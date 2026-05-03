"""
Quick test of fixed scrapers
"""
from src.crawlers.paste_scrapers import PastebinScraper, GitHubLeakScraper

print("=== Testing Fixed Pastebin Scraper ===\n")
pb_scraper = PastebinScraper()
pastes = pb_scraper.crawl(mode='archive', pages=1)
print(f"✓ Found {len(pastes)} pastes")

if pastes:
    print("\nSample pastes:")
    for i, paste in enumerate(pastes[:5], 1):
        print(f"{i}. {paste.get('title', 'No title')[:50]}")
        print(f"   ID: {paste.get('paste_id')}")
        print(f"   Posted: {paste.get('date')}")
        print(f"   Syntax: {paste.get('syntax')}")
        print()

print("\n=== Testing GitHub Scanner ===")
print("Note: GitHub API requires authentication for code search")
print("To enable: Set GITHUB_TOKEN in .env or pass as parameter\n")

gh_scraper = GitHubLeakScraper()
print("Status: Scraper initialized (requires token for actual searches)")
