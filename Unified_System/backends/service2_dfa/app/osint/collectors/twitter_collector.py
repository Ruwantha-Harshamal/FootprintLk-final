# =============================================================================
# TWITTER/X COLLECTOR
# =============================================================================
# Playwright-based collector for X/Twitter profile data.
# =============================================================================

"""
Twitter/X Collector

Collects public data from X (Twitter) profiles using Playwright headless browser.
"""

import logging
from typing import Dict, Any, List

from .base_collector import BaseCollector

logger = logging.getLogger(__name__)


class TwitterCollector(BaseCollector):
    """Twitter/X profile data collector using Playwright with anti-bot/stealth features."""

    def __init__(self, session_manager=None, user_agent=None, proxy=None):
        super().__init__(session_manager=session_manager, user_agent=user_agent, proxy=proxy)

    def get_platform_name(self) -> str:
        """Get platform name."""
        return "twitter"

    async def collect(self, url: str) -> Dict[str, Any]:
        """
        Collect data from a Twitter/X profile.
        
        Args:
            url: Twitter/X profile URL
        
        Returns:
            Collection results dict
        """
        result = {
            "success": False,
            "platform": "twitter",
            "url": url,
            "html": None,
            "text_blocks": {},
            "error": None
        }
        
        try:
            # Navigate to profile with random delay (anti-bot)
            success = await self.navigate_to_url(url, min_delay=2.0, max_delay=5.0)
            if not success:
                result["error"] = "Navigation failed"
                return result

            # Check for login wall
            has_login_wall = await self.check_login_wall()
            if has_login_wall:
                logger.warning(f"Login wall detected for {url}")
                result["error"] = "Login wall detected - session may be expired"
                return result

            # Extract HTML
            html = await self.get_page_html()
            if not html:
                result["error"] = "Failed to extract HTML"
                return result

            result["html"] = html

            # Extract text blocks
            text_blocks = await self.extract_text_blocks()
            result["text_blocks"] = text_blocks

            result["success"] = True
            logger.info(f"Successfully collected data from {url}")

        except Exception as e:
            logger.error(f"Error collecting from Twitter {url}: {e}")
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
        Search Twitter/X for profiles matching the identifier.
        
        Note: Twitter/X search is heavily restricted without API access.
        This is a placeholder implementation that may require API integration.
        
        Args:
            identifier: Search term (name, email, username, etc.)
            identifier_type: Type of identifier ('name', 'email', 'username', etc.)
            max_results: Maximum number of profiles to return
        
        Returns:
            List of profile dictionaries with basic information
        """
        try:
            logger.info(f"[Twitter] Search for '{identifier}' requested (limited functionality)")
            
            # Twitter/X search is heavily restricted without API access
            # For now, return empty list with a warning
            logger.warning("[Twitter] Native search not implemented - requires API access")
            
            # TODO: Implement Twitter API integration or web scraping workaround
            return []
            
        except Exception as e:
            logger.error(f"[Twitter] Search profiles failed: {str(e)}")
            return []

    async def collect_profile(
        self,
        profile_url: str,
        scrape_posts: bool = False,
        max_posts: int = 20
    ) -> Dict[str, Any]:
        """
        Collect detailed data from a specific Twitter/X profile.
        
        Args:
            profile_url: Direct URL to the Twitter/X profile
            scrape_posts: Whether to also scrape recent posts
            max_posts: Maximum number of posts to scrape
        
        Returns:
            Dict with detailed profile data including posts if requested
        """
        try:
            logger.info(f"[Twitter] Collecting profile data from: {profile_url}")
            
            await self.initialize_browser()
            
            # Use existing collect method
            result = await self.collect(url=profile_url)
            
            # TODO: Add post scraping functionality if requested
            if scrape_posts:
                logger.warning("[Twitter] Post scraping not yet implemented")
                result["posts"] = []
            
            await self.close_browser()
            
            if result.get("success"):
                logger.info(f"[Twitter] Successfully collected profile data")
                return result
            else:
                logger.warning(f"[Twitter] Failed to collect profile: {result.get('error', 'Unknown error')}")
                return result
                
        except Exception as e:
            logger.error(f"[Twitter] Collect profile failed: {str(e)}")
            await self.close_browser()
            return {
                "success": False,
                "error": str(e),
                "platform": "twitter",
                "url": profile_url
            }
