# =============================================================================
# PROFILE PARSER
# =============================================================================
# Generic profile parser base class for extracting structured data from HTML.
# =============================================================================

"""
Profile Parser

Base class for platform-specific HTML parsers. Uses BeautifulSoup to
extract profile information from collected HTML.

Common fields extracted:
- name
- username
- bio/description
- follower/following counts
- job titles
- locations
- external URLs
"""

from abc import ABC, abstractmethod
from typing import Dict, Any, Optional, List
from bs4 import BeautifulSoup
import re
import logging

logger = logging.getLogger(__name__)


# =============================================================================
# PROFILE PARSER CLASS
# =============================================================================

# Domains that are platform chrome / boilerplate and should never appear
# as "exposed" user data.  Checked via substring match against the URL's
# netloc (hostname).
# NOTE: URLs pointing back to the SAME social-media platform are almost
# always internal navigation links (Events, Photos, Careers, footer
# links) — not the user's personal data.  The user's own profile URL
# is already captured separately as a structured field.
BOILERPLATE_URL_DOMAINS = {
    # Facebook / Meta — block ALL facebook.com links incl. internal nav
    'facebook.com', 'fb.com', 'fbcdn.net', 'fbsbx.com',
    'meta.ai', 'about.meta.com', 'transparency.meta.com', 'store.meta.com',
    # Instagram — internal links are not user PII
    'instagram.com', 'cdninstagram.com',
    # Threads
    'threads.com', 'threads.net',
    # App stores
    'play.google.com', 'apps.apple.com', 'itunes.apple.com',
    # Google / policies
    'support.google.com', 'policies.google.com', 'accounts.google.com',
    # LinkedIn boilerplate
    'linkedin.com',
    # Twitter / X
    'twitter.com', 'x.com', 't.co',
    # TikTok
    'tiktok.com',
    # Generic platform
    'developer.apple.com', 'microsoft.com',
}

# URL path prefixes that indicate non-profile / boilerplate pages
BOILERPLATE_URL_PATHS = {
    '/legal', '/privacy', '/terms', '/help', '/about',
    '/policies', '/cookie', '/tos', '/policy',
    '/accounts/login', '/accounts/signup',
    '/signup', '/login', '/register',
    '/download', '/install',
}


def is_boilerplate_url(url: str) -> bool:
    """
    Return True if a URL is platform boilerplate (help pages, about pages,
    app store links, legal docs, etc.) and should NOT appear as user-exposed
    data.
    """
    if not url or not isinstance(url, str):
        return True
    low = url.lower().strip()
    try:
        from urllib.parse import urlparse
        parsed = urlparse(low)
        host = parsed.netloc or ''
        path = parsed.path or ''
    except Exception:
        host = low
        path = ''

    # Check domain blocklist
    for domain in BOILERPLATE_URL_DOMAINS:
        if domain in host:
            return True

    # Check path blocklist (only for known social-media hosts)
    social_hosts = ('instagram.com', 'facebook.com', 'linkedin.com',
                    'twitter.com', 'x.com', 'threads.net', 'tiktok.com')
    if any(sh in host for sh in social_hosts):
        for bp_path in BOILERPLATE_URL_PATHS:
            if path.startswith(bp_path):
                return True

    return False


