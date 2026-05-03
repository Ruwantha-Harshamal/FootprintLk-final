# =============================================================================
# INSTAGRAM COLLECTOR
# =============================================================================
# Playwright-based collector for Instagram profile data.
# =============================================================================

"""
Instagram Collector

Collects public data from Instagram profiles using Playwright headless browser.
Supports both direct profile collection and native search-based discovery.

Features:
- Profile HTML extraction
- Bio and metadata collection
- Login wall detection
- Native search functionality
- Rate limiting and error handling

Example Usage:
    collector = InstagramCollector()
    await collector.initialize_browser()
    result = await collector.search("John Doe")
    await collector.close_browser()
"""

import asyncio
import logging
import re
from typing import Dict, Any, List, Optional
from bs4 import BeautifulSoup

from .base_collector import BaseCollector
from app.osint.content_scraper import ContentScraper

logger = logging.getLogger(__name__)


# =============================================================================
# INSTAGRAM COLLECTOR CLASS
# =============================================================================

class InstagramCollector(BaseCollector):
    """
    Instagram profile data collector with native search support.
    """
    
    SEARCH_URL = "https://www.instagram.com/"

    def __init__(self, session_manager=None, user_agent=None, proxy=None):
        super().__init__(session_manager=session_manager, user_agent=user_agent, proxy=proxy)
        self.content_scraper = ContentScraper("instagram")

    def get_platform_name(self) -> str:
        """Get platform name."""
        return "instagram"

    async def collect(self, url: str, scrape_posts: bool = False, max_posts: int = 20) -> Dict[str, Any]:
        """
        Collect data from an Instagram profile.
        
        Args:
            url: Instagram profile URL
            scrape_posts: Whether to scrape post content (Phase 2)
            max_posts: Maximum number of posts to scrape (default: 20)
        
        Returns:
            Collection results dict
        """
        result = {
            "success": False,
            "platform": "instagram",
            "url": url,
            "html": None,
            "text_blocks": {},
            "posts": [],  # Phase 2: Post content
            "error": None,
            "requires_login": False
        }
        
        try:
            # Navigate to profile with random delay (anti-bot)
            success = await self.navigate_to_url(url, min_delay=2.0, max_delay=5.0)
            if not success:
                result["error"] = "Navigation failed"
                return result

            # Wait for page to fully load
            await asyncio.sleep(3)

            # Check for login wall (but don't fail immediately)
            has_login_wall = await self.check_login_wall()
            if has_login_wall:
                logger.warning(f"Login wall detected for {url} - attempting to extract anyway")
                result["requires_login"] = True
                # DON'T return here - try to extract what we can!

            # Extract HTML (even if login wall present)
            html = await self.get_page_html()
            if not html:
                result["error"] = "Failed to extract HTML"
                return result

            result["html"] = html

            # Extract text blocks
            text_blocks = await self.extract_text_blocks()
            result["text_blocks"] = text_blocks

            # Phase 2: Scrape post content if requested
            if scrape_posts and self.page:
                try:
                    logger.info(f"[Instagram] Scraping posts from {url} (max: {max_posts})...")
                    posts = await self.content_scraper.scrape_instagram_posts(self.page, url, max_posts)
                    result["posts"] = posts
                    logger.info(f"[Instagram] Scraped {len(posts)} posts")
                except Exception as e:
                    logger.warning(f"[Instagram] Post scraping failed: {e}")
                    result["posts"] = []

            result["success"] = True
            logger.info(f"✅ Successfully collected data from {url}")

        except Exception as e:
            logger.error(f"❌ Error collecting from Instagram {url}: {e}")
            result["error"] = str(e)

        return result

    async def get_authenticated_username(self) -> Optional[str]:
        """
        Get the username of the currently logged-in Instagram account.
        
        Returns:
            Username of authenticated account, or None if not logged in or error
        """
        try:
            if not self.page:
                return None
            
            # Try to extract username from profile link or page metadata
            username = await self.page.evaluate("""
                () => {
                    // Method 1: Check for profile link in navigation
                    const profileLinks = document.querySelectorAll('a[href^="/"]');
                    for (const link of profileLinks) {
                        const href = link.getAttribute('href');
                        const ariaLabel = link.getAttribute('aria-label');
                        if (ariaLabel && ariaLabel.includes('Profile')) {
                            const match = href.match(/^\/([a-z0-9._]+)\/?$/);
                            if (match) return match[1];
                        }
                    }
                    
                    // Method 2: Check page URL if on profile page
                    const urlMatch = window.location.pathname.match(/^\/([a-z0-9._]+)\/?$/);
                    if (urlMatch) return urlMatch[1];
                    
                    // Method 3: Check for username in page metadata
                    const metaUsername = document.querySelector('meta[property="al:ios:url"]');
                    if (metaUsername) {
                        const content = metaUsername.getAttribute('content');
                        const match = content?.match(/instagram:\/\/user\?username=([a-z0-9._]+)/);
                        if (match) return match[1];
                    }
                    
                    return null;
                }
            """)
            
            if username:
                logger.debug(f"[Instagram] Detected authenticated username: {username}")
            return username
            
        except Exception as e:
            logger.debug(f"[Instagram] Could not detect authenticated username: {e}")
            return None
    
    async def search_multiple_profiles(self, identifier: str, max_results: int = 5) -> List[str]:
        """
        Extract multiple profile URLs from Instagram search results.
        
        Args:
            identifier: Username or name to search for
            max_results: Maximum number of profiles to return (default: 5)
            
        Returns:
            List of profile URLs
        """
        profile_urls = []
        
        try:
            # Use Instagram's JSON search API — much more reliable than UI automation.
            # The session cookies (loaded via storage_state) authenticate the request.
            import urllib.parse
            query_enc = urllib.parse.quote(identifier)
            api_url = f"https://www.instagram.com/web/search/topsearch/?query={query_enc}&context=blended&rank_token=&include_reel=true"
            
            await self.navigate_to_url(api_url, min_delay=1.0, max_delay=2.0)
            
            # Get the JSON body
            body = await self.page.inner_text("body")
            
            import json as _json
            try:
                data = _json.loads(body)
            except Exception:
                logger.warning("[Instagram] API response is not JSON — session may be invalid")
                return profile_urls
            
            users = data.get("users", [])
            logger.info(f"[Instagram] API returned {len(users)} users for '{identifier}'")
            
            # Get authenticated username to filter self out
            authenticated_username = None
            try:
                authenticated_username = await self.get_authenticated_username()
            except Exception:
                pass
            
            seen = set()
            for entry in users[:max_results * 2]:
                user = entry.get("user", {})
                username = user.get("username", "")
                if not username:
                    continue
                if authenticated_username and username.lower() == authenticated_username.lower():
                    continue
                full_url = f"https://www.instagram.com/{username}/"
                if full_url not in seen:
                    profile_urls.append(full_url)
                    seen.add(full_url)
                if len(profile_urls) >= max_results:
                    break
            
            logger.info(f"[Instagram] Found {len(profile_urls)} profile URLs for '{identifier}'")
            
        except Exception as e:
            logger.error(f"[Instagram] Error extracting multiple profiles: {e}")
        
        return profile_urls
    
    async def search_profile(self, identifier: str) -> str:
        """
        Search for a profile using Instagram's search UI.
        
        Args:
            identifier: Search term (name or username)
            
        Returns:
            URL of the best matching profile, or None if not found
        """
        if not self.page:
            logger.error("Page not initialized")
            return None
            
        try:
            logger.info(f"🔎 Converting identifier '{identifier}' to profile URL via Search...")
            
            # Go to home page first
            await self.navigate_to_url("https://www.instagram.com/", min_delay=2.0)
            await asyncio.sleep(3)  # Wait for page to fully load
            
            # Take screenshot for debugging
            try:
                await self.page.screenshot(path="debug_instagram_home.png")
                logger.info("📸 Saved debug screenshot of Instagram home")
            except:
                pass
            
            # Updated search selectors for Instagram's current UI (2025-2026)
            # Instagram uses various selectors depending on viewport and version
            search_selectors = [
                # Primary: SVG with Search aria-label
                'svg[aria-label="Search"]',
                # Parent link containing Search SVG
                'a:has(svg[aria-label="Search"])',
                # Span containing "Search" text in sidebar
                'span:text("Search")',
                # Navigation link with Search
                'a[href="#"]:has-text("Search")',
                # Div role="button" approach
                'div[role="button"]:has-text("Search")',
                # Generic clickable search area
                '[data-testid="search"]',
                # Mobile/responsive search icon
                'a[aria-label="Search"]',
                # Newer Instagram UI patterns
                'div[class*="search"] svg',
                'nav svg[aria-label="Search"]',
                # Fallback: any element with Search text
                ':text("Search"):visible'
            ]
            
            search_clicked = False
            for selector in search_selectors:
                try:
                    logger.debug(f"Trying search selector: {selector}")
                    element = await self.page.wait_for_selector(selector, timeout=2000, state="visible")
                    if element:
                        await element.click()
                        search_clicked = True
                        logger.info(f"✅ Clicked search using selector: {selector}")
                        break
                except Exception as e:
                    logger.debug(f"Selector {selector} failed: {e}")
                    continue
            
            if not search_clicked:
                # Fallback: Try keyboard shortcut
                logger.warning("Could not click search icon, trying keyboard shortcut...")
                try:
                    await self.page.keyboard.press("Control+k")
                    await asyncio.sleep(1)
                    # Check if search opened
                    search_input = await self.page.query_selector('input[placeholder*="Search"], input[aria-label*="Search"]')
                    if search_input:
                        search_clicked = True
                        logger.info("✅ Opened search via keyboard shortcut")
                except:
                    pass
            
            if not search_clicked:
                # Last resort: Navigate directly to search URL pattern
                logger.warning("All search methods failed. Taking debug screenshot...")
                try:
                    await self.page.screenshot(path="debug_search_failed.png")
                except:
                    pass
                raise RuntimeError("Could not find/click Search icon - Instagram UI may have changed")
            
            # Wait for search drawer/modal animation
            await asyncio.sleep(2)
            
            # Updated input selectors for current Instagram
            input_selectors = [
                'input[aria-label="Search input"]',
                'input[placeholder="Search"]',
                'input[type="text"][placeholder*="Search"]',
                'input[autocomplete="off"]',
                'input[class*="search"]',
                'input[name="search"]',
                # Generic visible text input after search opens
                'input[type="text"]:visible'
            ]
            
            search_input = None
            for selector in input_selectors:
                try:
                    search_input = await self.page.wait_for_selector(selector, timeout=3000, state="visible")
                    if search_input:
                        logger.info(f"✅ Found search input: {selector}")
                        break
                except:
                    continue
            
            if not search_input:
                logger.error("Search input not found after clicking search icon")
                try:
                    await self.page.screenshot(path="debug_no_input.png")
                except:
                    pass
                raise RuntimeError("Search input not visible")
            
            # Clear any existing text and type the identifier
            await search_input.fill("")
            await asyncio.sleep(0.5)
            
            # Type slowly to trigger autocomplete
            await search_input.type(identifier, delay=100)
            logger.info(f"Typed '{identifier}' into search")
            
            # Wait for search results to load
            await asyncio.sleep(4)
            
            # Take screenshot of search results
            try:
                await self.page.screenshot(path="debug_search_results.png")
                logger.info("📸 Saved debug screenshot of search results")
            except:
                pass
            
            # Updated result extraction for current Instagram UI
            profile_url = await self.page.evaluate("""
                () => {
                    // Method 1: Look for search result links in the search panel
                    // Instagram search results typically appear in a specific container
                    const searchResults = document.querySelectorAll('a[href^="/"]');
                    
                    // Reserved paths to exclude
                    const reserved = [
                        'explore', 'direct', 'reels', 'stories', 'p', 'tv', 'reel', 
                        'tags', 'locations', 'api', 'static', 'legal', 'about', 
                        'instagram', 'accounts', 'emails', 'privacy', 'help', 
                        'session', 'settings', 'nametag', 'web', 'developer'
                    ];
                    
                    for (const link of searchResults) {
                        const href = link.getAttribute('href');
                        if (!href || href === '/') continue;
                        
                        // Clean the href
                        const cleanHref = href.replace(/\\/$/, '');
                        const parts = cleanHref.split('/').filter(p => p);
                        
                        // We want single-segment paths like /username
                        if (parts.length === 1) {
                            const username = parts[0].toLowerCase();
                            
                            // Check if it's a reserved word
                            if (reserved.includes(username)) continue;
                            
                            // Check if it looks like a username (alphanumeric, underscores, dots)
                            if (/^[a-z0-9._]+$/.test(username) && username.length > 1 && username.length < 31) {
                                // Additional check: the link should be visible and in search results area
                                const rect = link.getBoundingClientRect();
                                if (rect.top > 0 && rect.top < window.innerHeight) {
                                    return href;
                                }
                            }
                        }
                    }
                    
                    // Method 2: Look for user profile cards with avatar images
                    const userCards = document.querySelectorAll('[role="link"], [role="button"]');
                    for (const card of userCards) {
                        const anchor = card.closest('a') || card.querySelector('a');
                        if (anchor) {
                            const href = anchor.getAttribute('href');
                            if (href && href.match(/^\\/[a-z0-9._]+\\/?$/i)) {
                                const username = href.replace(/\\//g, '');
                                if (!reserved.includes(username.toLowerCase())) {
                                    return href;
                                }
                            }
                        }
                    }
                    
                    return null;
                }
            """)
            
            if profile_url:
                # Ensure full URL
                if profile_url.startswith('/'):
                    full_url = f"https://www.instagram.com{profile_url}"
                else:
                    full_url = profile_url
                logger.info(f"📍 Search found profile: {full_url}")
                return full_url
            
            # Fallback: Try clicking the first search result directly
            logger.warning("No profile URL found via evaluation, trying direct click...")
            try:
                # Look for clickable search result items
                result_selectors = [
                    'div[role="none"] a[href^="/"]',
                    '[data-testid="user-result"] a',
                    'a[href^="/"]:has(img[alt])',
                    'div[class*="result"] a[href^="/"]'
                ]
                
                for selector in result_selectors:
                    try:
                        result_link = await self.page.wait_for_selector(selector, timeout=2000)
                        if result_link:
                            href = await result_link.get_attribute('href')
                            if href and href.match(r'^/[a-z0-9._]+/?$'):
                                await result_link.click()
                                await asyncio.sleep(2)
                                # Get current URL
                                current_url = self.page.url
                                if '/p/' not in current_url and '/explore/' not in current_url:
                                    logger.info(f"📍 Navigated to profile: {current_url}")
                                    return current_url
                    except:
                        continue
            except Exception as e:
                logger.debug(f"Fallback click failed: {e}")
            
            logger.warning("No valid profile URL found in search results")
            return None

        except Exception as e:
            logger.error(f"Error during search: {e}")
            try:
                await self.page.screenshot(path="debug_search_error.png")
            except:
                pass
            return None

    async def search_and_collect(self, identifier: str) -> Dict[str, Any]:
        """
        Search for a profile then collect its data using the robust API search.
        
        This method replaces the UI-based search_profile with the internal 
        topsearch API, which is much more reliable and efficient.
        """
        try:
            logger.info(f"[Instagram] Searching and collecting for: {identifier}")
            
            # Use the API search to find the best match (max_results=1)
            search_result = await self.search(identifier, max_results=1)
            
            if search_result.get("success") and search_result.get("profiles"):
                best_match = search_result["profiles"][0]
                profile_url = best_match.get("profile_url")
                
                if profile_url:
                    logger.info(f"📍 API search found best match: {profile_url}")
                    # Collect full data from this profile
                    return await self.collect(profile_url)
            
            logger.warning(f"[Instagram] No profile found via API search for '{identifier}'")
            return {
                "success": False,
                "platform": "instagram",
                "error": "Profile not found via native search",
                "input_identifier": identifier
            }
            
        except Exception as e:
            logger.error(f"[Instagram] search_and_collect failed: {e}")
            return {
                "success": False,
                "platform": "instagram",
                "error": str(e),
                "input_identifier": identifier
            }

    async def search(self, identifier: str, max_results: int = 3, scrape_posts: bool = False, max_posts: int = 20) -> Dict[str, Any]:
        """
        Search Instagram using native search interface.
        
        Args:
            identifier: Name or username to search for
            max_results: Maximum number of profiles to collect (default: 3)
            scrape_posts: Whether to scrape post content (Phase 2)
            max_posts: Maximum number of posts to scrape per profile (default: 20)
            
        Returns:
            Dict with search results including profiles found
        """
        result = {
            "success": False,
            "platform": "instagram",
            "query": identifier,
            "profiles": [],
            "error": None
        }
        
        try:
            logger.info(f"[Instagram] Searching for: {identifier} (max_results={max_results})")
            
            # Use the topsearch JSON API — it returns full profile metadata in one
            # request so we never need to visit individual profile pages.
            # We MUST send X-IG-App-ID; plain navigation without that header returns
            # an empty users list even with a valid session.
            import urllib.parse as _ul, json as _json
            query_enc = _ul.quote(identifier)
            api_url = f"https://www.instagram.com/web/search/topsearch/?query={query_enc}&context=blended&rank_token=&include_reel=true"
            
            # Load the Instagram homepage first so session cookies are active in
            # the browser context, then call the API via fetch() with the required
            # X-IG-App-ID header.
            await self.navigate_to_url("https://www.instagram.com/", min_delay=0.5, max_delay=1.0)
            
            try:
                raw = await self.page.evaluate(f"""
                    async () => {{
                        // Get CSRF token from cookies for auth header
                        const csrfMatch = document.cookie.match(/csrftoken=([^;]+)/);
                        const csrfToken = csrfMatch ? csrfMatch[1] : '';
                        
                        const resp = await fetch({_json.dumps(api_url)}, {{
                            headers: {{
                                'X-IG-App-ID': '936619743392459',
                                'X-CSRFToken': csrfToken,
                                'Accept': 'application/json',
                                'X-Requested-With': 'XMLHttpRequest'
                            }},
                            credentials: 'include'
                        }});
                        const text = await resp.text();
                        return JSON.stringify({{status: resp.status, body: text}});
                    }}
                """)
                wrapper = _json.loads(raw)
                http_status = wrapper.get("status")
                body_text = wrapper.get("body", "")
                logger.info(f"[Instagram] API HTTP {http_status}, body[:200]={body_text[:200]}")
                data = _json.loads(body_text)
            except Exception as exc:
                result["error"] = f"Instagram API fetch failed: {exc}"
                return result
            
            api_users = data.get("users", [])
            if not api_users:
                # If API returned a failure status, the session needs to be refreshed
                if data.get("status") == "fail" or http_status == 401 or data.get("message"):
                    result["error"] = "Instagram session expired — run refresh_instagram_session.py to re-authenticate"
                    logger.warning(f"[Instagram] Session needs refresh: HTTP {http_status}, data={data}")
                    return result
            logger.info(f"[Instagram] API returned {len(api_users)} users for '{identifier}' (HTTP {http_status})")
            
            if not api_users:
                result["error"] = "No profiles found via search"
                return result
            
            generic_accounts = {'mosseri', 'instagram', 'creators', 'shop', 'business'}
            authenticated_username = None
            try:
                authenticated_username = await self.get_authenticated_username()
            except Exception:
                pass
            
            profiles = []
            for entry in api_users:
                user = entry.get("user", {})
                username = user.get("username", "")
                if not username:
                    continue
                if username.lower() in generic_accounts:
                    continue
                if authenticated_username and username.lower() == authenticated_username.lower():
                    continue
                
                profile_url = f"https://www.instagram.com/{username}/"
                profile = {
                    "name": user.get("full_name") or username,
                    "username": username,
                    "profile_url": profile_url,
                    "profile_image": user.get("profile_pic_url"),
                    "bio": None,
                    "follower_count": user.get("follower_count"),
                    "verified": user.get("is_verified", False),
                    "post_count": None,
                    "location": None,
                    "workplace": None,
                    "platform": "instagram"
                }
                profiles.append(profile)
                logger.info(f"[Instagram] Collected profile: {profile_url}")
                if len(profiles) >= max_results:
                    break
            
            result["profiles"] = profiles
            result["success"] = len(profiles) > 0
            result["profile_count"] = len(profiles)
            
            logger.info(f"[Instagram] Search found {len(profiles)} profiles")
            
        except Exception as e:
            logger.error(f"[Instagram] Search failed: {e}")
            result["error"] = str(e)
        
        return result

    # =============================================================================
    # NEW TWO-PHASE WORKFLOW METHODS
    # =============================================================================
    
    async def search_profiles(
        self, 
        identifier: str, 
        identifier_type: str, 
        max_results: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Search Instagram for profiles matching the identifier.
        
        Args:
            identifier: Search term (name, email, username, etc.)
            identifier_type: Type of identifier ('name', 'email', 'username', etc.)
            max_results: Maximum number of profiles to return
        
        Returns:
            List of profile dictionaries with basic information
        """
        try:
            logger.info(f"[Instagram] Searching for '{identifier}' (type: {identifier_type})")
            
            await self.initialize_browser()
            
            # Use existing search method but return formatted results
            search_result = await self.search(
                identifier=identifier,
                max_results=max_results,
                scrape_posts=False  # Search phase doesn't need posts
            )
            
            profiles = []
            if search_result.get("success") and search_result.get("profiles"):
                for profile in search_result["profiles"][:max_results]:
                    formatted_profile = {
                        "name": profile.get("name", profile.get("username", "Unknown")),
                        "username": profile.get("username"),
                        "url": profile.get("profile_url"),
                        "profile_picture": profile.get("profile_image"),
                        "bio": profile.get("bio"),
                        "verified": False,  # Instagram verification not easily detectable in search
                        "followers": None,  # Not available in search results
                        "location": profile.get("location")
                    }
                    profiles.append(formatted_profile)
            
            await self.close_browser()
            
            logger.info(f"[Instagram] Found {len(profiles)} profiles in search")
            return profiles
            
        except Exception as e:
            logger.error(f"[Instagram] Search profiles failed: {str(e)}")
            await self.close_browser()
            return []

    async def collect_profile(
        self,
        profile_url: str,
        scrape_posts: bool = False,
        max_posts: int = 20
    ) -> Dict[str, Any]:
        """
        Collect detailed data from a specific Instagram profile.
        
        Args:
            profile_url: Direct URL to the Instagram profile
            scrape_posts: Whether to also scrape recent posts
            max_posts: Maximum number of posts to scrape
        
        Returns:
            Dict with detailed profile data including posts if requested
        """
        try:
            logger.info(f"[Instagram] Collecting profile data from: {profile_url}")
            
            await self.initialize_browser()
            
            # Use existing collect method
            result = await self.collect(
                url=profile_url,
                scrape_posts=scrape_posts,
                max_posts=max_posts
            )
            
            await self.close_browser()
            
            if result.get("success"):
                logger.info(f"[Instagram] Successfully collected profile data")
                return result
            else:
                logger.warning(f"[Instagram] Failed to collect profile: {result.get('error', 'Unknown error')}")
                return result
                
        except Exception as e:
            logger.error(f"[Instagram] Collect profile failed: {str(e)}")
            await self.close_browser()
            return {
                "success": False,
                "error": str(e),
                "platform": "instagram",
                "url": profile_url
            }
