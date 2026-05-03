"""
Test Cases for Privacy Risk Analyzer Web Interface
Database has 2,988 breaches loaded
"""

print("=" * 80)
print("🧪 TEST CASES FOR PRIVACY RISK ANALYZER")
print("=" * 80)

test_cases = [
    {
        "title": "Test Case 1: Adobe Breach (2013)",
        "email": "test@adobe.com",
        "expected": "Should find Adobe breach with ~153M accounts",
        "risk_level": "HIGH/CRITICAL"
    },
    {
        "title": "Test Case 2: 000webhost Breach (2015)",
        "email": "user@000webhost.com",
        "expected": "Should find 000webhost breach with ~15M accounts",
        "risk_level": "HIGH (plain text passwords)"
    },
    {
        "title": "Test Case 3: 123RF Stock Photo Breach (2020)",
        "email": "photographer@123rf.com",
        "expected": "Should find 123RF breach with ~8.6M accounts",
        "risk_level": "MEDIUM/HIGH"
    },
    {
        "title": "Test Case 4: Multiple Domain Search",
        "email": "admin@linkedin.com",
        "expected": "Should find LinkedIn breaches if available",
        "risk_level": "Varies"
    },
    {
        "title": "Test Case 5: Unknown Email (Safe)",
        "email": "definitely-not-breached@example-fake-domain-12345.com",
        "expected": "No breaches found - SAFE",
        "risk_level": "NONE"
    },
    {
        "title": "Test Case 6: Common Domain",
        "email": "testuser@gmail.com",
        "expected": "May find multiple Gmail-related breaches",
        "risk_level": "Varies"
    },
    {
        "title": "Test Case 7: Username Search",
        "username": "admin123",
        "expected": "Search by username (if implemented)",
        "risk_level": "Varies"
    },
    {
        "title": "Test Case 8: Multiple Identifiers",
        "email": "user@adobe.com",
        "username": "adobe_user",
        "expected": "Combined search results",
        "risk_level": "HIGH"
    }
]

print("\n📋 Available Test Cases:\n")

for i, test in enumerate(test_cases, 1):
    print(f"\n{i}. {test['title']}")
    print("   " + "-" * 70)
    if test.get('email'):
        print(f"   📧 Email: {test['email']}")
    if test.get('username'):
        print(f"   👤 Username: {test['username']}")
    if test.get('phone'):
        print(f"   📱 Phone: {test['phone']}")
    print(f"   ✅ Expected: {test['expected']}")
    print(f"   ⚠️  Risk Level: {test['risk_level']}")

print("\n" + "=" * 80)
print("🌐 WEB INTERFACE")
print("=" * 80)
print("\n1. Dashboard: http://localhost:5000")
print("   - View database statistics (2,988 breaches)")
print("   - See top severe breaches")
print("   - Quick action buttons")

print("\n2. Search: http://localhost:5000/search")
print("   - Test with any email from above")
print("   - Real-time breach detection")
print("   - Risk assessment with badges")

print("\n3. Bulk Upload: http://localhost:5000/bulk")
print("   - Download Excel template")
print("   - Add multiple emails")
print("   - Get batch results")

print("\n4. Admin Panel: http://localhost:5000/admin")
print("   - Click 'RUN CRAWLER' to update database")
print("   - View database statistics")
print("   - Monitor system status")

print("\n" + "=" * 80)
print("📊 TOP BREACHES IN DATABASE")
print("=" * 80)

# Read actual breach data
from pathlib import Path
import json

breach_file = Path('data/raw/breach_database.json')
if breach_file.exists():
    with open(breach_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
        breaches = data.get('breaches', [])[:15]
        
        print("\nTop 15 breaches for testing:\n")
        for i, breach in enumerate(breaches, 1):
            name = breach.get('Name', 'Unknown')
            domain = breach.get('Domain', 'N/A')
            accounts = breach.get('PwnCount', 0)
            date = breach.get('BreachDate', 'Unknown')
            
            print(f"{i:2}. {name:30} | Domain: {domain:25} | {accounts:>12,} accounts | {date}")
            print(f"    Test email: user@{domain}")
            print()

print("\n" + "=" * 80)
print("🎯 RECOMMENDED TESTS")
print("=" * 80)
print("""
1. Start with: test@adobe.com
   - Should show HIGH risk
   - Multiple data types exposed
   
2. Try: user@000webhost.com
   - Should show CRITICAL (plain text passwords!)
   
3. Test safe email: random-user-12345@nonexistent-domain-xyz.com
   - Should show NO breaches found
   
4. Admin panel: Click 'RUN CRAWLER'
   - Watch progress bar
   - See new breaches added
   
5. Bulk upload:
   - Download template
   - Add 5-10 test emails
   - Upload and get results
""")

print("=" * 80)
