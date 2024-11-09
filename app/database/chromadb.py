from chromadb import PersistentClient, Collection
from app.config import settings

class ChromaDBManager:
    def __init__(self):
        self.client = PersistentClient(path=settings.DATABASE_PATH)
        self.collection = self.client.get_or_create_collection(
            name="paragliding_sites",
            metadata={"hnsw:space": "cosine"}
        )
    
    def add_documents(self, documents: list, embeddings: list, metadatas: list, ids: list):
        return self.collection.add(
            documents=documents,
            embeddings=embeddings,
            metadatas=metadatas,
            ids=ids
        )
    
    def query(self, query_texts: list, n_results: int = 10, where: dict = None):
        return self.collection.query(
            query_texts=query_texts,
            n_results=n_results,
            where=where
        )
