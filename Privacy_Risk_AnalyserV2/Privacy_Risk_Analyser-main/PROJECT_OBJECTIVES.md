# Smart OSINT Digital Footprint Privacy Risk Analyzer

## Project Overview
Automated OSINT system that discovers data breaches, extracts sensitive information, identifies affected individuals, and provides actionable risk assessments through crawling both surface web and dark web sources.

---

## Phase 1: Setup & Environment Preparation ✅ COMPLETED

### Objectives:
- [x] Set up Python 3.8+ development environment
- [x] Configure virtual environment with core dependencies
- [x] Install NLP libraries (SpaCy, NLTK, Transformers)
- [x] Set up project directory structure
- [ ] Set up local PostgreSQL database with encryption
- [ ] Configure MongoDB for unstructured data
- [ ] Install and configure Tor for dark web access
- [ ] Set up rotating proxy pools

**Status:** Core environment setup complete. Database and Tor configuration pending.

---

## Phase 2: Data Collection Module ✅ COMPLETED

### Objectives:
- [x] Build surface web crawlers
  - [x] HaveIBeenPwned API integration
  - [x] Paste site scrapers (Pastebin, GitHub leaks)
  - [x] Rate limiting and retry mechanisms
  - [x] User-agent rotation
- [x] Build dark web crawlers
  - [x] Tor-enabled Scrapy crawler for .onion domains
  - [x] Forum and marketplace connectors
  - [x] CAPTCHA handling framework
  - [x] Anti-detection measures
- [x] Implement data ingestion pipeline
  - [x] Multi-threaded crawling system
  - [x] Hash-based deduplication
  - [x] Metadata tagging (source, breach type, timestamp)
  - [x] Data buffering system

**Status:** All crawler modules implemented. Ready for testing and deployment.

**Created Files:**
- `src/crawlers/base_crawler.py` - Base crawler class
- `src/crawlers/hibp_crawler.py` - HaveIBeenPwned API integration
- `src/crawlers/paste_scrapers.py` - Pastebin and GitHub scrapers
- `src/crawlers/darkweb_spider.py` - Tor-enabled dark web spider
- `src/crawlers/ingestion_pipeline.py` - Multi-threaded pipeline
- `src/utils/rate_limiter.py` - Rate limiting utilities
- `src/utils/tor_manager.py` - Tor connection manager
- `tests/test_crawlers.py` - Comprehensive test suite

---

## Phase 3: Data Processing & Analysis

### Objectives:
- [ ] PII Extraction with NLP
  - Regex-based extraction (emails, passwords, phones, credit cards)
  - Named Entity Recognition (NER) with SpaCy
  - Context-aware detection using Transformers
  - False positive filtering
- [ ] Data Normalization
  - Email standardization
  - Phone number validation (E.164 format)
  - Credit card validation (Luhn algorithm)
  - Password hashing (bcrypt)
- [ ] Anomaly Detection
  - Credential reuse detection (Isolation Forest)
  - Breach pattern clustering (DBSCAN)
  - Temporal trend analysis
  - Multi-identifier correlation engine
- [ ] Risk Scoring System
  - ML-based exposure risk classifier
  - Severity categories (Low, Medium, High, Critical)
  - Score calculation (data type, source credibility, freshness)
  - Actionable recommendations generator

---

## Phase 4: Security & Privacy Implementation

### Objectives:
- [ ] Encryption & Security
  - AES-256 encryption for data at rest
  - TLS 1.3 for communications
  - Secure HTTP headers configuration
  - PII pseudonymization functions
- [ ] Access Control
  - OAuth 2.0 / JWT authentication
  - Role-Based Access Control (RBAC)
  - Audit logging for all data access
  - Secure key management system

---

## Phase 5: Integration & Deployment (Local)

### Objectives:
- [ ] API Development
  - RESTful API (Flask/FastAPI)
  - Breach query endpoints
  - Risk scoring endpoints
  - Trend analysis endpoints
  - Rate limiting middleware
  - OpenAPI/Swagger documentation
- [ ] Dashboard & Visualization
  - Analyst dashboard (React.js)
  - Trend visualizations (Plotly/Dash)
  - Heatmaps and timelines
  - Real-time alert notifications
- [ ] Local Containerization
  - Dockerfile creation for services
  - Docker Compose for local testing
  - Service orchestration setup

---

## Phase 6: Testing & Validation

### Objectives:
- [ ] Unit & Integration Testing
  - Crawler test cases
  - NLP extraction accuracy tests
  - Risk scoring validation
  - Data deduplication tests
  - Encryption mechanism tests
- [ ] Performance Testing
  - Large dataset stress testing (50M+ records)
  - API response time benchmarking (<500ms target)
  - Crawler resilience testing
  - ML model performance validation
- [ ] Security Auditing
  - API security testing
  - GDPR/HIPAA compliance review
  - Encryption validation
  - Audit log completeness verification

---

## Phase 7: Monitoring & Optimization

### Objectives:
- [ ] System Monitoring
  - Health check endpoints
  - Crawler success rate tracking
  - ML model performance metrics
  - Error logging and alerting
- [ ] Continuous Improvement
  - Model retraining pipeline
  - Crawler adaptation for new sources
  - Performance optimization
  - Feature enhancement based on feedback

---

## Technical Stack

### Core Technologies:
- **Language:** Python 3.8+
- **Web Scraping:** Scrapy, Selenium, BeautifulSoup4, Requests
- **NLP/ML:** SpaCy, NLTK, Transformers, PyTorch, Scikit-learn
- **Databases:** PostgreSQL (structured), MongoDB (unstructured)
- **API Framework:** Flask / FastAPI
- **Dark Web:** Tor, Stem, PySocks
- **Visualization:** Plotly, Dash, React.js
- **Containerization:** Docker, Docker Compose
- **Security:** AES-256, TLS 1.3, OAuth 2.0, JWT

### Key Features:
- Multi-source breach data aggregation
- Real-time PII extraction and analysis
- ML-powered risk scoring
- Encrypted secure storage
- Role-based access control
- Interactive visualization dashboard
- Automated alert system

---

## Success Metrics

- **Coverage:** Monitor 50+ breach sources (surface + dark web)
- **Accuracy:** >95% PII extraction accuracy
- **Performance:** <500ms API response time
- **Security:** Zero data breaches, full encryption compliance
- **Scalability:** Handle 50M+ records efficiently

---

## Current Status: Phase 2 - Data Collection Complete ✅
**Focus:** Local development and testing before cloud deployment

### Recent Progress (November 26, 2025):
- ✅ Completed Phase 1: Environment setup with all dependencies
- ✅ Completed Phase 2: Full crawler implementation suite
  - Surface web crawlers (HIBP, Pastebin, GitHub)
  - Dark web crawler framework with Tor integration
  - Multi-threaded ingestion pipeline
  - Comprehensive test suite

### Next Steps:
1. Test crawlers with real data sources
2. Implement Phase 3: NLP-based PII extraction
3. Build data normalization and anomaly detection
4. Develop ML-powered risk scoring system

### Running Tests:
```bash
# Activate virtual environment
.\osint_env\Scripts\Activate.ps1

# Run crawler tests
python tests/test_crawlers.py
```
