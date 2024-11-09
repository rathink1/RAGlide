import openai
from app.config import settings
from app.database.chromadb import ChromaDBManager
from app.services.embedding_service import EmbeddingService
from typing import List, Dict
import redis
import json
from geopy.distance import geodesic

openai.api_key = settings.OPENAI_API_KEY

class QueryService:
    def __init__(self):
        self.db = ChromaDBManager()
        self.embedding_service = EmbeddingService()
        self.redis = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            decode_responses=True
        )
    
    def generate_response(self, query: str, context: str) -> str:
        prompt = f"""You are a knowledgeable paragliding expert. Answer the following question using the provided context.
        Focus on safety and provide relevant details about conditions and requirements when applicable.
        
        Question: {query}
        Context: {context}
        """
        
        response = openai.ChatCompletion.create(
            model="gpt-4",
            messages=[
                {"role": "system", "content": "You are a paragliding expert assistant."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
    
    def filter_by_location(self, results: Dict, location: Dict, max_distance: float) -> List[int]:
        valid_indices = []
        for i, metadata in enumerate(results['metadatas'][0]):
            site_location = (metadata['latitude'], metadata['longitude'])
            query_coords = (location['lat'], location['lon'])
            distance = geodesig(site_location, query_coords).kilometers
            if distance <= max_distance:
                valid_indices.append(i)
        return valid_indices