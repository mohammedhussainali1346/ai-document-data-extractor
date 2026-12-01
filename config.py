"""Project configuration loaded from the local .env file."""
from pathlib import Path
from dotenv import load_dotenv
import os

PROJECT_DIR = Path(__file__).resolve().parent
load_dotenv(PROJECT_DIR / ".env")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
TESSERACT_PATH = Path(r"C:\Program Files\Tesseract-OCR\tesseract.exe")
POPLER_PATH = Path(r"C:\Users\dell\Downloads\Release-26.09.0-0\poppler-26.09.0\Library\bin")
