"""
Simple Dark Web Test using Requests + Tor
"""
import requests
from bs4 import BeautifulSoup
import time

# Configure session with Tor proxy
session = requests.Session()
session.proxies = {
    'http': 'socks5h://127.0.0.1:9050',
    'https': 'socks5h://127.0.0.1:9050'
}

# Test with known working .onion sites (as of Nov 2025)
test_urls = [
    'http://thehiddenwiki.onion',     # Try first
    'http://zqktlwiuavvvqqt4ybvgvi7tyo4hjl5xgfuvpdf6otjiycgwqbym2qad.onion',  # Torch Search
]

print("🌐 Testing Dark Web Connection via Tor...\n")

for url in test_urls:
    print(f"📡 Connecting to: {url}")
    try:
        response = session.get(
            url,
            timeout=60,  # .onion sites are slow
            headers={'User-Agent': 'Mozilla/5.0'}
        )
        
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            title = soup.title.string if soup.title else 'No title'
            
            print(f"✅ SUCCESS!")
            print(f"   Status: {response.status_code}")
            print(f"   Title: {title}")
            print(f"   Content Length: {len(response.content)} bytes")
            print(f"   Links Found: {len(soup.find_all('a'))}")
            print()
        else:
            print(f"⚠️  Status: {response.status_code}")
            print()
            
    except Exception as e:
        print(f"❌ FAILED: {str(e)}")
        print()
    
    time.sleep(3)  # Be polite

print("✅ Dark web test complete!")
