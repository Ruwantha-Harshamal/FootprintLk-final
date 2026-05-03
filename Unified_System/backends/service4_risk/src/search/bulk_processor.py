"""
Bulk Excel Processor
Process multiple people's data from Excel file
"""
import sys
import json
from pathlib import Path
from typing import List, Dict, Any
import pandas as pd
from datetime import datetime
import logging

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.database.json_db import JSONDatabase
from src.search.personal_search import PersonalDataSearcher

logger = logging.getLogger(__name__)


class BulkProcessor:
    """Process bulk personal data searches from Excel"""
    
    def __init__(self, db: JSONDatabase):
        """Initialize with JSON database"""
        self.db = db
        self.searcher = PersonalDataSearcher(db)
    
    def load_excel(self, file_path: Path) -> pd.DataFrame:
        """
        Load Excel file with personal data
        
        Expected columns:
        - name (optional)
        - email (required or username required)
        - username (optional)
        - phone (optional)
        
        Args:
            file_path: Path to Excel file
            
        Returns:
            pandas DataFrame
        """
        try:
            df = pd.read_excel(file_path)
            logger.info(f"✅ Loaded {len(df)} records from {file_path.name}")
            return df
        except Exception as e:
            logger.error(f"Failed to load Excel: {e}")
            return None
    
    def validate_data(self, df: pd.DataFrame) -> bool:
        """Validate Excel data has required columns"""
        required_cols = ['email', 'username']  # At least one required
        
        has_email = 'email' in df.columns
        has_username = 'username' in df.columns
        
        if not has_email and not has_username:
            logger.error("Excel must have 'email' or 'username' column")
            return False
        
        logger.info("✅ Data validation passed")
        return True
    
    def process_bulk_search(
        self,
        file_path: Path,
        output_path: Path = None
    ) -> Dict[str, Any]:
        """
        Process bulk search from Excel file
        
        Args:
            file_path: Input Excel file
            output_path: Optional output path for results
            
        Returns:
            Bulk search results
        """
        print(f"\n📂 Loading Excel file: {file_path.name}")
        
        # Load data
        df = self.load_excel(file_path)
        if df is None:
            return None
        
        # Validate
        if not self.validate_data(df):
            return None
        
        # Log upload
        upload_id = self._log_upload(file_path.name, len(df))
        
        # Process each person
        results = []
        processed = 0
        failed = 0
        
        print(f"\n🔍 Searching {len(df)} people for breaches...\n")
        
        for idx, row in df.iterrows():
            try:
                # Extract identifiers
                email = row.get('email', None)
                username = row.get('username', None)
                phone = row.get('phone', None)
                name = row.get('name', None)
                
                # Skip if no identifiers
                if pd.isna(email) and pd.isna(username):
                    logger.warning(f"Row {idx+1}: No identifiers, skipping")
                    failed += 1
                    continue
                
                # Search
                search_result = self.searcher.search_person(
                    email=str(email) if not pd.isna(email) else None,
                    username=str(username) if not pd.isna(username) else None,
                    phone=str(phone) if not pd.isna(phone) else None,
                    name=str(name) if not pd.isna(name) else None
                )
                
                # Add to results
                result_summary = {
                    'row_number': idx + 1,
                    'name': name if not pd.isna(name) else 'N/A',
                    'email': email if not pd.isna(email) else 'N/A',
                    'username': username if not pd.isna(username) else 'N/A',
                    'breaches_found': search_result['total_breaches'],
                    'risk_score': search_result['risk_summary']['overall_risk_score'],
                    'risk_level': search_result['risk_summary']['overall_risk_level'],
                    'exposed_data_types': ', '.join(search_result['exposed_data_types'][:5]),
                    'full_results': search_result
                }
                
                results.append(result_summary)
                processed += 1
                
                # Progress
                if processed % 10 == 0:
                    print(f"   Processed: {processed}/{len(df)}")
                
            except Exception as e:
                logger.error(f"Row {idx+1} failed: {e}")
                failed += 1
                continue
        
        print(f"\n✅ Processing complete!")
        print(f"   Processed: {processed}")
        print(f"   Failed: {failed}")
        
        # Create results DataFrame
        results_df = pd.DataFrame(results)
        
        # Save to Excel
        if output_path is None:
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = Path(f'data/analysis/bulk_results_{timestamp}.xlsx')
        
        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Create Excel with multiple sheets
        with pd.ExcelWriter(output_path, engine='openpyxl') as writer:
            # Summary sheet
            results_df[['row_number', 'name', 'email', 'breaches_found', 
                       'risk_score', 'risk_level', 'exposed_data_types']].to_excel(
                writer, sheet_name='Summary', index=False
            )
            
            # Statistics sheet
            stats_df = self._generate_statistics(results)
            pd.DataFrame([stats_df]).to_excel(writer, sheet_name='Statistics', index=False)
        
        print(f"\n💾 Results saved to: {output_path}")
        
        # Update upload log
        self._update_upload_log(upload_id, processed, failed, str(output_path))
        
        # Calculate affected count
        affected_count = sum(1 for r in results if r['breaches_found'] > 0)
        safe_count = processed - affected_count
        avg_risk_score = round(sum(r['risk_score'] for r in results) / processed, 2) if processed > 0 else 0
        
        return {
            'upload_id': upload_id,
            'total_records': len(df),
            'total_processed': processed,
            'affected_count': affected_count,
            'safe_count': safe_count,
            'avg_risk_score': avg_risk_score,
            'failed': failed,
            'results': results,
            'output_file': str(output_path)
        }
    
    def _log_upload(self, filename: str, total_records: int) -> int:
        """Log bulk upload - simplified for JSON"""
        # Just return a timestamp ID
        from datetime import datetime
        return int(datetime.now().timestamp())
    
    def _update_upload_log(
        self,
        upload_id: int,
        processed: int,
        failed: int,
        output_path: str
    ):
        """Update upload log"""
        # Log to JSON file
        log_entry = {
            'upload_id': upload_id,
            'processed': processed,
            'failed': failed,
            'output_path': output_path,
            'completed_at': datetime.now().isoformat()
        }
        
        log_file = Path('data/raw/bulk_uploads.json')
        
        try:
            if log_file.exists():
                with open(log_file, 'r') as f:
                    logs = json.load(f)
            else:
                logs = {'uploads': []}
            
            logs['uploads'].append(log_entry)
            
            with open(log_file, 'w') as f:
                json.dump(logs, f, indent=2)
        except Exception as e:
            logger.error(f"Failed to update upload log: {e}")
    
    def _generate_statistics(self, results: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate bulk search statistics"""
        if not results:
            return {}
        
        total = len(results)
        total_breaches = sum(r['breaches_found'] for r in results)
        avg_breaches = total_breaches / total if total > 0 else 0
        
        risk_counts = {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0, 'NONE': 0}
        for r in results:
            level = r['risk_level']
            if level in risk_counts:
                risk_counts[level] += 1
        
        people_at_risk = risk_counts['CRITICAL'] + risk_counts['HIGH']
        
        return {
            'total_people_searched': total,
            'total_breaches_found': total_breaches,
            'average_breaches_per_person': round(avg_breaches, 2),
            'people_at_critical_risk': risk_counts['CRITICAL'],
            'people_at_high_risk': risk_counts['HIGH'],
            'people_at_medium_risk': risk_counts['MEDIUM'],
            'people_at_low_risk': risk_counts['LOW'],
            'people_with_no_breaches': risk_counts['NONE'],
            'percentage_at_risk': round(people_at_risk / total * 100, 2) if total > 0 else 0
        }


def main():
    """Demo bulk processing"""
    print("\n" + "="*80)
    print("📊 BULK EXCEL BREACH SEARCH")
    print("="*80 + "\n")
    
    # Load JSON database
    db = JSONDatabase()
    db.load_all_breaches()
    db.build_search_index()
    
    # Create sample Excel file
    print("📝 Creating sample Excel template...")
    
    sample_data = {
        'name': ['John Doe', 'Jane Smith', 'Bob Johnson'],
        'email': ['john@example.com', 'jane@example.com', 'bob@example.com'],
        'username': ['johndoe', 'janesmith', 'bobjohnson'],
        'phone': ['555-0001', '555-0002', '555-0003']
    }
    
    sample_df = pd.DataFrame(sample_data)
    sample_file = Path('data/templates/sample_bulk_search.xlsx')
    sample_file.parent.mkdir(parents=True, exist_ok=True)
    sample_df.to_excel(sample_file, index=False)
    
    print(f"✅ Sample template created: {sample_file}")
    print("\nTemplate columns:")
    print("   • name (optional)")
    print("   • email (required)")
    print("   • username (optional)")
    print("   • phone (optional)")
    
    print("\n" + "="*80)
    print("To process your Excel file:")
    print("1. Fill in the template with your data")
    print("2. Run: python src/search/bulk_processor.py <your_file.xlsx>")
    print("="*80)
    
    # No need to disconnect JSON database


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) > 1:
        # Process provided file
        file_path = Path(sys.argv[1])
        if not file_path.exists():
            print(f"❌ File not found: {file_path}")
            sys.exit(1)
        
        db = JSONDatabase()
        db.load_all_breaches()
        db.build_search_index()
        
        processor = BulkProcessor(db)
        processor.process_bulk_search(file_path)
    else:
        # Show demo
        main()
