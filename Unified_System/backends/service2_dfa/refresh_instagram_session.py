"""
Refresh Instagram Session

This script helps you refresh the Instagram session when it expires.

OPTION 1: Using Browser Extension (RECOMMENDED)
-----------------------------------------------
1. Open Chrome with the DigitalFootprint extension
2. Navigate to Instagram and login
3. The extension will automatically capture and save the session
4. Session file will be saved to: backend/app/osint/sessions/instagram_session.json

OPTION 2: Manual Playwright Browser (Interactive)
--------------------------------------------------
This script will open a real browser window where you can:
1. Login to Instagram manually
2. Complete any 2FA/verification
3. The script will then capture and save the session cookies

Run: python refresh_instagram_session.py
"""

import asyncio
import json
import logging
from pathlib import Path
from playwright.async_api import async_playwright

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

SESSIONS_DIR = Path(__file__).parent / "app" / "osint" / "sessions"
INSTAGRAM_SESSION_FILE = SESSIONS_DIR / "instagram_session.json"


async def refresh_instagram_session_interactive():
    """
    Open an interactive browser for manual Instagram login.
    Captures cookies after login and saves them.
    """
    logger.info("=" * 80)
    logger.info("INSTAGRAM SESSION REFRESH - Interactive Mode")
    logger.info("=" * 80)

    # Ensure sessions directory exists
    SESSIONS_DIR.mkdir(parents=True, exist_ok=True)

    async with async_playwright() as p:
        logger.info("🌐 Launching browser (headful mode)...")

        # Launch browser in HEADFUL mode (user can see and interact)
        browser = await p.chromium.launch(
            headless=False,  # Show browser window
            args=[
                '--disable-blink-features=AutomationControlled',
                '--disable-dev-shm-usage'
            ]
        )

        # Create browser context
        context = await browser.new_context(
            viewport={'width': 1280, 'height': 720},
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        )

        page = await context.new_page()

        logger.info("=" * 80)
        logger.info("📸 INSTRUCTIONS:")
        logger.info("=" * 80)
        logger.info("1. A browser window will open")
        logger.info("2. Login to Instagram manually in the browser")
        logger.info("3. Complete any 2FA/verification if needed")
        logger.info("4. Once logged in, navigate to your Instagram homepage")
        logger.info("5. Return to this terminal and press ENTER")
        logger.info("=" * 80)

        # Navigate to Instagram
        logger.info("\n🔗 Opening Instagram...")
        await page.goto("https://www.instagram.com", wait_until="domcontentloaded")

        # Wait for user to login
        input("\n⏸️  Press ENTER after you have successfully logged in to Instagram... ")

        # Give a moment for page to settle
        await asyncio.sleep(2)

        # Capture cookies
        logger.info("\n🍪 Capturing session cookies...")
        cookies = await context.cookies()

        if not cookies:
            logger.error("❌ No cookies found! Make sure you logged in successfully.")
            await browser.close()
            return False

        # Check if we have essential Instagram cookies
        has_essential = any(c['name'] in ['sessionid', 'csrftoken'] for c in cookies)
        if not has_essential:
            logger.warning("⚠️  Missing essential Instagram cookies (sessionid, csrftoken)")
            logger.warning("Make sure you are fully logged in")

        # Save session
        from datetime import datetime
        session_data = {
            "metadata": {
                "platform": "instagram",
                "created_at": datetime.now().isoformat(),
                "version": "1.0"
            },
            "storageState": {
                "cookies": cookies
            }
        }

        with open(INSTAGRAM_SESSION_FILE, 'w') as f:
            json.dump(session_data, f, indent=2)

        logger.info(f"✅ Session saved successfully!")
        logger.info(f"📁 Location: {INSTAGRAM_SESSION_FILE}")
        logger.info(f"🍪 Captured {len(cookies)} cookies")

        # Show some cookie info
        logger.info("\n📋 Cookie Summary:")
        for cookie in cookies[:5]:  # Show first 5
            logger.info(f"   - {cookie['name']}: {cookie['value'][:20]}..." if len(cookie['value']) > 20 else f"   - {cookie['name']}: {cookie['value']}")
        if len(cookies) > 5:
            logger.info(f"   ... and {len(cookies) - 5} more cookies")

        logger.info("\n🎉 Instagram session refresh complete!")
        logger.info("You can now close the browser window.")

        # Wait a bit before closing
        await asyncio.sleep(3)
        await browser.close()

        return True


async def check_current_session():
    """Check if an Instagram session exists and show its status."""
    if not INSTAGRAM_SESSION_FILE.exists():
        logger.info("❌ No Instagram session found")
        logger.info(f"📁 Expected location: {INSTAGRAM_SESSION_FILE}")
        return False

    try:
        with open(INSTAGRAM_SESSION_FILE, 'r') as f:
            session = json.load(f)

        cookies = session.get('cookies', [])
        timestamp = session.get('timestamp', 0)

        logger.info("=" * 80)
        logger.info("CURRENT INSTAGRAM SESSION STATUS")
        logger.info("=" * 80)
        logger.info(f"📁 File: {INSTAGRAM_SESSION_FILE}")
        logger.info(f"🍪 Cookies: {len(cookies)}")
        logger.info(f"⏰ Timestamp: {timestamp}")

        # Check for essential cookies
        essential_cookies = ['sessionid', 'csrftoken', 'ds_user_id']
        found_essential = [c['name'] for c in cookies if c['name'] in essential_cookies]

        if found_essential:
            logger.info(f"✅ Essential cookies found: {', '.join(found_essential)}")
        else:
            logger.warning(f"⚠️  Missing essential cookies")

        logger.info("=" * 80)
        return True

    except Exception as e:
        logger.error(f"❌ Error reading session: {e}")
        return False


async def main():
    """Main function."""
    logger.info("\n")
    logger.info("╔" + "=" * 78 + "╗")
    logger.info("║" + " " * 20 + "INSTAGRAM SESSION REFRESH TOOL" + " " * 27 + "║")
    logger.info("╚" + "=" * 78 + "╝")
    logger.info("\n")

    # Check current session
    logger.info("📊 Checking current session status...\n")
    await check_current_session()

    logger.info("\n")
    logger.info("Choose an option:")
    logger.info("  1. Refresh session (open browser for manual login)")
    logger.info("  2. Check current session status only")
    logger.info("  3. Exit")

    choice = input("\nEnter choice (1-3): ").strip()

    if choice == "1":
        logger.info("\n🔄 Starting interactive session refresh...\n")
        success = await refresh_instagram_session_interactive()
        if success:
            logger.info("\n✅ Session refresh completed successfully!")
            logger.info("\n💡 TIP: Test the new session by running:")
            logger.info("   python test_instagram_direct.py")
        else:
            logger.error("\n❌ Session refresh failed")

    elif choice == "2":
        logger.info("\n📊 Session status shown above")

    else:
        logger.info("\n👋 Exiting...")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("\n\n⚠️  Interrupted by user")
    except Exception as e:
        logger.error(f"\n❌ Error: {e}", exc_info=True)