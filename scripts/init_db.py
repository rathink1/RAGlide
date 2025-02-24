# scripts/init_db.py
import os
import sys
import logging
from pathlib import Path

# Add the project root to Python path
project_root = Path(__file__).parent.parent
sys.path.append(str(project_root))

from app.database.chromadb import ChromaDBManager, check_database
from app.config import settings

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def init_database():
    """Initialize the database and verify it's working"""
    try:
        # Ensure database directory exists
        os.makedirs(settings.DATABASE_PATH, exist_ok=True)
        
        # Initialize ChromaDB
        logger.info("Initializing ChromaDB...")
        is_working, message = check_database()
        
        if is_working:
            logger.info("Database initialization successful!")
            logger.info(message)
            return True
        else:
            logger.error(f"Database initialization failed: {message}")
            return False
            
    except Exception as e:
        logger.error(f"Error during database initialization: {str(e)}")
        return False

if __name__ == "__main__":
    success = init_database()
    sys.exit(0 if success else 1)