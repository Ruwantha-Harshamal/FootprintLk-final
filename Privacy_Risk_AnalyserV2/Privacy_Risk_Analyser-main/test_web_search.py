"""
Quick test of web search API
"""
import requests
import json

# Test search endpoint
url = 'http://localhost:5000/api/search'

# Test data
test_data = {
    'email': 'test@adobe.com',
    'username': '',
    'phone': ''
}

print("Testing search API...")
print(f"URL: {url}")
print(f"Data: {test_data}")

try:
    response = requests.post(url, json=test_data)
    print(f"\nStatus Code: {response.status_code}")
    print(f"Response Headers: {dict(response.headers)}")
    
    if response.status_code == 200:
        result = response.json()
        print("\n✅ SUCCESS!")
        print(f"Breaches found: {result.get('total_breaches', 0)}")
        print(f"Risk level: {result.get('summary', {}).get('risk_level', 'N/A')}")
        print(f"\nFull response:")
        print(json.dumps(result, indent=2))
    else:
        print(f"\n❌ ERROR: {response.status_code}")
        print(response.text)
        
except requests.exceptions.ConnectionError:
    print("\n❌ Connection Error - Is the Flask server running?")
except Exception as e:
    print(f"\n❌ Error: {e}")
