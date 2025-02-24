# import openai
from app.config import settings
from app.database.chromadb import ChromaDBManager
from app.services.embedding_service import EmbeddingService
from app.services.llm_service import OllamaService
from typing import List, Dict
import redis
import json
from geopy.distance import geodesic

# openai.api_key = settings.OPENAI_API_KEY

# class QueryService:
#     def __init__(self):
#         self.db = ChromaDBManager()
#         self.embedding_service = EmbeddingService()
#         self.redis = redis.Redis(
#             host=settings.REDIS_HOST,
#             port=settings.REDIS_PORT,
#             decode_responses=True
#         )
    
#     def generate_response(self, query: str, context: str) -> str:
#         prompt = f"""You are a knowledgeable paragliding expert. Answer the following question using the provided context.
#         Focus on safety and provide relevant details about conditions and requirements when applicable.
        
#         Question: {query}
#         Context: {context}
#         """
        
#         response = openai.ChatCompletion.create(
#             model="gpt-4",
#             messages=[
#                 {"role": "system", "content": "You are a paragliding expert assistant."},
#                 {"role": "user", "content": prompt}
#             ]
#         )
#         return response.choices[0].message.content
    
#     def filter_by_location(self, results: Dict, location: Dict, max_distance: float) -> List[int]:
#         valid_indices = []
#         for i, metadata in enumerate(results['metadatas'][0]):
#             site_location = (metadata['latitude'], metadata['longitude'])
#             query_coords = (location['lat'], location['lon'])
#             distance = geodesig(site_location, query_coords).kilometers
#             if distance <= max_distance:
#                 valid_indices.append(i)
#         return valid_indices

class QueryService:
    def __init__(self):
        self.db = ChromaDBManager()
        self.embedding_service = EmbeddingService()
        self.llm_service = OllamaService()
        self.redis = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            decode_responses=True
        )
    
    async def generate_response(self, query: str, context: str) -> str:
        """Generate response using local LLM"""
        prompt = f"""You are a knowledgeable paragliding expert. Answer the following question using the provided context.
        Focus on safety and provide relevant details about conditions and requirements when applicable.
        If the information seems incomplete or if there are important safety considerations not mentioned in the context,
        make sure to point that out.

        Question: {query}
        Context: {context}
        """
        
        return await self.llm_service.generate_response(prompt)
    
    async def query_sites(self, request) -> dict:
        """Query sites with LLM-enhanced processing"""
        try:
            # Generate additional questions for better retrieval
            additional_questions = await self.llm_service.generate_questions(request.query)
            all_queries = [request.query] + additional_questions
            
            # Query ChromaDB
            results = self.db.query(
                query_texts=all_queries,
                n_results=request.n_results
            )
            
            # Process results
            documents = results['documents'][0]
            metadatas = results['metadatas'][0]
            distances = results['distances'][0]
            
            # Generate context for LLM
            context = "\n".join([
                f"Site: {meta['site_name']}\n"
                f"Elevation: {meta['elevation']}m\n"
                f"Wind Directions: {meta['wind_direction']}\n"
                f"Content: {doc}\n"
                for doc, meta in zip(documents[:5], metadatas[:5])
            ])
            
            # Generate response using Ollama
            answer = await self.generate_response(request.query, context)
            
            return {
                "answer": answer,
                "sites": [{
                    "site_name": meta["site_name"],
                    "location": {
                        "lat": meta["latitude"],
                        "lon": meta["longitude"]
                    },
                    "elevation": meta["elevation"],
                    "wind_direction": meta["wind_direction"].split(","),
                    "difficulty_level": meta["difficulty_level"],
                    "content": doc,
                    "relevance_score": 1 - dist
                } for doc, meta, dist in zip(documents, metadatas, distances)]
            }
            
        except Exception as e:
            raise Exception(f"Error querying sites: {str(e)}")