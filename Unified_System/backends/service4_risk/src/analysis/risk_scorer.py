"""
Risk Scoring Engine
Calculates privacy risk scores based on breach characteristics
"""
from typing import Dict, List, Any
from datetime import datetime, timedelta
from enum import Enum
import math
import logging

logger = logging.getLogger(__name__)


class RiskLevel(Enum):
    """Overall risk assessment"""
    CRITICAL = "CRITICAL"  # 80-100
    HIGH = "HIGH"          # 60-79
    MEDIUM = "MEDIUM"      # 40-59
    LOW = "LOW"            # 20-39
    MINIMAL = "MINIMAL"    # 0-19


class RiskScorer:
    """Calculate privacy risk scores for breach data"""
    
    def __init__(self):
        """Initialize scoring parameters"""
        
        # Sensitivity level weights (0-40 points)
        self.sensitivity_weights = {
            'CRITICAL': 40,
            'HIGH': 30,
            'MEDIUM': 20,
            'LOW': 10,
            'UNKNOWN': 5,
        }
        
        # Data type risk multipliers
        self.datatype_multipliers = {
            'identity': 2.0,      # SSN, passport
            'financial': 1.8,     # Credit cards
            'credentials': 1.5,   # Passwords
            'personal': 1.2,      # Names, DOB
            'contact': 1.0,       # Email, phone
            'technical': 0.8,     # IPs
            'metadata': 0.5,      # Logs
        }
        
        # Breach size impact (0-20 points)
        self.size_thresholds = [
            (1000000, 20),    # >1M records
            (100000, 18),     # >100K records
            (10000, 15),      # >10K records
            (1000, 12),       # >1K records
            (100, 8),         # >100 records
            (0, 5),           # Any records
        ]
        
        # Recency impact (0-20 points)
        self.recency_thresholds = [
            (30, 20),         # <30 days
            (90, 18),         # <3 months
            (180, 15),        # <6 months
            (365, 12),        # <1 year
            (730, 8),         # <2 years
            (float('inf'), 5), # Older
        ]
        
        # Source credibility (0-10 points)
        self.source_weights = {
            'haveibeenpwned': 10,
            'github': 9,
            'pastebin': 8,
            'darkweb': 7,
            'unknown': 5,
        }
        
        # PII volume impact (0-10 points)
        self.pii_volume_thresholds = [
            (100, 10),
            (50, 8),
            (20, 6),
            (10, 4),
            (0, 2),
        ]
    
    def calculate_sensitivity_score(self, sensitivity_level: str) -> float:
        """
        Calculate score based on data sensitivity
        
        Args:
            sensitivity_level: CRITICAL, HIGH, MEDIUM, LOW, UNKNOWN
            
        Returns:
            Score (0-40)
        """
        return self.sensitivity_weights.get(sensitivity_level, 5)
    
    def calculate_recency_score(self, breach_date: str = None) -> float:
        """
        Calculate score based on breach recency
        
        Args:
            breach_date: ISO format date string
            
        Returns:
            Score (0-20)
        """
        if not breach_date:
            return 10  # Unknown date = moderate score
        
        try:
            # Parse date
            if isinstance(breach_date, str):
                breach_dt = datetime.fromisoformat(breach_date.replace('Z', '+00:00'))
            else:
                breach_dt = breach_date
            
            # Calculate days since breach
            days_ago = (datetime.now(breach_dt.tzinfo or None) - breach_dt).days
            
            # Find matching threshold
            for threshold, score in self.recency_thresholds:
                if days_ago < threshold:
                    return score
            
            return 5  # Very old
            
        except Exception as e:
            logger.warning(f"Failed to parse date '{breach_date}': {e}")
            return 10
    
    def calculate_size_score(self, record_count: int = 0) -> float:
        """
        Calculate score based on breach size
        
        Args:
            record_count: Number of records in breach
            
        Returns:
            Score (0-20)
        """
        for threshold, score in self.size_thresholds:
            if record_count >= threshold:
                return score
        return 5
    
    def calculate_source_score(self, source: str = '') -> float:
        """
        Calculate score based on data source credibility
        
        Args:
            source: Source identifier
            
        Returns:
            Score (0-10)
        """
        source_lower = source.lower()
        for key, score in self.source_weights.items():
            if key in source_lower:
                return score
        return 5
    
    def calculate_pii_volume_score(self, pii_count: int = 0) -> float:
        """
        Calculate score based on PII volume
        
        Args:
            pii_count: Number of PII items found
            
        Returns:
            Score (0-10)
        """
        for threshold, score in self.pii_volume_thresholds:
            if pii_count >= threshold:
                return score
        return 2
    
    def calculate_datatype_multiplier(self, data_types: List[str]) -> float:
        """
        Calculate multiplier based on data types present
        
        Args:
            data_types: List of data type names
            
        Returns:
            Multiplier (0.5-2.0)
        """
        if not data_types:
            return 1.0
        
        # Use highest multiplier
        max_multiplier = 1.0
        for dt in data_types:
            multiplier = self.datatype_multipliers.get(dt, 1.0)
            max_multiplier = max(max_multiplier, multiplier)
        
        return max_multiplier
    
    def calculate_risk_score(self, breach_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate comprehensive risk score
        
        Args:
            breach_data: Breach data with classification info
            
        Returns:
            Risk assessment with score breakdown
        """
        # Extract relevant fields
        sensitivity = breach_data.get('sensitivity_level', 'UNKNOWN')
        data_types = breach_data.get('data_types', [])
        pii_count = breach_data.get('pii_count', 0)
        breach_date = breach_data.get('BreachDate') or breach_data.get('breach_date') or breach_data.get('created_at')
        
        # Determine record count
        record_count = breach_data.get('PwnCount', 0) or breach_data.get('affected_accounts', 0)
        
        # Determine source
        source = breach_data.get('source', '') or breach_data.get('Source', '')
        
        # Calculate component scores
        sensitivity_score = self.calculate_sensitivity_score(sensitivity)
        recency_score = self.calculate_recency_score(breach_date)
        size_score = self.calculate_size_score(record_count)
        source_score = self.calculate_source_score(source)
        pii_volume_score = self.calculate_pii_volume_score(pii_count)
        
        # Calculate base score (0-100)
        base_score = (
            sensitivity_score +   # 0-40
            recency_score +       # 0-20
            size_score +          # 0-20
            source_score +        # 0-10
            pii_volume_score      # 0-10
        )
        
        # Apply data type multiplier
        datatype_multiplier = self.calculate_datatype_multiplier(data_types)
        final_score = min(base_score * datatype_multiplier, 100.0)
        
        # Determine risk level
        if final_score >= 80:
            risk_level = RiskLevel.CRITICAL
        elif final_score >= 60:
            risk_level = RiskLevel.HIGH
        elif final_score >= 40:
            risk_level = RiskLevel.MEDIUM
        elif final_score >= 20:
            risk_level = RiskLevel.LOW
        else:
            risk_level = RiskLevel.MINIMAL
        
        return {
            'risk_score': round(final_score, 2),
            'risk_level': risk_level.value,
            'score_breakdown': {
                'sensitivity': sensitivity_score,
                'recency': recency_score,
                'size': size_score,
                'source': source_score,
                'pii_volume': pii_volume_score,
                'base_score': base_score,
                'datatype_multiplier': datatype_multiplier,
            },
            'requires_immediate_action': risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH],
            'recommended_actions': self._generate_recommendations(risk_level, data_types, sensitivity),
        }
    
    def _generate_recommendations(
        self,
        risk_level: RiskLevel,
        data_types: List[str],
        sensitivity: str
    ) -> List[str]:
        """Generate actionable recommendations"""
        recommendations = []
        
        if risk_level in [RiskLevel.CRITICAL, RiskLevel.HIGH]:
            recommendations.append("🚨 IMMEDIATE ACTION REQUIRED")
            
            if 'identity' in data_types:
                recommendations.append("• Freeze credit with all 3 bureaus")
                recommendations.append("• File identity theft report with FTC")
            
            if 'financial' in data_types:
                recommendations.append("• Contact bank/credit card companies")
                recommendations.append("• Request new cards with new numbers")
            
            if 'credentials' in data_types:
                recommendations.append("• Change all passwords immediately")
                recommendations.append("• Enable 2FA on all accounts")
            
            recommendations.append("• Monitor credit reports weekly")
            recommendations.append("• Consider identity theft protection service")
        
        elif risk_level == RiskLevel.MEDIUM:
            recommendations.append("⚠️  Action Recommended")
            recommendations.append("• Change passwords for affected accounts")
            recommendations.append("• Enable 2FA where available")
            recommendations.append("• Monitor accounts for suspicious activity")
        
        else:
            recommendations.append("ℹ️  Low Priority")
            recommendations.append("• Review account security settings")
            recommendations.append("• Update passwords periodically")
        
        return recommendations
    
    def batch_score(self, breach_items: List[Dict[str, Any]]) -> Dict[str, Any]:
        """
        Score multiple breach items and generate statistics
        
        Args:
            breach_items: List of breach data dictionaries
            
        Returns:
            Risk statistics and scored items
        """
        scored_items = []
        risk_counts = {level.value: 0 for level in RiskLevel}
        total_score = 0.0
        
        for item in breach_items:
            try:
                risk_assessment = self.calculate_risk_score(item)
                scored_item = {**item, **risk_assessment}
                scored_items.append(scored_item)
                
                risk_counts[risk_assessment['risk_level']] += 1
                total_score += risk_assessment['risk_score']
                
            except Exception as e:
                logger.error(f"Risk scoring failed: {e}")
                continue
        
        total = len(scored_items)
        avg_score = total_score / total if total > 0 else 0
        
        # Sort by risk score (highest first)
        scored_items.sort(key=lambda x: x['risk_score'], reverse=True)
        
        return {
            'total_items': total,
            'average_risk_score': round(avg_score, 2),
            'risk_distribution': risk_counts,
            'critical_count': risk_counts[RiskLevel.CRITICAL.value],
            'high_count': risk_counts[RiskLevel.HIGH.value],
            'immediate_action_needed': risk_counts[RiskLevel.CRITICAL.value] + risk_counts[RiskLevel.HIGH.value],
            'scored_items': scored_items,
            'top_risks': scored_items[:10],  # Top 10 highest risks
        }


def main():
    """Demo risk scoring"""
    scorer = RiskScorer()
    
    # Sample breach data
    sample_breaches = [
        {
            'Name': 'MegaCorp Breach 2025',
            'sensitivity_level': 'CRITICAL',
            'data_types': ['identity', 'financial', 'credentials'],
            'pii_count': 75,
            'PwnCount': 5000000,
            'BreachDate': '2025-11-01',
            'source': 'haveibeenpwned',
        },
        {
            'Name': 'Old Forum Dump',
            'sensitivity_level': 'MEDIUM',
            'data_types': ['contact', 'credentials'],
            'pii_count': 15,
            'PwnCount': 50000,
            'BreachDate': '2018-03-15',
            'source': 'pastebin',
        },
        {
            'Name': 'Server Logs',
            'sensitivity_level': 'LOW',
            'data_types': ['technical'],
            'pii_count': 3,
            'PwnCount': 0,
            'BreachDate': '2025-10-20',
            'source': 'github',
        },
    ]
    
    print("\n⚡ Risk Scoring Demo\n")
    
    for breach in sample_breaches:
        print(f"🎯 Analyzing: {breach['Name']}")
        assessment = scorer.calculate_risk_score(breach)
        print(f"   Risk Score: {assessment['risk_score']}/100")
        print(f"   Risk Level: {assessment['risk_level']}")
        print(f"   Immediate Action: {'✅ YES' if assessment['requires_immediate_action'] else '❌ NO'}")
        print(f"   Recommendations:")
        for rec in assessment['recommended_actions'][:3]:
            print(f"     {rec}")
        print()
    
    # Batch statistics
    print("📊 Batch Statistics:")
    stats = scorer.batch_score(sample_breaches)
    print(f"   Average Risk Score: {stats['average_risk_score']}/100")
    print(f"   Risk Distribution: {stats['risk_distribution']}")
    print(f"   Immediate Action Needed: {stats['immediate_action_needed']} items")


if __name__ == '__main__':
    main()
