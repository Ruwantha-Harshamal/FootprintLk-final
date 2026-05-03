# =============================================================================
# INSTAGRAM PARSER
# =============================================================================
# Parse Instagram profile HTML to extract structured data.
# =============================================================================

"""
Instagram Parser

Extracts profile data from Instagram HTML using BeautifulSoup and
Open Graph meta tags.
"""

import json
import logging
from typing import Dict, Any

from .profile_parser import ProfileParser

logger = logging.getLogger(__name__)


class InstagramParser(ProfileParser):
    """Instagram profile HTML parser."""
    
    def get_platform_name(self) -> str:
        """Get platform name."""
        return "instagram"
    
    def _extract_json_ld(self, soup) -> Dict[str, Any]:
        """
        Extract Instagram's JSON-LD structured data.
        
        Instagram embeds comprehensive profile data in JSON-LD format.
        This is MORE reliable than Open Graph meta tags.
        
        Args:
            soup: BeautifulSoup object
        
        Returns:
            Dict with extracted JSON-LD data
        """
        json_ld_data = {}
        
        try:
            # Find JSON-LD script tags
            scripts = soup.find_all('script', type='application/ld+json')
            
            for script in scripts:
                if script.string:
                    try:
                        data = json.loads(script.string)
                        
                        # Check if it's a ProfilePage
                        if isinstance(data, dict) and data.get('@type') == 'ProfilePage':
                            json_ld_data['name'] = data.get('name')
                            json_ld_data['identifier'] = data.get('identifier')  # username
                            json_ld_data['description'] = data.get('description')  # bio
                            
                            # Extract follower count
                            interaction = data.get('interactionStatistic', {})
                            if isinstance(interaction, dict):
                                json_ld_data['followers'] = interaction.get('userInteractionCount')
                            
                            logger.info(f"Extracted JSON-LD data: {json_ld_data}")
                            break
                            
                    except json.JSONDecodeError as e:
                        logger.debug(f"Failed to parse JSON-LD: {e}")
                        continue
        
        except Exception as e:
            logger.error(f"Error extracting JSON-LD: {e}")
        
        return json_ld_data

    def _clean_instagram_name(self, name: str) -> str:
        """
        Clean og:title-style Instagram name strings.

        Examples of polluted values:
        - "Shehani Joseph (@shehani_joseph) • Instagram photos and videos"
        - "John Doe (@john) | Instagram photos and videos"
        """
        if not name:
            return name

        import re

        cleaned = name.strip()

        # Remove trailing "Instagram photos and videos" suffix variants
        cleaned = re.sub(
            r'\s*[•|\-–—]\s*Instagram photos and videos.*$',
            '', cleaned, flags=re.IGNORECASE
        )

        # Remove trailing "(@username)" helper from og:title values
        cleaned = re.sub(r'\s*\(@[^)]+\)\s*$', '', cleaned, flags=re.IGNORECASE)

        cleaned = cleaned.strip(' -–—|•').strip()
        return cleaned or name
    
    def parse(self, html: str) -> Dict[str, Any]:
        """
        Parse Instagram profile HTML.
        
        Args:
            html: HTML content
        
        Returns:
            Extracted profile data
        """
        soup = self.parse_html(html)
        
        profile = {
            "platform": "instagram",
            "name": None,
            "username": None,
            "bio": None,
            "followers": None,
            "following": None,
            "location": None,
            "urls": [],
            "job_title": None,
            "metadata": {}
        }
        
        try:
            # PRIORITY 1: Extract from JSON-LD (most reliable)
            json_ld_data = self._extract_json_ld(soup)
            if json_ld_data:
                # Use explicit None checking to handle empty strings properly
                if json_ld_data.get("name"):
                    profile["name"] = json_ld_data["name"]
                if json_ld_data.get("identifier"):
                    profile["username"] = json_ld_data["identifier"]
                if json_ld_data.get("description"):
                    profile["bio"] = json_ld_data["description"]
                if json_ld_data.get("followers"):
                    profile["followers"] = json_ld_data["followers"]
                logger.info(f"✅ Extracted from JSON-LD: {profile['username']}")
            
            # PRIORITY 2: Extract from Open Graph (fallback)
            if not profile["name"]:
                profile["name"] = self.extract_meta_content(soup, "og:title")

            # Clean noisy title/name variants
            if profile["name"]:
                profile["name"] = self._clean_instagram_name(profile["name"])
            
            if not profile["bio"]:
                # Clean og:description immediately; stats-only values are discarded
                raw_og_desc = self.extract_meta_content(soup, "og:description")
                if raw_og_desc:
                    profile["bio"] = self._clean_instagram_bio(raw_og_desc, profile.get("username"))

            # PRIORITY 3: Extract bio from page DOM content (last resort).
            # Also runs when og:description was stats-only and was discarded above.
            if not profile["bio"]:
                dom_bio = self._extract_bio_from_dom(soup)
                if dom_bio:
                    profile["bio"] = self._clean_instagram_bio(dom_bio, profile.get("username"))
            
            if not profile["username"]:
                og_url = self.extract_meta_content(soup, "og:url")
                if og_url:
                    parts = og_url.rstrip('/').split('/')
                    if parts:
                        profile["username"] = parts[-1]
            
            # Extract external link (link in bio)
            external_url = self._extract_external_link(soup)
            if external_url:
                profile["external_url"] = external_url
                profile["urls"].append(external_url)
            
            # Extract URLs from bio text
            if profile["bio"]:
                bio_urls = self.extract_urls_from_text(profile["bio"])
                profile["urls"].extend(bio_urls)
            
            # Extract URLs from HTML links
            html_urls = self.extract_urls(soup)
            profile["urls"].extend(html_urls)
            
            # Deduplicate URLs
            profile["urls"] = list(set(profile["urls"]))
            
            logger.info(f"✅ Parsed Instagram profile: @{profile['username']} - {profile['name']} | bio={'yes' if profile['bio'] else 'no'}")
            
        except Exception as e:
            logger.error(f"Error parsing Instagram HTML: {e}")
        
        return profile
    
    def _extract_bio_from_dom(self, soup) -> str:
        """
        Extract bio text directly from Instagram page DOM.
        
        Instagram renders the bio in a header section. Look for
        meta description or spans in the profile header area.
        """
        try:
            # Try meta description tag
            desc = self.extract_meta_content(soup, "description")
            if desc and len(desc) > 10:
                return desc
            
            # Look for bio in span elements within header
            header = soup.find('header')
            if header:
                spans = header.find_all('span', recursive=True)
                for span in spans:
                    text = span.get_text(strip=True)
                    # Instagram bio max is 150 chars; cap at 200 to tolerate edge cases,
                    # reject anything longer (it's page chrome, not a real bio)
                    if text and 10 < len(text) < 200:
                        # Skip follower counts and navigation text
                        if not any(x in text.lower() for x in [
                            'followers', 'following', 'posts', 'log in', 'sign up',
                            'home', 'reels', 'explore', 'notifications', 'also from meta',
                        ]):
                            return text
        except Exception as e:
            logger.debug(f"Error extracting bio from DOM: {e}")
        
        return None
    
    def _clean_instagram_bio(self, bio: str, username: str = None) -> str:
        """
        Remove Instagram boilerplate from og:description bio text.
        
        Instagram og:description often looks like:
        '1,234 Followers, 567 Following, 89 Posts - See Instagram photos and videos from Name (@username)'
        We want to strip that prefix and extract any actual bio text.
        """
        if not bio:
            return bio
        
        import re

        # --- Pattern 1: strip leading stats block ---
        # Instagram og:description begins with follower/following/posts counts.
        # Counts may be abbreviated: 45K, 1.2M, 632K, etc.
        # Examples:
        #   "1,234 Followers, 567 Following, 89 Posts - ..."
        #   "45K Followers, 2,977 Following, 632 Posts - ..."
        _STAT = r'[\d,.]+[KMBkmb]?'   # digit string optionally ending with K/M/B
        boilerplate = re.sub(
            rf'^{_STAT}\s+Followers?,\s*{_STAT}\s+Following,\s*{_STAT}\s+Posts?\s*[-–—]\s*',
            '', bio, flags=re.IGNORECASE
        )

        # --- Pattern 2: strip 'See Instagram photos and videos from Name (@user)' suffix ---
        # Note: username can contain dots/underscores, so use [^)]+ instead of \w+
        boilerplate = re.sub(
            r'See Instagram photos and videos from [^@]+\([^)]+\)\s*',
            '', boilerplate, flags=re.IGNORECASE
        )

        # Also catch bare boilerplate with no follower prefix
        if re.fullmatch(
            r'see instagram photos and videos from .+',
            boilerplate.strip(), flags=re.IGNORECASE
        ):
            return None

        cleaned = boilerplate.strip().strip('-–— ').strip()

        # --- Pattern 3: stats-remnant guard ---
        # If Pattern 1 failed (e.g. K-abbreviated counts didn't strip), the
        # remaining string may look like "45K Followers, 2,977 Following, 632 Posts -".
        # Reject anything that is purely a stats cluster.
        if re.fullmatch(
            rf'^{_STAT}\s+Followers?,\s*{_STAT}\s+Following[,\s\d.KMBkmb Posts–\-]*$',
            cleaned, flags=re.IGNORECASE
        ):
            return None

        # If the entire text was boilerplate, return None
        if not cleaned or len(cleaned) < 3:
            return None

        return cleaned
    
    def _extract_external_link(self, soup) -> str:
        """Extract the external 'link in bio' from Instagram profile."""
        try:
            # Instagram external links typically have a specific data attribute
            # or are inside a specific div with a linktree-like URL
            links = soup.find_all('a', href=True)
            for link in links:
                href = link.get('href', '')
                # Skip Instagram's own URLs
                if 'instagram.com' in href or 'facebook.com' in href:
                    continue
                if href.startswith('http') and not href.startswith('https://l.instagram.com'):
                    return href
                # Instagram wraps external links through l.instagram.com/... 
                if 'l.instagram.com' in href:
                    import urllib.parse
                    parsed = urllib.parse.urlparse(href)
                    params = urllib.parse.parse_qs(parsed.query)
                    if 'u' in params:
                        return urllib.parse.unquote(params['u'][0])
        except Exception as e:
            logger.debug(f"Error extracting external link: {e}")
        
        return None
