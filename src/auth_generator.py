"""
auth_generator.py

Run this script ONCE manually per target site, or whenever your session expires.
It opens a real visible browser window so you can log in yourself — handling
any 2FA, biometrics, or CAPTCHA that would block an automated agent.

Once you've successfully reached the authenticated dashboard, press ENTER in
the terminal and the script captures the full browser storage state (cookies +
local storage) and saves it to auth_session.json at the project root.

Usage:
    python src/auth_generator.py
"""

import asyncio
import json
from pathlib import Path
from playwright.async_api import async_playwright

# ── Configuration ────────────────────────────────────────────────────────────

# The URL the browser will open first — change this to your target site's login page.
TARGET_URL = "https://example.com/login"

# Where the captured session state will be saved.
# This path is relative to the project root (one level up from src/).
AUTH_SESSION_PATH = Path(__file__).parent.parent / "auth_session.json"

# ── Main Routine ──────────────────────────────────────────────────────────────

async def capture_auth_session():
    """
    Opens a headed (visible) Chromium browser, navigates to the target login
    page, waits for the user to complete authentication manually, then captures
    and saves the full browser storage state.
    """

    async with async_playwright() as p:

        # Launch a VISIBLE (headed) browser — headless=False is intentional here.
        # The user needs to see the browser to type credentials, solve 2FA, etc.
        # A persistent context is used so the browser behaves like a real profile
        # (retains cookies, local storage, session storage across pages).
        browser = await p.chromium.launch(headless=False)

        # Create a fresh browser context — this is the isolated "profile" that
        # will hold all the session data we want to capture.
        context = await browser.new_context()

        # Open a new page (tab) inside that context.
        page = await context.new_page()

        # Navigate to the login page of the target site.
        print(f"\n[auth_generator] Opening: {TARGET_URL}")
        await page.goto(TARGET_URL)

        # ── Hand control to the human ─────────────────────────────────────────
        # The script pauses here. The browser window is open and fully interactive.
        # The user logs in manually — including any 2FA, SMS codes, biometrics,
        # or CAPTCHA challenges that an automated agent cannot handle.
        print("\n[auth_generator] Browser is open.")
        print("[auth_generator] Log in manually in the browser window.")
        print("[auth_generator] Once you have reached the authenticated dashboard,")
        input("[auth_generator] press ENTER here to capture the session...\n")

        # ── Capture the storage state ─────────────────────────────────────────
        # storage_state() extracts the full browser context state:
        #   - All cookies (session tokens, auth tokens, etc.)
        #   - localStorage entries
        #   - sessionStorage entries
        # This is everything the target site needs to recognize the browser as
        # already authenticated — no password required on future visits.
        storage_state = await context.storage_state()

        # Save the captured state to auth_session.json.
        # This file is loaded by browser_agent.py to initialize authenticated
        # sessions without going through the login flow again.
        AUTH_SESSION_PATH.write_text(
            json.dumps(storage_state, indent=2),
            encoding="utf-8"
        )

        print(f"[auth_generator] Session saved to: {AUTH_SESSION_PATH}")
        print("[auth_generator] You can now close this script and run the agent.")

        # Close the browser cleanly.
        await browser.close()


# ── Entry Point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    # asyncio.run() is the standard way to execute an async function from a
    # synchronous entry point in Python 3.7+.
    asyncio.run(capture_auth_session())
