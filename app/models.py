from __future__ import annotations

from datetime import datetime
from typing import Optional

from sqlmodel import Field, SQLModel


class Game(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    room_code: Optional[str] = Field(default=None, index=True, max_length=8)
    mode: str = Field(max_length=10)

    player1_name: str = Field(max_length=100)
    player2_name: Optional[str] = Field(default=None, max_length=100)

    player1_secret: Optional[str] = Field(default=None, max_length=4)
    player2_secret: Optional[str] = Field(default=None, max_length=4)
    machine_secret: Optional[str] = Field(default=None, max_length=4)

    status: str = Field(default="waiting", max_length=30)
    current_turn_name: Optional[str] = Field(default=None, max_length=100)
    winner_name: Optional[str] = Field(default=None, max_length=100)

    attempts_used: int = 0
    max_attempts: int = 0

    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)


class Guess(SQLModel, table=True):
    id: Optional[int] = Field(default=None, primary_key=True)
    game_id: int = Field(foreign_key="game.id", nullable=False, index=True)
    player_name: str = Field(max_length=100)
    guess: str = Field(max_length=4)
    picas: int
    fijas: int
    created_at: datetime = Field(default_factory=datetime.utcnow, nullable=False)


class SoloGameCreate(SQLModel):
    player_name: str = Field(min_length=1, max_length=100)
    machine_secret: Optional[str] = Field(default=None, max_length=4)


class GuessRequest(SQLModel):
    player_name: str = Field(min_length=1, max_length=100)
    guess: str = Field(min_length=4, max_length=4)


class RoomCreateRequest(SQLModel):
    player_name: str = Field(min_length=1, max_length=100)


class RoomJoinRequest(SQLModel):
    player_name: str = Field(min_length=1, max_length=100)
    room_code: str = Field(min_length=8, max_length=8)


class SecretRequest(SQLModel):
    player_name: str = Field(min_length=1, max_length=100)
    secret: str = Field(min_length=4, max_length=4)


class RestartRoomRequest(SQLModel):
    player_name: str = Field(min_length=1, max_length=100)
