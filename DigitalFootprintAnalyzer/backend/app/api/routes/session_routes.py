"""
Session Management Routes

Provides REST API endpoints for managing authentication sessions
for social media platforms (Instagram, Facebook, LinkedIn).

Endpoints:
- GET  /api/sessions              - List all session statuses
- GET  /api/sessions/{platform}   - Get session status for a platform
- DELETE /api/sessions/{platform} - Delete a session
- POST /api/sessions/{platform}/login - Automated headless login with credentials
- POST /api/sessions/{platform}/upload-cookies - Upload cookies from browser
"""

from fastapi import APIRouter, HTTPException, Header, Body
from fastapi.responses import JSONResponse
from pydantic import BaseModel
from typing import Optional, Dict, Any, List
import json
import logging
from datetime import datetime, timedelta
from playwright.async_api import async_playwright
import asyncio

from app.osint.session_manager import SessionManager

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/sessions", tags=["sessions"])

# Initialize session manager
session_manager = SessionManager()


# =============================================================================
# REQUEST MODELS
# =============================================================================

class LoginRequest(BaseModel):
    email: str
    password: str


class CookieUploadRequest(BaseModel):
    cookies: List[Dict[str, Any]]


# =============================================================================
# REST ENDPOINTS
# =============================================================================

@router.get("")
async def get_all_sessions():
    """
    Get status of all platform sessions.

    Returns:
        Dict mapping platform names to their status info
    """
    try:
        statuses = session_manager.get_all_sessions_status()
        return JSONResponse({
            "status": "success",
            "sessions": statuses,
            "platforms": SessionManager.SUPPORTED_PLATFORMS
        })
    except Exception as e:
        logger.error(f"Error getting session statuses: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{platform}")
async def get_session_status(platform: str):
    """
    Get status of a specific platform's session.

    Args:
        platform: Platform name (instagram, facebook, linkedin)

    Returns:
        Session status info
    """
    try:
        platform = platform.lower()
        if platform not in SessionManager.SUPPORTED_PLATFORMS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported platform. Supported: {SessionManager.SUPPORTED_PLATFORMS}"
            )

        status = session_manager.validate_session(platform)
        return JSONResponse({"status": "success", "session": status})

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting session status for {platform}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.delete("/{platform}")
async def delete_session(platform: str):
    """
    Delete a session for a platform.

    Args:
        platform: Platform name

    Returns:
        Success status
    """
    try:
        platform = platform.lower()
        if platform not in SessionManager.SUPPORTED_PLATFORMS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported platform. Supported: {SessionManager.SUPPORTED_PLATFORMS}"
            )

        success = session_manager.delete_session(platform)

        if success:
            return JSONResponse({
                "status": "success",
                "message": f"Session for {platform} deleted successfully"
            })
        else:
            raise HTTPException(status_code=404, detail=f"Session not found for {platform}")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error deleting session for {platform}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# COOKIE UPLOAD ENDPOINT
# =============================================================================

