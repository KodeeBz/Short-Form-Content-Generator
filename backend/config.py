import os
from dotenv import load_dotenv

load_dotenv()

# Only Groq needs an API key (free at https://console.groq.com/keys)
GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

# Pollinations.ai (images) - NO API key needed
# Edge-TTS (voice) - NO API key needed

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "output")
TEMP_DIR = os.path.join(os.path.dirname(__file__), "temp")

os.makedirs(OUTPUT_DIR, exist_ok=True)
os.makedirs(TEMP_DIR, exist_ok=True)
