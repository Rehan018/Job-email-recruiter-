import logging
import sqlite3
import os
from datetime import datetime

# Configure logging - use absolute path for reliability
PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOG_DIR = os.path.join(PROJECT_ROOT, 'data')
LOG_FILE = os.path.join(LOG_DIR, 'agent.log')
DB_FILE = os.path.join(LOG_DIR, 'agent_history.db')

# Ensure log directory exists
os.makedirs(LOG_DIR, exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)

logger = logging.getLogger('email_agent')

def init_db():
    """Initialize SQLite database for tracking sent emails."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS email_log (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            email TEXT NOT NULL,
            subject TEXT,
            status TEXT,
            timestamp TEXT,
            error TEXT
        )
    ''')
    conn.commit()
    conn.close()

def log_email(company: str, email: str, subject: str, status: str, error: str = None):
    """Log an email send attempt to the database."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        INSERT INTO email_log (company, email, subject, status, timestamp, error)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (company, email, subject, status, datetime.now().isoformat(), error))
    conn.commit()
    conn.close()

def was_email_sent(company: str, email: str) -> bool:
    """Check if an email was already sent to this company/email combo."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute('''
        SELECT COUNT(*) FROM email_log 
        WHERE company = ? AND email = ? AND status = 'completed'
    ''', (company, email))
    count = cursor.fetchone()[0]
    conn.close()
    return count > 0

# Initialize DB on module load
init_db()
