"""
Pastebin and Paste Sites Scraper
Scrapes publicly available paste sites for potential data leaks
"""
import requests
from bs4 import BeautifulSoup
import time
import re
from typing import List, Dict, Any, Optional
from src.crawlers.base_crawler import BaseCrawler
from src.utils.rate_limiter import rate_limit, retry_on_failure, get_random_headers, random_delay

class PastebinScraper(BaseCrawler):
    """Scraper for Pastebin and similar sites"""
    
    PASTEBIN_BASE = "https://pastebin.com"
    PASTEBIN_ARCHIVE = f"{PASTEBIN_BASE}/archive"
    
    def __init__(self, log_file: str = None):
        """
        Initialize Pastebin scraper
        
        Args:
            log_file: Path to log file
        """
        super().__init__(name="Pastebin_Scraper", log_file=log_file)
        self.session = requests.Session()
        
    @retry_on_failure(max_retries=3, delay=2)
    @rate_limit(calls_per_second=0.5)  # Be gentle with Pastebin
    def _make_request(self, url: str) -> Optional[requests.Response]:
        """
        Make HTTP request with random headers
        
        Args:
            url: URL to request
            
        Returns:
            Response object or None
        """
        try:
            headers = get_random_headers()
            response = self.session.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            return response
        except Exception as e:
            self.logger.error(f"Request failed for {url}: {str(e)}")
            return None
    
    def scrape_archive(self, pages: int = 5) -> List[Dict[str, Any]]:
        """
        Scrape Pastebin public archive
        
        Args:
            pages: Number of archive pages to scrape
            
        Returns:
            List of paste records
        """
        paste_list = []
        
        for page in range(pages):
            try:
                url = f"{self.PASTEBIN_ARCHIVE}"
                if page > 0:
                    url += f"?page={page}"
                
                self.logger.info(f"Scraping archive page {page + 1}")
                response = self._make_request(url)
                
                if not response:
                    continue
                
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Find table and get all rows (skip header)
                table = soup.find('table')
                if not table:
                    self.logger.warning("No table found in archive page")
                    continue
                
                paste_items = table.find_all('tr')[1:]  # Skip header row
                
                for item in paste_items:
                    try:
                        # Extract paste information
                        cells = item.find_all('td')
                        if len(cells) < 3:
                            continue
                        
                        # First cell contains title and link
                        link_elem = cells[0].find('a', href=True)
                        if not link_elem:
                            continue
                        
                        paste_id = link_elem['href'].strip('/')
                        title = link_elem.text.strip()
                        
                        # Second cell contains posted time
                        date = cells[1].text.strip() if len(cells) > 1 else None
                        
                        # Third cell contains syntax/language
                        syntax = cells[2].text.strip() if len(cells) > 2 else None
                        
                        paste_record = {
                            'paste_id': paste_id,
                            'title': title,
                            'url': f"{self.PASTEBIN_BASE}/{paste_id}",
                            'date': date,
                            'syntax': syntax,
                            'type': 'pastebin'
                        }
                        
                        paste_list.append(paste_record)
                        
                    except Exception as e:
                        self.logger.error(f"Error parsing paste item: {str(e)}")
                        continue
                
                # Random delay between pages
                if page < pages - 1:
                    random_delay(2, 5)
                    
            except Exception as e:
                self.logger.error(f"Error scraping archive page {page}: {str(e)}")
                continue
        
        self.logger.info(f"Found {len(paste_list)} pastes from archive")
        return paste_list
    
    def scrape_paste_content(self, paste_id: str) -> Optional[Dict[str, Any]]:
        """
        Scrape content of a specific paste
        
        Args:
            paste_id: Pastebin paste ID
            
        Returns:
            Paste content and metadata
        """
        try:
            url = f"{self.PASTEBIN_BASE}/raw/{paste_id}"
            response = self._make_request(url)
            
            if not response:
                return None
            
            content = response.text
            
            # Basic PII pattern detection (for filtering interesting pastes)
            has_emails = bool(re.search(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', content))
            has_passwords = bool(re.search(r'password|passwd|pwd', content, re.IGNORECASE))
            has_credit_cards = bool(re.search(r'\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b', content))
            
            paste_data = {
                'paste_id': paste_id,
                'url': f"{self.PASTEBIN_BASE}/{paste_id}",
                'raw_url': url,
                'content': content[:5000],  # Store first 5000 chars
                'content_length': len(content),
                'has_emails': has_emails,
                'has_passwords': has_passwords,
                'has_credit_cards': has_credit_cards,
                'type': 'pastebin_content'
            }
            
            return paste_data
            
        except Exception as e:
            self.logger.error(f"Error scraping paste {paste_id}: {str(e)}")
            return None
    
    def search_pastebin(self, query: str, max_results: int = 50) -> List[Dict[str, Any]]:
        """
        Search Pastebin for specific keywords
        Note: Pastebin search requires login or API key in practice
        This is a placeholder for the structure
        
        Args:
            query: Search query
            max_results: Maximum results to return
            
        Returns:
            List of matching pastes
        """
        self.logger.warning("Pastebin search requires authentication - returning empty results")
        # In production, implement with Pastebin Pro account or API
        return []
    
    def crawl(self, mode: str = 'archive', **kwargs) -> List[Dict[str, Any]]:
        """
        Main crawl method
        
        Args:
            mode: Crawl mode - 'archive' or 'content'
            **kwargs: Additional parameters
                - pages: Number of archive pages (for archive mode)
                - paste_ids: List of paste IDs (for content mode)
                
        Returns:
            List of crawled data
        """
        self.results = []
        
        if mode == 'archive':
            pages = kwargs.get('pages', 5)
            paste_list = self.scrape_archive(pages=pages)
            
            for paste in paste_list:
                enriched = self._add_metadata(paste, 'Pastebin_Archive')
                self.results.append(enriched)
                
        elif mode == 'content':
            paste_ids = kwargs.get('paste_ids', [])
            
            for paste_id in paste_ids:
                content = self.scrape_paste_content(paste_id)
                if content:
                    enriched = self._add_metadata(content, f'Pastebin_Content_{paste_id}')
                    self.results.append(enriched)
                
                # Delay between content requests
                random_delay(3, 6)
        
        return self.results


class GitHubLeakScraper(BaseCrawler):
    """Scraper for GitHub code search to find potential leaks"""
    
    GITHUB_SEARCH_API = "https://api.github.com/search/code"
    
    def __init__(self, github_token: str = None, log_file: str = None):
        """
        Initialize GitHub leak scraper
        
        Args:
            github_token: GitHub personal access token
            log_file: Path to log file
        """
        super().__init__(name="GitHub_Leak_Scraper", log_file=log_file)
        self.github_token = github_token
        self.headers = {
            'Accept': 'application/vnd.github.v3+json',
            'User-Agent': 'Privacy-Risk-Analyzer'
        }
        if github_token:
            self.headers['Authorization'] = f'token {github_token}'
    
    @retry_on_failure(max_retries=3, delay=2)
    @rate_limit(calls_per_second=0.33)  # GitHub rate limits
    def search_code(self, query: str, max_results: int = 30) -> List[Dict[str, Any]]:
        """
        Search GitHub code for potential leaks
        
        Args:
            query: Search query
            max_results: Maximum results
            
        Returns:
            List of matching code snippets
        """
        results = []
        
        try:
            params = {
                'q': query,
                'per_page': min(max_results, 100)
            }
            
            response = requests.get(
                self.GITHUB_SEARCH_API,
                headers=self.headers,
                params=params,
                timeout=30
            )
            response.raise_for_status()
            
            data = response.json()
            items = data.get('items', [])
            
            for item in items[:max_results]:
                result = {
                    'name': item.get('name'),
                    'path': item.get('path'),
                    'repository': item.get('repository', {}).get('full_name'),
                    'html_url': item.get('html_url'),
                    'type': 'github_code_search'
                }
                results.append(result)
            
            self.logger.info(f"Found {len(results)} results for query: {query}")
            
        except Exception as e:
            self.logger.error(f"Error searching GitHub: {str(e)}")
        
        return results
    
    def crawl(self, queries: List[str] = None, **kwargs) -> List[Dict[str, Any]]:
        """
        Main crawl method for GitHub
        
        Args:
            queries: List of search queries
            **kwargs: Additional parameters
            
        Returns:
            List of crawled data
        """
        self.results = []
        
        if not queries:
            # Default sensitive keywords to search
            queries = [
                'password filename:.env',
                'api_key filename:config',
                'AWS_SECRET_ACCESS_KEY',
                'private_key'
            ]
        
        for query in queries:
            search_results = self.search_code(query)
            
            for result in search_results:
                enriched = self._add_metadata(result, f'GitHub_Search_{query}')
                self.results.append(enriched)
            
            # Rate limit between queries
            time.sleep(3)
        
        return self.results


# Example usage
if __name__ == "__main__":
    # Pastebin scraper
    print("Testing Pastebin scraper...")
    pb_scraper = PastebinScraper()
    pastes = pb_scraper.crawl(mode='archive', pages=2)
    print(f"Found {len(pastes)} pastes")
    pb_scraper.save_results('data/raw/pastebin_archive.json')
    
    # GitHub scraper
    print("\nTesting GitHub scraper...")
    gh_scraper = GitHubLeakScraper()
    leaks = gh_scraper.crawl(queries=['password filename:.env'])
    print(f"Found {len(leaks)} potential leaks")
    gh_scraper.save_results('data/raw/github_leaks.json')
