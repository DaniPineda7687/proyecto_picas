def test_solo_game_loses_after_ten_attempts(client):
    create_response = client.post(
        "/api/games/solo", json={"player_name": "Ana", "machine_secret": "1234"}
    )
    assert create_response.status_code == 200
    game_id = create_response.json()["id"]

    attempts = [
        "5678",
        "5670",
        "5671",
        "5672",
        "5673",
        "5689",
        "5690",
        "5698",
        "5708",
        "5789",
    ]

    last_payload = None
    for attempt in attempts:
        response = client.post(
            f"/api/games/solo/{game_id}/guess",
            json={"player_name": "Ana", "guess": attempt},
        )
        assert response.status_code == 200
        last_payload = response.json()

    assert last_payload["status"] == "finished"
    assert last_payload["winner_name"] == "machine"
    assert last_payload["attempts_used"] == 10
    assert last_payload["attempts_left"] == 0


def test_room_full_and_idempotent_join(client):
    created = client.post("/api/rooms", json={"player_name": "Ana"})
    room_code = created.json()["room_code"]

    first_join = client.post(
        "/api/rooms/join", json={"player_name": "Beto", "room_code": room_code}
    )
    second_join_same_player = client.post(
        "/api/rooms/join", json={"player_name": "Beto", "room_code": room_code}
    )
    full_join = client.post(
        "/api/rooms/join", json={"player_name": "Carla", "room_code": room_code}
    )

    assert first_join.status_code == 200
    assert second_join_same_player.status_code == 200
    assert full_join.status_code == 409


def test_room_game_win_and_restart(client):
    created = client.post("/api/rooms", json={"player_name": "Ana"})
    room_code = created.json()["room_code"]

    join = client.post("/api/rooms/join", json={"player_name": "Beto", "room_code": room_code})
    assert join.status_code == 200

    set_one = client.post(
        f"/api/rooms/{room_code}/secret", json={"player_name": "Ana", "secret": "1234"}
    )
    set_two = client.post(
        f"/api/rooms/{room_code}/secret", json={"player_name": "Beto", "secret": "5678"}
    )

    assert set_one.status_code == 200
    assert set_two.status_code == 200
    assert set_two.json()["status"] == "in_progress"

    win_guess = client.post(
        f"/api/rooms/{room_code}/guess",
        json={"player_name": "Ana", "guess": "5678"},
    )

    assert win_guess.status_code == 200
    payload = win_guess.json()
    assert payload["status"] == "finished"
    assert payload["winner_name"] == "Ana"
    assert payload["guesses"]

    restart = client.post(
        f"/api/rooms/{room_code}/restart", json={"player_name": "Ana"}
    )

    assert restart.status_code == 200
    restarted = restart.json()
    assert restarted["status"] == "waiting_for_secrets"
    assert restarted["winner_name"] is None

    after_restart = client.get(f"/api/rooms/{room_code}")
    assert after_restart.status_code == 200
    assert after_restart.json()["guesses"] == []