class ProfileParser(ABC):
    """
    Base class for profile HTML parsers.
    
    Provides common utilities for parsing HTML and extracting data.
    """
    
    def __init__(self):
        """Initialize the parser."""
        pass
    
    @abstractmethod
    def get_platform_name(self) -> str:
        """
        Get the platform name.
        
        Returns:
            Platform name (lowercase)
        """
        pass
    
    def parse_html(self, html: str) -> BeautifulSoup:
        """
        Parse HTML string into BeautifulSoup object.
        
        Args:
            html: HTML content as string
        
        Returns:
            BeautifulSoup object
        """
        return BeautifulSoup(html, 'lxml')
    
    def extract_meta_content(self, soup: BeautifulSoup, property_name: str) -> Optional[str]:
        """
        Extract content from Open Graph meta tags.
        
        Args:
            soup: BeautifulSoup object
            property_name: Meta property name (e.g., "og:title")
        
        Returns:
            Content string or None
        """
        tag = soup.find('meta', property=property_name) or soup.find('meta', attrs={'name': property_name})
        if tag and tag.get('content'):
            return tag['content'].strip()
        return None
    
    def extract_text_by_selector(self, soup: BeautifulSoup, selector: str) -> Optional[str]:
        """
        Extract text using CSS selector.
        
        Args:
            soup: BeautifulSoup object
            selector: CSS selector
        
        Returns:
            Text content or None
        """
        element = soup.select_one(selector)
        if element:
            return element.get_text(strip=True)
        return None
    
    def extract_all_text_by_selector(self, soup: BeautifulSoup, selector: str) -> List[str]:
        """
        Extract text from all elements matching selector.
        
        Args:
            soup: BeautifulSoup object
            selector: CSS selector
        
        Returns:
            List of text content
        """
        elements = soup.select(selector)
        return [el.get_text(strip=True) for el in elements if el.get_text(strip=True)]
    
    def extract_number_from_text(self, text: str) -> Optional[int]:
        """
        Extract number from text (e.g., "1.2K followers" -> 1200).
        
        Args:
            text: Text containing number
        
        Returns:
            Extracted number or None
        """
        if not text:
            return None
        
        # Remove commas and spaces
        text = text.replace(',', '').replace(' ', '').lower()
        
        # Handle K, M, B suffixes
        multipliers = {'k': 1000, 'm': 1000000, 'b': 1000000000}
        
        for suffix, multiplier in multipliers.items():
            if suffix in text:
                try:
                    number = float(re.findall(r'[\d.]+', text)[0])
                    return int(number * multiplier)
                except (IndexError, ValueError):
                    pass
        
        # Try to extract plain number
        try:
            numbers = re.findall(r'\d+', text)
            if numbers:
                return int(numbers[0])
        except ValueError:
            pass
        
        return None
    
    def extract_urls(self, soup: BeautifulSoup) -> List[str]:
        """
        Extract all URLs from links in the HTML.
        Filters out platform boilerplate / navigation URLs.
        
        Args:
            soup: BeautifulSoup object
        
        Returns:
            List of URLs
        """
        links = soup.find_all('a', href=True)
        urls = []
        
        for link in links:
            href = link['href']
            # Filter out internal navigation links and boilerplate
            if href.startswith('http') and not is_boilerplate_url(href):
                urls.append(href)
        
        return list(set(urls))  # Deduplicate
    
    def extract_urls_from_text(self, text: str) -> List[str]:
        """
        Extract URLs from plain text (e.g., from bio).
        
        Args:
            text: Text containing URLs
        
        Returns:
            List of extracted URLs
        """
        if not text:
            return []
        
        # URL pattern - matches http://, https://, and bare domains
        # More specific pattern to avoid false positives
        url_pattern = r'https?://(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[^\s]*)?|www\.(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[^\s]*)?|(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}(?:/[^\s]*)?'
        urls = re.findall(url_pattern, text)
        
        # Clean up URLs (remove trailing punctuation)
        cleaned_urls = []
        for url in urls:
            url = url.rstrip('.,;:!?)')
            # Only add if it looks like a valid domain (has at least one dot and proper TLD)
            if '.' in url and not url.endswith('.'):
                if not url.startswith('http'):
                    url = 'https://' + url
                # Skip boilerplate platform URLs
                if not is_boilerplate_url(url):
                    cleaned_urls.append(url)
        
        return list(set(cleaned_urls))  # Deduplicate
    
    @abstractmethod
    def parse(self, html: str) -> Dict[str, Any]:
        """
        Parse HTML and extract profile data.
        
        Must be implemented by each platform parser.
        
        Args:
            html: HTML content as string
        
        Returns:
            Dict with extracted profile data:
            {
                "platform": str,
                "name": str,
                "username": str,
                "bio": str,
                "followers": int,
                "following": int,
                "location": str,
                "urls": List[str],
                "job_title": str,
                "metadata": Dict[str, Any]
            }
        """
        pass
