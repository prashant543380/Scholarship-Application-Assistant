
import os
from pathlib import Path
from dotenv import load_dotenv
from google import genai

# Load environment variables
BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

# Get Gemini API key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API key not found in .env")

# Connect to Gemini
client = genai.Client(api_key=api_key)

# Send test request
response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Introduce yourself as a friendly Scholarship Application Assistant. Reply in simple English."
)

# Display response
print("\nGemini AI Response:")
print(response.text)
