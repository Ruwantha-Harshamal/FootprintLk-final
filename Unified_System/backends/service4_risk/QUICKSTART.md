# Quick Start Guide - Privacy Risk Analyzer

## 🚀 Getting Started

### Prerequisites
- Python 3.8+ installed
- Internet connection for API access
- (Optional) Tor Browser for dark web crawling

### Installation

1. **Activate Virtual Environment**
   ```bash
   # Windows PowerShell
   .\osint_env\Scripts\Activate.ps1
   
   # If you see execution policy errors, run:
   Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser
   ```

2. **Verify Installation**
   ```bash
   # Check Python version
   python --version
   
   # Verify packages
   pip list | Select-String "scrapy|spacy|requests"
   ```

3. **Configure Environment**
   ```bash
   # Copy example env file
   Copy-Item .env.example .env
   
   # Edit .env with your API keys (optional for basic testing)
   notepad .env
   ```

## 🧪 Running Tests

### Test Individual Crawlers

**1. Test HaveIBeenPwned Crawler**
```python
from src.crawlers.hibp_crawler import HIBPCrawler

crawler = HIBPCrawler()
breaches = crawler.crawl(mode='all_breaches')
print(f"Found {len(breaches)} breaches")
crawler.save_results('data/raw/hibp_test.json')
```

**2. Test Pastebin Scraper**
```python
from src.crawlers.paste_scrapers import PastebinScraper

scraper = PastebinScraper()
pastes = scraper.crawl(mode='archive', pages=2)
print(f"Found {len(pastes)} pastes")
```

**3. Test GitHub Leak Scanner**
```python
from src.crawlers.paste_scrapers import GitHubLeakScraper

scraper = GitHubLeakScraper()
leaks = scraper.crawl(queries=['password filename:.env'])
print(f"Found {len(leaks)} potential leaks")
```

### Run Complete Test Suite
```bash
python tests/test_crawlers.py
```

## 📊 Using the Data Pipeline

### Basic Pipeline Usage
```python
from src.crawlers.ingestion_pipeline import DataIngestionPipeline
from src.crawlers.hibp_crawler import HIBPCrawler
from src.crawlers.paste_scrapers import PastebinScraper

# Initialize pipeline
pipeline = DataIngestionPipeline(max_workers=3)

# Configure crawlers
crawler_configs = [
    {'crawler': HIBPCrawler(), 'kwargs': {'mode': 'all_breaches'}},
    {'crawler': PastebinScraper(), 'kwargs': {'mode': 'archive', 'pages': 3}}
]

# Run in parallel
results = pipeline.run_crawlers_parallel(crawler_configs)

# Save results
pipeline.save_to_file('breach_data.json')

# View statistics
print(pipeline.get_stats())
```

## 🔍 Querying Breach Data

### Check Specific Email
```python
from src.crawlers.hibp_crawler import HIBPCrawler

crawler = HIBPCrawler(api_key='your-api-key')

# Check breaches for an email
breaches = crawler.get_breaches_for_account('test@example.com')

if breaches:
    print(f"Account found in {len(breaches)} breaches:")
    for breach in breaches:
        print(f"  - {breach['Name']} ({breach['BreachDate']})")
else:
    print("No breaches found")
```

### Search Multiple Accounts
```python
accounts = ['user1@example.com', 'user2@example.com']

crawler = HIBPCrawler()
results = crawler.crawl(mode='accounts', targets=accounts)

print(f"Total breaches found: {len(results)}")
```

## 🕵️ Dark Web Crawling (Advanced)

### Prerequisites
1. Install Tor Browser
2. Start Tor service
3. Verify Tor is running on port 9050

### Test Tor Connection
```python
from src.utils.tor_manager import TorManager

tor = TorManager()

# Check Tor status
status = tor.check_tor_connection()
print(f"Connected via Tor: {status['is_tor']}")
print(f"Exit IP: {status['ip']}")
```

### Run Dark Web Spider
```bash
# Using Scrapy
scrapy crawl darkweb_spider -a start_urls="http://example.onion"

# Or programmatically
# (Requires active Tor connection)
```

## 📁 Project Structure

```
Privacy_Risk_Analyzer/
├── src/
│   ├── crawlers/              # All crawler modules
│   │   ├── base_crawler.py
│   │   ├── hibp_crawler.py
│   │   ├── paste_scrapers.py
│   │   ├── darkweb_spider.py
│   │   └── ingestion_pipeline.py
│   ├── utils/                 # Utility functions
│   │   ├── logger.py
│   │   ├── rate_limiter.py
│   │   └── tor_manager.py
│   ├── processors/            # Data processing (Phase 3)
│   ├── models/                # ML models (Phase 3)
│   └── api/                   # REST API (Phase 5)
├── data/
│   ├── raw/                   # Crawled data
│   └── processed/             # Processed data
├── tests/                     # Test suites
├── config/                    # Configuration
└── logs/                      # Application logs
```

## 🔧 Configuration

### Environment Variables (.env)
```bash
# API Keys
HAVEIBEENPWNED_API_KEY=your_key_here

# Tor Settings
TOR_PROXY_HOST=127.0.0.1
TOR_PROXY_PORT=9050
USE_TOR=False

# Crawler Settings
MAX_THREADS=5
REQUEST_TIMEOUT=30
RATE_LIMIT_DELAY=2
MAX_RETRIES=3
```

## 📈 Monitoring & Logs

All operations are logged to:
- Console output (real-time)
- `logs/app.log` (persistent)

View logs:
```bash
# View latest logs
Get-Content logs/app.log -Tail 50

# Monitor in real-time
Get-Content logs/app.log -Wait
```

## ⚠️ Important Notes

### Rate Limiting
- **HIBP API**: 1 request per 1.5 seconds (enforced)
- **Pastebin**: 2 requests per second (recommended)
- **GitHub**: 10 requests per minute (unauthenticated)

### Legal & Ethical
- Only crawl publicly available data
- Respect robots.txt and Terms of Service
- Use responsibly for security research only
- Obtain proper authorization before scanning accounts

### API Keys
- **HIBP**: Required for account searches - Get from https://haveibeenpwned.com/API/Key
- **GitHub**: Optional but recommended - Generate at https://github.com/settings/tokens

## 🐛 Troubleshooting

### Import Errors
If you see import errors, ensure virtual environment is activated:
```bash
.\osint_env\Scripts\Activate.ps1
```

### Tor Connection Failed
1. Install Tor Browser: https://www.torproject.org/download/
2. Start Tor Browser (keeps service running)
3. Verify port 9050 is open:
   ```bash
   netstat -an | Select-String "9050"
   ```

### Rate Limit Errors
Adjust delays in `.env`:
```bash
RATE_LIMIT_DELAY=5  # Increase delay between requests
```

## 📚 Next Steps

1. **Test crawlers** with sample data
2. **Review Phase 3** objectives for NLP implementation
3. **Set up databases** (PostgreSQL, MongoDB) when ready
4. **Implement PII extraction** using SpaCy and Transformers

## 🆘 Need Help?

- Check logs in `logs/app.log`
- Review `PROJECT_OBJECTIVES.md` for detailed roadmap
- Test with `python tests/test_crawlers.py`

---

**Current Status:** Phase 1 & 2 Complete ✅  
**Ready for:** Phase 3 - Data Processing & Analysis
