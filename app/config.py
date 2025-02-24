import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    PROJECT_NAME = "Paragliding RAG System"
    VERSION = "1.0.0"
    API_V1_STR = "/api/v1"
    
    #OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
    
    # Local llama3.1 Settings
    LLM_MODEL = os.getenv("LLM_MODEL", "llama3.1")
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    
    # Local llama3.1 Parameters
    LLM_PARAMS = {
        "temperature": 0.7,  # Good balance between creativity and accuracy
        "top_p": 0.9,       # Maintains good response diversity
        "top_k": 40,        # Helps with focused responses
        "num_ctx": 4096,    # Large context window for better comprehension
        "num_thread": 8     # Optimized for M2 Pro
    }
    
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    DATABASE_PATH = os.getenv("DATABASE_PATH", "./data/paragliding_db")

settings = Settings()