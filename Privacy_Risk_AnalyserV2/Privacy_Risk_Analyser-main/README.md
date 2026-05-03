#  Privacy Risk Analyzer

![Security](https://img.shields.io/badge/Security-Privacy%20Analysis-blue?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3.8+-green?style=for-the-badge&logo=python)
![Flask](https://img.shields.io/badge/Flask-Web%20Interface-black?style=for-the-badge&logo=flask)

**A comprehensive OSINT-based privacy risk analysis system with modern web interface**

##  Project Overview

Privacy Risk Analyzer is an advanced security tool that helps individuals and organizations identify potential privacy exposures by analyzing data breaches from multiple sources.

###  Key Capabilities

-  Search by **email**, **username**, or **phone number**
-  Analyze **2,989+ data breaches** with 15+ million records
-  Generate detailed **risk reports** with actionable recommendations
-  **Excel bulk upload** for enterprise-scale analysis
-  **Real-time statistics** dashboard with live updates
-  **Modern dark theme UI** with smooth animations
-  **API endpoints** for programmatic access

##  Quick Start

### Windows Users (Easiest)

1. Clone: `git clone https://github.com/yourusername/Privacy_Risk_Analyzer.git`
2. Double-click `START_SERVER.bat`
3. Browser opens automatically at http://localhost:5000

### Manual Installation

```bash
# Clone repository
git clone https://github.com/yourusername/Privacy_Risk_Analyzer.git
cd Privacy_Risk_Analyzer

# Install dependencies
pip install flask flask-cors requests pandas openpyxl

# Run server
cd web
python app.py
```

##  Features

###  Personal Search
- Search breach databases by email/username/phone
- Instant results with breach details
- Risk assessment and security recommendations

###  Dashboard
- Real-time statistics
- Top breach rankings
- Risk visualization
- System status monitoring

###  Bulk Analysis
- Upload Excel files with multiple accounts
- Parallel processing
- Comprehensive reports

###  Modern UI
- Elegant dark theme
- Glass morphism design
- Smooth animations
- Responsive layout

##  Project Structure

```
Privacy_Risk_Analyzer/
 web/                    # Flask web application
    app.py             # Main application
    static/
       css/
          cyber-theme.css
       js/
           dashboard.js
           search.js
           bulk.js
           admin.js
    templates/
        index.html
        search.html
        bulk.html
        admin.html
        404.html
 src/
    crawlers/          # Data collection
    analysis/          # Risk assessment
    search/            # Search engine
    utils/             # Utilities
 data/
    raw/               # Breach database
    processed/         # Processed data
    analysis/          # Reports
 START_SERVER.bat       # Quick launcher
```

##  API Endpoints

```http
POST /api/search
GET /api/statistics
POST /api/bulk-upload
```

##  Documentation

- [QUICKSTART.md](QUICKSTART.md) - Usage guide
- [USER_GUIDE.md](USER_GUIDE.md) - User manual
- [PROJECT_OBJECTIVES.md](PROJECT_OBJECTIVES.md) - Roadmap
- [ARCHITECTURE.md](ARCHITECTURE.md) - System architecture

##  Security Features

- AES-256 encryption for sensitive data
- Rate limiting to prevent abuse
- No PII retention
- Privacy-focused design

##  Status

-  Phase 1: Environment Setup - Complete
-  Phase 2: Data Collection - Complete
-  Phase 3: Web Interface - Complete
-  Phase 4: Modern UI/UX - Complete
-  Phase 5: ML Risk Scoring - In Progress

##  Disclaimer

This tool is for **educational and research purposes only**. Users are responsible for complying with all applicable laws and using the tool ethically.

##  License

MIT License - See LICENSE file for details

---

**Made with  for Privacy & Security**
