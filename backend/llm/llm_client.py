"""
Gemini LLM client for answer generation.
"""

from typing import Dict, List, Any, Optional
import logging
import google.generativeai as genai
from backend.config import settings
from backend.llm.prompt_templates import build_system_prompt, build_user_prompt

logger = logging.getLogger(__name__)


class GeminiClient:
    """
    Client for Google Gemini API.
    """
    
    def __init__(self):
        """Initialize Gemini client."""
        self.model = None
        self.configured = False
    
    def configure(self):
        """Configure Gemini API."""
        try:
            genai.configure(api_key=settings.gemini_api_key)
            self.model = genai.GenerativeModel(settings.gemini_model)
            self.configured = True
            logger.info(f"Gemini client configured with model: {settings.gemini_model}")
        except Exception as e:
            logger.error(f"Error configuring Gemini: {e}", exc_info=True)
            raise
    
    async def generate_answer(
        self,
        query: str,
        context_chunks: List[Dict[str, Any]],
        language: str = "en",
        deterministic: bool = False
    ) -> str:
        """
        Generate answer using Gemini LLM.
        
        Args:
            query: User's query
            context_chunks: Retrieved and reranked context chunks
            language: Detected language code
            deterministic: Use temperature=0 for deterministic output
        
        Returns:
            Generated answer with inline citations
        """
        if not self.configured:
            self.configure()
        
        try:
            # Build prompts
            system_prompt = build_system_prompt(language)
            user_prompt = build_user_prompt(query, context_chunks)
            
            # Combine prompts
            full_prompt = f"{system_prompt}\n\n{user_prompt}"
            
            # Set temperature
            temperature = (
                settings.llm_temperature_deterministic if deterministic
                else settings.llm_temperature_explanatory
            )
            
            # Generate response
            logger.info(f"Generating answer (temp={temperature}, lang={language})")
            
            response = self.model.generate_content(
                full_prompt,
                generation_config=genai.GenerationConfig(
                    temperature=temperature,
                    max_output_tokens=settings.llm_max_tokens,
                )
            )
            
            answer = response.text
            
            logger.info(f"Answer generated: {len(answer)} characters")
            
            return answer
            
        except Exception as e:
            logger.error(f"Error generating answer: {e}", exc_info=True)
            raise


# Global client instance
_client_instance: Optional[GeminiClient] = None


def get_llm_client() -> GeminiClient:
    """Get or create global LLM client instance."""
    global _client_instance
    if _client_instance is None:
        _client_instance = GeminiClient()
        _client_instance.configure()
    return _client_instance
