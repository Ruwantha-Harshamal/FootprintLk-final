# Scrapy settings for Privacy Risk Analyzer
BOT_NAME = 'privacy_risk_analyzer'

SPIDER_MODULES = ['src.crawlers']
NEWSPIDER_MODULE = 'src.crawlers'

# Tor Proxy Configuration - Force all requests through Tor
DOWNLOADER_MIDDLEWARES = {
    'scrapy.downloadermiddlewares.httpproxy.HttpProxyMiddleware': 750,
}

# Use Tor SOCKS5 proxy for .onion sites
HTTPPROXY_ENABLED = True

# Set default proxy for all requests
DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en',
}

# Enable HTTP proxy environment variable support
HTTP_PROXY = 'socks5h://127.0.0.1:9050'
HTTPS_PROXY = 'socks5h://127.0.0.1:9050'

# Obey robots.txt
ROBOTSTXT_OBEY = False

# Configure maximum concurrent requests
CONCURRENT_REQUESTS = 4
CONCURRENT_REQUESTS_PER_DOMAIN = 1

# Download delay
DOWNLOAD_DELAY = 3
RANDOMIZE_DOWNLOAD_DELAY = True

# Retry settings
RETRY_ENABLED = True
RETRY_TIMES = 3
DOWNLOAD_TIMEOUT = 180

# User Agent
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; rv:91.0) Gecko/20100101 Firefox/91.0'

# Cookies
COOKIES_ENABLED = False

# AutoThrottle
AUTOTHROTTLE_ENABLED = True
AUTOTHROTTLE_START_DELAY = 3
AUTOTHROTTLE_MAX_DELAY = 10
AUTOTHROTTLE_TARGET_CONCURRENCY = 2.0

# Logging
LOG_LEVEL = 'INFO'
