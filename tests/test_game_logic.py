import pytest

from app.game_logic import evaluate_guess, generate_room_code, generate_secret, is_valid_secret


def test_secret_validation():
    assert is_valid_secret("1234") is True
    assert is_valid_secret("1123") is False
    assert is_valid_secret("12a4") is False
    assert is_valid_secret("123") is False


def test_evaluate_guess_counts_picas_and_fijas():
    picas, fijas = evaluate_guess("1234", "1243")
    assert picas == 2
    assert fijas == 2


def test_evaluate_guess_full_match():
    picas, fijas = evaluate_guess("5678", "5678")
    assert picas == 0
    assert fijas == 4


def test_evaluate_guess_rejects_invalid_data():
    with pytest.raises(ValueError):
        evaluate_guess("1234", "1123")


def test_generated_secret_is_valid():
    assert is_valid_secret(generate_secret()) is True


def test_room_code_has_8_digits():
    code = generate_room_code()
    assert len(code) == 8
    assert code.isdigit()
