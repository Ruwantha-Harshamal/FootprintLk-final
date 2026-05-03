"""
Quick Personal Search - Command Line Tool
Usage: python quick_search.py --email your@email.com
"""
import sys
import argparse
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.database.json_db import JSONDatabase
from src.search.personal_search import PersonalDataSearcher


def main():
    parser = argparse.ArgumentParser(description='Search for your data in breaches')
    parser.add_argument('--email', help='Your email address')
    parser.add_argument('--username', help='Your username')
    parser.add_argument('--phone', help='Your phone number')
    
    args = parser.parse_args()
    
    if not args.email and not args.username and not args.phone:
        print("\n❌ Please provide at least one identifier:")
        print("   python quick_search.py --email your@email.com")
        print("   python quick_search.py --username yourusername")
        return
    
    print("\n" + "="*80)
    print("🔍 PERSONAL BREACH SEARCH")
    print("="*80)
    
    # Load database
    print("\n📂 Loading breach database...")
    db = JSONDatabase()
    count = db.load_all_breaches()
    db.build_search_index()
    print(f"✅ Loaded {count:,} breaches")
    
    # Create searcher
    searcher = PersonalDataSearcher(db)
    
    # Search
    print(f"\n🔍 Searching for:")
    if args.email:
        print(f"   Email: {args.email}")
    if args.username:
        print(f"   Username: {args.username}")
    if args.phone:
        print(f"   Phone: {args.phone}")
    
    results = searcher.search_person(
        email=args.email,
        username=args.username,
        phone=args.phone
    )
    
    # Display results
    print("\n" + "="*80)
    print(f"📊 RESULTS")
    print("="*80)
    print(f"\n✅ Found in {results['total_breaches']} breaches")
    
    risk = results['risk_summary']
    risk_icon = "🔴" if risk['overall_risk_level'] == "CRITICAL" else "🟠" if risk['overall_risk_level'] == "HIGH" else "🟡"
    print(f"\n{risk_icon} Risk Level: {risk['overall_risk_level']} ({risk['overall_risk_score']}/100)")
    print(f"   • Critical: {risk['critical_count']}")
    print(f"   • High: {risk['high_count']}")
    print(f"   • Medium: {risk['medium_count']}")
    print(f"   • Low: {risk['low_count']}")
    
    if results['exposed_data_types']:
        print(f"\n🔓 Data Exposed:")
        for data_type in results['exposed_data_types'][:15]:
            print(f"   • {data_type}")
    
    if results['breaches_found']:
        print(f"\n📋 Breaches Found (Top 10):")
        for i, breach in enumerate(results['breaches_found'][:10], 1):
            risk_badge = f"[{breach.get('risk_score', 0):.0f}/100]"
            print(f"\n   {i}. {breach.get('Name', 'Unknown')} {risk_badge}")
            print(f"      Date: {breach.get('BreachDate', 'Unknown')}")
            print(f"      Exposed: {', '.join((breach.get('DataClasses', []) or [])[:5])}")
    
    # Recommendations
    recommendations = searcher.generate_recommendations(results)
    print(f"\n💡 WHAT TO DO:")
    for rec in recommendations[:8]:
        print(f"   {rec}")
    
    print("\n" + "="*80)
    print(f"✅ Search complete! Check data/raw/search_log.json for history")
    print("="*80 + "\n")


if __name__ == '__main__':
    main()
