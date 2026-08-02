import os
from dotenv import load_dotenv

load_dotenv()

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

LLM_MODEL = os.getenv("LLM_MODEL", "gemini-3.5-flash")

EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL")
EMBEDDING_BATCH_SIZE = int(os.getenv("EMBEDDING_BATCH_SIZE", "32"))

CHROMA_DB_PATH = os.getenv("CHROMA_DB_PATH")

DATABASE_PATH = os.getenv("DATABASE_PATH")