"""
Base crawler class for all breach data crawlers
"""
import abc
import hashlib
import json
from datetime import datetime
from typing import Dict, List, Any
from src.utils.logger import setup_logger
from src.utils.rate_limiter import retry_on_failure, rate_limit

class BaseCrawler(abc.ABC):
    """Abstract base class for all crawlers"""
    
    def __init__(self, name: str, log_file: str = None):
        """
        Initialize base crawler
        
        Args:
            name: Crawler name
            log_file: Path to log file
        """
        self.name = name
        self.logger = setup_logger(name, log_file)
        self.results = []
        
    @abc.abstractmethod
    def crawl(self, **kwargs) -> List[Dict[str, Any]]:
        """
        Main crawl method - must be implemented by subclasses
        
        Returns:
            List of crawled data records
        """
        pass
    
    def _generate_hash(self, data: str) -> str:
        """
        Generate SHA256 hash for deduplication
        
        Args:
            data: String to hash
            
        Returns:
            SHA256 hash hex string
        """
        return hashlib.sha256(data.encode('utf-8')).hexdigest()
    
    def _add_metadata(self, record: Dict[str, Any], source: str) -> Dict[str, Any]:
        """
        Add metadata to crawled record
        
        Args:
            record: Data record
            source: Source identifier
            
        Returns:
            Record with metadata added
        """
        record['_metadata'] = {
            'source': source,
            'crawler': self.name,
            'timestamp': datetime.utcnow().isoformat(),
            'hash': self._generate_hash(json.dumps(record, sort_keys=True))
        }
        return record
    
    def save_results(self, filepath: str):
        """
        Save crawled results to JSON file
        
        Args:
            filepath: Output file path
        """
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(self.results, f, indent=2, ensure_ascii=False)
            self.logger.info(f"Saved {len(self.results)} records to {filepath}")
        except Exception as e:
            self.logger.error(f"Error saving results: {str(e)}")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get crawler statistics
        
        Returns:
            Dictionary with stats
        """
        return {
            'crawler': self.name,
            'total_records': len(self.results),
            'timestamp': datetime.utcnow().isoformat()
        }
