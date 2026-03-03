import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')
    SQLALCHEMY_DATABASE_URI = os.getenv('DATABASE_URL', f'sqlite:///{BASE_DIR}/scanner.db')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SCANS_DIR = BASE_DIR / 'scans'
    
    def __init__(self):
        self.SCANS_DIR.mkdir(exist_ok=True)
