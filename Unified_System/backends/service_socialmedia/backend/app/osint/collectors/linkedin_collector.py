# =============================================================================
# LINKEDIN COLLECTOR
# =============================================================================
# Playwright-based collector for LinkedIn profile data.
# =============================================================================

"""
LinkedIn Collector

Collects public data from LinkedIn profiles using Playwright headless browser.
Supports both direct profile collection and native search-based discovery.
"""

import asyncio
import logging
import re
from typing import Dict, Any, List
from bs4 import BeautifulSoup

from .base_collector import BaseCollector
from app.osint.content_scraper import ContentScraper

logger = logging.getLogger(__name__)


class LinkedInCollector(BaseCollector):
    """LinkedIn profile data collector with native search support."""
    
    SEARCH_URL = "https://www.linkedin.com/search/results/people/?keywords={query}"

    def __init__(self, session_manager=None, user_agent=None, proxy=None):
        super().__init__(session_manager=session_manager, user_agent=user_agent, proxy=proxy)
        self.content_scraper = ContentScraper("linkedin")

    def get_platform_name(self) -> str:
        """Get platform name."""
        return "linkedin"

    async def collect(self, url: str, scrape_posts: bool = False, max_posts: int = 20) -> Dict[str, Any]:
        """
        Collect data from a LinkedIn profile.
        
        Args:
            url: LinkedIn profile URL
            scrape_posts: Whether to scrape post content (Phase 2)
            max_posts: Maximum number of posts to scrape (default: 20)
        
        Returns:
            Collection results dict
        """
        result = {
            "success": False,
            "platform": "linkedin",
            "url": url,
            "html": None,
            "text_blocks": {},
            "posts": [],  # Phase 2: Post content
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

            # Phase 2: Scrape post content if requested
            if scrape_posts and self.page:
                try:
                    logger.info(f"[LinkedIn] Scraping posts from {url} (max: {max_posts})...")
                    posts = await self.content_scraper.scrape_linkedin_posts(self.page, url, max_posts)
                    result["posts"] = posts
                    logger.info(f"[LinkedIn] Scraped {len(posts)} posts")
                except Exception as e:
                    logger.warning(f"[LinkedIn] Post scraping failed: {e}")
                    result["posts"] = []

            result["success"] = True
            logger.info(f"Successfully collected data from {url}")

        except Exception as e:
            logger.error(f"Error collecting from LinkedIn {url}: {e}")
            result["error"] = str(e)

        return result
    
    async def search(self, identifier: str, max_results: int = 3, scrape_posts: bool = False, max_posts: int = 20) -> Dict[str, Any]:
        """
        Search LinkedIn using native search interface.
        
        Args:
            identifier: Name or keyword to search for
            max_results: Maximum number of profiles to return (default: 3)
            scrape_posts: Whether to scrape post content (Phase 2)
            max_posts: Maximum number of posts to scrape per profile (default: 20)
            
        Returns:
            Dict with search results including profiles found
        """
        search_url = self.SEARCH_URL.format(query=identifier.replace(' ', '%20'))
        
        result = {
            "success": False,
            "platform": "linkedin",
            "query": identifier,
            "profiles": [],
            "error": None
        }
        
        try:
            logger.info(f"[LinkedIn] Searching for: {identifier}")
            success = await self.navigate_to_url(search_url, min_delay=3.0, max_delay=5.0)
            
            if not success:
                result["error"] = "Navigation to search page failed"
                return result
            
            # Check if logged in
            if await self.check_login_wall():
                result["error"] = "Not authenticated - session may be expired"
                logger.warning("[LinkedIn] Login wall detected during search")
                return result
            
            # Wait for search results to load
            await asyncio.sleep(3)
            
            # Extract search result HTML
            html = await self.get_page_html()
            if not html:
                result["error"] = "Failed to extract search results HTML"
                return result
            
            # Parse search results
            profiles = self._parse_search_results(html, identifier, max_results)
            
            # Phase 2: Optionally scrape posts from each profile
            if scrape_posts and profiles:
                logger.info(f"[LinkedIn] Scraping posts from {len(profiles)} profiles...")
                for profile in profiles:
                    if profile.get("profile_url"):
                        try:
                            # Navigate to profile and scrape posts
                            await self.navigate_to_url(profile["profile_url"], min_delay=2.0)
                            await asyncio.sleep(2)
                            
                            posts = await self.content_scraper.scrape_linkedin_posts(
                                self.page, profile["profile_url"], max_posts
                            )
                            profile["posts"] = posts
                            logger.info(f"[LinkedIn] Scraped {len(posts)} posts from {profile['username']}")
                        except Exception as e:
                            logger.warning(f"[LinkedIn] Failed to scrape posts from {profile['username']}: {e}")
                            profile["posts"] = []
            
            result["profiles"] = profiles
            result["success"] = True
            result["profile_count"] = len(profiles)
            
            logger.info(f"[LinkedIn] Search found {len(profiles)} profiles for '{identifier}'")
            
        except Exception as e:
            logger.error(f"[LinkedIn] Search failed: {e}")
            result["error"] = str(e)
        
        return result
    
    def _parse_search_results(self, html: str, query: str, max_results: int = 3) -> List[Dict]:
        """
        Parse LinkedIn search result HTML to extract profile information.
        
        Args:
            html: Page HTML content
            query: Original search query
            max_results: Maximum number of profiles to return
            
        Returns:
            List of profile dictionaries
        """
        soup = BeautifulSoup(html, 'html.parser')
        profiles = []
        
        try:
            # LinkedIn search results are in list items with specific classes
            search_cards = soup.find_all('li', class_=re.compile(r'reusable-search__result-container'))
            
            if not search_cards:
                # Fallback: look for profile links
                search_cards = soup.find_all('a', href=re.compile(r'linkedin\.com/in/[^/]+'))
            
            seen_urls = set()
            
            for card in search_cards[:max_results * 10]:  # Check more cards to ensure we get max_results valid profiles
                try:
                    profile = {
                        "name": None,
                        "username": None,
                        "profile_url": None,
                        "profile_image": None,
                        "bio": None,
                        "location": None,
                        "workplace": None,
                        "platform": "linkedin"
                    }
                    
                    # Find the profile link
                    profile_link = card.find('a', href=re.compile(r'linkedin\.com/in/[^/]+'))
                    if not profile_link:
                        continue
                    
                    # Extract profile URL
                    href = profile_link.get('href', '')
                    if href:
                        # Clean up URL
                        profile_url = href.split('?')[0]  # Remove query params
                        profile_url = profile_url.rstrip('/')
                        
                        # Skip duplicate URLs
                        if profile_url in seen_urls:
                            continue
                        
                        profile["profile_url"] = profile_url
                        seen_urls.add(profile_url)
                        
                        # Extract username from URL
                        username_match = re.search(r'/in/([^/?]+)', profile_url)
                        if username_match:
                            profile["username"] = username_match.group(1)
                    
                    if not profile["profile_url"]:
                        continue
                    
                    # Extract name
                    name_el = card.find('span', class_=re.compile(r'entity-result__title'))
                    if name_el:
                        profile["name"] = name_el.get_text(strip=True)
                    
                    # Fallback: aria-label
                    if not profile["name"]:
                        aria_label = profile_link.get('aria-label', '')
                        if aria_label:
                            profile["name"] = aria_label.split(',')[0].strip()
                    
                    # Extract profile image
                    img = card.find('img')
                    if img and img.get('src'):
                        profile["profile_image"] = img['src']
                    
                    # Extract headline/bio
                    headline_el = card.find('div', class_=re.compile(r'entity-result__primary-subtitle'))
                    if headline_el:
                        profile["bio"] = headline_el.get_text(strip=True)
                    
                    # Extract location
                    location_el = card.find('div', class_=re.compile(r'entity-result__secondary-subtitle'))
                    if location_el:
                        profile["location"] = location_el.get_text(strip=True)
                    
                    # Only add if we have at least name and URL
                    if profile["name"] and profile["profile_url"]:
                        profiles.append(profile)
                        
                        # Stop if we've reached max_results
                        if len(profiles) >= max_results:
                            break
                        
                except Exception as e:
                    logger.debug(f"Error parsing LinkedIn search card: {e}")
                    continue
        
        except Exception as e:
            logger.error(f"Error parsing LinkedIn search results: {e}")
        
        return profiles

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
        Search LinkedIn for profiles matching the identifier.
        
        Args:
            identifier: Search term (name, email, username, etc.)
            identifier_type: Type of identifier ('name', 'email', 'username', etc.)
            max_results: Maximum number of profiles to return
        
        Returns:
            List of profile dictionaries with basic information
        """
        try:
            logger.info(f"[LinkedIn] Searching for '{identifier}' (type: {identifier_type})")
            
            await self.initialize_browser()
            
            # Use existing search method
            profiles = await self._search_people(
                query=identifier,
                max_results=max_results
            )
            
            # Format results for the new interface
            formatted_profiles = []
            for profile in profiles:
                formatted_profile = {
                    "name": profile.get("name"),
                    "username": profile.get("username"),
                    "url": profile.get("profile_url"),
                    "profile_picture": profile.get("profile_picture"),
                    "bio": profile.get("headline"),  # LinkedIn uses headline instead of bio
                    "verified": profile.get("verified", False),
                    "followers": None,  # Not available in search results
                    "location": profile.get("location")
                }
                formatted_profiles.append(formatted_profile)
            
            await self.close_browser()
            
            logger.info(f"[LinkedIn] Found {len(formatted_profiles)} profiles in search")
            return formatted_profiles
            
        except Exception as e:
            logger.error(f"[LinkedIn] Search profiles failed: {str(e)}")
            await self.close_browser()
            return []

    async def collect_profile(
        self,
        profile_url: str,
        scrape_posts: bool = False,
        max_posts: int = 20
    ) -> Dict[str, Any]:
        """
        Collect detailed data from a specific LinkedIn profile.
        
        Args:
            profile_url: Direct URL to the LinkedIn profile
            scrape_posts: Whether to also scrape recent posts
            max_posts: Maximum number of posts to scrape
        
        Returns:
            Dict with detailed profile data including posts if requested
        """
        try:
            logger.info(f"[LinkedIn] Collecting profile data from: {profile_url}")
            
            await self.initialize_browser()
            
            # Use existing collect method
            result = await self.collect(
                url=profile_url,
                scrape_posts=scrape_posts,
                max_posts=max_posts
            )
            
            await self.close_browser()
            
            if result.get("success"):
                logger.info(f"[LinkedIn] Successfully collected profile data")
                return result
            else:
                logger.warning(f"[LinkedIn] Failed to collect profile: {result.get('error', 'Unknown error')}")
                return result
                
        except Exception as e:
            logger.error(f"[LinkedIn] Collect profile failed: {str(e)}")
            await self.close_browser()
            return {
                "success": False,
                "error": str(e),
                "platform": "linkedin",
                "url": profile_url
            }
