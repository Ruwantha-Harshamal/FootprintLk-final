"""
Scrapy Spider for Dark Web Crawling with Tor Support
Crawls .onion sites and dark web forums
"""
import scrapy
from scrapy.http import Request
from typing import Generator, Dict, Any
import re
from urllib.parse import urljoin, urlparse
from datetime import datetime

class DarkWebSpider(scrapy.Spider):
    """Spider for crawling dark web .onion sites"""
    
    name = 'darkweb_spider'
    
    custom_settings = {
        # Tor proxy settings
        'CONCURRENT_REQUESTS': 4,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 1,
        'DOWNLOAD_DELAY': 3,
        'RANDOMIZE_DOWNLOAD_DELAY': True,
        
        # Retry and timeout
        'RETRY_TIMES': 3,
        'DOWNLOAD_TIMEOUT': 180,  # .onion sites can be slow
        
        # User agent
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; rv:91.0) Gecko/20100101 Firefox/91.0',
        
        # Cookies
        'COOKIES_ENABLED': False,
        
        # Output
        'FEED_FORMAT': 'jsonlines',
        'FEED_URI': 'data/raw/darkweb_crawl_%(time)s.jsonl'
    }
    
    def __init__(self, start_urls=None, max_depth=2, *args, **kwargs):
        """
        Initialize spider
        
        Args:
            start_urls: List of starting .onion URLs
            max_depth: Maximum crawl depth
        """
        super(DarkWebSpider, self).__init__(*args, **kwargs)
        
        if start_urls:
            self.start_urls = start_urls if isinstance(start_urls, list) else [start_urls]
        else:
            # Default .onion directories - known working sites (Nov 2025)
            self.start_urls = [
                'http://duskgytldkxiuqc6.onion',  # Dusk - Search Engine
                'http://thehiddenwiki.onion',     # The Hidden Wiki
                'http://hss3uro2hsxfogfq.onion',  # Not Evil Search
            ]
        
        self.max_depth = max_depth
        self.visited_urls = set()
        
    def start_requests(self) -> Generator[Request, None, None]:
        """Generate initial requests with Tor proxy"""
        for url in self.start_urls:
            yield Request(
                url,
                callback=self.parse,
                meta={
                    'depth': 0,
                    'proxy': 'socks5h://127.0.0.1:9050'  # Force Tor proxy
                },
                dont_filter=True,
                errback=self.errback_httpbin
            )
    
    def parse(self, response) -> Generator[Dict[str, Any], None, None]:
        """
        Parse response and extract data
        
        Args:
            response: Scrapy response object
            
        Yields:
            Extracted data items
        """
        current_depth = response.meta.get('depth', 0)
        url = response.url
        
        # Extract page content
        item = {
            'url': url,
            'title': self._extract_title(response),
            'content': self._extract_text(response),
            'links': self._extract_links(response),
            'timestamp': datetime.utcnow().isoformat(),
            'depth': current_depth,
            'status_code': response.status,
            'has_breach_keywords': self._check_breach_keywords(response)
        }
        
        yield item
        
        # Follow links if not at max depth
        if current_depth < self.max_depth:
            for link in item['links']:
                if link not in self.visited_urls and self._is_valid_onion(link):
                    self.visited_urls.add(link)
                    yield Request(
                        link,
                        callback=self.parse,
                        meta={'depth': current_depth + 1},
                        errback=self.errback_httpbin
                    )
    
    def _extract_title(self, response) -> str:
        """Extract page title"""
        title = response.css('title::text').get()
        return title.strip() if title else ''
    
    def _extract_text(self, response) -> str:
        """Extract main text content"""
        # Remove script and style elements
        text = ' '.join(response.css('body *::text').getall())
        # Clean whitespace
        text = re.sub(r'\s+', ' ', text).strip()
        return text[:10000]  # Limit to first 10000 chars
    
    def _extract_links(self, response) -> list:
        """Extract all links from page"""
        links = []
        
        for href in response.css('a::attr(href)').getall():
            # Convert relative URLs to absolute
            absolute_url = urljoin(response.url, href)
            
            # Only keep .onion links
            if self._is_valid_onion(absolute_url):
                links.append(absolute_url)
        
        return list(set(links))  # Remove duplicates
    
    def _is_valid_onion(self, url: str) -> bool:
        """Check if URL is a valid .onion address"""
        try:
            parsed = urlparse(url)
            return parsed.netloc.endswith('.onion')
        except:
            return False
    
    def _check_breach_keywords(self, response) -> bool:
        """
        Check if page contains breach-related keywords
        
        Returns:
            True if breach keywords found
        """
        text = response.text.lower()
        
        keywords = [
            'breach', 'leak', 'dump', 'database',
            'hacked', 'credentials', 'passwords',
            'email:pass', 'combo', 'cracked'
        ]
        
        return any(keyword in text for keyword in keywords)
    
    def errback_httpbin(self, failure):
        """Handle request failures"""
        self.logger.error(f'Request failed: {failure.request.url}')
        self.logger.error(f'Reason: {repr(failure)}')


class ForumSpider(DarkWebSpider):
    """Specialized spider for dark web forums"""
    
    name = 'forum_spider'
    
    def parse(self, response) -> Generator[Dict[str, Any], None, None]:
        """
        Parse forum page
        
        Yields:
            Forum posts and threads
        """
        # Extract forum posts
        posts = self._extract_forum_posts(response)
        
        for post in posts:
            yield {
                'url': response.url,
                'type': 'forum_post',
                'author': post.get('author'),
                'title': post.get('title'),
                'content': post.get('content'),
                'timestamp': post.get('timestamp'),
                'replies': post.get('replies'),
                'crawl_timestamp': datetime.utcnow().isoformat()
            }
        
        # Follow pagination and thread links
        for next_page in response.css('a.pagination::attr(href)').getall():
            yield response.follow(next_page, callback=self.parse)
    
    def _extract_forum_posts(self, response) -> list:
        """
        Extract posts from forum page
        Note: This is a generic template - customize for specific forum structures
        
        Returns:
            List of post dictionaries
        """
        posts = []
        
        # Generic selectors (customize for target forums)
        for post_elem in response.css('.post, .thread, .message'):
            post = {
                'author': post_elem.css('.author::text, .username::text').get(),
                'title': post_elem.css('.title::text, h2::text, h3::text').get(),
                'content': ' '.join(post_elem.css('.content *::text, .message-body *::text').getall()),
                'timestamp': post_elem.css('.timestamp::text, .date::text').get(),
                'replies': post_elem.css('.replies::text').get()
            }
            
            if post['content']:  # Only add if content exists
                posts.append(post)
        
        return posts


# Scrapy settings for Tor integration
SCRAPY_TOR_SETTINGS = {
    # HTTP Proxy (Tor)
    'HTTPPROXY_ENABLED': True,
    'HTTPPROXY_AUTH_ENCODING': 'latin-1',
    
    # Downloader middlewares
    'DOWNLOADER_MIDDLEWARES': {
        'scrapy.downloadermiddlewares.httpproxy.HttpProxyMiddleware': 110,
        'scrapy.downloadermiddlewares.retry.RetryMiddleware': 90,
    },
    
    # Tor SOCKS proxy
    'PROXY': 'socks5://127.0.0.1:9050',
    
    # DNS through Tor
    'REACTOR_THREADPOOL_MAXSIZE': 20,
}
