"""
Personal Data Search Module
Search JSON database for user's personal information in breaches
"""
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
import hashlib
import logging

sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from src.database.json_db import JSONDatabase

logger = logging.getLogger(__name__)


class PersonalDataSearcher:
    """Search for personal data in breach database"""
    
    def __init__(self, db: JSONDatabase):
        """Initialize with JSON database"""
        self.db = db
    
    def search_person(
        self,
        email: str = None,
        username: str = None,
        phone: str = None,
        name: str = None
    ) -> Dict[str, Any]:
        """
        Search for a person across all identifiers
        
        Args:
            email: Email address
            username: Username/handle
            phone: Phone number
            name: Full name
            
        Returns:
            Comprehensive breach report
        """
        results = {
            'search_identifiers': {
                'email': email,
                'username': username,
                'phone': phone,
                'name': name
            },
            'breaches_found': [],
            'total_breaches': 0,
            'risk_summary': {},
            'exposed_data_types': set(),
            'timeline': []
        }
        
        # Search by email
        if email:
            email_breaches = self.db.search_by_email(email)
            results['breaches_found'].extend(email_breaches)
        
        # Search by username (if method exists in db_manager)
        if username:
            # username_breaches = self.db.search_by_username(username)
            # results['breaches_found'].extend(username_breaches)
            pass
        
        # Search by phone
        if phone:
            # phone_breaches = self.db.search_by_phone(phone)
            # results['breaches_found'].extend(phone_breaches)
            pass
        
        # Deduplicate breaches
        unique_breaches = {}
        for breach in results['breaches_found']:
            breach_name = breach.get('Name', breach.get('name', 'Unknown'))
            if breach_name not in unique_breaches:
                unique_breaches[breach_name] = breach
        
        results['breaches_found'] = list(unique_breaches.values())
        results['total_breaches'] = len(results['breaches_found'])
        
        # Calculate risk summary
        results['risk_summary'] = self._calculate_risk_summary(results['breaches_found'])
        
        # Extract exposed data types
        for breach in results['breaches_found']:
            classes = breach.get('data_classes') or breach.get('DataClasses')
            if classes and isinstance(classes, list):
                results['exposed_data_types'].update(classes)
        
        results['exposed_data_types'] = sorted(list(results['exposed_data_types']))
        
        # Build timeline
        results['timeline'] = self._build_timeline(results['breaches_found'])
        
        # Log search
        query_hash = hashlib.sha256(f"{email}{username}{phone}".encode()).hexdigest()
        self.db.log_search({
            'query_type': 'personal_search',
            'query_hash': query_hash,
            'results_found': len(results['breaches_found']),
            'breaches_matched': results['total_breaches'],
            'email': email if email else None,
            'username': username if username else None
        })
        
        return results
    
    def _calculate_risk_summary(self, breaches: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Calculate overall risk metrics"""
        if not breaches:
            return {
                'overall_risk_score': 0,
                'overall_risk_level': 'NONE',
                'critical_count': 0,
                'high_count': 0,
                'medium_count': 0,
                'low_count': 0
            }
        
        risk_counts = {'CRITICAL': 0, 'HIGH': 0, 'MEDIUM': 0, 'LOW': 0, 'MINIMAL': 0}
        total_risk_score = 0
        
        for breach in breaches:
            risk_level = breach.get('risk_level', 'UNKNOWN')
            if risk_level in risk_counts:
                risk_counts[risk_level] += 1
            total_risk_score += breach.get('risk_score', 0)
        
        avg_risk_score = total_risk_score / len(breaches)
        
        # Determine overall risk level
        if risk_counts['CRITICAL'] > 0 or avg_risk_score >= 80:
            overall_risk_level = 'CRITICAL'
        elif risk_counts['HIGH'] > 2 or avg_risk_score >= 60:
            overall_risk_level = 'HIGH'
        elif avg_risk_score >= 40:
            overall_risk_level = 'MEDIUM'
        else:
            overall_risk_level = 'LOW'
        
        return {
            'overall_risk_score': round(avg_risk_score, 2),
            'overall_risk_level': overall_risk_level,
            'critical_count': risk_counts['CRITICAL'],
            'high_count': risk_counts['HIGH'],
            'medium_count': risk_counts['MEDIUM'],
            'low_count': risk_counts['LOW'],
            'total_exposed_accounts': sum(b.get('pwn_count', 0) for b in breaches)
        }
    
    def _build_timeline(self, breaches: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        """Build chronological breach timeline"""
        timeline = []
        
        for breach in breaches:
            # Handle different breach data structures
            breach_date = breach.get('breach_date') or breach.get('BreachDate') or breach.get('Date') or 'Unknown'
            breach_name = breach.get('name') or breach.get('Name') or 'Unknown'
            risk_score = breach.get('risk_score', 0)
            pwn_count = breach.get('pwn_count') or breach.get('PwnCount', 0)
            data_classes = breach.get('data_classes') or breach.get('DataClasses', [])
            description = breach.get('description') or breach.get('Description', '')
            
            timeline.append({
                'date': breach_date,
                'name': breach_name,
                'breach_date': breach_date,
                'risk_score': risk_score,
                'affected_accounts': pwn_count,
                'data_classes': data_classes if isinstance(data_classes, list) else [],
                'description': description
            })
        
        # Sort by date (most recent first)
        try:
            timeline.sort(key=lambda x: x['date'] if x['date'] != 'Unknown' else '0', reverse=True)
        except:
            pass
        
        return timeline
    
    def generate_recommendations(self, search_results: Dict[str, Any]) -> List[str]:
        """Generate actionable recommendations based on findings"""
        recommendations = []
        risk_level = search_results['risk_summary']['overall_risk_level']
        exposed_types = search_results['exposed_data_types']
        
        if risk_level in ['CRITICAL', 'HIGH']:
            recommendations.append("🚨 IMMEDIATE ACTION REQUIRED")
            
            if 'Passwords' in exposed_types:
                recommendations.append("• Change ALL passwords immediately")
                recommendations.append("• Enable 2FA on all accounts")
            
            if any(x in exposed_types for x in ['SSN', 'Social security numbers']):
                recommendations.append("• Freeze credit with Equifax, Experian, TransUnion")
                recommendations.append("• File identity theft report with FTC")
            
            if any(x in exposed_types for x in ['Credit cards', 'Bank account numbers']):
                recommendations.append("• Contact bank/credit card companies")
                recommendations.append("• Request new cards")
                recommendations.append("• Monitor accounts daily")
            
            recommendations.append("• Sign up for identity theft protection")
            recommendations.append("• Monitor credit reports weekly")
        
        elif risk_level == 'MEDIUM':
            recommendations.append("⚠️  Action Recommended")
            recommendations.append("• Change passwords for affected services")
            recommendations.append("• Enable 2FA where possible")
            recommendations.append("• Monitor accounts for suspicious activity")
            recommendations.append("• Review credit report quarterly")
        
        else:
            recommendations.append("ℹ️  Low Risk - Preventive Measures")
            recommendations.append("• Use unique passwords for each service")
            recommendations.append("• Enable 2FA on important accounts")
            recommendations.append("• Use a password manager")
            recommendations.append("• Review account security settings")
        
        return recommendations


def main():
    """Demo personal search"""
    print("\n" + "="*80)
    print("🔍 PERSONAL DATA BREACH SEARCH")
    print("="*80 + "\n")
    
    # Load JSON database
    db = JSONDatabase()
    print("📂 Loading breach database...")
    count = db.load_all_breaches()
    db.build_search_index()
    print(f"✅ Loaded {count} breaches\n")
    
    # Create searcher
    searcher = PersonalDataSearcher(db)
    
    # Example search
    print("Enter your details to search for breaches:\n")
    email = input("Email (press Enter to skip): ").strip()
    username = input("Username (press Enter to skip): ").strip()
    
    if not email and not username:
        print("\n⚠️  You must provide at least one identifier")
        return
    
    print("\n🔍 Searching for breaches...\n")
    
    results = searcher.search_person(
        email=email if email else None,
        username=username if username else None
    )
    
    # Display results
    print("="*80)
    print(f"📊 SEARCH RESULTS")
    print("="*80)
    print(f"\nTotal Breaches Found: {results['total_breaches']}")
    
    risk = results['risk_summary']
    print(f"\n⚠️  Overall Risk: {risk['overall_risk_level']} ({risk['overall_risk_score']}/100)")
    print(f"   • Critical: {risk['critical_count']}")
    print(f"   • High: {risk['high_count']}")
    print(f"   • Medium: {risk['medium_count']}")
    print(f"   • Low: {risk['low_count']}")
    
    if results['exposed_data_types']:
        print(f"\n🔓 Exposed Data Types:")
        for data_type in results['exposed_data_types'][:10]:
            print(f"   • {data_type}")
    
    if results['breaches_found']:
        print(f"\n📋 Breaches (Top 5):")
        for i, breach in enumerate(results['breaches_found'][:5], 1):
            print(f"\n   {i}. {breach['name']}")
            print(f"      Date: {breach.get('breach_date', 'Unknown')}")
            print(f"      Risk: {breach.get('risk_score', 0)}/100 ({breach.get('risk_level', 'UNKNOWN')})")
            print(f"      Affected: {breach.get('pwn_count', 0):,} accounts")
    
    # Recommendations
    recommendations = searcher.generate_recommendations(results)
    print(f"\n💡 RECOMMENDATIONS:")
    for rec in recommendations:
        print(f"   {rec}")
    
    print("\n" + "="*80)


if __name__ == '__main__':
    main()
