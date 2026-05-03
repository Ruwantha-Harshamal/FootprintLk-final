# Digital Footprint Analyzer v3.0

A comprehensive OSINT (Open Source Intelligence) platform for analyzing digital footprints, detecting privacy exposure, and assessing identity risks across social media platforms. This tool helps users understand what personal information they have exposed online and identify potential security threats.

## Table of Contents

- [Overview](#overview)
- [Recent Updates](#-recent-updates)
- [Sri Lanka Focus](#sri-lanka-focus)
- [Features](#features)
- [Tech Stack](#tech-stack)
- [System Requirements](#system-requirements)
- [Installation](#installation)
- [Configuration](#configuration)
- [Usage](#usage)
- [Architecture](#architecture)
- [API Documentation](#api-documentation)
- [Deployment](#deployment)
- [Security](#security)
- [Development](#development)
- [Troubleshooting](#troubleshooting)
- [License](#license)

## Overview

The Digital Footprint Analyzer is a full-stack web application designed to help ordinary users understand their digital presence across social media platforms. It performs automated analysis of online profiles to identify exposed personally identifiable information (PII), assess privacy risks, and detect potential impersonation.

The application operates in a two-phase workflow:
1. **Phase 1 — Profile Discovery**: Search across Instagram, Facebook, and LinkedIn using authenticated sessions. Supports Sinhala-to-English transliteration for Sri Lankan names.
2. **Phase 2 — Targeted Analysis**: User selects relevant profiles, then the system collects detailed profile data, extracts PII, detects impersonation risks, and generates a risk assessment.

Comprehensive System Diagram: https://mermaid.ai/d/ea2cdeb2-ff4a-4734-9d9f-c483dacf7480

## Features

### Core Capabilities

- **Multi-Platform Search**: Profile discovery across Instagram, Facebook, and LinkedIn
- **Impersonation Detection**: Identifies potential duplicate or fake accounts across all search results
- **Cross-Platform Correlation**: Links identities across multiple social media platforms
- **PDF Report Generation**: Exportable analysis reports with recommendations

### Technical Features

- **Session Management UI**: Built-in session management page for Instagram, Facebook, and LinkedIn — supports automated headless login and manual cookie upload
- **Anti-Bot Protection**: User-agent rotation, stealth mode, intelligent rate limiting
- **Browser Automation**: Playwright-based web scraping with headless browser support
- **WebSocket Support**: Real-time progress updates during scans
- **Sri Lanka-Tuned NER**: Custom spaCy EntityRuler patterns for Sri Lankan cities, surnames, and major organizations
- **Sinhala Language Support**: 
  - Automatic Sinhala text detection (සිංහල)
  - Two-tier transliteration engine (Dictionary + Indic NLP)
  - Interactive variant selection - users select the correct romanization before search
  - Support for multiple spelling variants
- **RESTful API**: Complete REST API for programmatic access

## Tech Stack

### Backend

- **Framework**: FastAPI 0.109+
- **Language**: Python 3.11+
- **Browser Automation**: Playwright
- **NLP Engine**: spaCy (en_core_web_sm)
- **Data Validation**: Pydantic
- **ASGI Server**: Uvicorn
- **Containerization**: Docker

### Frontend

- **Framework**: React 18
- **Styling**: Tailwind CSS 3
- **Routing**: React Router v6
- **HTTP Client**: Fetch API
- **Internationalization**: i18next
- **Build Tool**: Webpack (via Create React App)
- **Web Server**: Nginx (production)

### Infrastructure

- **Container Orchestration**: Docker Compose
- **Reverse Proxy**: Nginx
- **Network**: Docker bridge network

## System Requirements

### Minimum Requirements

- **OS**: Windows 10+, macOS 10.15+, Linux (Ubuntu 20.04+)
- **RAM**: 4 GB
- **Disk Space**: 5 GB (includes Playwright browsers and spaCy models)
- **Docker**: 20.10+
- **Docker Compose**: 1.29+

### Recommended Requirements

- **RAM**: 8 GB or more
- **CPU**: Multi-core processor (4+ cores)
- **Disk Space**: 10 GB+ for development

## Installation

### Using Docker Compose (Recommended)

Docker Compose is the recommended deployment method as it handles all dependencies automatically.

#### Prerequisites

1. Install Docker Desktop: https://www.docker.com/products/docker-desktop
2. Install Docker Compose (included with Docker Desktop)
3. Clone the repository:

```bash
git clone https://github.com/justdsn/DigitalFootprintAnalyzer-v3.0.git
cd DigitalFootprintAnalyzer-v3.0
```

#### Quick Start

1. **Start the Application** (Option 1: Full Docker)
```bash
docker-compose up -d --build
```
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000

2. **Set Up Sessions** (one-time per platform)
   - Navigate to http://localhost:3000/sessions
   - Use **Automated Login** (enter credentials) or **Cookie Upload** (paste exported cookies)
   - See [Session Management](#session-management) for detailed instructions

#### Quick Start Scripts

Windows users:
```bash
# Run setup script
setup-sessions.bat
```

macOS/Linux users:
```bash
# Run setup script
chmod +x setup-sessions.sh
./setup-sessions.sh
```

These scripts will:
- Create frontend `.env` file with optimal settings
- Display step-by-step setup instructions
- Configure Docker + Local Sessions setup (recommended)

See [SETUP_SESSIONS.md](SETUP_SESSIONS.md) for comprehensive setup guide.

#### Access the Application

- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- Session Management: http://localhost:3000/sessions
- API Documentation: http://localhost:8000/docs

### Manual Installation (Local Development)

For local development without Docker:

#### Backend Setup

```bash
cd backend

# Create virtual environment
python -m venv .venv

# Activate virtual environment
# On Windows:
.venv\Scripts\activate
# On macOS/Linux:
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium

# Download spaCy model
python -m spacy download en_core_web_sm

# Start backend server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

#### Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Start development server
npm start
```

The application will be available at:
- Frontend: http://localhost:3000
- Backend: http://localhost:8000

## Configuration

### Frontend Environment Variables

Create a `.env` file in the `frontend/` directory (optional — defaults work for Docker deployment):

```env
# Main API URL — defaults to /api (relative) when running behind Nginx in Docker
# Only set this for local development outside Docker:
# REACT_APP_API_URL=http://localhost:8000/api
```

> **Note:** Since v3.0.8, all session management endpoints are served through the main `/api/sessions` path. The old `REACT_APP_SESSIONS_API_URL` and `REACT_APP_SESSIONS_WS_URL` variables are no longer used.

### Backend Environment Variables

Create a `.env` file in the `backend/` directory (see `.env.example` for template):

```env
# Application Settings
APP_NAME=Digital Footprint Analyzer
DEBUG=False

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:8080

# NLP Configuration
SPACY_MODEL=en_core_web_sm

# OSINT Configuration
OSINT_BROWSER_HEADLESS=true
OSINT_BROWSER_TIMEOUT=30000
OSINT_MAX_RETRIES=3
OSINT_RATE_LIMIT_DELAY=2

# Optional: Google Custom Search (for enhanced discovery)
GOOGLE_API_KEY=your_api_key_here
GOOGLE_CSE_ID=your_cse_id_here

# Optional: SerpAPI (alternative search provider)
SERPAPI_KEY=your_serpapi_key_here
```

### Docker Compose Configuration

The `docker-compose.yml` file defines:
- Backend service: FastAPI application on port 8000
- Frontend service: React app served via Nginx on port 3000
- Network: Private Docker network for inter-service communication
- Volumes: Data persistence and code mounting (development)
- Health checks: Automatic service health monitoring

## Usage

### Interactive Scan Experience

While scans are running, the application displays an engaging dashboard with:

- **Real-time Progress** 📊 - Live statistics (platforms scanned, profiles found, PII items discovered)
- **Activity Timeline** ⏱️ - Chronological log of all scan events
- **Privacy Facts** 💡 - Educational tips about digital privacy (rotates every 8 seconds)
- **Platform Tips** 📱 - Security recommendations for each platform
- **Elapsed Time** ⏲️ - Visual countdown of scan duration
- **Platform Status** ✅ - Real-time status for each platform (Searching/Complete/Failed)

### Session Management

Authentication sessions are required for searching Instagram, Facebook, and LinkedIn. The Session Management page provides a built-in UI for creating and managing sessions.

1. **Access Session Manager**: Navigate to http://localhost:3000/sessions
2. **Choose a setup method for each platform:**

   **Method A: Automated Login** (Easiest)
   - Click **"Login with Credentials"** on the platform card
   - Enter your email/username and password
   - The backend performs a headless Playwright login inside the Docker container
   - On success the session is saved automatically
   - ⚠️ May fail if the platform requires CAPTCHA or 2FA — use Cookie Upload in that case

   **Method B: Cookie Upload** (Most Reliable)
   - Log in to the platform in your own browser
   - Install a cookie export extension (e.g. **Cookie-Editor** for Chrome/Edge/Firefox)
   - Click the extension icon → **Export → JSON**
   - On the Session Management page, click **"Upload Cookies"** and paste the JSON array
   - The system validates that essential cookies are present (e.g. `sessionid` for Instagram, `c_user` + `xs` for Facebook, `li_at` for LinkedIn)
   - `sameSite` values are automatically sanitized for Playwright compatibility

3. **Manage Sessions**:
   - View session status and expiration (valid for 30 days)
   - Delete expired or unused sessions with the **"Delete Session"** button
   - Re-login or re-upload cookies anytime to refresh

**Session Methods Comparison:**

| Method | Ease | Works in Docker | CAPTCHA/2FA |
|--------|------|-----------------|-------------|
| Automated Login | Easy | ✅ | May fail |
| Cookie Upload | Moderate | ✅ | Always works |

### Starting a Profile Analysis

1. **Access the Application**: Navigate to http://localhost:3000
2. **Phase 1 - Profile Search**: 
   - Enter a name or username
   - **Sinhala Support**: If you enter a Sinhala name (e.g., දුෂාන්), the system will:
     * Automatically detect Sinhala characters
     * Generate multiple romanized transliterations
     * Display an interactive selector for you to choose the correct spelling
     * Search using your selected transliteration
   - Select platforms to search (Instagram, Facebook, LinkedIn)
   - View discovered profiles with basic information
3. **Phase 2 - Deep Analysis**:
   - Select one or more profiles for detailed analysis
   - System performs deep scan to extract PII and assess risks
   - Analyze results with detailed breakdown
4. **Phase 3 - Review Results**:
   - View extracted PII and risk assessments
   - See cross-platform correlations
   - Review recommendations

### Sinhala Transliteration Feature

**How It Works:**

1. **Input Detection**: When you enter text containing Sinhala Unicode characters (සිංහල අකුරු), the system automatically detects it
2. **Transliteration**: The two-tier transliteration engine generates romanized variants:
   - **Tier 1**: Dictionary lookup for common Sri Lankan names and locations (50+ entries)
   - **Tier 2**: Indic NLP Library for linguistic transliteration of unknown words
3. **Variant Selection**: An interactive selector displays all possible transliterations (e.g., "dushan", "dushaan", "dusan")
4. **User Choice**: You select the spelling that matches how the name appears on social media profiles
5. **Search**: The search proceeds using your selected transliteration for best results

**Example:**
```
Input: අනුර කුමාර
↓
Transliterations: 
  - anura kumara (recommended)
  - anura kumaara
  - anura kumare
↓
User selects: anura kumara
↓
Search proceeds with selected variant
```

**Supported Languages:**
- Sinhala (සිංහල) → English transliteration
- English input works directly (no transliteration needed)

### NER Scope and Current Limitations

The backend NER engine uses spaCy with Sri Lanka-specific custom patterns.

**Currently implemented:**
- Sri Lankan cities such as Colombo, Kandy, Galle, Jaffna, Negombo, and Nuwara Eliya
- Common Sri Lankan surnames such as Perera, Silva, Fernando, and Bandara
- Major Sri Lankan organizations such as Dialog, Mobitel, SLT, BOC, HNB, Cargills, John Keells, MAS Holdings, and SriLankan Airlines

**Important limitation:**
- The system does **not** currently maintain a dedicated Sri Lankan schools/universities gazetteer.
- School and university names may still be detected through generic spaCy organization recognition or platform-specific education extraction, but there is not yet a Sri Lanka-specific school database in the NER configuration.

This means city recognition is explicitly localized, while school recognition is currently partial and context-dependent.

### API Endpoints

#### Main Analysis Endpoints

```
POST /api/platform-search
  Purpose: Discover profiles across platforms (Phase 1)
  Payload: { identifier, platforms }
  Returns: List of discovered profiles

POST /api/analyze-selected-profiles
  Purpose: Deep analysis of selected profiles (Phase 2)
  Payload: { search_id, selected_profile_ids, analysis_options,
             platform_results (optional fallback), identifier (optional) }
  Returns: { exposed_pii, impersonations, risk_assessment, recommendations }

POST /api/scan
  Purpose: Combined profile discovery and analysis
  Payload: { identifier, platforms, analyze }
  Returns: Complete scan results
```

#### Utility Endpoints

```
GET /api/health
  Purpose: Health check for monitoring
  Returns: { status: "healthy", timestamp }

GET /api/
  Purpose: API information and available endpoints
  Returns: API documentation
```

See `http://localhost:8000/docs` for interactive API documentation (Swagger UI).

## Architecture

### System Architecture

```
Client Browser (React Frontend)
        |
        v
    [Nginx Proxy]
        |
        +---> /api/* -----> [FastAPI Backend]
        |                      |
        |                      +---> [spaCy NLP]
        |                      +---> [Playwright Browser]
        |                      +---> [Session Manager]
        |
        +---> /* --------> [React Static Files]
```

### Backend Architecture

```
app/
├── api/
│   ├── routes.py          # Main API endpoints
│   └── routes/            # Modular route handlers
├── core/
│   ├── config.py          # Configuration management
│   └── logging_config.py  # Logging setup
├── models/
│   └── schemas.py         # Pydantic data models
├── osint/
│   ├── orchestrator.py    # Main OSINT workflow
│   ├── collectors/        # Platform-specific scrapers
│   ├── parsers/           # Data parsing logic
│   ├── discovery/         # Profile discovery modules
│   ├── sessions/          # Authentication session files
│   └── tools/             # Utility tools
└── services/
    ├── ner_engine.py      # NLP entity extraction
    ├── pii_extractor.py   # PII detection
    ├── impersonation_detector.py
    ├── exposure_analyzer.py
    └── profile_generator.py
```

### Data Flow

1. **Profile Discovery Phase**:
   - User submits search query
   - Collectors search each platform
   - Results aggregated and returned

2. **Deep Analysis Phase**:
   - Selected profiles fetched in detail
   - Profile data parsed and extracted
   - NLP engine processes bio/descriptions

3. **PII Extraction**:
   - Named Entity Recognition identifies entities
   - Regex patterns detect emails, phones, locations
   - Context analysis correlates information

4. **Risk Assessment**:
   - Severity scoring based on exposure type
   - Impersonation probability calculation
   - Cross-platform correlation analysis

## API Documentation

### Response Format

All API responses follow a consistent format:

```json
{
  "success": true,
  "status": "completed",
  "data": {
    // Response payload
  },
  "message": "Operation successful"
}
```

### Error Handling

Errors are returned with appropriate HTTP status codes:

- 400: Bad Request (invalid input)
- 401: Unauthorized
- 403: Forbidden
- 404: Not Found
- 500: Internal Server Error
- 503: Service Unavailable

Error response format:

```json
{
  "success": false,
  "status": "error",
  "detail": "Error message describing what went wrong",
  "error_code": "ERROR_TYPE"
}
```

### Authentication

Platform authentication is handled through session files stored in `backend/app/osint/sessions/`. Sessions contain authentication cookies and are persisted between runs for Instagram, Facebook, and LinkedIn.

## Deployment

### Deployment Architectures

The application supports three deployment configurations:

#### 1. Full Docker (Production Standard)
All services run in containers. Requires manual cookie upload for session authentication.

```bash
docker-compose up -d
```

**Pros**: Complete isolation, easy scaling, production-ready
**Cons**: Can't use interactive browser login

#### 2. Full Local (Development)
All services run on local machine.

**Pros**: Easiest development setup, full browser access
**Cons**: Not suitable for production

### Docker Compose Deployment

```bash
# Build images
docker-compose build

# Start services
docker-compose up -d

# Check status
docker-compose ps

# View logs
docker-compose logs -f

# Scale services (if needed)
docker-compose up -d --scale backend=2

# Stop all services
docker-compose down

# Clean up everything (volumes, networks)
docker-compose down -v
```

### Environment Configuration for Production

Before deploying to production, update `.env`:

```env
DEBUG=False
CORS_ORIGINS=https://yourdomain.com,https://www.yourdomain.com
# Restrict to your production domain

# Session management (use approach that fits your deployment)
REACT_APP_API_URL=https://yourdomain.com
REACT_APP_SESSIONS_API_URL=https://yourdomain.com:8001
REACT_APP_SESSIONS_WS_URL=wss://yourdomain.com:8001
```

### Scaling Considerations

- **Backend**: Can be scaled horizontally with multiple instances
- **Frontend**: Served from Nginx, stateless
- **Session Manager**: Single instance recommended (stateful with cookies); session files persisted via Docker volume mount
- **Storage**: Session files mounted from `./backend/app/osint/sessions` into the container
- **Database**: Ready for database integration (currently in-memory)

## Security

### Security Practices

1. **No Hardcoded Credentials**: All sensitive data loaded from environment variables
2. **Session File Protection**: Session files are .gitignored and excluded from version control
3. **CORS Configuration**: Restricted to specified origins only
4. **Input Validation**: All inputs validated using Pydantic
5. **Error Handling**: Sensitive information not exposed in error messages

### Data Privacy

- Session data stored locally in `backend/app/osint/sessions/`
- No data stored on external servers by default
- No analytics or tracking enabled
- HTTPS recommended for production

### Authentication Notes

- Instagram, Facebook, LinkedIn sessions require manual authentication
- Sessions persist across runs
- Session files contain authentication cookies - handle with care
- Refresh session using utility scripts if authentication fails

### Session Security

**Session Duration**
- Sessions validated for 30 days from creation
- Automatic refresh triggers when running scans on expired sessions

**Session Storage**
- Sessions stored locally in `backend/app/osint/sessions/` (JSON format)
- Session files excluded from git via `.gitignore`
- Treat session files as sensitive credentials

**Environment-Based Security**
- Session API endpoints served through the same Nginx reverse proxy on `/api/sessions`
- No separate ports or environment variables required for session management
- Docker volume mount (`./backend/app/osint/sessions`) persists session files across container restarts

**Session Access**
- Session management page is accessible to all users (no admin gate)
- Credentials entered for automated login are sent once to the backend for headless login and are **never stored**
- Cookie upload sanitizes `sameSite` values at three layers (upload, save, load) to prevent browser-format compatibility issues

## Development

### Project Structure

```
DigitalFootprintAnalyzer-v3.0/
├── backend/                    # Python FastAPI application
│   ├── app/                    # Application code
│   ├── requirements.txt        # Python dependencies
│   ├── Dockerfile              # Backend container definition
│   └── DEPLOYMENT.md           # Deployment guide
├── frontend/                   # React application
│   ├── src/                    # React source code
│   ├── package.json            # Node dependencies
│   ├── Dockerfile              # Frontend container definition
│   └── nginx.conf              # Nginx configuration
├── docker-compose.yml          # Docker Compose orchestration
├── .gitignore                  # Git ignore rules
└── README.md                   # This file
```

### Code Standards

- **Python**: PEP 8
- **JavaScript**: ES6+
- **Documentation**: Docstrings for all functions and classes
- **Comments**: Descriptive comments for complex logic

### Testing

Test files are archived in `backend/files_archive/`. To use them:

```bash
# Restore test files
cp -r backend/files_archive/test_*.py backend/

# Run tests
pytest backend/tests/

# Run with coverage
pytest --cov backend/tests/
```

## Troubleshooting

### Common Issues

#### Docker Issues

**Problem**: Port already in use
```bash
# Check what's using the port
lsof -i :3000
lsof -i :8000

# Use different ports in docker-compose.yml
# Or kill the process using the port
```

**Problem**: Out of memory
```bash
# Increase Docker memory in Docker Desktop settings
# Or run without `--build` flag to use cached layers
docker-compose up
```

#### Backend Issues

**Problem**: `ModuleNotFoundError: No module named 'spacy'`
```bash
# Ensure virtual environment is activated
# Reinstall dependencies
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

**Problem**: Playwright browser not found
```bash
# Install browsers
playwright install chromium
```

#### Frontend Issues

**Problem**: `npm install` fails
```bash
# Clear npm cache
npm cache clean --force

# Reinstall dependencies
rm -rf node_modules package-lock.json
npm install
```

**Problem**: API calls failing with CORS error
```bash
# Check CORS_ORIGINS in backend/.env
# Ensure frontend is accessing correct API URL
# Check docker-compose.yml CORS configuration
```

#### Session Authentication

**Session Renewal Procedure**

If your Instagram, Facebook, LinkedIn, or Twitter/X session expires, renew it using the interactive session creation script:

```bash
# Instagram
python backend/app/osint/tools/create_session.py --platform instagram --headless false

# Facebook
python backend/app/osint/tools/create_session.py --platform facebook --headless false

# LinkedIn
python backend/app/osint/tools/create_session.py --platform linkedin --headless false

# Twitter/X
python backend/app/osint/tools/create_session.py --platform twitter --headless false
```

This will launch a Playwright browser window for the selected platform. Log in manually, then press ENTER in the terminal to capture and save the session data. The session file will be updated and used for future authenticated scans.

### Debug Mode

Enable debug logging:

```bash
# In docker-compose.yml or .env
DEBUG=True
LOG_LEVEL=DEBUG

# Or in local development
export DEBUG=True
uvicorn app.main:app --reload --log-level debug
```

### Getting Help

1. Check logs: `docker-compose logs -f`
2. Review API docs: http://localhost:8000/docs
3. Check backend output for detailed error messages
4. Enable debug mode for more verbose logging

## Production Checklist

Before deploying to production:

- [ ] Update CORS_ORIGINS to production domain
- [ ] Set DEBUG=False
- [ ] Generate and use HTTPS certificates
- [ ] Configure environment variables securely
- [ ] Set up monitoring and logging
- [ ] Enable automated backups for session storage
- [ ] Review security settings
- [ ] Test all integrations (Instagram, Facebook, LinkedIn)
- [ ] Set up incident response procedures
- [ ] Document backup and recovery procedures

## License

This project is licensed under the MIT License - see LICENSE file for details.

## Disclaimer

This tool is intended for educational and research purposes only.

Users must comply with:
- Terms of Service of all analyzed platforms (Instagram, Facebook, LinkedIn, etc.)
- Privacy laws and regulations (GDPR, CCPA, local data protection laws)
- Ethical guidelines for OSINT research and responsible disclosure

Prohibited uses:
- Unauthorized surveillance or stalking
- Violating platform Terms of Service
- Scraping without consent or legitimate purpose
- Storing or sharing personal data without permission
- Identity theft or impersonation

The creators and contributors assume no liability for misuse of this tool.

## Contributing

Contributions are welcome. Please:

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## Support

For issues and feature requests, please use the GitHub Issues tracker:
https://github.com/justdsn/DigitalFootprintAnalyzer-v3.0/issues

## Acknowledgments

Built with Python, React, FastAPI, and Playwright. Special thanks to the spaCy team for NLP capabilities.

---

**Version**: 3.0.8  
**Last Updated**: March 2026  
**Status**: Production Ready

For the latest updates and documentation, visit:
https://github.com/justdsn/DigitalFootprintAnalyzer-v3.0
