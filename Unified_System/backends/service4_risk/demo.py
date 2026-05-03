"""
Simple Demo Script - Privacy Risk Analyzer
Demonstrates basic crawler functionality
"""
import os
import sys

# Ensure we're in the correct directory
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.crawlers.hibp_crawler import HIBPCrawler
from src.utils.logger import setup_logger

def main():
    """Run a simple demo of the HIBP crawler"""
    
    print("\n" + "="*70)
    print(" Privacy Risk Analyzer - Demo")
    print("="*70)
    
    # Setup logger
    logger = setup_logger('Demo', 'logs/demo.log')
    logger.info("Starting demo...")
    
    print("\n📊 Initializing HaveIBeenPwned Crawler...")
    crawler = HIBPCrawler()
    
    print("🔍 Fetching recent breaches from HIBP...")
    print("⏳ This may take a moment (API rate limiting in effect)...\n")
    
    try:
        # Fetch all breaches
        breaches = crawler.crawl(mode='all_breaches')
        
        print(f"✅ Successfully retrieved {len(breaches)} breaches!\n")
        
        # Show some statistics
        if breaches:
            print("📈 Breach Statistics:")
            print("-" * 70)
            
            # Sort by pwn count
            sorted_breaches = sorted(
                breaches,
                key=lambda x: x.get('PwnCount', 0),
                reverse=True
            )
            
            # Show top 5 largest breaches
            print("\n🔥 Top 5 Largest Breaches:")
            for i, breach in enumerate(sorted_breaches[:5], 1):
                name = breach.get('Name', 'Unknown')
                date = breach.get('BreachDate', 'Unknown')
                pwn_count = breach.get('PwnCount', 0)
                domain = breach.get('Domain', 'Unknown')
                
                print(f"\n{i}. {name}")
                print(f"   Date: {date}")
                print(f"   Affected: {pwn_count:,} accounts")
                print(f"   Domain: {domain}")
            
            # Show recent breaches
            recent_breaches = sorted(
                breaches,
                key=lambda x: x.get('BreachDate', ''),
                reverse=True
            )
            
            print("\n\n📅 Most Recent Breaches:")
            for i, breach in enumerate(recent_breaches[:5], 1):
                name = breach.get('Name', 'Unknown')
                date = breach.get('BreachDate', 'Unknown')
                pwn_count = breach.get('PwnCount', 0)
                
                print(f"\n{i}. {name} ({date})")
                print(f"   Affected: {pwn_count:,} accounts")
        
        # Save results
        output_file = 'data/raw/demo_breaches.json'
        crawler.save_results(output_file)
        print(f"\n\n💾 Full results saved to: {output_file}")
        
        # Show crawler stats
        stats = crawler.get_stats()
        print("\n\n📊 Crawler Statistics:")
        print("-" * 70)
        print(f"Total records: {stats['total_records']}")
        print(f"Crawler: {stats['crawler']}")
        print(f"Timestamp: {stats['timestamp']}")
        
        print("\n" + "="*70)
        print("✅ Demo completed successfully!")
        print("="*70)
        
        print("\n💡 Next Steps:")
        print("  1. Check the output file: data/raw/demo_breaches.json")
        print("  2. Review logs: logs/demo.log")
        print("  3. Try other crawlers (Pastebin, GitHub)")
        print("  4. Run full test suite: python tests/test_crawlers.py")
        
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")
        logger.error(f"Demo failed: {str(e)}", exc_info=True)
        print("\n💡 Troubleshooting:")
        print("  - Check your internet connection")
        print("  - Ensure HIBP API is accessible")
        print("  - Review logs/demo.log for details")
        return 1
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
