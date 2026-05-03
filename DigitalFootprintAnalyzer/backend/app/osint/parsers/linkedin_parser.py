# =============================================================================
# LINKEDIN PARSER
# =============================================================================
# Parse LinkedIn profile HTML to extract structured data.
# =============================================================================

"""
LinkedIn Parser

Extracts profile data from LinkedIn HTML.
"""

import re
import logging
from typing import Dict, Any, Optional

from .profile_parser import ProfileParser

logger = logging.getLogger(__name__)


class LinkedInParser(ProfileParser):
    """LinkedIn profile HTML parser."""
    
    def get_platform_name(self) -> str:
        """Get platform name."""
        return "linkedin"
    
    def _extract_about_section(self, soup) -> Optional[str]:
        """
        Extract the About/Summary section from LinkedIn profile HTML.
        
        LinkedIn has an 'About' section that contains the full professional
        summary/bio text — this is more detailed than og:description.
        """
        try:
            # Method 1: Look for the About section by heading text
            headings = soup.find_all(['h2', 'h3'], recursive=True)
            for heading in headings:
                heading_text = heading.get_text(strip=True).lower()
                if heading_text in ['about', 'summary']:
                    # Get the next sibling or parent's next content div
                    parent = heading.find_parent('section') or heading.find_parent('div')
                    if parent:
                        # Find text content within this section
                        spans = parent.find_all('span', recursive=True)
                        for span in spans:
                            text = span.get_text(strip=True)
                            if text and len(text) > 20 and text.lower() != heading_text:
                                return text[:2000]  # Cap at 2000 chars
            
            # Method 2: og:description often has the summary
            og_desc = self.extract_meta_content(soup, "og:description")
            if og_desc and len(og_desc) > 20:
                return og_desc
            
            # Method 3: meta description
            desc = self.extract_meta_content(soup, "description")
            if desc and len(desc) > 20:
                return desc
                
        except Exception as e:
            logger.debug(f"Error extracting About section: {e}")
        
        return None
    
    def _extract_linkedin_fields(self, soup) -> Dict[str, Optional[str]]:
        """
        Extract structured fields from LinkedIn profile HTML.
        """
        fields = {
            "headline": None,
            "location": None,
            "education": None,
            "current_company": None
        }
        
        try:
            page_text = soup.get_text(" ", strip=True)
            
            # Extract location from LinkedIn's location div
            loc_patterns = [
                r'(?:Location|Based in|Located in)[:\s]+([^\n•·|]+)',
            ]
            for pattern in loc_patterns:
                match = re.search(pattern, page_text, re.IGNORECASE)
                if match:
                    fields["location"] = match.group(1).strip()[:200]
                    break
            
            # Extract education
            edu_patterns = [
                r'(?:Education|Studied at|Attended)\s+([^\n•·|]+)',
            ]
            for pattern in edu_patterns:
                match = re.search(pattern, page_text, re.IGNORECASE)
                if match:
                    fields["education"] = match.group(1).strip()[:200]
                    break
            
        except Exception as e:
            logger.debug(f"Error extracting LinkedIn fields: {e}")
        
        return fields
    
    def parse(self, html: str) -> Dict[str, Any]:
        """
        Parse LinkedIn profile HTML.
        
        Extracts About/summary section, headline, location, education,
        and job title.
        
        Args:
            html: HTML content
        
        Returns:
            Extracted profile data
        """
        soup = self.parse_html(html)
        
        profile = {
            "platform": "linkedin",
            "name": None,
            "username": None,
            "bio": None,
            "headline": None,
            "followers": None,
            "following": None,
            "location": None,
            "education": None,
            "workplace": None,
            "urls": [],
            "job_title": None,
            "metadata": {}
        }
        
        try:
            # Extract name from Open Graph
            profile["name"] = self.extract_meta_content(soup, "og:title")
            
            # Extract About/summary section (enhanced bio extraction)
            profile["bio"] = self._extract_about_section(soup)
            
            # Try to extract job title and clean name from title
            title = profile["name"]
            if title and " - " in title:
                parts = title.split(" - ")
                profile["name"] = parts[0].strip()
                if len(parts) > 1:
                    profile["job_title"] = parts[1].strip()
                    profile["headline"] = parts[1].strip()
                if len(parts) > 2:
                    profile["workplace"] = parts[2].strip()
            
            # Extract username from URL
            og_url = self.extract_meta_content(soup, "og:url")
            if og_url:
                parts = og_url.rstrip('/').split('/')
                if 'in' in parts:
                    idx = parts.index('in')
                    if idx + 1 < len(parts):
                        profile["username"] = parts[idx + 1]
            
            # Extract structured fields from DOM
            fields = self._extract_linkedin_fields(soup)
            if not profile["location"] and fields.get("location"):
                profile["location"] = fields["location"]
            if fields.get("education"):
                profile["education"] = fields["education"]
            
            # Extract URLs
            profile["urls"] = self.extract_urls(soup)
            
            # Extract URLs from bio text
            if profile["bio"]:
                bio_urls = self.extract_urls_from_text(profile["bio"])
                profile["urls"].extend(bio_urls)
                profile["urls"] = list(set(profile["urls"]))
            
            logger.info(f"Parsed LinkedIn profile: {profile['username']} | bio={'yes' if profile['bio'] else 'no'} | headline={profile['headline']}")
            
        except Exception as e:
            logger.error(f"Error parsing LinkedIn HTML: {e}")
        
        return profile
