import logging
from logging.handlers import RotatingFileHandler
import builtins

# Set up logging configuration
log_formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')

log_file = '/opt/yt-trans-bible-search/app.log'

file_handler = RotatingFileHandler(log_file, maxBytes=5*1024*1024, backupCount=5)  # 5 MB per file, 5 backups
file_handler.setFormatter(log_formatter)

console_handler = logging.StreamHandler()
console_handler.setFormatter(log_formatter)

logging.basicConfig(level=logging.DEBUG,  # Set the logging level
                    handlers=[file_handler, console_handler])

logger = logging.getLogger(__name__)

# Save the original print function
original_print = builtins.print

# Redefine print to use logging
def print(*args, **kwargs):
    # Call the original print function
    original_print(*args, **kwargs)
    # Log the message
    logger.info(' '.join(map(str, args)))

# Ensure the redefined print function is used globally
builtins.print = print

def log_example_messages():
    print("This is a print statement")
    logger.debug("This is a debug message")
    logger.info("This is an info message")
    logger.warning("This is a warning message")
    logger.error("This is an error message")
    logger.critical("This is a critical message")
