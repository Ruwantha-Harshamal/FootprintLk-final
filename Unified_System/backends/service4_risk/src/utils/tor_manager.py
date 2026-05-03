"""
Tor Network Configuration and Utilities
"""
import stem
import stem.connection
from stem.control import Controller
import socks
import socket
from typing import Optional, Dict
from src.utils.logger import setup_logger

class TorManager:
    """Manage Tor connection and circuit rotation"""
    
    def __init__(self, tor_proxy_host: str = '127.0.0.1', 
                 tor_proxy_port: int = 9050,
                 tor_control_port: int = 9051,
                 tor_password: str = None):
        """
        Initialize Tor manager
        
        Args:
            tor_proxy_host: Tor SOCKS proxy host
            tor_proxy_port: Tor SOCKS proxy port
            tor_control_port: Tor control port
            tor_password: Tor control password
        """
        self.tor_proxy_host = tor_proxy_host
        self.tor_proxy_port = tor_proxy_port
        self.tor_control_port = tor_control_port
        self.tor_password = tor_password
        self.logger = setup_logger('TorManager')
        
    def setup_tor_proxy(self):
        """Configure SOCKS proxy for Tor"""
        try:
            socks.set_default_proxy(
                socks.SOCKS5,
                self.tor_proxy_host,
                self.tor_proxy_port
            )
            socket.socket = socks.socksocket
            self.logger.info("Tor proxy configured successfully")
            return True
        except Exception as e:
            self.logger.error(f"Failed to setup Tor proxy: {str(e)}")
            return False
    
    def get_new_circuit(self) -> bool:
        """
        Request new Tor circuit (new IP address)
        
        Returns:
            True if successful
        """
        try:
            with Controller.from_port(
                port=self.tor_control_port
            ) as controller:
                if self.tor_password:
                    controller.authenticate(password=self.tor_password)
                else:
                    controller.authenticate()
                
                controller.signal(stem.Signal.NEWNYM)
                self.logger.info("New Tor circuit established")
                return True
                
        except Exception as e:
            self.logger.error(f"Failed to get new circuit: {str(e)}")
            return False
    
    def check_tor_connection(self) -> Dict[str, any]:
        """
        Check if Tor is working and get current exit IP
        
        Returns:
            Dictionary with connection status and IP
        """
        import requests
        
        try:
            # Configure proxy for this request
            proxies = {
                'http': f'socks5h://{self.tor_proxy_host}:{self.tor_proxy_port}',
                'https': f'socks5h://{self.tor_proxy_host}:{self.tor_proxy_port}'
            }
            
            # Check IP via Tor
            response = requests.get(
                'https://check.torproject.org/api/ip',
                proxies=proxies,
                timeout=30
            )
            
            data = response.json()
            
            result = {
                'connected': True,
                'is_tor': data.get('IsTor', False),
                'ip': data.get('IP', 'Unknown')
            }
            
            if result['is_tor']:
                self.logger.info(f"Connected via Tor. Exit IP: {result['ip']}")
            else:
                self.logger.warning("Connection not routed through Tor!")
            
            return result
            
        except Exception as e:
            self.logger.error(f"Tor connection check failed: {str(e)}")
            return {
                'connected': False,
                'is_tor': False,
                'ip': None,
                'error': str(e)
            }
    
    def get_tor_version(self) -> Optional[str]:
        """
        Get Tor version
        
        Returns:
            Tor version string or None
        """
        try:
            with Controller.from_port(port=self.tor_control_port) as controller:
                if self.tor_password:
                    controller.authenticate(password=self.tor_password)
                else:
                    controller.authenticate()
                
                version = controller.get_version()
                self.logger.info(f"Tor version: {version}")
                return str(version)
                
        except Exception as e:
            self.logger.error(f"Failed to get Tor version: {str(e)}")
            return None


# Example usage and testing
if __name__ == "__main__":
    tor_manager = TorManager()
    
    # Check Tor version
    print("Checking Tor version...")
    version = tor_manager.get_tor_version()
    print(f"Tor version: {version}")
    
    # Check connection
    print("\nChecking Tor connection...")
    status = tor_manager.check_tor_connection()
    print(f"Connected: {status['connected']}")
    print(f"Using Tor: {status['is_tor']}")
    print(f"Exit IP: {status['ip']}")
    
    # Request new circuit
    print("\nRequesting new circuit...")
    if tor_manager.get_new_circuit():
        print("New circuit established")
        
        # Check IP again
        status = tor_manager.check_tor_connection()
        print(f"New exit IP: {status['ip']}")
