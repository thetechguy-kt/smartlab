# ============================================
# SmartLab Auth Server Configuration
# ============================================

# Flask secret key (must be long and random)
SECRET_KEY = "k9m2x7v4b1c8n6p3a5s0d8f2h7j1q4w6e9r3t5y"

# --------------------------------------------
# Server Settings
# --------------------------------------------

AUTH_HOST = "0.0.0.0"
AUTH_PORT = 80

# --------------------------------------------
# Dashboard (SmartLab Server)
# --------------------------------------------

DASHBOARD_IP = "192.168.88.141"
DASHBOARD_PORT = 8081

DASHBOARD_URL = f"http://{DASHBOARD_IP}:{DASHBOARD_PORT}"

# --------------------------------------------
# MySQL Database
# --------------------------------------------

DB_HOST = "127.0.0.1"
DB_PORT = 3306
DB_USER = "root"
DB_PASSWORD = "admin123@K"
DB_NAME = "smartlab"

# --------------------------------------------
# Session Settings
# --------------------------------------------

SESSION_TIMEOUT_MINUTES = 30

# Only one login per teacher
SINGLE_SESSION_ONLY = True

# --------------------------------------------
# App Info
# --------------------------------------------

APP_NAME = "SmartLab Auth Server"