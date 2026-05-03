"""
Test Tor Connection
Verifies Tor proxy is working and shows our current IP
"""
import requests
import socks
import socket
from src.utils.tor_manager import TorManager

def test_regular_ip():
    """Get our regular IP (without Tor)"""
    try:
        response = requests.get('https://api.ipify.org?format=json', timeout=10)
        return response.json()['ip']
    except Exception as e:
        return f"Error: {e}"

def test_tor_ip():
    """Get our IP through Tor"""
    try:
        # Configure SOCKS proxy
        session = requests.Session()
        session.proxies = {
            'http': 'socks5h://127.0.0.1:9050',
            'https': 'socks5h://127.0.0.1:9050'
        }
        
        response = session.get('https://check.torproject.org/api/ip', timeout=30)
        data = response.json()
        return data['IP'], data.get('IsTor', False)
    except Exception as e:
        return f"Error: {e}", False

def test_tor_manager():
    """Test TorManager class"""
    print("\n🔧 Testing TorManager...")
    tor_manager = TorManager()
    
    # Check connection
    if tor_manager.check_tor_connection():
        print("✅ Tor connection verified!")
    else:
        print("❌ Tor connection failed!")
        return False
    
    # Get version
    version = tor_manager.get_tor_version()
    if version:
        print(f"📦 Tor Version: {version}")
    
    # Test circuit rotation
    print("\n🔄 Testing circuit rotation...")
    if tor_manager.get_new_circuit():
        print("✅ New circuit established!")
    else:
        print("⚠️ Circuit rotation not available (needs control port auth)")
    
    return True

if __name__ == "__main__":
    print("="*60)
    print("🔍 TOR CONNECTION TEST")
    print("="*60)
    
    # Test 1: Regular IP
    print("\n1️⃣ Your Regular IP:")
    regular_ip = test_regular_ip()
    print(f"   {regular_ip}")
    
    # Test 2: Tor IP
    print("\n2️⃣ Your Tor IP:")
    tor_ip, is_tor = test_tor_ip()
    if isinstance(tor_ip, str) and not tor_ip.startswith("Error"):
        print(f"   {tor_ip}")
        print(f"   Is Tor: {'✅ YES' if is_tor else '❌ NO'}")
    else:
        print(f"   {tor_ip}")
    
    # Test 3: TorManager
    print("\n3️⃣ TorManager Test:")
    test_tor_manager()
    
    print("\n" + "="*60)
    print("✅ Test Complete!")
    print("="*60)
