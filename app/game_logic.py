from __future__ import annotations

import random
from typing import Tuple


def is_valid_secret(number: str) -> bool:
    """Validate a 4-digit number with all unique digits."""
    return len(number) == 4 and number.isdigit() and len(set(number)) == 4


def evaluate_guess(secret: str, guess: str) -> Tuple[int, int]:
    """Return (picas, fijas) for a guess against the secret."""
    if not is_valid_secret(secret) or not is_valid_secret(guess):
        raise ValueError("secret and guess must be valid 4-digit unique numbers")

    fijas = sum(1 for i in range(4) if secret[i] == guess[i])
    picas = sum(1 for digit in guess if digit in secret) - fijas
    return picas, fijas


def generate_secret() -> str:
    digits = random.sample("0123456789", 4)
    return "".join(digits)


def generate_room_code() -> str:
    return f"{random.randint(0, 99_999_999):08d}"
