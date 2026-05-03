"""
Utility functions for rate limiting and request handling
"""
import time
import random
from functools import wraps
from fake_useragent import UserAgent

class RateLimiter:
    """Rate limiter for API/crawler requests"""
    
    def __init__(self, calls_per_second=1):
        self.calls_per_second = calls_per_second
        self.min_interval = 1.0 / calls_per_second
        self.last_call = 0
    
    def wait(self):
        """Wait if necessary to respect rate limit"""
        elapsed = time.time() - self.last_call
        if elapsed < self.min_interval:
            time.sleep(self.min_interval - elapsed)
        self.last_call = time.time()


def rate_limit(calls_per_second=1):
    """
    Decorator to rate limit function calls
    
    Args:
        calls_per_second: Maximum number of calls per second
    """
    limiter = RateLimiter(calls_per_second)
    
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            limiter.wait()
            return func(*args, **kwargs)
        return wrapper
    return decorator


def retry_on_failure(max_retries=3, delay=1, backoff=2):
    """
    Decorator to retry function on failure
    
    Args:
        max_retries: Maximum number of retry attempts
        delay: Initial delay between retries (seconds)
        backoff: Multiplier for delay after each retry
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            attempts = 0
            current_delay = delay
            
            while attempts < max_retries:
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    attempts += 1
                    if attempts >= max_retries:
                        raise
                    
                    print(f"Attempt {attempts} failed: {str(e)}. Retrying in {current_delay}s...")
                    time.sleep(current_delay)
                    current_delay *= backoff
            
        return wrapper
    return decorator


class UserAgentRotator:
    """Rotate user agents for requests"""
    
    def __init__(self):
        self.ua = UserAgent()
    
    def get_random(self):
        """Get a random user agent string"""
        return self.ua.random
    
    def get_chrome(self):
        """Get Chrome user agent"""
        return self.ua.chrome
    
    def get_firefox(self):
        """Get Firefox user agent"""
        return self.ua.firefox


def get_random_headers():
    """
    Generate random HTTP headers
    
    Returns:
        Dictionary of HTTP headers
    """
    ua_rotator = UserAgentRotator()
    
    headers = {
        'User-Agent': ua_rotator.get_random(),
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.5',
        'Accept-Encoding': 'gzip, deflate',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1'
    }
    
    return headers


def random_delay(min_seconds=1, max_seconds=5):
    """
    Add a random delay to avoid detection
    
    Args:
        min_seconds: Minimum delay in seconds
        max_seconds: Maximum delay in seconds
    """
    delay = random.uniform(min_seconds, max_seconds)
    time.sleep(delay)
