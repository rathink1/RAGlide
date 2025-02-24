# app/database/chromadb.py
import chromadb
from app.config import settings
import logging

logger = logging.getLogger(__name__)

class ChromaDBManager:
    def __init__(self):
        # Updated to use Client instead of PersistentClient
        self.client = chromadb.Client(
            chromadb.Settings(
                chroma_db_impl="duckdb+parquet",
                persist_directory=settings.DATABASE_PATH
            )
        )
        
        try:
            self.collection = self.client.get_collection("paragliding_sites")
        except Exception:
            self.collection = self.client.create_collection(
                name="paragliding_sites",
                metadata={"hnsw:space": "cosine"}
            )
    
    def add_documents(self, documents: list, embeddings: list, metadatas: list, ids: list):
        try:
            self.collection.add(
                documents=documents,
                embeddings=embeddings,
                metadatas=metadatas,
                ids=ids
            )
        except Exception as e:
            logger.error(f"Error adding documents to ChromaDB: {str(e)}")
            raise
    
    def query(self, query_texts: list, n_results: int = 10, where: dict = None):
        try:
            return self.collection.query(
                query_texts=query_texts,
                n_results=n_results,
                where=where
            )
        except Exception as e:
            logger.error(f"Error querying ChromaDB: {str(e)}")
            raise

# Optional: Add a function to check database health
def check_database():
    try:
        manager = ChromaDBManager()
        # Try a simple query to verify the database is working
        manager.query(query_texts=["test"], n_results=1)
        return True, "ChromaDB is working correctly"
    except Exception as e:
        return False, f"ChromaDB error: {str(e)}"