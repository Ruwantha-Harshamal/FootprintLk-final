"""
JSON-Based Local Database Manager
Simple, fast, no SQL required - perfect for research!
"""
import json
import hashlib
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class JSONDatabase:
    """Local JSON file database - simple and effective"""
    
    def __init__(self, data_dir: Path = None):
        """Initialize database"""
        if data_dir is None:
            data_dir = Path('data/raw')
        
        self.data_dir = data_dir
        self.data_dir.mkdir(parents=True, exist_ok=True)
        
        # Database files
        self.breach_db_file = self.data_dir / 'breach_database.json'
        self.search_log_file = self.data_dir / 'search_log.json'
        self.index_file = self.data_dir / 'search_index.json'
        
        # In-memory cache
        self.breach_database = []
        self.search_index = {}
        
        logger.info(f"📁 Database directory: {self.data_dir}")
    
    def load_all_breaches(self) -> int:
        """
        Load all breach data from JSON files
        
        Returns:
            Number of breaches loaded
        """
        logger.info("📂 Loading breach data from JSON files...")
        
        all_breaches = []
        json_files = list(self.data_dir.glob('*.json'))
        
        # Skip database files
        skip_files = {self.breach_db_file.name, self.search_log_file.name, self.index_file.name}
        json_files = [f for f in json_files if f.name not in skip_files]
        
        for json_file in json_files:
            try:
                with open(json_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                # Handle different JSON structures
                if isinstance(data, dict):
                    if 'breaches' in data:
                        breaches = data['breaches']
                    elif 'items' in data:
                        breaches = data['items']
                    elif 'analyzed_items' in data:
                        breaches = data['analyzed_items']
                    else:
                        breaches = [data]
                else:
                    breaches = data
                
                all_breaches.extend(breaches)
                logger.info(f"  ✅ Loaded {len(breaches)} from {json_file.name}")
                
            except Exception as e:
                logger.error(f"  ❌ Failed to load {json_file}: {e}")
        
        self.breach_database = all_breaches
        logger.info(f"✅ Total breaches loaded: {len(self.breach_database)}")
        
        return len(self.breach_database)
    
    def save_database(self):
        """Save consolidated database to single JSON file"""
        try:
            with open(self.breach_db_file, 'w', encoding='utf-8') as f:
                json.dump({
                    'total_breaches': len(self.breach_database),
                    'last_updated': datetime.now().isoformat(),
                    'breaches': self.breach_database
                }, f, indent=2, ensure_ascii=False)
            
            logger.info(f"💾 Database saved: {self.breach_db_file}")
            return True
        except Exception as e:
            logger.error(f"Failed to save database: {e}")
            return False
    
    def build_search_index(self):
        """
        Build search index for fast lookups
        Creates hash-based index for emails, usernames, etc.
        """
        logger.info("🔨 Building search index...")
        
        self.search_index = {
            'email_hashes': {},
            'username_hashes': {},
            'phone_hashes': {},
            'domain_index': {},
            'data_class_index': {}
        }
        
        for idx, breach in enumerate(self.breach_database):
            breach_id = idx
            breach_name = breach.get('Name', f'breach_{idx}')
            
            # Index by domain
            domain = breach.get('Domain', '')
            if domain:
                if domain not in self.search_index['domain_index']:
                    self.search_index['domain_index'][domain] = []
                self.search_index['domain_index'][domain].append(breach_id)
            
            # Index by data classes
            data_classes = breach.get('DataClasses', []) or breach.get('data_classes', [])
            for data_class in data_classes:
                if data_class not in self.search_index['data_class_index']:
                    self.search_index['data_class_index'][data_class] = []
                self.search_index['data_class_index'][data_class].append(breach_id)
        
        # Save index
        try:
            with open(self.index_file, 'w', encoding='utf-8') as f:
                json.dump(self.search_index, f, indent=2)
            logger.info(f"✅ Index built and saved")
        except Exception as e:
            logger.error(f"Failed to save index: {e}")
    
    @staticmethod
    def hash_identifier(identifier: str) -> str:
        """Hash an identifier (email, username, etc)"""
        if not identifier:
            return None
        return hashlib.sha256(identifier.lower().strip().encode()).hexdigest()
    
    def search_by_email(self, email: str) -> List[Dict[str, Any]]:
        """
        Search breaches by email
        Checks if email domain matches breach domain
        
        Args:
            email: Email address to search
            
        Returns:
            List of matching breaches
        """
        if not email:
            return []
        
        results = []
        email_lower = email.lower().strip()
        email_domain = email_lower.split('@')[-1] if '@' in email_lower else ''
        
        # Search by domain
        if email_domain and email_domain in self.search_index.get('domain_index', {}):
            breach_ids = self.search_index['domain_index'][email_domain]
            for breach_id in breach_ids:
                if breach_id < len(self.breach_database):
                    results.append(self.breach_database[breach_id])
        
        # Also check if email appears in breach descriptions
        for breach in self.breach_database:
            description = (breach.get('Description', '') or '').lower()
            title = (breach.get('Title', '') or '').lower()
            
            if email_domain in description or email_domain in title:
                if breach not in results:
                    results.append(breach)
        
        return results
    
    def search_by_username(self, username: str) -> List[Dict[str, Any]]:
        """Search breaches by username"""
        # For now, search in breach names/descriptions
        results = []
        username_lower = username.lower().strip()
        
        for breach in self.breach_database:
            name = (breach.get('Name', '') or '').lower()
            description = (breach.get('Description', '') or '').lower()
            
            if username_lower in name or username_lower in description:
                results.append(breach)
        
        return results
    
    def search_by_data_class(self, data_class: str) -> List[Dict[str, Any]]:
        """Search breaches containing specific data class (e.g., 'Passwords')"""
        if data_class in self.search_index.get('data_class_index', {}):
            breach_ids = self.search_index['data_class_index'][data_class]
            return [self.breach_database[bid] for bid in breach_ids if bid < len(self.breach_database)]
        return []
    
    def log_search(self, query_data: Dict[str, Any]):
        """Log search query for analytics"""
        try:
            # Load existing log
            if self.search_log_file.exists():
                with open(self.search_log_file, 'r', encoding='utf-8') as f:
                    search_log = json.load(f)
            else:
                search_log = {'searches': []}
            
            # Add new search
            query_data['timestamp'] = datetime.now().isoformat()
            search_log['searches'].append(query_data)
            
            # Save log
            with open(self.search_log_file, 'w', encoding='utf-8') as f:
                json.dump(search_log, f, indent=2)
                
        except Exception as e:
            logger.error(f"Failed to log search: {e}")
    
    def get_statistics(self) -> Dict[str, Any]:
        """Get database statistics"""
        stats = {
            'total_breaches': len(self.breach_database),
            'total_searches': 0,
            'total_breached_accounts': sum(b.get('pwn_count', 0) for b in self.breach_database),
            'unique_data_classes': len(self.search_index.get('data_class_index', {})),
            'average_risk': 0,
            'risk_distribution': {},
            'data_class_counts': {},
            'top_breaches': []
        }
        
        # Risk distribution and average risk
        total_risk = 0
        for breach in self.breach_database:
            risk_level = breach.get('risk_level', 'UNKNOWN')
            stats['risk_distribution'][risk_level] = stats['risk_distribution'].get(risk_level, 0) + 1
            total_risk += breach.get('risk_score', 0)
        
        if stats['total_breaches'] > 0:
            stats['average_risk'] = round(total_risk / stats['total_breaches'], 1)
        
        # Data class counts
        for data_class, breach_ids in self.search_index.get('data_class_index', {}).items():
            stats['data_class_counts'][data_class] = len(breach_ids)
        
        # Top breaches (by risk score and account count)
        raw_top = sorted(
            self.breach_database, 
            key=lambda x: (x.get('risk_score', 0), x.get('pwn_count', x.get('PwnCount', 0))), 
            reverse=True
        )[:10]
        
        stats['top_breaches'] = []
        for b in raw_top:
            stats['top_breaches'].append({
                'name': b.get('Name', b.get('name', 'Unknown')),
                'breach_date': b.get('BreachDate', b.get('breach_date', b.get('Date', 'Unknown'))),
                'pwn_count': b.get('PwnCount', b.get('pwn_count', 0)),
                'risk_score': b.get('risk_score', 0),
                'data_classes': b.get('DataClasses', b.get('data_classes', []))
            })
        
        # Search count
        if self.search_log_file.exists():
            try:
                with open(self.search_log_file, 'r', encoding='utf-8') as f:
                    search_log = json.load(f)
                    stats['total_searches'] = len(search_log.get('searches', []))
            except:
                pass
        
        return stats


def main():
    """Demo JSON database"""
    print("\n" + "="*80)
    print("📊 JSON DATABASE SETUP")
    print("="*80 + "\n")
    
    # Create database
    db = JSONDatabase()
    
    # Load all breaches
    count = db.load_all_breaches()
    print(f"\n✅ Loaded {count} breaches from JSON files")
    
    # Build index
    db.build_search_index()
    
    # Save consolidated database
    db.save_database()
    
    # Show statistics
    print("\n📊 Database Statistics:")
    stats = db.get_statistics()
    print(f"   Total Breaches: {stats['total_breaches']}")
    print(f"   Risk Distribution: {stats['risk_distribution']}")
    print(f"   Top Data Classes:")
    sorted_classes = sorted(stats['data_class_counts'].items(), key=lambda x: x[1], reverse=True)
    for data_class, count in sorted_classes[:10]:
        print(f"      • {data_class}: {count} breaches")
    
    # Test search
    print("\n🔍 Test Search:")
    test_email = "test@adobe.com"
    results = db.search_by_email(test_email)
    print(f"   Email: {test_email}")
    print(f"   Results: {len(results)} breaches found")
    for breach in results[:3]:
        print(f"      • {breach.get('Name', 'Unknown')}")
    
    print("\n✅ Database ready!")
    print(f"📁 Database file: {db.breach_db_file}")
    print(f"📁 Index file: {db.index_file}")


if __name__ == '__main__':
    main()
