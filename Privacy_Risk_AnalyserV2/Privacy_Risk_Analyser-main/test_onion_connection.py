"""
Simple Dark Web Test
Tests Tor connection by fetching a known .onion site
"""
import requests
from bs4 import BeautifulSoup
import time

def test_onion_site():
    """Test fetching a .onion site through Tor"""
    
    print("="*70)
    print("🧅 DARK WEB CONNECTION TEST (.onion sites)")
    print("="*70)
    
    # Configure session with Tor proxy
    session = requests.Session()
    session.proxies = {
        'http': 'socks5h://127.0.0.1:9050',
        'https': 'socks5h://127.0.0.1:9050'
    }
    
    # Test sites (these are known public .onion sites)
    test_sites = [
        {
            'name': 'DuckDuckGo Onion',
            'url': 'https://duckduckgogg42xjoc72x3sjasowoarfbgcmvfimaftt6twagswzczad.onion/',
            'description': 'DuckDuckGo search engine .onion mirror'
        },
        {
            'name': 'The Hidden Wiki',
            'url': 'http://zqktlwiuavvvqqt4ybvgvi7tyo4hjl5xgfuvpdf6otjiycgwqbym2qad.onion/wiki/',
            'description': 'Directory of .onion sites'
        }
    ]
    
    results = []
    
    for site in test_sites:
        print(f"\n{'='*70}")
        print(f"🎯 Testing: {site['name']}")
        print(f"📝 Description: {site['description']}")
        print(f"🔗 URL: {site['url']}")
        print(f"{'='*70}")
        
        try:
            print("⏳ Connecting through Tor... (this may take 30-60 seconds)")
            start_time = time.time()
            
            response = session.get(
                site['url'],
                timeout=90,
                headers={
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; rv:91.0) Gecko/20100101 Firefox/91.0'
                }
            )
            
            elapsed = time.time() - start_time
            
            if response.status_code == 200:
                print(f"✅ SUCCESS! (took {elapsed:.1f} seconds)")
                print(f"   Status Code: {response.status_code}")
                print(f"   Content Length: {len(response.content)} bytes")
                
                # Try to parse HTML
                try:
                    soup = BeautifulSoup(response.content, 'html.parser')
                    title = soup.find('title')
                    if title:
                        print(f"   Page Title: {title.text.strip()[:100]}")
                    
                    # Count links
                    links = soup.find_all('a')
                    print(f"   Total Links: {len(links)}")
                    
                    # Show first 3 links
                    print("   First 3 links:")
                    for i, link in enumerate(links[:3], 1):
                        href = link.get('href', 'N/A')
                        text = link.text.strip()[:50]
                        print(f"      {i}. {text} -> {href[:60]}")
                    
                except Exception as parse_error:
                    print(f"   ⚠️ Could not parse HTML: {parse_error}")
                
                results.append({
                    'name': site['name'],
                    'status': 'SUCCESS',
                    'time': elapsed,
                    'size': len(response.content)
                })
            else:
                print(f"⚠️ FAILED - Status Code: {response.status_code}")
                results.append({
                    'name': site['name'],
                    'status': f'FAILED ({response.status_code})',
                    'time': elapsed
                })
                
        except requests.exceptions.Timeout:
            print("❌ TIMEOUT - Site took too long to respond")
            results.append({'name': site['name'], 'status': 'TIMEOUT'})
            
        except requests.exceptions.ConnectionError as e:
            print(f"❌ CONNECTION ERROR: {str(e)[:200]}")
            results.append({'name': site['name'], 'status': 'CONNECTION_ERROR'})
            
        except Exception as e:
            print(f"❌ ERROR: {str(e)[:200]}")
            results.append({'name': site['name'], 'status': f'ERROR: {type(e).__name__}'})
    
    # Summary
    print(f"\n{'='*70}")
    print("📊 TEST SUMMARY")
    print(f"{'='*70}")
    
    successful = sum(1 for r in results if r['status'] == 'SUCCESS')
    print(f"\n✅ Successful: {successful}/{len(test_sites)}")
    
    for result in results:
        status_emoji = "✅" if result['status'] == 'SUCCESS' else "❌"
        print(f"\n{status_emoji} {result['name']}")
        print(f"   Status: {result['status']}")
        if 'time' in result:
            print(f"   Time: {result['time']:.1f}s")
        if 'size' in result:
            print(f"   Size: {result['size']:,} bytes")
    
    print(f"\n{'='*70}")
    
    if successful > 0:
        print("🎉 SUCCESS! Dark web connection is working!")
        print("✅ You can now crawl .onion sites through Tor")
    else:
        print("⚠️ No successful connections. This could be:")
        print("   • Sites are currently down (common on dark web)")
        print("   • Tor network congestion")
        print("   • Need to try different .onion URLs")
    
    print(f"{'='*70}\n")

if __name__ == "__main__":
    test_onion_site()
