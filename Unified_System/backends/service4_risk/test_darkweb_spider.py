"""
Test Dark Web Spider
Tests crawling of .onion sites through Tor
"""
import sys
from scrapy.crawler import CrawlerProcess
from scrapy.utils.project import get_project_settings
from src.crawlers.darkweb_spider import DarkWebSpider, ForumSpider
import json
from datetime import datetime

def test_dark_web_spider():
    """Test dark web spider with known .onion sites"""
    
    print("="*70)
    print("🕷️  DARK WEB SPIDER TEST")
    print("="*70)
    
    # Known stable .onion sites (these are public directories/search engines)
    test_urls = [
        'http://thehiddenwiki.com/',  # Will redirect to .onion
        # Note: Most .onion URLs change frequently
        # Add verified .onion URLs here for testing
    ]
    
    print("\n⚙️  Configuring Scrapy with Tor proxy...")
    
    # Create settings
    settings = {
        # Tor proxy
        'PROXY': 'socks5h://127.0.0.1:9050',
        
        # Concurrent requests
        'CONCURRENT_REQUESTS': 2,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 1,
        
        # Delays
        'DOWNLOAD_DELAY': 5,
        'RANDOMIZE_DOWNLOAD_DELAY': True,
        
        # Timeout
        'DOWNLOAD_TIMEOUT': 180,
        
        # Retry
        'RETRY_TIMES': 2,
        'RETRY_HTTP_CODES': [500, 502, 503, 504, 408, 429],
        
        # User agent
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; rv:91.0) Gecko/20100101 Firefox/91.0',
        
        # Disable cookies
        'COOKIES_ENABLED': False,
        
        # Output
        'FEEDS': {
            f'data/raw/darkweb_test_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json': {
                'format': 'json',
                'encoding': 'utf8',
                'store_empty': False,
                'indent': 4,
            }
        },
        
        # Logging
        'LOG_LEVEL': 'INFO',
        
        # Download handlers for SOCKS proxy
        'DOWNLOAD_HANDLERS': {
            'http': 'scrapy.core.downloader.handlers.http.HTTPDownloadHandler',
            'https': 'scrapy.core.downloader.handlers.http.HTTPDownloadHandler',
        },
    }
    
    print("✅ Settings configured")
    print(f"\n🎯 Target URLs: {len(test_urls)}")
    for url in test_urls:
        print(f"   • {url}")
    
    print("\n🚀 Starting crawler...")
    print("⏳ This may take a few minutes (dark web is slow)...\n")
    
    # Create process
    process = CrawlerProcess(settings)
    
    # Add spider
    process.crawl(
        DarkWebSpider,
        start_urls=test_urls,
        max_depth=1  # Only crawl starting URLs (depth 1)
    )
    
    # Start crawling
    try:
        process.start()
        print("\n✅ Crawl complete!")
    except Exception as e:
        print(f"\n❌ Error during crawl: {e}")

if __name__ == "__main__":
    print("\n⚠️  DARK WEB CRAWLER TEST")
    print("This will attempt to access .onion sites through Tor\n")
    
    test_dark_web_spider()
