# =============================================================================
# MAIN APPLICATION ENTRY POINT
# =============================================================================
# FastAPI application initialization and configuration.
# This file sets up the main application instance with CORS, routes, and
# lifecycle events for the Sri Lanka Digital Footprint Analyzer.
# =============================================================================

# CRITICAL: Apply Windows asyncio fix FIRST (before any other asyncio imports)
import sys
import asyncio

if sys.platform == "win32":
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')
    print("Windows asyncio and Unicode fix applied")

"""
Main FastAPI Application

This module initializes the FastAPI application with:
- CORS middleware configuration for frontend communication
- API route registration
- Startup/shutdown lifecycle events
- NLP model preloading for optimal performance
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from contextlib import asynccontextmanager
import logging
import os

from app.core.logging_config import setup_structured_logging


# Set up structured logging
setup_structured_logging()
logger = logging.getLogger(__name__)

# Import API routes
from app.api.routes import router as api_router

# Import configuration
from app.core.config import settings

# Import NER engine for preloading
from app.services.ner_engine import preload_nlp_model

# Phase 5: WebSocket manager (No caching - user data never stored)
from app.services.websocket.connection_manager import ConnectionManager
import os

# Phase 5: Global instances
ws_manager = ConnectionManager()

# =============================================================================
# APPLICATION LIFECYCLE MANAGEMENT
# =============================================================================

@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Manage application lifecycle events.
    
    Startup:
    - Validate Python version (3.11.9 required for Playwright)
    - Check Playwright installation
    - Preload the spaCy NLP model to avoid cold start delays
    
    Shutdown:
    - Clean up any resources if needed
    
    Args:
        app: FastAPI application instance
    """
    # CRITICAL: Re-apply Windows asyncio fix inside the running event loop
    if sys.platform == "win32":
        try:
            asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
            logger.info("✅ Re-applied WindowsSelectorEventLoopPolicy for Playwright")
        except Exception as e:
            logger.warning(f"⚠️  Could not set event loop policy: {e}")
    
    # Startup: Check Python version and Playwright installation
    logger.info("🚀 Starting Digital Footprint Analyzer...")
    
    # Check Python version (CRITICAL for Playwright)
    python_version = f"{sys.version_info.major}.{sys.version_info.minor}.{sys.version_info.micro}"
    logger.info(f"🐍 Python version: {python_version}")
    
    # CRITICAL: Python 3.13+ breaks Playwright
    if sys.version_info >= (3, 13):
        logger.error("❌ Python 3.13+ is NOT compatible with Playwright!")
        logger.error("❌ Deep Scan will NOT work with Python 3.13+")
        logger.error("⚠️  SOLUTION: Downgrade to Python 3.11.9")
        logger.error("   - Use pyenv: pyenv install 3.11.9 && pyenv local 3.11.9")
        logger.error("   - Or conda: conda install python=3.11.9")
    elif sys.version_info.major == 3 and sys.version_info.minor == 11:
        logger.info("✅ Python 3.11.x detected - Perfect for Playwright!")
    elif sys.version_info.major == 3 and sys.version_info.minor == 12:
        logger.info("✅ Python 3.12.x detected - Playwright compatible")
    else:
        logger.warning(f"⚠️  Python {python_version} detected - compatibility unknown")
    
    # Show Windows event loop status
    if sys.platform == "win32":
        current_policy = asyncio.get_event_loop_policy().__class__.__name__
        logger.info(f"🪟 Windows detected - Event loop policy: {current_policy}")
        if "Selector" in current_policy:
            logger.info("✅ Windows SelectorEventLoopPolicy is active (Playwright compatible)")
        else:
            logger.warning("⚠️  ProactorEventLoop detected - Playwright may fail!")
            logger.warning("Restart application to apply Windows asyncio fix")
    
    # Skip Playwright browser check during startup (causes NotImplementedError on Windows)
    # Browsers will be checked when first scan is initiated
    logger.info("⏩ Skipping Playwright browser check during startup (Windows compatibility)")
    logger.info("   Browsers will be checked when first OSINT scan is initiated")
    
    # Preload NLP model for faster first requests
    preload_nlp_model()
    logger.info("✅ NLP model loaded successfully")
    
    logger.info("ℹ️  No user data caching - privacy policy enforced")
    logger.info("✅ Application ready")
    
    yield  # Application is running
    
    # Shutdown: Cleanup
    logger.info("👋 Shutting down Digital Footprint Analyzer...")


# =============================================================================
# APPLICATION INITIALIZATION
# =============================================================================

# Create FastAPI application instance with metadata
app = FastAPI(
    title="Digital Footprint Analyzer API",
    description="""
    ## Sri Lanka OSINT Digital Footprint Analyzer
    
    A web application designed to help Sri Lankan citizens analyze their digital 
    footprint across social media platforms.
    
    ### Features:
    - **PII Extraction**: Identify personally identifiable information in text
    - **Username Analysis**: Generate platform URLs and variations for usernames
    - **NER Engine**: Extract named entities with Sri Lankan context
    - **Platform URL Generation**: Create links for Facebook, Instagram, X, LinkedIn, etc.
    
    ### Supported Identifiers:
    - Username (required)
    - Email address (optional)
    - Phone number - Sri Lankan formats supported (optional)
    - Full name (optional)
    """,
    version="1.0.0",
    contact={
        "name": "Digital Footprint Analyzer Team",
    },
    license_info={
        "name": "MIT License",
    },
    lifespan=lifespan
)


# =============================================================================
# CORS MIDDLEWARE CONFIGURATION
# =============================================================================
# Configure Cross-Origin Resource Sharing to allow frontend communication.
# In production, restrict origins to your specific frontend domain.
# =============================================================================

app.add_middleware(
    CORSMiddleware,
    # Allow requests from frontend development server and production
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    # Allow all standard HTTP methods
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    # Allow common headers
    allow_headers=["*"],
)


# =============================================================================
# ROUTE REGISTRATION
# =============================================================================

# Include API routes with /api prefix
app.include_router(api_router, prefix="/api", tags=["Analysis"])

# Include OSINT routes
from app.api.routes.osint import router as osint_router
app.include_router(osint_router, prefix="/api/osint", tags=["OSINT"])

# Include Session Management routes
from app.api.routes.session_routes import router as session_router
app.include_router(session_router, tags=["Session Management"])


# =============================================================================
# ROOT ENDPOINT
# =============================================================================

@app.get("/", tags=["Root"])
async def root():
    """
    Root endpoint providing API information.
    
    Returns:
        dict: Basic API information and links
    """
    return {
        "message": "Welcome to Digital Footprint Analyzer API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health"
    }


# =============================================================================
# APPLICATION ENTRY POINT
# =============================================================================
# For development: uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
# =============================================================================

if __name__ == "__main__":
    import uvicorn
    import argparse
    parser = argparse.ArgumentParser(description='Digital Footprint Analyzer API')
    parser.add_argument('--port', type=int, default=int(os.environ.get('PORT', 8000)), help='Port to run the server on')
    args = parser.parse_args()
    
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=args.port,
        reload=True
    )
