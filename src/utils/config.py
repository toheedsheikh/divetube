"""
Configuration management for DiveTube project.
Loads environment variables and provides configuration constants.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# ==================== PROJECT PATHS ====================
PROJECT_ROOT = Path(__file__).parent.parent.parent
DATA_DIR = PROJECT_ROOT / "data"
LOGS_DIR = PROJECT_ROOT / "logs"

# Create directories if they don't exist
DATA_DIR.mkdir(exist_ok=True)
LOGS_DIR.mkdir(exist_ok=True)

# Subdirectories
CHANNEL_INFO_DIR = DATA_DIR / "channel_info"
VIDEOS_DIR = DATA_DIR / "videos"
TRANSCRIPTS_DIR = DATA_DIR / "transcripts"
ANALYSIS_DIR = DATA_DIR / "analysis"

for directory in [CHANNEL_INFO_DIR, VIDEOS_DIR, TRANSCRIPTS_DIR, ANALYSIS_DIR]:
    directory.mkdir(exist_ok=True)

# ==================== ENVIRONMENT CONFIGURATION ====================
DEBUG = os.getenv('DEBUG', 'False').lower() == 'true'
ENVIRONMENT = os.getenv('ENVIRONMENT', 'development')

# ==================== API KEYS ====================
GEMINI_API_KEY = os.getenv('GEMINI_API_KEY')

# ==================== YOUTUBE SCRAPER CONFIG ====================
YOUTUBE_BASE_URL = "https://www.youtube.com"

# ==================== LOGGING CONFIG ====================
LOG_LEVEL = 'DEBUG' if DEBUG else 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
LOG_FILE = LOGS_DIR / 'divetube.log'

# ==================== DATA EXPORT CONFIG ====================
EXCEL_ENGINE = 'openpyxl'
CSV_ENCODING = 'utf-8'

# ==================== CONSTANTS ====================
CHANNEL_INFO_COLUMNS = [
    'Channel Name',
    'Description',
    'Subscriber Count',
    'Video Count',
    'Total Views',
    'Joined Date',
    'Channel URL',
    'Profile URL',
    'Email',
    'Website',
    'Instagram',
    'Twitter',
    'Scraped Date'
]

VIDEO_INFO_COLUMNS = [
    'Video Title',
    'Video Description',
    'Video URL',
    'Upload Date',
    'View Count',
    'Like Count',
    'Comment Count',
    'Duration',
    'Video ID',
    'Channel Name'
]
