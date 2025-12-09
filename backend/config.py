import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Paths
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "professors.db"

# Database
DATABASE_URL = f"sqlite:///{DB_PATH}"

# SSO Credentials (IITB)
SSO_EMAIL = os.getenv("SSO_EMAIL", "")  # Your .iitb.ac.in email
SSO_PASSWORD = os.getenv("SSO_PASSWORD", "")  # Your IITB password

# SMTP Configuration (IITB Mail Server)
SMTP_SERVER = os.getenv("SMTP_SERVER", "smtp-auth.iitb.ac.in")
SMTP_PORT = int(os.getenv("SMTP_PORT", "587"))  # TLS port
SMTP_USE_TLS = os.getenv("SMTP_USE_TLS", "True").lower() == "true"

# App Config
APP_NAME = "Cold Mailing App"
DEBUG = os.getenv("DEBUG", "True").lower() == "true"

# LDAP Configuration (IITB SSO)
LDAP_SERVER = os.getenv("LDAP_SERVER", "ldap://ldap.iitb.ac.in")
LDAP_BASE_DN = os.getenv("LDAP_BASE_DN", "ou=People,dc=iitb,dc=ac,dc=in")
LDAP_SEARCH_FILTER = os.getenv("LDAP_SEARCH_FILTER", "(uid={username})")

# JWT Configuration
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "your-secret-key-change-this-in-production-use-openssl-rand-hex-32")
JWT_ALGORITHM = "HS256"
JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "1440"))  # 24 hours

# Sender Info (for email signature)
SENDER_NAME = os.getenv("SENDER_NAME", "Your Name")
SENDER_ROLL_NO = os.getenv("SENDER_ROLL_NO", "")
SENDER_DEPARTMENT = os.getenv("SENDER_DEPARTMENT", "")
SENDER_PHONE = os.getenv("SENDER_PHONE", "")
