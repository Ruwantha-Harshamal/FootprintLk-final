"""
Debug script to check Pastebin structure
"""
from bs4 import BeautifulSoup
import requests

# Fetch Pastebin archive
r = requests.get('https://pastebin.com/archive')
soup = BeautifulSoup(r.text, 'html.parser')

print("=== Pastebin Archive Analysis ===\n")

# Check for different possible selectors
print("1. Table rows with class 'data':", len(soup.find_all('tr', class_='data')))
print("2. All table rows:", len(soup.find_all('tr')))
print("3. Links with href starting with '/':", len(soup.find_all('a', href=True)))

# Find paste links
paste_links = []
for a in soup.find_all('a', href=True):
    href = a['href']
    if href.startswith('/') and len(href) > 1 and not href.startswith('/archive'):
        paste_links.append(href)

print(f"\n4. Potential paste links found: {len(paste_links)}")

if paste_links:
    print("\nSample paste links (first 10):")
    for link in paste_links[:10]:
        print(f"  - {link}")

# Check for table structure
tables = soup.find_all('table')
print(f"\n5. Tables found: {len(tables)}")

if tables:
    print("\nFirst table sample:")
    rows = tables[0].find_all('tr')[:5]
    for i, row in enumerate(rows):
        print(f"  Row {i}: {row.get_text(strip=True)[:100]}")
