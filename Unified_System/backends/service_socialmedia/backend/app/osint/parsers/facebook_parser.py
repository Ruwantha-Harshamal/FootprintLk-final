# =============================================================================
# FACEBOOK PARSER
# =============================================================================
# Parse Facebook profile HTML to extract structured data.
# =============================================================================

"""
Facebook Parser

Extracts profile data from Facebook HTML.
"""

import re
import logging
from typing import Dict, Any, Optional

from .profile_parser import ProfileParser

logger = logging.getLogger(__name__)


class FacebookParser(ProfileParser):
    """Facebook profile HTML parser."""
    
    def get_platform_name(self) -> str:
        """Get platform name."""
        return "facebook"
    
    def _extract_bio_from_dom(self, soup) -> Optional[str]:
        """
        Extract bio/intro text from Facebook profile DOM.
        
        Facebook stores the bio in the intro section, often inside
        nested divs under the profile header area.
        """
        bio_candidates = []
        
        try:
            # Method 1: Look for the intro section text blocks
            # Facebook wraps intro items in spans inside divs
            all_spans = soup.find_all('span', recursive=True)
            for span in all_spans:
                text = span.get_text(strip=True)
                # Bio text is usually 15-500 chars, not a navigation label
                if text and 15 < len(text) < 500:
                    # Skip obvious non-bio text
                    skip_patterns = [
                        'log in', 'sign up', 'create', 'forgot', 'facebook',
                        'privacy', 'terms', 'cookie', 'meta ©', 'see more',
                        'see less', 'write something', 'add bio'
                    ]
                    if not any(p in text.lower() for p in skip_patterns):
                        bio_candidates.append(text)
            
            # Method 2: Look in og:description (often contains bio summary)
            og_desc = self.extract_meta_content(soup, "og:description")
            if og_desc and len(og_desc) > 10:
                bio_candidates.insert(0, og_desc)
            
            # Method 3: Search for description meta tag
            desc = self.extract_meta_content(soup, "description")
            if desc and len(desc) > 10 and desc not in bio_candidates:
                bio_candidates.append(desc)
            
        except Exception as e:
            logger.debug(f"Error extracting bio from DOM: {e}")
        
        # Return the best candidate (longest meaningful one)
        if bio_candidates:
            # Prefer og:description if it has real content (not boilerplate)
            for candidate in bio_candidates:
                boilerplate = ['see photos', 'join facebook', 'log in or create']
                if not any(bp in candidate.lower() for bp in boilerplate):
                    return candidate
            return bio_candidates[0]
        
        return None
    
    def _extract_profile_fields(self, soup, extra_text: str = "") -> Dict[str, Optional[str]]:
        """
        Extract structured profile fields (workplace, education, location, etc)
        from Facebook profile HTML.  Also accepts optional extra_text to search
        when the HTML soup doesn't contain clean text patterns.

        NOTE: Facebook's page text (from get_text) is a continuous string with
        no newlines.  We therefore stop captures at common Facebook UI keywords
        so we don't swallow half the page into a single field value.
        """
        fields = {
            "workplace": None,
            "education": None,
            "location": None,
            "hometown": None,
            "relationship_status": None
        }

        # Boundary words: when we see one of these in a captured value it
        # means the regex over-ran into surrounding page chrome.
        _BOUNDARY = (
            r'(?=\s*(?:'
            r'More\b|All\b|About\b|Friends\b|Photos\b|Videos\b|'
            r'Check-ins\b|Posts\b|Reels\b|Events\b|Likes\b|'
            r'Followers\b|Following\b|Groups\b|Reviews\b|'
            r'Personal details\b|Details about\b|'
            r'See more\b|See less\b|Edit\b|Add\b|'
            r'Intro\b|Featured\b|Overview\b|'
            r'Education\b|Work\b|Places lived\b|'
            r'Contact and basic info\b|Family and relationships\b|'
            r'Life events\b|Facebook\b|Filters\b|'
            r'Male\b|Female\b|$'
            r'))'
        )

        try:
            page_text = soup.get_text(" ", strip=True)
            combined_text = f"{page_text} {extra_text}" if extra_text else page_text

            # ── Workplace ──
            work_patterns = [
                rf'(?:Works? at|Working at)\s+(.+?){_BOUNDARY}',
                rf'(?:CEO|Founder|Manager|Engineer|Developer|Director|Owner|Employee)\s+(?:at|of)\s+(.+?){_BOUNDARY}',
            ]
            for pattern in work_patterns:
                match = re.search(pattern, combined_text, re.IGNORECASE)
                if match:
                    fields["workplace"] = match.group(1).strip()[:200]
                    break

            # ── Education ──
            edu_patterns = [
                rf'(?:Studied|Studies|Went to|Goes to)\s+(?:at\s+)?(.+?){_BOUNDARY}',
                rf'(?:University|College|School|Institute)\s+(?:of\s+)?(.+?){_BOUNDARY}',
            ]
            for pattern in edu_patterns:
                match = re.search(pattern, combined_text, re.IGNORECASE)
                if match:
                    fields["education"] = match.group(1).strip()[:200]
                    break

            # ── Location ──
            loc_patterns = [
                rf'(?:Lives? in)\s+(.+?){_BOUNDARY}',
                rf'(?:Current city|Current town)[:\s]+(.+?){_BOUNDARY}',
            ]
            for pattern in loc_patterns:
                match = re.search(pattern, combined_text, re.IGNORECASE)
                if match:
                    fields["location"] = match.group(1).strip()[:200]
                    break

            # ── Hometown ──
            hometown_patterns = [
                rf'(?:From)\s+(.+?){_BOUNDARY}',
            ]
            for pattern in hometown_patterns:
                match = re.search(pattern, combined_text, re.IGNORECASE)
                if match:
                    val = match.group(1).strip()[:200]
                    if val != fields.get("location"):
                        fields["hometown"] = val
                    break

            # ── Relationship ──
            rel_patterns = [
                r'(Single|In a relationship|Engaged|Married|In a civil union|In a domestic partnership|It\'s complicated|Separated|Divorced|Widowed)',
            ]
            for pattern in rel_patterns:
                match = re.search(pattern, combined_text, re.IGNORECASE)
                if match:
                    fields["relationship_status"] = match.group(1).strip()
                    break

        except Exception as e:
            logger.debug(f"Error extracting profile fields: {e}")

        return fields
    
    def parse(self, html: str, extra_text: str = "") -> Dict[str, Any]:
        """
        Parse Facebook profile HTML.
        
        Extracts bio from DOM (not just meta tags), plus workplace,
        education, location, hometown, and relationship status.
        
        Args:
            html: HTML content
            extra_text: Optional extra visible text (e.g. from text_blocks)
                        to supplement regex-based field extraction.
        
        Returns:
            Extracted profile data
        """
        soup = self.parse_html(html)
        
        profile = {
            "platform": "facebook",
            "name": None,
            "username": None,
            "bio": None,
            "followers": None,
            "following": None,
            "location": None,
            "hometown": None,
            "workplace": None,
            "education": None,
            "relationship_status": None,
            "urls": [],
            "job_title": None,
            "metadata": {}
        }
        
        try:
            # Extract name from Open Graph
            profile["name"] = self.extract_meta_content(soup, "og:title")
            
            # Extract bio from DOM (enhanced - not just og:description)
            profile["bio"] = self._extract_bio_from_dom(soup)
            
            # Extract username from URL
            og_url = self.extract_meta_content(soup, "og:url")
            if og_url:
                parts = og_url.rstrip('/').split('/')
                if parts:
                    profile["username"] = parts[-1]
            
            # Extract structured profile fields
            fields = self._extract_profile_fields(soup, extra_text=extra_text)
            profile["location"] = fields.get("location")
            profile["hometown"] = fields.get("hometown")
            profile["workplace"] = fields.get("workplace")
            profile["education"] = fields.get("education")
            profile["relationship_status"] = fields.get("relationship_status")
            
            # Extract URLs
            profile["urls"] = self.extract_urls(soup)
            
            # Also extract URLs from bio text
            if profile["bio"]:
                bio_urls = self.extract_urls_from_text(profile["bio"])
                profile["urls"].extend(bio_urls)
                profile["urls"] = list(set(profile["urls"]))
            
            logger.info(f"Parsed Facebook profile: {profile['username']} | bio={'yes' if profile['bio'] else 'no'} | location={profile['location']} | workplace={profile['workplace']}")
            
        except Exception as e:
            logger.error(f"Error parsing Facebook HTML: {e}")
        
        return profile
