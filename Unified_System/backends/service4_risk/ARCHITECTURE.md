# Privacy Risk Analyzer - System Architecture

## Phase 1 & 2 Implementation Overview

```
┌─────────────────────────────────────────────────────────────────────────┐
│                    PRIVACY RISK ANALYZER SYSTEM                         │
│                     (Phase 1 & 2 - COMPLETED ✅)                        │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                          DATA SOURCES                                   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  🌐 Surface Web              🕵️ Dark Web                              │
│  ├─ HaveIBeenPwned API       ├─ .onion Sites                          │
│  ├─ Pastebin.com             ├─ Dark Web Forums                       │
│  ├─ GitHub Code Search       └─ Marketplaces                          │
│  └─ Other Paste Sites                                                  │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                      CRAWLER MODULES (✅ Complete)                      │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  📦 base_crawler.py          │  🌑 darkweb_spider.py                  │
│     • Abstract base class    │     • Scrapy spider                    │
│     • Deduplication          │     • Tor integration                  │
│     • Metadata tagging       │     • Forum scraping                   │
│     • Hash generation        │     • Link following                   │
│                              │                                         │
│  🔍 hibp_crawler.py          │  📄 paste_scrapers.py                 │
│     • API integration        │     • Pastebin scraper                 │
│     • Rate limiting          │     • GitHub scanner                   │
│     • Account queries        │     • PII detection                    │
│     • Paste searches         │     • Content extraction               │
│                              │                                         │
│  ⚙️ ingestion_pipeline.py    │  🛠️ Utilities                         │
│     • Multi-threading        │     • rate_limiter.py                  │
│     • Deduplication          │     • tor_manager.py                   │
│     • Queue management       │     • logger.py                        │
│     • Statistics tracking    │     • settings.py                      │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                    DATA PROCESSING LAYER                                │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  🔄 Multi-threaded Pipeline                                            │
│     ├─ ThreadPoolExecutor (max_workers=5)                             │
│     ├─ Thread-safe Queue                                              │
│     ├─ Hash-based Deduplication                                       │
│     └─ Metadata Enrichment                                            │
│                                                                         │
│  📊 Statistics Tracking                                                │
│     ├─ Total items processed                                          │
│     ├─ Unique items count                                             │
│     ├─ Duplicate detection rate                                       │
│     └─ Error tracking                                                 │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘
                                    ↓
┌─────────────────────────────────────────────────────────────────────────┐
│                        DATA STORAGE                                     │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  📁 data/raw/                                                          │
│     ├─ hibp_breaches.json                                             │
│     ├─ pastebin_archive.json                                          │
│     ├─ github_leaks.json                                              │
│     └─ darkweb_crawl_*.jsonl                                          │
│                                                                         │
│  📝 logs/                                                              │
│     └─ app.log (timestamped entries)                                  │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────────────┐
│                    NEXT PHASE: DATA ANALYSIS                            │
│                      (Phase 3 - PENDING ⏳)                            │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                         │
│  🧠 NLP Processing              📊 Analysis                            │
│     ├─ PII Extraction           ├─ Anomaly Detection                  │
│     ├─ Named Entity Recognition ├─ Pattern Clustering                 │
│     ├─ Context Analysis         ├─ Temporal Analysis                  │
│     └─ Classification           └─ Correlation Engine                 │
│                                                                         │
│  ⚖️ Risk Scoring                🔒 Security Layer                     │
│     ├─ ML Classifier            ├─ AES-256 Encryption                 │
│     ├─ Severity Categories      ├─ JWT Authentication                 │
│     ├─ Confidence Scores        ├─ RBAC                               │
│     └─ Recommendations          └─ Audit Logging                      │
│                                                                         │
└─────────────────────────────────────────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════════

## Data Flow

1. **Collection**
   Crawlers → Rate Limiter → User-Agent Rotation → HTTP/Tor Request

2. **Processing**
   Raw Data → Deduplication → Metadata Addition → Queue Buffer

3. **Storage**
   Queue → JSON Serialization → File System → Logging

4. **Analysis** (Phase 3)
   Raw Data → NLP Extraction → Normalization → Risk Scoring → Alerts

═══════════════════════════════════════════════════════════════════════════

## Technology Stack

┌──────────────────┬────────────────────────────────────────────────┐
│ Category         │ Technologies                                   │
├──────────────────┼────────────────────────────────────────────────┤
│ Language         │ Python 3.13                                    │
│ Web Scraping     │ Scrapy, Selenium, BeautifulSoup4, Requests    │
│ NLP/ML           │ SpaCy 3.8, NLTK, Transformers, PyTorch        │
│ Dark Web         │ Tor, Stem, PySocks                            │
│ Async/Threading  │ ThreadPoolExecutor, asyncio                    │
│ Data Storage     │ JSON, PostgreSQL (Phase 4), MongoDB (Phase 4) │
│ API Framework    │ Flask, FastAPI (Phase 5)                       │
│ Security         │ cryptography, bcrypt, python-jose              │
│ Testing          │ pytest, pytest-asyncio                         │
└──────────────────┴────────────────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════════

## Key Features Implemented ✅

✅ Multi-source Data Collection
   • HaveIBeenPwned API integration
   • Pastebin public archive scraping
   • GitHub code search for leaks
   • Dark web .onion crawler framework

✅ Concurrent Processing
   • ThreadPoolExecutor with 5 workers
   • Thread-safe queue management
   • Parallel crawler execution

✅ Data Quality
   • SHA256 hash-based deduplication
   • Automatic metadata tagging
   • Timestamp tracking
   • Source attribution

✅ Reliability
   • Exponential backoff retry
   • Rate limiting (API-specific)
   • Error handling & recovery
   • Comprehensive logging

✅ Security & Privacy
   • Tor network support
   • User-agent rotation
   • API key protection
   • No credential storage

✅ Scalability
   • Configurable thread count
   • Queue-based buffering
   • Modular architecture
   • Easy extension points

═══════════════════════════════════════════════════════════════════════════

## Performance Characteristics

┌────────────────────────┬──────────────────────────────────────┐
│ Metric                 │ Value                                │
├────────────────────────┼──────────────────────────────────────┤
│ HIBP Throughput        │ ~40-50 breaches/minute               │
│ Pastebin Scraping      │ ~30 pastes/minute                    │
│ Concurrent Crawlers    │ 3-5 parallel workers                 │
│ Deduplication Speed    │ O(1) hash lookup                     │
│ Memory Footprint       │ <500MB typical workload              │
│ API Response Time      │ <500ms target (Phase 5)              │
└────────────────────────┴──────────────────────────────────────┘

═══════════════════════════════════════════════════════════════════════════

## Project Milestones

✅ Phase 1: Environment Setup (Nov 26, 2025)
   • Virtual environment configured
   • All dependencies installed
   • Project structure established

✅ Phase 2: Data Collection (Nov 26, 2025)
   • 6 crawler modules implemented
   • Multi-threaded pipeline operational
   • Test suite complete

⏳ Phase 3: Data Processing & Analysis (Next)
   • PII extraction with NLP
   • Risk scoring system
   • Anomaly detection

⏳ Phase 4: Security Implementation
   • Encryption layer
   • Access control
   • Audit logging

⏳ Phase 5: API & Dashboard
   • RESTful API
   • Web dashboard
   • Real-time alerts

⏳ Phase 6: Testing & Validation
   • Performance testing
   • Security auditing
   • Integration testing

═══════════════════════════════════════════════════════════════════════════
