import os

# Ollama Configuration
OLLAMA_BASE_URL = "http://localhost:11434"  # Use local Ollama instance
RESEARCH_MODEL = "llama3.1:latest"  # Local available model (8B)
WRITER_MODEL = "llama3.1:latest"    # Local available model (8B)

# Browser Settings
HEADLESS = False  # Set to True for production
USER_DATA_DIR = os.path.expanduser("~/.config/google-chrome/Default") # Adjust as needed for user's system

# Sender Info
# Sender Info
SENDER_EMAIL = "put your email here "
GMAIL_APP_PASSWORD = "put your password here 16 digit"

# Search Settings
MAX_SEARCH_RESULTS = 3

# Timeout Settings (in milliseconds for Playwright, seconds for SMTP)
# Increased from 30s to 60s to handle high-latency networks (150-200ms latency)
PLAYWRIGHT_TIMEOUT = 60000  # Browser page load timeout
SMTP_TIMEOUT = 30  # SMTP connection timeout in seconds

# Paths
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA_DIR = os.path.join(BASE_DIR, "data")
DB_PATH = os.path.join(DATA_DIR, "job_outreach.db")
