from __future__ import annotations

from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, Request, status
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy import delete
from sqlmodel import select
from sqlmodel.ext.asyncio.session import AsyncSession

from app.db import get_session, init_db
from app.game_logic import evaluate_guess, generate_room_code, generate_secret, is_valid_secret
from app.models import (
    Game,
    Guess,
    GuessRequest,
    RestartRoomRequest,
    RoomCreateRequest,
    RoomJoinRequest,
    SecretRequest,
    SoloGameCreate,
)

BASE_DIR = Path(__file__).resolve().parent

app = FastAPI(title="Picas y Fijas")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")
templates = Jinja2Templates(directory=str(BASE_DIR / "templates"))


@app.on_event("startup")
async def on_startup() -> None:
    await init_db()


@app.get("/", response_class=HTMLResponse)
def read_root(request: Request) -> HTMLResponse:
    return templates.TemplateResponse("index.html", {"request": request})


@app.get("/api/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


def _clean_name(name: str) -> str:
    cleaned = name.strip()
    if not cleaned:
        raise HTTPException(status_code=400, detail="El nombre del jugador es obligatorio")
    return cleaned


def _serialize_guess(guess: Guess) -> dict[str, object]:
    return {
        "id": guess.id,
        "player_name": guess.player_name,
        "guess": guess.guess,
        "picas": guess.picas,
        "fijas": guess.fijas,
        "created_at": guess.created_at.isoformat(),
    }


def _serialize_game(game: Game, guesses: list[Guess] | None = None) -> dict[str, object]:
    attempts_left = max(game.max_attempts - game.attempts_used, 0) if game.max_attempts else None
    return {
        "id": game.id,
        "room_code": game.room_code,
        "mode": game.mode,
        "status": game.status,
        "player1_name": game.player1_name,
        "player2_name": game.player2_name,
        "player1_secret_set": bool(game.player1_secret),
        "player2_secret_set": bool(game.player2_secret),
        "current_turn_name": game.current_turn_name,
        "winner_name": game.winner_name,
        "attempts_used": game.attempts_used,
        "max_attempts": game.max_attempts,
        "attempts_left": attempts_left,
        "guesses": [_serialize_guess(guess) for guess in (guesses or [])],
    }


async def _load_guesses(session: AsyncSession, game_id: int) -> list[Guess]:
    result = await session.execute(select(Guess).where(Guess.game_id == game_id).order_by(Guess.id))
    return list(result.scalars().all())


async def _find_room(session: AsyncSession, room_code: str) -> Game:
    result = await session.execute(
        select(Game).where(Game.room_code == room_code, Game.mode == "pvp")
    )
    game = result.scalar_one_or_none()
    if game is None:
        raise HTTPException(status_code=404, detail="Sala no encontrada")
    return game


def _ensure_room_player(game: Game, player_name: str) -> None:
    if player_name not in {game.player1_name, game.player2_name}:
        raise HTTPException(status_code=403, detail="No perteneces a esta sala")


async def _new_room_code(session: AsyncSession) -> str:
    for _ in range(30):
        candidate = generate_room_code()
        result = await session.execute(select(Game.id).where(Game.room_code == candidate))
        if result.first() is None:
            return candidate
    raise HTTPException(status_code=500, detail="No fue posible generar el codigo de sala")


@app.post("/api/games/solo")
async def create_solo_game(
    payload: SoloGameCreate, session: AsyncSession = Depends(get_session)
) -> dict[str, object]:
    player_name = _clean_name(payload.player_name)

    machine_secret = payload.machine_secret or generate_secret()
    if not is_valid_secret(machine_secret):
        raise HTTPException(status_code=400, detail="Numero secreto de maquina invalido")

    game = Game(
        mode="solo",
        player1_name=player_name,
        machine_secret=machine_secret,
        status="in_progress",
        current_turn_name=player_name,
        max_attempts=10,
        attempts_used=0,
    )
    session.add(game)
    await session.commit()
    await session.refresh(game)

    return _serialize_game(game)


@app.get("/api/games/solo/{game_id}")
async def get_solo_game(
    game_id: int, session: AsyncSession = Depends(get_session)
) -> dict[str, object]:
    result = await session.execute(select(Game).where(Game.id == game_id, Game.mode == "solo"))
    game = result.scalar_one_or_none()
    if game is None:
        raise HTTPException(status_code=404, detail="Partida no encontrada")

    guesses = await _load_guesses(session, game.id)
    return _serialize_game(game, guesses)


@app.post("/api/games/solo/{game_id}/guess")
async def guess_solo(
    game_id: int, payload: GuessRequest, session: AsyncSession = Depends(get_session)
) -> dict[str, object]:
    result = await session.execute(select(Game).where(Game.id == game_id, Game.mode == "solo"))
    game = result.scalar_one_or_none()
    if game is None:
        raise HTTPException(status_code=404, detail="Partida no encontrada")
    if game.status != "in_progress":
        raise HTTPException(status_code=409, detail="La partida ya termino")

    player_name = _clean_name(payload.player_name)
    if player_name != game.player1_name:
        raise HTTPException(status_code=403, detail="Jugador invalido para esta partida")
    if not is_valid_secret(payload.guess):
        raise HTTPException(
            status_code=400,
            detail="El intento debe ser un numero valido de 4 cifras sin repetir",
        )

    picas, fijas = evaluate_guess(game.machine_secret or "", payload.guess)
    game.attempts_used += 1

    guess = Guess(
        game_id=game.id,
        player_name=player_name,
        guess=payload.guess,
        picas=picas,
        fijas=fijas,
    )
    session.add(guess)

    if fijas == 4:
        game.status = "finished"
        game.winner_name = player_name
    elif game.attempts_used >= game.max_attempts:
        game.status = "finished"
        game.winner_name = "machine"

    await session.commit()
    await session.refresh(game)
    guesses = await _load_guesses(session, game.id)
    return _serialize_game(game, guesses)


@app.post("/api/rooms")
async def create_room(
    payload: RoomCreateRequest, session: AsyncSession = Depends(get_session)
) -> dict[str, object]:
    player_name = _clean_name(payload.player_name)
    room_code = await _new_room_code(session)

    game = Game(
        room_code=room_code,
        mode="pvp",
        player1_name=player_name,
        status="waiting_for_player",
    )
    session.add(game)
    await session.commit()
    await session.refresh(game)

    return _serialize_game(game)


@app.post("/api/rooms/join")
async def join_room(
    payload: RoomJoinRequest, session: AsyncSession = Depends(get_session)
) -> dict[str, object]:
    player_name = _clean_name(payload.player_name)
    room_code = payload.room_code.strip()
    if len(room_code) != 8 or not room_code.isdigit():
        raise HTTPException(status_code=400, detail="El codigo de sala debe tener 8 digitos")

    game = await _find_room(session, room_code)

    if game.player1_name == player_name or game.player2_name == player_name:
        guesses = await _load_guesses(session, game.id)
        return _serialize_game(game, guesses)

    if game.player2_name is not None:
        raise HTTPException(status_code=409, detail="La sala ya tiene dos jugadores")

    game.player2_name = player_name
    game.status = "waiting_for_secrets"
    await session.commit()
    await session.refresh(game)
    return _serialize_game(game)


@app.get("/api/rooms/{room_code}")
async def get_room(
    room_code: str, session: AsyncSession = Depends(get_session)
) -> dict[str, object]:
    game = await _find_room(session, room_code)
    guesses = await _load_guesses(session, game.id)
    return _serialize_game(game, guesses)


@app.post("/api/rooms/{room_code}/secret")
async def set_secret(
    room_code: str,
    payload: SecretRequest,
    session: AsyncSession = Depends(get_session),
) -> dict[str, object]:
    game = await _find_room(session, room_code)
    player_name = _clean_name(payload.player_name)
    _ensure_room_player(game, player_name)

    if not is_valid_secret(payload.secret):
        raise HTTPException(
            status_code=400,
            detail="El secreto debe ser un numero valido de 4 cifras sin repetir",
        )

    if player_name == game.player1_name:
        game.player1_secret = payload.secret
    elif player_name == game.player2_name:
        game.player2_secret = payload.secret

    if game.player1_secret and game.player2_secret:
        game.status = "in_progress"
        game.current_turn_name = game.player1_name

    await session.commit()
    await session.refresh(game)
    guesses = await _load_guesses(session, game.id)
    return _serialize_game(game, guesses)


@app.post("/api/rooms/{room_code}/guess")
async def guess_room(
    room_code: str,
    payload: GuessRequest,
    session: AsyncSession = Depends(get_session),
) -> dict[str, object]:
    game = await _find_room(session, room_code)

    if game.status != "in_progress":
        raise HTTPException(status_code=409, detail="La partida no esta en curso")

    player_name = _clean_name(payload.player_name)
    _ensure_room_player(game, player_name)

    if player_name != game.current_turn_name:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="No es tu turno")

    if not is_valid_secret(payload.guess):
        raise HTTPException(
            status_code=400,
            detail="El intento debe ser un numero valido de 4 cifras sin repetir",
        )

    if player_name == game.player1_name:
        opponent_secret = game.player2_secret
        next_player = game.player2_name
    else:
        opponent_secret = game.player1_secret
        next_player = game.player1_name

    if not opponent_secret:
        raise HTTPException(status_code=409, detail="Aun faltan secretos por definir")

    picas, fijas = evaluate_guess(opponent_secret, payload.guess)

    guess = Guess(
        game_id=game.id,
        player_name=player_name,
        guess=payload.guess,
        picas=picas,
        fijas=fijas,
    )
    session.add(guess)

    if fijas == 4:
        game.status = "finished"
        game.winner_name = player_name
        game.current_turn_name = None
    else:
        game.current_turn_name = next_player

    await session.commit()
    await session.refresh(game)
    guesses = await _load_guesses(session, game.id)
    return _serialize_game(game, guesses)


@app.post("/api/rooms/{room_code}/restart")
async def restart_room(
    room_code: str,
    payload: RestartRoomRequest,
    session: AsyncSession = Depends(get_session),
) -> dict[str, object]:
    game = await _find_room(session, room_code)
    player_name = _clean_name(payload.player_name)
    _ensure_room_player(game, player_name)

    game.player1_secret = None
    game.player2_secret = None
    game.winner_name = None
    game.current_turn_name = None
    game.status = "waiting_for_secrets" if game.player2_name else "waiting_for_player"

    await session.execute(delete(Guess).where(Guess.game_id == game.id))
    await session.commit()
    await session.refresh(game)
    return _serialize_game(game)
