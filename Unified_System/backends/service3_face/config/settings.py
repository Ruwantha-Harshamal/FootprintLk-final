"""
settings.py

Configuration settings for OSINT Face Recognition System
"""

import os
from pathlib import Path

# ═══════════════════════════════════════════════════════════
#  SUPPRESS TENSORFLOW/CUDA WARNINGS
# ═══════════════════════════════════════════════════════════

# Suppress TensorFlow warnings and info messages
os.environ['TF_CPP_MIN_LOG_LEVEL'] = '2'  # 0=ALL, 1=INFO, 2=WARNING, 3=ERROR
os.environ['TF_ENABLE_ONEDNN_OPTS'] = '0'  # Disable oneDNN custom operations messages

# Suppress CUDA warnings if not using GPU
os.environ['CUDA_VISIBLE_DEVICES'] = '-1'  # Disable GPU (use CPU only)

# ═══════════════════════════════════════════════════════════
#  PROJECT PATHS
# ═══════════════════════════════════════════════════════════

# Project root directory
PROJECT_ROOT = Path(__file__).parent.parent
DATA_DIR = PROJECT_ROOT / 'data'
DATABASE_DIR = DATA_DIR / 'database'
FAISS_DIR = DATA_DIR / 'faiss_index'
UPLOADS_DIR = DATA_DIR / 'uploads'

# Ensure directories exist
DATABASE_DIR.mkdir(parents=True, exist_ok=True)
FAISS_DIR.mkdir(parents=True, exist_ok=True)
UPLOADS_DIR.mkdir(parents=True, exist_ok=True)

# ═══════════════════════════════════════════════════════════
#  DATABASE CONFIGURATION
# ═══════════════════════════════════════════════════════════

# Database type: 'sqlite' or 'postgresql'
DB_TYPE = os.getenv('DB_TYPE', 'sqlite')

# SQLite configuration
SQLITE_DB_PATH = os.getenv('SQLITE_DB_PATH', str(DATABASE_DIR / 'face_recognition.db'))

# PostgreSQL configuration
# SECURITY: No default credentials - must be set via environment variables
_postgres_user = os.getenv('POSTGRES_USER')
_postgres_password = os.getenv('POSTGRES_PASSWORD')

if DB_TYPE == 'postgresql':
    if not _postgres_user or not _postgres_password:
        raise ValueError(
            "SECURITY ERROR: PostgreSQL credentials must be set via environment variables!\n"
            "Set POSTGRES_USER and POSTGRES_PASSWORD before running.\n"
            "Never use default credentials in production."
        )

POSTGRES_CONFIG = {
    'host': os.getenv('POSTGRES_HOST', 'localhost'),
    'port': int(os.getenv('POSTGRES_PORT', '5432')),
    'database': os.getenv('POSTGRES_DB', 'face_recognition'),
    'user': _postgres_user,
    'password': _postgres_password,
}

# ═══════════════════════════════════════════════════════════
#  FACE DETECTION CONFIGURATION
# ═══════════════════════════════════════════════════════════

# Minimum confidence threshold for face detection (0.0 - 1.0)
MIN_FACE_CONFIDENCE = float(os.getenv('MIN_FACE_CONFIDENCE', '0.75'))

# Thumbnail size (width, height) in pixels
THUMBNAIL_SIZE = (144, 144)  # Optimized for avatar display

# JPEG quality for thumbnails (1-100)
THUMBNAIL_JPEG_QUALITY = 85
THUMBNAIL_QUALITY = THUMBNAIL_JPEG_QUALITY  # Alias for backward compatibility

# Minimum face size (width, height) in pixels
# Note: Images must be at least 3x this size for reliable detection
MIN_FACE_SIZE = (20, 20)

# Face detector: 'mtcnn' (only MTCNN supported currently)
FACE_DETECTOR = 'mtcnn'

# ═══════════════════════════════════════════════════════════
#  EMBEDDING CONFIGURATION
# ═══════════════════════════════════════════════════════════

# Embedding model: 'facenet' (only FaceNet supported currently)
EMBEDDING_MODEL = 'facenet'

# Embedding dimensions
EMBEDDING_DIM = 512  # FaceNet produces 512-dimensional embeddings
EMBEDDING_DIMENSIONS = EMBEDDING_DIM  # Alias for backward compatibility

# ═══════════════════════════════════════════════════════════
#  FAISS CONFIGURATION
# ═══════════════════════════════════════════════════════════

# FAISS index file path
FAISS_INDEX_PATH = os.getenv('FAISS_INDEX_PATH', str(FAISS_DIR / 'faiss_index.bin'))

# FAISS index type: 'flat' (exact) or 'ivf' (approximate)
FAISS_INDEX_TYPE = os.getenv('FAISS_INDEX_TYPE', 'flat')

# For IVF index: number of clusters
FAISS_IVF_CLUSTERS = int(os.getenv('FAISS_IVF_CLUSTERS', '100'))

# Distance metric: 'L2' (Euclidean) or 'IP' (cosine similarity)
FAISS_METRIC = os.getenv('FAISS_METRIC', 'L2')

# Similarity threshold for search results
FAISS_SIMILARITY_THRESHOLD = float(os.getenv('FAISS_SIMILARITY_THRESHOLD', '0.60'))

