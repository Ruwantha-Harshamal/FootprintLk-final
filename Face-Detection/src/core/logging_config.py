"""
Logging Configuration for RP Scraper

Sets up comprehensive console and file logging with colored output
"""

import logging
import sys
from pathlib import Path

# ANSI color codes for console output
class LogColors:
    """ANSI color codes for pretty console logging"""
    RESET = '\033[0m'
    BOLD = '\033[1m'
    
    # Log level colors
    DEBUG = '\033[36m'      # Cyan
    INFO = '\033[32m'       # Green
    WARNING = '\033[33m'    # Yellow
    ERROR = '\033[31m'      # Red
    CRITICAL = '\033[35m'   # Magenta
    
    # Emoji/symbol colors
    SUCCESS = '\033[92m'    # Bright Green
    FAIL = '\033[91m'       # Bright Red
    PROCESS = '\033[94m'    # Bright Blue


class ColoredFormatter(logging.Formatter):
    """Custom formatter with colors for console output"""
    
    FORMATS = {
        logging.DEBUG: LogColors.DEBUG + '%(levelname)s' + LogColors.RESET + ' - %(name)s - %(message)s',
        logging.INFO: LogColors.INFO + '%(levelname)s' + LogColors.RESET + ' - %(message)s',
        logging.WARNING: LogColors.WARNING + '%(levelname)s' + LogColors.RESET + ' - %(message)s',
        logging.ERROR: LogColors.ERROR + '%(levelname)s' + LogColors.RESET + ' - %(name)s - %(message)s',
        logging.CRITICAL: LogColors.CRITICAL + '%(levelname)s' + LogColors.RESET + ' - %(name)s - %(message)s',
    }
    
    def format(self, record):
        log_fmt = self.FORMATS.get(record.levelno, '%(levelname)s - %(message)s')
        formatter = logging.Formatter(log_fmt, datefmt='%H:%M:%S')
        return formatter.format(record)


def setup_logging(log_level=None, log_file=None, enable_colors=True):
    """
    Configure logging for the application
    
    Args:
        log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
        log_file: Path to log file (optional, for file logging)
        enable_colors: Enable colored console output (default: True)
    """
    # Determine log level from config if not specified
    if log_level is None:
        try:
            from config import settings
            log_level = getattr(logging, settings.LOG_LEVEL.upper(), logging.INFO)
        except:
            log_level = logging.INFO
    
    # Configure root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(log_level)
    
    # Remove existing handlers
    for handler in root_logger.handlers[:]:
        root_logger.removeHandler(handler)
    
    # Console handler with colors
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(log_level)
    
    if enable_colors and sys.stdout.isatty():
        console_handler.setFormatter(ColoredFormatter())
    else:
        console_handler.setFormatter(
            logging.Formatter(
                '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
        )
    
    root_logger.addHandler(console_handler)
    
    # File handler (if log file specified)
    if log_file:
        log_path = Path(log_file)
        log_path.parent.mkdir(parents=True, exist_ok=True)
        
        file_handler = logging.FileHandler(log_file, encoding='utf-8')
        file_handler.setLevel(logging.DEBUG)  # Always log DEBUG to file
        file_handler.setFormatter(
            logging.Formatter(
                '%(asctime)s [%(levelname)s] %(name)s: %(message)s',
                datefmt='%Y-%m-%d %H:%M:%S'
            )
        )
        root_logger.addHandler(file_handler)
    
    # Suppress noisy third-party loggers
    logging.getLogger('selenium').setLevel(logging.WARNING)
    logging.getLogger('urllib3').setLevel(logging.WARNING)
    logging.getLogger('PIL').setLevel(logging.WARNING)
    logging.getLogger('tensorflow').setLevel(logging.ERROR)
    logging.getLogger('werkzeug').setLevel(logging.WARNING)
    logging.getLogger('apscheduler').setLevel(logging.INFO)
    logging.getLogger('faiss').setLevel(logging.WARNING)
    logging.getLogger('faiss.loader').setLevel(logging.WARNING)
    logging.getLogger('keras').setLevel(logging.ERROR)
    logging.getLogger('keras_facenet').setLevel(logging.WARNING)
    logging.getLogger('absl').setLevel(logging.ERROR)  # TensorFlow logging backend
    
    return root_logger


def get_logger(name):
    """
    Get a logger with the specified name
    
    Args:
        name: Logger name (usually __name__)
    
    Returns:
        Configured logger instance
    """
    return logging.getLogger(name)


# Convenience functions for common log patterns
def log_section(logger, title, char="=", length=70):
    """Log a section divider"""
    logger.info(char * length)
    logger.info(title)
    logger.info(char * length)


def log_success(logger, message):
    """Log a success message with emoji"""
    logger.info("✅ %s", message)


def log_error(logger, message, exception=None):
    """Log an error message with emoji"""
    logger.error("❌ %s", message)
    if exception:
        logger.exception("Exception details:")


def log_warning(logger, message):
    """Log a warning message with emoji"""
    logger.warning("⚠️  %s", message)


def log_info(logger, message):
    """Log an info message with emoji"""
    logger.info("ℹ️  %s", message)


def log_progress(logger, current, total, message=""):
    """Log progress"""
    percentage = (current / total * 100) if total > 0 else 0
    logger.info("📊 Progress: [%d/%d] (%.1f%%) %s", current, total, percentage, message)


# Initialize logging when module is imported
setup_logging()
