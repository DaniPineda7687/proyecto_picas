from pytest_bdd import given, parsers, scenarios, then, when

scenarios("features/game_service.feature")


@given(
    parsers.parse('existe una partida solo para "{player}" con secreto de máquina "{secret}"'),
    target_fixture="solo_game",
)
def solo_game(client, player, secret):
    response = client.post(
        "/api/games/solo", json={"player_name": player, "machine_secret": secret}
    )
    assert response.status_code == 200
    return {"game": response.json(), "last_response": None}


@when(parsers.parse('"{player}" intenta con "{guess}" en esa partida solo'))
def solo_guess(client, solo_game, player, guess):
    game_id = solo_game["game"]["id"]
    response = client.post(
        f"/api/games/solo/{game_id}/guess",
        json={"player_name": player, "guess": guess},
    )
    solo_game["last_response"] = response


@then(parsers.parse('la partida solo queda terminada y gana "{winner}"'))
def solo_result(solo_game, winner):
    response = solo_game["last_response"]
    assert response.status_code == 200
    payload = response.json()
    assert payload["status"] == "finished"
    assert payload["winner_name"] == winner


@given(parsers.parse('existe una sala creada por "{player}"'), target_fixture="created_room")
def created_room(client, player):
    response = client.post("/api/rooms", json={"player_name": player})
    assert response.status_code == 200
    return {"game": response.json(), "join_ok": None, "join_error": None}


@when(parsers.parse('se unen "{player_ok}" y luego "{player_error}" a esa sala'))
def join_two_players(client, created_room, player_ok, player_error):
    room_code = created_room["game"]["room_code"]

    join_ok = client.post(
        "/api/rooms/join",
        json={"player_name": player_ok, "room_code": room_code},
    )
    join_error = client.post(
        "/api/rooms/join",
        json={"player_name": player_error, "room_code": room_code},
    )

    created_room["join_ok"] = join_ok
    created_room["join_error"] = join_error


@then(parsers.parse('la sala acepta a "{player_ok}" y rechaza a "{player_error}"'))
def room_full_validation(created_room, player_ok, player_error):
    assert created_room["join_ok"].status_code == 200
    assert created_room["join_ok"].json()["player2_name"] == player_ok

    assert created_room["join_error"].status_code == 409
    assert player_error


@given(
    parsers.parse('existe una sala lista para jugar entre "{player1}" y "{player2}"'),
    target_fixture="ready_room",
)
def ready_room(client, player1, player2):
    create = client.post("/api/rooms", json={"player_name": player1})
    room_code = create.json()["room_code"]
    join = client.post("/api/rooms/join", json={"player_name": player2, "room_code": room_code})
    assert join.status_code == 200

    set_one = client.post(
        f"/api/rooms/{room_code}/secret", json={"player_name": player1, "secret": "1234"}
    )
    assert set_one.status_code == 200
    set_two = client.post(
        f"/api/rooms/{room_code}/secret", json={"player_name": player2, "secret": "5678"}
    )
    assert set_two.status_code == 200

    return {"room_code": room_code, "response": None}


@when(parsers.parse('"{player}" intenta adivinar primero en esa sala'))
def wrong_turn_guess(client, ready_room, player):
    response = client.post(
        f"/api/rooms/{ready_room['room_code']}/guess",
        json={"player_name": player, "guess": "1234"},
    )
    ready_room["response"] = response


@then("el servicio rechaza porque no es su turno")
def turn_rejected(ready_room):
    assert ready_room["response"].status_code == 409
    assert "turno" in ready_room["response"].json()["detail"].lower()
