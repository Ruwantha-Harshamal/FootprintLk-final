"""
Test GitHub Token Configuration
"""
import os
from dotenv import load_dotenv
from src.crawlers.paste_scrapers import GitHubLeakScraper

# Load environment variables
load_dotenv()

print("="*60)
print("GitHub Token Configuration Test")
print("="*60)

# Check if token exists
github_token = os.getenv('GITHUB_TOKEN')

if not github_token:
    print("\n❌ No GitHub token found!")
    print("\nTo set up your token:")
    print("1. Go to: https://github.com/settings/tokens/new")
    print("2. Generate a token with 'public_repo' scope")
    print("3. Add to .env file: GITHUB_TOKEN=your_token_here")
    print("\nSee GITHUB_TOKEN_SETUP.md for detailed instructions")
    exit(1)

print(f"\n✓ Token found: {github_token[:10]}...{github_token[-4:]}")
print(f"  Length: {len(github_token)} characters")

# Test the scraper
print("\n" + "="*60)
print("Testing GitHub API...")
print("="*60)

try:
    scraper = GitHubLeakScraper(github_token=github_token)
    
    # Simple query
    print("\nSearching for: 'password filename:.env'")
    results = scraper.crawl(queries=['password filename:.env'])
    
    print(f"\n✅ SUCCESS! Found {len(results)} potential leaks")
    
    if results:
        print("\n" + "="*60)
        print("Sample Results:")
        print("="*60)
        for i, leak in enumerate(results[:5], 1):
            print(f"\n{i}. Repository: {leak.get('repository')}")
            print(f"   File: {leak.get('path')}")
            print(f"   URL: {leak.get('html_url')}")
    
    # Save results
    scraper.save_results('data/raw/github_test_results.json')
    print(f"\n💾 Results saved to: data/raw/github_test_results.json")
    
    print("\n" + "="*60)
    print("✅ GitHub API is working correctly!")
    print("="*60)
    
except Exception as e:
    print(f"\n❌ Error: {str(e)}")
    print("\nPossible issues:")
    print("- Invalid token")
    print("- Token expired")
    print("- Insufficient permissions (need 'public_repo' scope)")
    print("\nGenerate new token at: https://github.com/settings/tokens/new")
    exit(1)