@router.post("/{platform}/upload-cookies")
async def upload_cookies(platform: str, body: CookieUploadRequest):
    """
    Upload cookies extracted from your browser to create a session.

    Steps for the user:
    1. Open the platform in your browser and log in
    2. Install a cookie export extension (e.g. EditThisCookie, Cookie-Editor)
    3. Export cookies as JSON
    4. Paste the JSON array here

    Args:
        platform: Platform name (instagram, facebook, linkedin)
        body: JSON body with 'cookies' array

    Returns:
        Success status
    """
    try:
        platform = platform.lower()
        if platform not in SessionManager.SUPPORTED_PLATFORMS:
            raise HTTPException(
                status_code=400,
                detail=f"Unsupported platform. Supported: {SessionManager.SUPPORTED_PLATFORMS}"
            )

        cookies = body.cookies
        if not cookies or len(cookies) == 0:
            raise HTTPException(status_code=400, detail="No cookies provided")

        # Validate essential cookies are present
        essential_cookies = {
            "facebook": ["c_user", "xs"],
            "instagram": ["sessionid"],
            "linkedin": ["li_at"],
        }

        required = essential_cookies.get(platform, [])
        found = [c.get("name", "") for c in cookies]
        missing = [r for r in required if r not in found]

        if missing:
            raise HTTPException(
                status_code=400,
                detail=f"Missing essential cookies for {platform}: {missing}. "
                       f"Required: {required}. Found: {found[:10]}"
            )

        # Build a session-compatible structure
        # The session_manager expects cookies in Playwright format
        formatted_cookies = []
        for c in cookies:
            # Normalize sameSite — Playwright only accepts Strict|Lax|None
            raw_ss = str(c.get("sameSite", "None")).strip().lower()
            ss_map = {
                "strict": "Strict",
                "lax": "Lax",
                "none": "None",
                "no_restriction": "None",   # Chrome export format
                "unspecified": "Lax",        # Chrome unspecified → Lax
                "0": "None",                 # Numeric fallback
                "1": "Lax",
                "2": "Strict",
            }
            safe_ss = ss_map.get(raw_ss, "Lax")

            cookie = {
                "name": c.get("name", ""),
                "value": c.get("value", ""),
                "domain": c.get("domain", f".{platform}.com"),
                "path": c.get("path", "/"),
                "secure": c.get("secure", True),
                "httpOnly": c.get("httpOnly", False),
                "sameSite": safe_ss,
            }
            if c.get("expires") or c.get("expirationDate"):
                cookie["expires"] = c.get("expires") or c.get("expirationDate")
            formatted_cookies.append(cookie)

        # Save as session
        storage_state = {
            "cookies": formatted_cookies,
            "origins": []
        }

        success = session_manager.save_session(platform, storage_state)

        if success:
            return JSONResponse({
                "status": "success",
                "message": f"Session for {platform} saved from uploaded cookies",
                "cookies_count": len(formatted_cookies),
                "platform": platform
            })
        else:
            raise HTTPException(status_code=500, detail="Failed to save session")

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error uploading cookies for {platform}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# =============================================================================
# AUTOMATED LOGIN ENDPOINT (Headless Playwright)
# =============================================================================

