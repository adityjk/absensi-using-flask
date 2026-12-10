import os
from dotenv import load_dotenv

load_dotenv()

def _database_url():
    """SQLAlchemy 2 needs the 'postgresql://' scheme; hosting panels still hand out 'postgres://'."""
    url = os.environ.get('DATABASE_URL', '')
    if url.startswith('postgres://'):
        url = url.replace('postgres://', 'postgresql://', 1)
    return url or None


class Config:
    SQLALCHEMY_DATABASE_URI = _database_url()
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY')