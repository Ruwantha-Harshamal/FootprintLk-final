"""
Analysis Pipeline - Orchestrates PII extraction, classification, and risk scoring
"""
import json
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
from datetime import datetime
import logging

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.analysis.pii_extractor import PIIExtractor
from src.analysis.data_classifier import DataClassifier
from src.analysis.risk_scorer import RiskScorer

logger = logging.getLogger(__name__)


class AnalysisPipeline:
    """End-to-end analysis pipeline for breach data"""
    
    def __init__(self):
        """Initialize analysis components"""
        logger.info("🚀 Initializing Analysis Pipeline...")
        
        self.pii_extractor = PIIExtractor()
        self.classifier = DataClassifier()
        self.risk_scorer = RiskScorer()
        
        logger.info("✅ Pipeline ready!")
    
    def analyze_single_item(self, data_item: Dict[str, Any]) -> Dict[str, Any]:
        """
        Analyze a single breach data item
        
        Args:
            data_item: Raw breach data
            
        Returns:
            Enriched data with PII, classification, and risk score
        """
        try:
            # Step 1: Extract PII
            enriched = self.pii_extractor.extract_from_breach_data(data_item)
            
            # Step 2: Classify data
            classification = self.classifier.classify_breach(enriched)
            enriched.update(classification)
            
            # Step 3: Calculate risk score
            risk_assessment = self.risk_scorer.calculate_risk_score(enriched)
            enriched.update(risk_assessment)
            
            # Add analysis metadata
            enriched['analyzed_at'] = datetime.now().isoformat()
            enriched['analysis_version'] = '1.0'
            
            return enriched
            
        except Exception as e:
            logger.error(f"Analysis failed for item: {e}")
            return {
                **data_item,
                'analysis_error': str(e),
                'risk_level': 'UNKNOWN'
            }
    
    def analyze_batch(
        self,
        data_items: List[Dict[str, Any]],
        progress_callback: Optional[callable] = None
    ) -> Dict[str, Any]:
        """
        Analyze multiple breach items
        
        Args:
            data_items: List of breach data items
            progress_callback: Optional callback for progress updates
            
        Returns:
            Analysis results with statistics
        """
        logger.info(f"📊 Analyzing {len(data_items)} items...")
        
        analyzed_items = []
        errors = 0
        
        for i, item in enumerate(data_items):
            try:
                analyzed = self.analyze_single_item(item)
                analyzed_items.append(analyzed)
                
                if progress_callback and (i + 1) % 100 == 0:
                    progress_callback(i + 1, len(data_items))
                    
            except Exception as e:
                logger.error(f"Failed to analyze item {i}: {e}")
                errors += 1
                continue
        
        # Generate batch statistics
        stats = self._generate_statistics(analyzed_items)
        
        logger.info(f"✅ Analysis complete! {len(analyzed_items)} items processed, {errors} errors")
        
        return {
            'analyzed_items': analyzed_items,
            'statistics': stats,
            'total_processed': len(analyzed_items),
            'errors': errors,
            'success_rate': (len(analyzed_items) / len(data_items) * 100) if data_items else 0,
        }
    
    def _generate_statistics(self, analyzed_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Generate comprehensive statistics"""
        
        if not analyzed_items:
            return {}
        
        # Risk distribution
        risk_counts = {}
        for item in analyzed_items:
            risk_level = item.get('risk_level', 'UNKNOWN')
            risk_counts[risk_level] = risk_counts.get(risk_level, 0) + 1
        
        # Sensitivity distribution
        sensitivity_counts = {}
        for item in analyzed_items:
            sensitivity = item.get('sensitivity_level', 'UNKNOWN')
            sensitivity_counts[sensitivity] = sensitivity_counts.get(sensitivity, 0) + 1
        
        # PII types found
        pii_types_all = set()
        for item in analyzed_items:
            pii_types_all.update(item.get('pii_types_found', []))
        
        # Data types found
        data_types_all = set()
        for item in analyzed_items:
            data_types_all.update(item.get('data_types', []))
        
        # Calculate averages
        total_pii = sum(item.get('pii_count', 0) for item in analyzed_items)
        total_risk_score = sum(item.get('risk_score', 0) for item in analyzed_items)
        
        # Top risks
        top_risks = sorted(
            analyzed_items,
            key=lambda x: x.get('risk_score', 0),
            reverse=True
        )[:10]
        
        # Immediate action needed
        action_needed = [
            item for item in analyzed_items
            if item.get('requires_immediate_action', False)
        ]
        
        return {
            'total_items': len(analyzed_items),
            'risk_distribution': risk_counts,
            'sensitivity_distribution': sensitivity_counts,
            'average_risk_score': round(total_risk_score / len(analyzed_items), 2),
            'average_pii_per_item': round(total_pii / len(analyzed_items), 2),
            'unique_pii_types': sorted(list(pii_types_all)),
            'unique_data_types': sorted(list(data_types_all)),
            'immediate_action_needed': len(action_needed),
            'action_needed_percentage': round(len(action_needed) / len(analyzed_items) * 100, 2),
            'top_10_risks': [
                {
                    'name': item.get('Name') or item.get('name') or item.get('source', 'Unknown'),
                    'risk_score': item.get('risk_score', 0),
                    'risk_level': item.get('risk_level', 'UNKNOWN'),
                    'pii_count': item.get('pii_count', 0),
                }
                for item in top_risks
            ],
        }
    
    def analyze_file(
        self,
        input_file: Path,
        output_file: Optional[Path] = None
    ) -> Dict[str, Any]:
        """
        Analyze breach data from JSON file
        
        Args:
            input_file: Path to input JSON file
            output_file: Optional path to save results
            
        Returns:
            Analysis results
        """
        logger.info(f"📂 Loading data from: {input_file}")
        
        # Load data
        with open(input_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # Handle different data formats
        if isinstance(data, dict):
            if 'breaches' in data:
                data_items = data['breaches']
            elif 'items' in data:
                data_items = data['items']
            else:
                data_items = [data]
        else:
            data_items = data
        
        # Analyze
        results = self.analyze_batch(data_items)
        
        # Save results
        if output_file:
            logger.info(f"💾 Saving results to: {output_file}")
            output_file.parent.mkdir(parents=True, exist_ok=True)
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(results, f, indent=2, ensure_ascii=False)
        
        return results
    
    def generate_report(self, analysis_results: Dict[str, Any]) -> str:
        """
        Generate human-readable report
        
        Args:
            analysis_results: Results from analyze_batch or analyze_file
            
        Returns:
            Formatted report string
        """
        stats = analysis_results.get('statistics', {})
        
        report = []
        report.append("\n" + "="*80)
        report.append("📊 PRIVACY RISK ANALYSIS REPORT")
        report.append("="*80 + "\n")
        
        # Summary
        report.append("📈 SUMMARY")
        report.append(f"   Total Items Analyzed: {stats.get('total_items', 0)}")
        report.append(f"   Average Risk Score: {stats.get('average_risk_score', 0)}/100")
        report.append(f"   Items Requiring Action: {stats.get('immediate_action_needed', 0)} ({stats.get('action_needed_percentage', 0)}%)")
        report.append("")
        
        # Risk Distribution
        report.append("⚠️  RISK DISTRIBUTION")
        risk_dist = stats.get('risk_distribution', {})
        for level in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'MINIMAL']:
            count = risk_dist.get(level, 0)
            if count > 0:
                icon = "🔴" if level == "CRITICAL" else "🟠" if level == "HIGH" else "🟡" if level == "MEDIUM" else "🟢"
                report.append(f"   {icon} {level}: {count} items")
        report.append("")
        
        # Sensitivity Distribution
        report.append("🔒 SENSITIVITY DISTRIBUTION")
        sens_dist = stats.get('sensitivity_distribution', {})
        for level in ['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']:
            count = sens_dist.get(level, 0)
            if count > 0:
                report.append(f"   • {level}: {count} items")
        report.append("")
        
        # PII Types Found
        report.append("🔍 PII TYPES DETECTED")
        pii_types = stats.get('unique_pii_types', [])
        if pii_types:
            for pii_type in pii_types[:15]:  # Top 15
                report.append(f"   • {pii_type}")
            if len(pii_types) > 15:
                report.append(f"   ... and {len(pii_types) - 15} more")
        report.append("")
        
        # Top Risks
        report.append("🎯 TOP 10 HIGHEST RISKS")
        top_risks = stats.get('top_10_risks', [])
        for i, risk in enumerate(top_risks, 1):
            report.append(f"   {i}. {risk['name']}")
            report.append(f"      Risk Score: {risk['risk_score']}/100 ({risk['risk_level']})")
            report.append(f"      PII Items: {risk['pii_count']}")
        
        report.append("\n" + "="*80)
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("="*80 + "\n")
        
        return "\n".join(report)


def main():
    """Demo analysis pipeline"""
    pipeline = AnalysisPipeline()
    
    # Check for collected data
    data_dir = Path('data/raw')
    json_files = list(data_dir.glob('*.json'))
    
    if json_files:
        print(f"\n📁 Found {len(json_files)} data files:")
        for f in json_files:
            print(f"   • {f.name}")
        
        # Analyze first file
        input_file = json_files[0]
        output_file = Path('data/analysis') / f'analyzed_{input_file.name}'
        
        print(f"\n🔍 Analyzing: {input_file.name}\n")
        results = pipeline.analyze_file(input_file, output_file)
        
        # Generate report
        report = pipeline.generate_report(results)
        print(report)
        
        # Save report
        report_file = Path('data/analysis') / 'analysis_report.txt'
        report_file.parent.mkdir(parents=True, exist_ok=True)
        with open(report_file, 'w', encoding='utf-8') as f:
            f.write(report)
        print(f"📄 Report saved to: {report_file}")
        
    else:
        print("\n❌ No data files found in data/raw/")
        print("   Run the data collection first!")


if __name__ == '__main__':
    main()
