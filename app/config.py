import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME = "Paragliding RAG System"
    VERSION = "1.0.0"
    API_V1_STR = "/api/v1"
    
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    DATABASE_PATH = os.getenv("DATABASE_PATH", "./data/paragliding_db")

settings = Settings()