import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

DATA_DIR = os.path.join(BASE_DIR, "data")
LOG_DIR = os.path.join(BASE_DIR, "logs")

CSV_FILE = os.path.join(DATA_DIR, "students.csv")
JSON_FILE = os.path.join(DATA_DIR, "students.json")
AUTH_DB_FILE = os.path.join(DATA_DIR, "accounts.sqlite3")
LOG_FILE = os.path.join(LOG_DIR, "app.log")

os.makedirs(DATA_DIR, exist_ok=True)
os.makedirs(LOG_DIR, exist_ok=True)