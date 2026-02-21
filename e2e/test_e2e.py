import os
import re

import httpx
from playwright.sync_api import expect, sync_playwright

BASE_URL = os.getenv("E2E_BASE_URL", "http://127.0.0.1:8000")


def test_solo_mode_win():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page()

        page.goto(f"{BASE_URL}/?test_secret=1234")
        page.fill("#playerNameInput", "Ana")
        page.click("#playSoloButton")

        page.fill("#soloGuessInput", "1234")
        page.click("#soloGuessButton")

        expect(page.locator("#soloStatus")).to_contain_text("Ganaste")
        browser.close()


def test_room_mode_create_join_and_win():
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page_a = browser.new_page()

        page_a.goto(BASE_URL)
        page_a.fill("#playerNameInput", "Ana")
        page_a.click("#createRoomButton")

        expect(page_a.locator("#roomCodeLabel")).to_have_text(re.compile(r"Sala:\s\d{8}"))
        room_text = page_a.locator("#roomCodeLabel").inner_text()
        room_code = room_text.split(":", 1)[1].strip()

        join_response = httpx.post(
            f"{BASE_URL}/api/rooms/join",
            json={"player_name": "Beto", "room_code": room_code},
            timeout=5.0,
        )
        assert join_response.status_code == 200

        secret_response = httpx.post(
            f"{BASE_URL}/api/rooms/{room_code}/secret",
            json={"player_name": "Beto", "secret": "5678"},
            timeout=5.0,
        )
        assert secret_response.status_code == 200

        expect(page_a.locator("#secretSetupBox")).to_be_visible()

        page_a.fill("#secretInput", "1234")
        page_a.click("#setSecretButton")

        expect(page_a.locator("#roomStatus")).to_contain_text("Es tu turno")
        page_a.fill("#roomGuessInput", "5678")
        page_a.click("#roomGuessButton")

        expect(page_a.locator("#roomStatus")).to_contain_text("Ganador: Ana")
        browser.close()
