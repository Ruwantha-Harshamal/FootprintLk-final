"""
Dark Web Crawler Demo
Demonstrates crawling .onion sites for breach/leak keywords
"""
from src.crawlers.darkweb_spider import DarkWebSpider
from scrapy.crawler import CrawlerRunner
from twisted.internet import reactor, defer
from scrapy.utils.log import configure_logging
import json
from datetime import datetime
import os

def run_dark_web_crawler():
    """Run dark web crawler on known .onion sites"""
    
    print("="*70)
    print("🕷️  DARK WEB CRAWLER - BREACH DATA SCANNER")
    print("="*70)
    
    # Target .onion sites
    target_sites = [
        'http://zqktlwiuavvvqqt4ybvgvi7tyo4hjl5xgfuvpdf6otjiycgwqbym2qad.onion/wiki/',  # The Hidden Wiki
    ]
    
    print(f"\n🎯 Targets: {len(target_sites)} .onion site(s)")
    for site in target_sites:
        print(f"   • {site}")
    
    print("\n🔍 Searching for keywords: breach, dump, leak, database, credentials")
    print("📊 Max Depth: 2 (crawl links from starting pages)")
    print("⏳ This will take several minutes (dark web is slow)...\n")
    
    # Configure logging
    configure_logging({'LOG_LEVEL': 'INFO'})
    
    # Setup crawler
    runner = CrawlerRunner(settings={
        # Tor proxy
        'DOWNLOADER_MIDDLEWARES': {
            'scrapy.downloadermiddlewares.httpproxy.HttpProxyMiddleware': 110,
        },
        'HTTP_PROXY': 'socks5h://127.0.0.1:9050',
        'HTTPS_PROXY': 'socks5h://127.0.0.1:9050',
        
        # Performance
        'CONCURRENT_REQUESTS': 2,
        'CONCURRENT_REQUESTS_PER_DOMAIN': 1,
        'DOWNLOAD_DELAY': 5,
        'RANDOMIZE_DOWNLOAD_DELAY': True,
        'DOWNLOAD_TIMEOUT': 180,
        
        # Retry
        'RETRY_TIMES': 2,
        'RETRY_HTTP_CODES': [500, 502, 503, 504, 408, 429],
        
        # Headers
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; rv:91.0) Gecko/20100101 Firefox/91.0',
        'COOKIES_ENABLED': False,
        
        # Output
        'FEEDS': {
            f'data/raw/darkweb_crawl_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json': {
                'format': 'json',
                'encoding': 'utf8',
                'indent': 4,
            }
        },
    })
    
    # Run crawler
    @defer.inlineCallbacks
    def crawl():
        yield runner.crawl(
            DarkWebSpider,
            start_urls=target_sites,
            max_depth=2
        )
        reactor.stop()
    
    crawl()
    reactor.run()
    
    print("\n" + "="*70)
    print("✅ Dark Web Crawl Complete!")
    print("="*70)
    
    # Show results
    data_dir = 'data/raw'
    if os.path.exists(data_dir):
        files = sorted([f for f in os.listdir(data_dir) if f.startswith('darkweb_crawl_')])
        if files:
            latest_file = os.path.join(data_dir, files[-1])
            print(f"\n📁 Results saved to: {latest_file}")
            
            try:
                with open(latest_file, 'r', encoding='utf-8') as f:
                    results = json.load(f)
                    
                print(f"📊 Total Results: {len(results)}")
                
                if results:
                    print("\n🔍 Sample Results:")
                    for i, item in enumerate(results[:3], 1):
                        print(f"\n   [{i}] {item.get('title', 'No Title')}")
                        print(f"       URL: {item.get('url', 'N/A')}")
                        print(f"       Keywords: {', '.join(item.get('keywords_found', []))}")
                        if 'content_snippet' in item:
                            snippet = item['content_snippet'][:100]
                            print(f"       Snippet: {snippet}...")
            except Exception as e:
                print(f"⚠️ Could not read results: {e}")

if __name__ == "__main__":
    print("\n⚠️  DARK WEB CRAWLER")
    print("Scanning .onion sites for breach/leak keywords\n")
    
    try:
        run_dark_web_crawler()
    except Exception as e:
        print(f"\n❌ Error: {e}")
        import traceback
        traceback.print_exc()
