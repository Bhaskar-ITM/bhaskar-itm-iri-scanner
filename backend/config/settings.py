import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
SCANS_DIR = BASE_DIR / "scans"
SCANS_DIR.mkdir(exist_ok=True)

# PostgreSQL Configuration
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "postgres")
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_PORT = os.getenv("DB_PORT", "5432")
DB_NAME = os.getenv("DB_NAME", "iri_scanner")

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

CORS_ORIGINS = ["http://localhost:5173", "https://yourdomain.com"]

SCAN_TIMEOUT = 7200
MAX_PARALLELISM = 750

SCAN_COMMANDS = {
    "ssl_enum": ("SSL Cipher Enumeration", ["nmap", "-sV", "--script", "ssl-enum-ciphers"]),
    "brute": ("Brute Force Test", ["nmap", "-Pn", "--script", "brute"]),
    "slowloris": ("HTTP Slowloris Check", ["nmap", "--max-parallelism", str(MAX_PARALLELISM), "-Pn", "--script", "http-slowloris"]),
    "dos": ("DoS Vulnerability Scan", ["nmap", "--script", "dos"]),
    "vuln_exploit": ("Vulnerability & Exploit Scan", ["nmap", "-Pn", "--script", "vuln,exploit"]),
    "aggressive": ("Aggressive Scan", ["nmap", "-T4", "-A", "-v"]),
}
