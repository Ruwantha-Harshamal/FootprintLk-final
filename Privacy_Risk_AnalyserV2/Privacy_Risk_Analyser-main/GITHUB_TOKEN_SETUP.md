# How to Get GitHub API Token

## Step-by-Step Guide

### 1. **Go to GitHub Settings**
   - Visit: https://github.com/settings/tokens
   - Or navigate: GitHub Profile → Settings → Developer settings → Personal access tokens → Tokens (classic)

### 2. **Generate New Token**
   - Click "Generate new token" → "Generate new token (classic)"
   - Or use this direct link: https://github.com/settings/tokens/new

### 3. **Configure Token**
   ```
   Note/Description: Privacy Risk Analyzer
   Expiration: 90 days (or your preference)
   
   Select scopes:
   ✅ public_repo (for public repository access)
   
   Or for full access:
   ✅ repo (full control of private repositories)
   ```

### 4. **Copy Your Token**
   - Click "Generate token" at the bottom
   - **IMPORTANT:** Copy the token immediately (you won't see it again!)
   - Token format: `ghp_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`

### 5. **Add to Your Project**

**Option A: Environment Variable (Recommended)**
```powershell
# Edit .env file
notepad .env

# Add this line:
GITHUB_TOKEN=ghp_your_token_here
```

**Option B: Direct in Code**
```python
from src.crawlers.paste_scrapers import GitHubLeakScraper

# Pass token directly
scraper = GitHubLeakScraper(github_token='ghp_your_token_here')
leaks = scraper.crawl(queries=['password filename:.env'])
```

### 6. **Test Your Token**
```powershell
# Activate environment
.\osint_env\Scripts\Activate.ps1

# Test with token
python test_github_token.py
```

---

## Quick Test Script

I'll create a test script for you to verify your token works:

```python
# test_github_token.py
from src.crawlers.paste_scrapers import GitHubLeakScraper
import os

# Read token from environment
github_token = os.getenv('GITHUB_TOKEN')

if not github_token:
    print("❌ No GitHub token found!")
    print("Set GITHUB_TOKEN in .env file or environment")
    exit(1)

print(f"✓ Token found: {github_token[:10]}...")

# Test the scraper
scraper = GitHubLeakScraper(github_token=github_token)
results = scraper.crawl(queries=['password filename:.env'])

print(f"\n✓ Found {len(results)} potential leaks")

if results:
    print("\nSample results:")
    for i, leak in enumerate(results[:3], 1):
        print(f"{i}. {leak.get('repository')}")
        print(f"   Path: {leak.get('path')}")
```

---

## Important Notes

⚠️ **Security Best Practices:**
- Never commit tokens to Git
- Use environment variables (.env file)
- Rotate tokens regularly
- Use minimal required permissions
- Revoke unused tokens

⚠️ **Rate Limits:**
- **Without token:** 10 requests/minute
- **With token:** 30 requests/minute (code search)
- **General API:** 5,000 requests/hour

⚠️ **Token Storage:**
The `.env` file is already in `.gitignore`, so your token won't be committed to Git.

---

## Verify Token Works

After adding your token to `.env`, run:
```powershell
python -c "import os; from dotenv import load_dotenv; load_dotenv(); print('Token:', 'Found ✓' if os.getenv('GITHUB_TOKEN') else 'Not found ✗')"
```

Then test the GitHub scraper again:
```powershell
python tests\test_crawlers.py
```
