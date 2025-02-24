class OllamaService:
    def __init__(self):
        self.base_url = settings.OLLAMA_BASE_URL
        self.model = settings.LLM_MODEL
        self.params = settings.LLM_PARAMS
    
    async def generate_response(self, prompt: str, context: str = None) -> str:
        try:
            full_prompt = f"""[INST] You are a paragliding expert assistant. Use the provided context to answer questions accurately and safely.
            Focus on:
            1. Safety considerations
            2. Weather and conditions
            3. Pilot skill requirements
            4. Site-specific details
            
            Context: {context}
            
            Question: {prompt} [/INST]"""
            
            url = f"{self.base_url}/api/generate"
            payload = {
                "model": self.model,
                "prompt": full_prompt,
                "stream": False,
                **self.params
            }
            
            response = requests.post(url, json=payload)
            response.raise_for_status()
            
            return response.json().get('response', '')
            
        except Exception as e:
            logger.error(f"Error generating response from Ollama: {str(e)}")
            return "Sorry, I couldn't generate a response at this time."
    
    async def generate_questions(self, query: str) -> list:
        try:
            prompt = f"""[INST] Generate three additional focused questions related to this paragliding query. 
            Make them specific and safety-oriented.
            Output only the questions, one per line.
            Query: {query} [/INST]"""
            
            response = await self.generate_response(prompt)
            return [q.strip() for q in response.split('\n') if q.strip()][:3]
        except Exception as e:
            logger.error(f"Error generating questions: {str(e)}")
            return []