import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/whatsapp_agent")
WAHA_BASE_URL = os.getenv("WAHA_BASE_URL", "http://localhost:3000")
WAHA_SESSION = os.getenv("WAHA_SESSION", "default")
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")
MY_NUMBER = os.getenv("MY_NUMBER")
RATE_LIMIT_PER_HOUR = int(os.getenv("RATE_LIMIT_PER_HOUR", "15"))
STYLE_EXAMPLES_PATH = os.getenv("STYLE_EXAMPLES_PATH", "style_examples.md")
MAX_HISTORY = int(os.getenv("MAX_HISTORY", "15"))
KILL_SWITCH_KEYWORD = os.getenv("KILL_SWITCH_KEYWORD", "PAUSE_BOT")
WEBHOOK_SECRET = os.getenv("WEBHOOK_SECRET")
HOST = os.getenv("HOST", "0.0.0.0")
PORT = int(os.getenv("PORT", "8000"))
WAHA_API_KEY = os.getenv("WAHA_API_KEY")

# --- Anti-ban delay settings ---
DELAY_MIN_SECONDS = int(os.getenv("DELAY_MIN_SECONDS", "10"))
DELAY_MAX_SECONDS = int(os.getenv("DELAY_MAX_SECONDS", "35"))
LONG_PAUSE_PROBABILITY = float(os.getenv("LONG_PAUSE_PROBABILITY", "0.05"))
LONG_PAUSE_MIN_SECONDS = int(os.getenv("LONG_PAUSE_MIN_SECONDS", "120"))
LONG_PAUSE_MAX_SECONDS = int(os.getenv("LONG_PAUSE_MAX_SECONDS", "300"))