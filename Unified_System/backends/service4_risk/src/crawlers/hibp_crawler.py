"""
HaveIBeenPwned (HIBP) API Crawler
Fetches breach data from HaveIBeenPwned API
"""
import requests
import time
from typing import List, Dict, Any, Optional
from src.crawlers.base_crawler import BaseCrawler
from src.utils.rate_limiter import rate_limit, retry_on_failure
from config.settings import Config

class HIBPCrawler(BaseCrawler):
    """Crawler for HaveIBeenPwned API"""
    
    BASE_URL = "https://haveibeenpwned.com/api/v3"
    
    def __init__(self, api_key: str = None, log_file: str = None):
        """
        Initialize HIBP crawler
        
        Args:
            api_key: HIBP API key (required for some endpoints)
            log_file: Path to log file
        """
        super().__init__(name="HIBP_Crawler", log_file=log_file)
        self.api_key = api_key or Config.HAVEIBEENPWNED_API_KEY
        self.headers = {
            'User-Agent': 'Privacy-Risk-Analyzer',
            'hibp-api-key': self.api_key
        }
        
    @retry_on_failure(max_retries=3, delay=2)
    @rate_limit(calls_per_second=0.33)  # HIBP allows ~1 request per 1.5 seconds
    def _make_request(self, endpoint: str, params: Dict = None) -> requests.Response:
        """
        Make API request to HIBP
        
        Args:
            endpoint: API endpoint
            params: Query parameters
            
        Returns:
            Response object
        """
        url = f"{self.BASE_URL}/{endpoint}"
        self.logger.info(f"Requesting: {url}")
        
        response = requests.get(url, headers=self.headers, params=params)
        response.raise_for_status()
        
        return response
    
    def get_all_breaches(self) -> List[Dict[str, Any]]:
        """
        Get all breach data from HIBP
        
        Returns:
            List of breach records
        """
        try:
            response = self._make_request("breaches")
            breaches = response.json()
            
            for breach in breaches:
                enriched_breach = self._add_metadata(breach, 'HIBP_AllBreaches')
                self.results.append(enriched_breach)
            
            self.logger.info(f"Retrieved {len(breaches)} breaches")
            return breaches
            
        except Exception as e:
            self.logger.error(f"Error fetching all breaches: {str(e)}")
            return []
    
    def get_breach_by_name(self, breach_name: str) -> Optional[Dict[str, Any]]:
        """
        Get specific breach details by name
        
        Args:
            breach_name: Name of the breach
            
        Returns:
            Breach details or None
        """
        try:
            response = self._make_request(f"breach/{breach_name}")
            breach = response.json()
            
            enriched_breach = self._add_metadata(breach, f'HIBP_Breach_{breach_name}')
            self.results.append(enriched_breach)
            
            return breach
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                self.logger.warning(f"Breach not found: {breach_name}")
            else:
                self.logger.error(f"Error fetching breach {breach_name}: {str(e)}")
            return None
    
    def get_breaches_for_account(self, account: str, 
                                  truncate_response: bool = False,
                                  include_unverified: bool = True) -> List[Dict[str, Any]]:
        """
        Get breaches for a specific account/email
        
        Args:
            account: Email address or username
            truncate_response: Return only breach names
            include_unverified: Include unverified breaches
            
        Returns:
            List of breaches affecting the account
        """
        try:
            params = {
                'truncateResponse': str(truncate_response).lower(),
                'includeUnverified': str(include_unverified).lower()
            }
            
            response = self._make_request(f"breachedaccount/{account}", params=params)
            breaches = response.json()
            
            for breach in breaches:
                enriched_breach = self._add_metadata(breach, f'HIBP_Account_{account}')
                self.results.append(enriched_breach)
            
            self.logger.info(f"Found {len(breaches)} breaches for account: {account}")
            return breaches
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                self.logger.info(f"No breaches found for account: {account}")
            else:
                self.logger.error(f"Error fetching breaches for {account}: {str(e)}")
            return []
    
    def get_pastes_for_account(self, account: str) -> List[Dict[str, Any]]:
        """
        Get paste exposures for an account
        
        Args:
            account: Email address
            
        Returns:
            List of paste exposures
        """
        try:
            response = self._make_request(f"pasteaccount/{account}")
            pastes = response.json()
            
            for paste in pastes:
                enriched_paste = self._add_metadata(paste, f'HIBP_Paste_{account}')
                self.results.append(enriched_paste)
            
            self.logger.info(f"Found {len(pastes)} paste exposures for: {account}")
            return pastes
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                self.logger.info(f"No pastes found for account: {account}")
            else:
                self.logger.error(f"Error fetching pastes for {account}: {str(e)}")
            return []
    
    def crawl(self, mode: str = 'all_breaches', targets: List[str] = None, **kwargs) -> List[Dict[str, Any]]:
        """
        Main crawl method
        
        Args:
            mode: Crawl mode - 'all_breaches', 'accounts', or 'pastes'
            targets: List of accounts/breach names to query
            **kwargs: Additional parameters
            
        Returns:
            List of crawled data
        """
        self.results = []  # Reset results
        
        if mode == 'all_breaches':
            self.get_all_breaches()
            
        elif mode == 'accounts' and targets:
            for account in targets:
                self.get_breaches_for_account(account)
                time.sleep(2)  # Additional safety delay
                
        elif mode == 'pastes' and targets:
            for account in targets:
                self.get_pastes_for_account(account)
                time.sleep(2)
                
        else:
            self.logger.error(f"Invalid crawl mode or missing targets: {mode}")
        
        return self.results


# Example usage
if __name__ == "__main__":
    # Initialize crawler
    crawler = HIBPCrawler()
    
    # Get all breaches
    print("Fetching all breaches...")
    breaches = crawler.crawl(mode='all_breaches')
    print(f"Found {len(breaches)} breaches")
    
    # Save results
    crawler.save_results('data/raw/hibp_breaches.json')
    
    # Get stats
    print(crawler.get_stats())
