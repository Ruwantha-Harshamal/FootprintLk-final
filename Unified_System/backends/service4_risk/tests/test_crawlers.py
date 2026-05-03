"""
Test script for crawlers and data collection
"""
import sys
import os

# Add src to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.crawlers.hibp_crawler import HIBPCrawler
from src.crawlers.paste_scrapers import PastebinScraper, GitHubLeakScraper
from src.crawlers.ingestion_pipeline import DataIngestionPipeline

def test_hibp_crawler():
    """Test HaveIBeenPwned crawler"""
    print("\n" + "="*60)
    print("Testing HaveIBeenPwned Crawler")
    print("="*60)
    
    crawler = HIBPCrawler()
    
    # Test: Get all breaches
    print("\nFetching all breaches...")
    try:
        breaches = crawler.crawl(mode='all_breaches')
        print(f"✓ Found {len(breaches)} breaches")
        
        if breaches:
            print(f"\nSample breach: {breaches[0].get('Name', 'Unknown')}")
            print(f"  - Date: {breaches[0].get('BreachDate', 'Unknown')}")
            print(f"  - Pwn Count: {breaches[0].get('PwnCount', 0):,}")
        
        # Save results
        crawler.save_results('data/raw/test_hibp_breaches.json')
        
        return True
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def test_pastebin_scraper():
    """Test Pastebin scraper"""
    print("\n" + "="*60)
    print("Testing Pastebin Scraper")
    print("="*60)
    
    scraper = PastebinScraper()
    
    # Test: Scrape archive
    print("\nScraping Pastebin archive (2 pages)...")
    try:
        pastes = scraper.crawl(mode='archive', pages=2)
        print(f"✓ Found {len(pastes)} pastes")
        
        if pastes:
            print(f"\nSample paste:")
            print(f"  - ID: {pastes[0].get('paste_id', 'Unknown')}")
            print(f"  - Title: {pastes[0].get('title', 'Unknown')}")
            print(f"  - URL: {pastes[0].get('url', 'Unknown')}")
        
        # Save results
        scraper.save_results('data/raw/test_pastebin_archive.json')
        
        return True
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def test_github_scraper():
    """Test GitHub leak scraper"""
    print("\n" + "="*60)
    print("Testing GitHub Leak Scraper")
    print("="*60)
    
    # Load token from environment
    from config.settings import Config
    scraper = GitHubLeakScraper(github_token=Config.GITHUB_TOKEN)
    
    # Test: Search for potential leaks
    print("\nSearching GitHub for potential leaks...")
    try:
        queries = ['password filename:.env']
        leaks = scraper.crawl(queries=queries)
        print(f"✓ Found {len(leaks)} potential leaks")
        
        if leaks:
            print(f"\nSample result:")
            print(f"  - Repository: {leaks[0].get('repository', 'Unknown')}")
            print(f"  - Path: {leaks[0].get('path', 'Unknown')}")
            print(f"  - URL: {leaks[0].get('html_url', 'Unknown')}")
        
        # Save results
        scraper.save_results('data/raw/test_github_leaks.json')
        
        return True
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        return False


def test_ingestion_pipeline():
    """Test data ingestion pipeline"""
    print("\n" + "="*60)
    print("Testing Data Ingestion Pipeline")
    print("="*60)
    
    try:
        # Initialize pipeline
        pipeline = DataIngestionPipeline(max_workers=2)
        
        # Configure crawlers
        crawler_configs = [
            {
                'crawler': HIBPCrawler(),
                'kwargs': {'mode': 'all_breaches'}
            },
            {
                'crawler': PastebinScraper(),
                'kwargs': {'mode': 'archive', 'pages': 1}
            }
        ]
        
        # Run crawlers in parallel
        print("\nRunning crawlers in parallel...")
        results = pipeline.run_crawlers_parallel(crawler_configs)
        
        # Get statistics
        stats = pipeline.get_stats()
        
        print("\n✓ Pipeline completed")
        print("\nStatistics:")
        print(f"  - Total items processed: {stats['total_items']}")
        print(f"  - Unique items: {stats['unique_items']}")
        print(f"  - Duplicates: {stats['duplicates']}")
        print(f"  - Deduplication rate: {stats['deduplication_rate']:.2f}%")
        
        # Save results
        pipeline.save_to_file('test_pipeline_output.json')
        
        return True
    except Exception as e:
        print(f"✗ Error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def main():
    """Run all tests"""
    print("\n" + "="*60)
    print("Privacy Risk Analyzer - Crawler Tests")
    print("="*60)
    
    results = {
        'HIBP Crawler': test_hibp_crawler(),
        'Pastebin Scraper': test_pastebin_scraper(),
        'GitHub Scraper': test_github_scraper(),
        'Ingestion Pipeline': test_ingestion_pipeline()
    }
    
    # Summary
    print("\n" + "="*60)
    print("Test Summary")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✓ PASSED" if passed else "✗ FAILED"
        print(f"{test_name}: {status}")
    
    # Overall result
    all_passed = all(results.values())
    print("\n" + "="*60)
    if all_passed:
        print("All tests PASSED ✓")
    else:
        print("Some tests FAILED ✗")
    print("="*60)
    
    return all_passed


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
