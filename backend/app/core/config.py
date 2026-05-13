from pathlib import Path

BASE_DIR = Path(__file__).resolve().parents[2]
DATA_DIR = BASE_DIR / 'data'
DATA_FILE = DATA_DIR / '1.json'
DATABASE_FILE = DATA_DIR / 'analysis.sqlite3'
UPLOADS_DIR = DATA_DIR / 'uploads'
MEDIA_DIR = DATA_DIR / 'media'
SOURCE_FRAME_FILE = MEDIA_DIR / 'source_frame.jpg'
