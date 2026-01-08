import os

# Ollama Models
RESEARCH_MODEL = "llama3.1:latest"  # Usage availability check passed
WRITER_MODEL = "llama3.1:latest"    # Usage availability check passed

# Browser Settings
HEADLESS = False  # Set to True for production
USER_DATA_DIR = os.path.expanduser("~/.config/google-chrome/Default") # Adjust as needed for user's system

# Sender Info
# Sender Info
SENDER_EMAIL = "put your email here "
GMAIL_APP_PASSWORD = "put your password here 16 digit"

# Search Settings
MAX_SEARCH_RESULTS = 3

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "job_outreach.db")
