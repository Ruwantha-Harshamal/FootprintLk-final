"""
Migrate JSON breach data to PostgreSQL database
"""
import sys
import json
from pathlib import Path
from typing import List, Dict, Any
import logging

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.database.db_manager import DatabaseManager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


def load_json_breaches(data_dir: Path) -> List[Dict[str, Any]]:
    """Load all breach data from JSON files"""
    all_breaches = []
    
    json_files = list(data_dir.glob('*.json'))
    logger.info(f"Found {len(json_files)} JSON files")
    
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
            logger.info(f"Loaded {len(breaches)} items from {json_file.name}")
            
        except Exception as e:
            logger.error(f"Failed to load {json_file}: {e}")
            continue
    
    return all_breaches


def migrate_to_database(db: DatabaseManager, breaches: List[Dict[str, Any]]):
    """Migrate breach data to PostgreSQL"""
    logger.info(f"\n📦 Migrating {len(breaches)} breaches to database...")
    
    inserted = db.batch_insert_breaches(breaches)
    
    logger.info(f"✅ Migration complete! {inserted} breaches inserted")
    
    # Show statistics
    stats = db.get_statistics()
    logger.info("\n📊 Database Statistics:")
    for key, value in stats.items():
        logger.info(f"   {key}: {value}")


def main():
    """Main migration script"""
    print("\n" + "="*80)
    print("📊 BREACH DATA MIGRATION TO POSTGRESQL")
    print("="*80 + "\n")
    
    # Connect to database
    db = DatabaseManager(
        host='localhost',
        port=5432,
        database='privacy_risk_db',
        user='postgres',
        password='postgres'  # Change this!
    )
    
    if not db.connect():
        print("\n❌ Cannot connect to PostgreSQL!")
        print("\n📝 Setup Instructions:")
        print("="*80)
        print("1. Download PostgreSQL:")
        print("   https://www.postgresql.org/download/windows/")
        print("")
        print("2. Install with default settings (remember your password!)")
        print("")
        print("3. Open pgAdmin or psql and run:")
        print("   CREATE DATABASE privacy_risk_db;")
        print("")
        print("4. Run this script again")
        print("="*80)
        return
    
    print("✅ Connected to PostgreSQL database\n")
    
    # Create tables
    schema_file = Path('database/schema.sql')
    if schema_file.exists():
        print("📋 Creating database tables...")
        if db.create_tables(schema_file):
            print("✅ Tables created successfully\n")
        else:
            print("⚠️  Tables might already exist\n")
    
    # Load JSON data
    data_dir = Path('data/raw')
    if not data_dir.exists():
        print(f"❌ Data directory not found: {data_dir}")
        db.disconnect()
        return
    
    breaches = load_json_breaches(data_dir)
    
    if not breaches:
        print("❌ No breach data found to migrate")
        db.disconnect()
        return
    
    # Migrate
    migrate_to_database(db, breaches)
    
    db.disconnect()
    print("\n✅ Migration complete!")


if __name__ == '__main__':
    main()