# Top K results to return
TOP_K_RESULTS = int(os.getenv('TOP_K_RESULTS', '50'))

# ═══════════════════════════════════════════════════════════
#  SCRAPING CONFIGURATION
# ═══════════════════════════════════════════════════════════

# Maximum concurrent download workers
MAX_WORKERS = int(os.getenv('MAX_WORKERS', '5'))

# Minimum seconds between requests to same domain
RATE_LIMIT_SECONDS = float(os.getenv('RATE_LIMIT_SECONDS', '0.2'))

# Seconds to wait for JavaScript to load page
PAGE_LOAD_WAIT_SECONDS = int(os.getenv('PAGE_LOAD_WAIT_SECONDS', '5'))

# Number of progressive scrolls to trigger lazy-loading
SCROLL_COUNT = int(os.getenv('SCROLL_COUNT', '5'))

# Delay between scrolls (seconds)
SCROLL_DELAY = float(os.getenv('SCROLL_DELAY', '1.5'))

# Run browser in headless mode
HEADLESS_BROWSER = os.getenv('HEADLESS_BROWSER', 'true').lower() == 'true'
SELENIUM_HEADLESS = HEADLESS_BROWSER  # Alias

# User agent string
USER_AGENT = "OSINT-Privacy-Scanner/2.0 (+https://github.com/privacy-scanner)"
SCRAPER_USER_AGENT = USER_AGENT  # Alias

# Request timeout in seconds
REQUEST_TIMEOUT = 20

# Request delay (seconds)
REQUEST_DELAY = RATE_LIMIT_SECONDS

# Maximum retries for failed requests
MAX_RETRIES = 3

# Maximum images per site
MAX_IMAGES_PER_SITE = int(os.getenv('MAX_IMAGES_PER_SITE', '1000'))

# Image file extensions to look for
IMAGE_EXTENSIONS = ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp', '.avif']

# Selenium specific settings
SELENIUM_TIMEOUT = PAGE_LOAD_WAIT_SECONDS
SELENIUM_SCROLL_PAUSE = SCROLL_DELAY

# ═══════════════════════════════════════════════════════════
#  ADVANCED IMAGE DETECTION
# ═══════════════════════════════════════════════════════════

# Enable CSS background-image detection
DETECT_CSS_BACKGROUNDS = os.getenv('DETECT_CSS_BACKGROUNDS', 'true').lower() == 'true'

# Enable link-to-image detection
DETECT_LINKED_IMAGES = os.getenv('DETECT_LINKED_IMAGES', 'true').lower() == 'true'

# Enable SVG image detection
DETECT_SVG_IMAGES = os.getenv('DETECT_SVG_IMAGES', 'true').lower() == 'true'

# Image URL validation regex
IMAGE_URL_PATTERN = r'(?:([^:\/?#]+):)?(?:\/\/([^\/?#]*))?([^?#]*\.(?:bmp|gif|ico|jfif|jpe?g|png|svg|tiff?|webp|avif))(?:\?([^#]*))?(?:#(.*))?'

# ═══════════════════════════════════════════════════════════
#  RE-SCRAPING CONFIGURATION
# ═══════════════════════════════════════════════════════════

# Days before considering a website "stale"
RESCRAPE_AFTER_DAYS = int(os.getenv('RESCRAPE_AFTER_DAYS', '30'))

# Automatic re-scraping settings
AUTO_RESCRAPE_ENABLED = os.getenv('AUTO_RESCRAPE_ENABLED', 'true').lower() == 'true'
AUTO_RESCRAPE_INTERVAL_DAYS = int(os.getenv('AUTO_RESCRAPE_INTERVAL_DAYS', '14'))
AUTO_RESCRAPE_TIME = os.getenv('AUTO_RESCRAPE_TIME', '23:00')
AUTO_RESCRAPE_MAX_WEBSITES = int(os.getenv('AUTO_RESCRAPE_MAX_WEBSITES', '50'))
AUTO_RESCRAPE_TIMEOUT_HOURS = int(os.getenv('AUTO_RESCRAPE_TIMEOUT_HOURS', '4'))

# ═══════════════════════════════════════════════════════════
#  LOGGING CONFIGURATION
# ═══════════════════════════════════════════════════════════

# Log level: DEBUG, INFO, WARNING, ERROR, CRITICAL
LOG_LEVEL = os.getenv('LOG_LEVEL', 'INFO')

# Log format
LOG_FORMAT = '%(asctime)s [%(levelname)s] %(name)s: %(message)s'

# ═══════════════════════════════════════════════════════════
#  SEARCH CONFIGURATION
# ═══════════════════════════════════════════════════════════

# Default number of search results to return
DEFAULT_SEARCH_RESULTS = 50

# Minimum similarity threshold for matches
MIN_SIMILARITY_THRESHOLD = float(os.getenv('MIN_SIMILARITY_THRESHOLD', '0.60'))

# ═══════════════════════════════════════════════════════════
#  CLUSTERING CONFIGURATION
# ═══════════════════════════════════════════════════════════

# Face matching threshold for clustering
FACE_MATCH_THRESHOLD = float(os.getenv('FACE_MATCH_THRESHOLD', '0.6'))

# Minimum number of faces to form a cluster
MIN_CLUSTER_SIZE = int(os.getenv('MIN_CLUSTER_SIZE', '2'))