@router.post("/{platform}/login")
async def automated_login(platform: str, body: LoginRequest):
    """
    Automated headless login using Playwright.

    Launches a headless browser inside the container, navigates to the
    platform's login page, enters provided credentials, and captures
    session cookies on successful login.

    Note: May fail if the platform requires CAPTCHA or 2FA. In that case,
    use the cookie upload method instead.

    Args:
        platform: Platform name (instagram, facebook, linkedin)
        body: JSON body with 'email' and 'password'

    Returns:
        Success/failure status
    """
    platform = platform.lower()
    if platform not in SessionManager.SUPPORTED_PLATFORMS:
        raise HTTPException(
            status_code=400,
            detail=f"Unsupported platform. Supported: {SessionManager.SUPPORTED_PLATFORMS}"
        )

    email = body.email
    password = body.password

    if not email or not password:
        raise HTTPException(status_code=400, detail="Email and password are required")

    logger.info(f"🔐 Attempting automated login for {platform}...")

    try:
        async with async_playwright() as pw:
            browser = await pw.chromium.launch(
                headless=True,
                args=[
                    '--disable-blink-features=AutomationControlled',
                    '--disable-dev-shm-usage',
                    '--no-sandbox',
                ]
            )

            context = await browser.new_context(
                viewport={'width': 1280, 'height': 800},
                user_agent=(
                    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                    'AppleWebKit/537.36 (KHTML, like Gecko) '
                    'Chrome/120.0.0.0 Safari/537.36'
                )
            )
            context.set_default_timeout(30000)
            page = await context.new_page()

            success = False
            error_detail = ""

            # ---- FACEBOOK ----
            if platform == "facebook":
                try:
                    await page.goto("https://www.facebook.com/", wait_until="domcontentloaded", timeout=30000)
                    await page.wait_for_timeout(2000)

                    # Fill login form
                    await page.fill('input[name="email"]', email, timeout=10000)
                    await page.fill('input[name="pass"]', password, timeout=10000)
                    await page.click('button[name="login"]', timeout=10000)

                    # Wait for navigation after login
                    await page.wait_for_timeout(5000)

                    # Check for successful login
                    cookies = await context.cookies()
                    has_c_user = any(c['name'] == 'c_user' for c in cookies)

                    if has_c_user:
                        success = True
                    else:
                        # Check for checkpoint/2FA
                        current_url = page.url
                        if "checkpoint" in current_url:
                            error_detail = "Facebook requires additional verification (checkpoint/2FA). Please use cookie upload instead."
                        elif "login" in current_url:
                            error_detail = "Login failed — invalid credentials or account locked."
                        else:
                            error_detail = f"Login uncertain — no session cookie found. Current URL: {current_url}"

                except Exception as e:
                    error_detail = f"Facebook login error: {str(e)}"

            # ---- INSTAGRAM ----
            elif platform == "instagram":
                try:
                    await page.goto("https://www.instagram.com/accounts/login/", wait_until="domcontentloaded", timeout=30000)
                    await page.wait_for_timeout(3000)

                    # Accept cookies dialog if present
                    try:
                        btn = page.locator('button:has-text("Allow")')
                        if await btn.count() > 0:
                            await btn.first.click(timeout=3000)
                            await page.wait_for_timeout(1000)
                    except:
                        pass

                    # Fill login form
                    await page.fill('input[name="username"]', email, timeout=10000)
                    await page.fill('input[name="password"]', password, timeout=10000)
                    await page.wait_for_timeout(500)
                    await page.click('button[type="submit"]', timeout=10000)

                    # Wait for navigation
                    await page.wait_for_timeout(6000)

                    # Check for successful login
                    cookies = await context.cookies()
                    has_sessionid = any(c['name'] == 'sessionid' for c in cookies)

                    if has_sessionid:
                        success = True
                    else:
                        current_url = page.url
                        if "challenge" in current_url or "two_factor" in current_url:
                            error_detail = "Instagram requires 2FA verification. Please use cookie upload instead."
                        elif "login" in current_url:
                            error_detail = "Login failed — invalid credentials or account locked."
                        else:
                            error_detail = f"Login uncertain — no session cookie found. URL: {current_url}"

                except Exception as e:
                    error_detail = f"Instagram login error: {str(e)}"

            # ---- LINKEDIN ----
            elif platform == "linkedin":
                try:
                    await page.goto("https://www.linkedin.com/login", wait_until="domcontentloaded", timeout=30000)
                    await page.wait_for_timeout(2000)

                    await page.fill('#username', email, timeout=10000)
                    await page.fill('#password', password, timeout=10000)
                    await page.click('button[type="submit"]', timeout=10000)

                    await page.wait_for_timeout(5000)

                    cookies = await context.cookies()
                    has_li_at = any(c['name'] == 'li_at' for c in cookies)

                    if has_li_at:
                        success = True
                    else:
                        current_url = page.url
                        if "checkpoint" in current_url or "challenge" in current_url:
                            error_detail = "LinkedIn requires verification. Please use cookie upload instead."
                        elif "login" in current_url:
                            error_detail = "Login failed — invalid credentials."
                        else:
                            error_detail = f"Login uncertain — no session cookie. URL: {current_url}"

                except Exception as e:
                    error_detail = f"LinkedIn login error: {str(e)}"

            # ---- Save session if successful ----
            if success:
                storage_state = await context.storage_state()
                session_manager.save_session(platform, storage_state)
                logger.info(f"✅ Automated login successful for {platform}")

                await browser.close()
                return JSONResponse({
                    "status": "success",
                    "message": f"Successfully logged into {platform} and saved session",
                    "platform": platform,
                    "saved_at": datetime.now().isoformat()
                })
            else:
                await browser.close()
                logger.warning(f"❌ Automated login failed for {platform}: {error_detail}")
                return JSONResponse(
                    status_code=401,
                    content={
                        "status": "error",
                        "message": error_detail or f"Login failed for {platform}",
                        "platform": platform,
                        "suggestion": "Try uploading cookies from your browser instead."
                    }
                )

    except Exception as e:
        logger.error(f"Automated login error for {platform}: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Login process failed: {str(e)}. Try uploading cookies instead."
        )
