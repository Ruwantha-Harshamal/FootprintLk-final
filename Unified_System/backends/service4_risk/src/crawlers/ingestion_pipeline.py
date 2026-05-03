"""
Data Ingestion Pipeline
Manages multi-threaded crawling with deduplication and metadata
"""
import threading
import queue
import hashlib
import json
from datetime import datetime
from typing import List, Dict, Any, Callable
from concurrent.futures import ThreadPoolExecutor, as_completed
from src.utils.logger import setup_logger
from src.crawlers.base_crawler import BaseCrawler

class DataIngestionPipeline:
    """
    Multi-threaded data ingestion pipeline with deduplication
    """
    
    def __init__(self, max_workers: int = 5, output_dir: str = 'data/raw'):
        """
        Initialize pipeline
        
        Args:
            max_workers: Maximum number of worker threads
            output_dir: Directory for output files
        """
        self.max_workers = max_workers
        self.output_dir = output_dir
        self.logger = setup_logger('DataPipeline')
        
        # Thread-safe data structures
        self.data_queue = queue.Queue()
        self.seen_hashes = set()
        self.lock = threading.Lock()
        
        # Statistics
        self.stats = {
            'total_items': 0,
            'unique_items': 0,
            'duplicates': 0,
            'errors': 0
        }
    
    def _calculate_hash(self, data: Dict[str, Any]) -> str:
        """
        Calculate hash for deduplication
        
        Args:
            data: Data record
            
        Returns:
            SHA256 hash
        """
        # Create deterministic string representation
        data_str = json.dumps(data, sort_keys=True)
        return hashlib.sha256(data_str.encode()).hexdigest()
    
    def _is_duplicate(self, data_hash: str) -> bool:
        """
        Check if data is duplicate (thread-safe)
        
        Args:
            data_hash: Hash of data record
            
        Returns:
            True if duplicate
        """
        with self.lock:
            if data_hash in self.seen_hashes:
                return True
            self.seen_hashes.add(data_hash)
            return False
    
    def add_metadata(self, record: Dict[str, Any], source: str, 
                    breach_type: str = None) -> Dict[str, Any]:
        """
        Add pipeline metadata to record
        
        Args:
            record: Data record
            source: Source identifier
            breach_type: Type of breach data
            
        Returns:
            Record with metadata
        """
        if '_metadata' not in record:
            record['_metadata'] = {}
        
        record['_metadata'].update({
            'pipeline_timestamp': datetime.utcnow().isoformat(),
            'source': source,
            'breach_type': breach_type,
            'data_hash': self._calculate_hash(record)
        })
        
        return record
    
    def process_item(self, item: Dict[str, Any]) -> bool:
        """
        Process a single item with deduplication
        
        Args:
            item: Data item
            
        Returns:
            True if item was added (not duplicate)
        """
        with self.lock:
            self.stats['total_items'] += 1
        
        # Check for duplicates
        data_hash = item.get('_metadata', {}).get('data_hash')
        if not data_hash:
            data_hash = self._calculate_hash(item)
        
        if self._is_duplicate(data_hash):
            with self.lock:
                self.stats['duplicates'] += 1
            self.logger.debug(f"Duplicate item skipped: {data_hash[:16]}...")
            return False
        
        # Add to queue
        self.data_queue.put(item)
        
        with self.lock:
            self.stats['unique_items'] += 1
        
        return True
    
    def run_crawler(self, crawler: BaseCrawler, **kwargs) -> List[Dict[str, Any]]:
        """
        Run a crawler and process results
        
        Args:
            crawler: Crawler instance
            **kwargs: Arguments for crawler.crawl()
            
        Returns:
            List of processed items
        """
        try:
            self.logger.info(f"Starting crawler: {crawler.name}")
            results = crawler.crawl(**kwargs)
            
            processed = []
            for item in results:
                if self.process_item(item):
                    processed.append(item)
            
            self.logger.info(f"Crawler {crawler.name} completed. Processed {len(processed)} items")
            return processed
            
        except Exception as e:
            self.logger.error(f"Crawler {crawler.name} failed: {str(e)}")
            with self.lock:
                self.stats['errors'] += 1
            return []
    
    def run_crawlers_parallel(self, crawler_configs: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """
        Run multiple crawlers in parallel
        
        Args:
            crawler_configs: List of crawler configurations
                Each config: {'crawler': crawler_instance, 'kwargs': {...}}
                
        Returns:
            Combined list of all results
        """
        all_results = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            # Submit crawler tasks
            future_to_crawler = {
                executor.submit(
                    self.run_crawler,
                    config['crawler'],
                    **config.get('kwargs', {})
                ): config['crawler'].name
                for config in crawler_configs
            }
            
            # Collect results as they complete
            for future in as_completed(future_to_crawler):
                crawler_name = future_to_crawler[future]
                try:
                    results = future.result()
                    all_results.extend(results)
                    self.logger.info(f"Completed: {crawler_name}")
                except Exception as e:
                    self.logger.error(f"Exception in {crawler_name}: {str(e)}")
        
        return all_results
    
    def save_to_file(self, filename: str = None):
        """
        Save queued data to file
        
        Args:
            filename: Output filename (default: timestamped)
        """
        if not filename:
            timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S')
            filename = f"breach_data_{timestamp}.json"
        
        filepath = f"{self.output_dir}/{filename}"
        
        # Drain queue
        items = []
        while not self.data_queue.empty():
            try:
                items.append(self.data_queue.get_nowait())
            except queue.Empty:
                break
        
        # Save to file
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(items, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Saved {len(items)} items to {filepath}")
        except Exception as e:
            self.logger.error(f"Error saving to file: {str(e)}")
    
    def get_stats(self) -> Dict[str, Any]:
        """
        Get pipeline statistics
        
        Returns:
            Statistics dictionary
        """
        with self.lock:
            return {
                **self.stats,
                'deduplication_rate': (
                    self.stats['duplicates'] / self.stats['total_items'] * 100
                    if self.stats['total_items'] > 0 else 0
                ),
                'queue_size': self.data_queue.qsize(),
                'unique_hashes': len(self.seen_hashes)
            }
    
    def reset(self):
        """Reset pipeline state"""
        with self.lock:
            self.data_queue = queue.Queue()
            self.seen_hashes.clear()
            self.stats = {
                'total_items': 0,
                'unique_items': 0,
                'duplicates': 0,
                'errors': 0
            }


# Example usage
if __name__ == "__main__":
    from src.crawlers.hibp_crawler import HIBPCrawler
    from src.crawlers.paste_scrapers import PastebinScraper
    
    # Initialize pipeline
    pipeline = DataIngestionPipeline(max_workers=3)
    
    # Configure crawlers
    crawler_configs = [
        {
            'crawler': HIBPCrawler(),
            'kwargs': {'mode': 'all_breaches'}
        },
        {
            'crawler': PastebinScraper(),
            'kwargs': {'mode': 'archive', 'pages': 2}
        }
    ]
    
    # Run crawlers in parallel
    print("Starting parallel crawling...")
    results = pipeline.run_crawlers_parallel(crawler_configs)
    
    # Save results
    pipeline.save_to_file()
    
    # Print statistics
    stats = pipeline.get_stats()
    print("\n=== Pipeline Statistics ===")
    for key, value in stats.items():
        print(f"{key}: {value}")
