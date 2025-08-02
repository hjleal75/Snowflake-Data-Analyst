"""
LLM module for Snowflake Data Analyst Agent
Handles LLM interactions using langchain-groq
"""

import os
import logging
from typing import Optional
from langchain_groq import ChatGroq
from langchain.schema import HumanMessage, SystemMessage

logger = logging.getLogger(__name__)

class LLMHandler:
    """Handles LLM interactions using langchain-groq"""
    
    def __init__(self, model_name: str = "llama3-70b-8192"):
        self.model_name = model_name
        self.llm = ChatGroq(
            groq_api_key=os.getenv('GROQ_API_KEY'),
            model_name=model_name
        )
        logger.info(f"Initialized LLM with model: {model_name}")
    
    def generate_response(self, prompt: str, system_message: Optional[str] = None, 
                         max_tokens: int = 500) -> str:
        """Generate a response from the LLM"""
        try:
            messages = []
            
            if system_message:
                messages.append(SystemMessage(content=system_message))
            
            messages.append(HumanMessage(content=prompt))
            
            response = self.llm.invoke(messages, max_tokens=max_tokens)
            return response.content.strip()
            
        except Exception as e:
            logger.error(f"Error generating LLM response: {e}")
            raise
    
    def test_connection(self) -> bool:
        """Test if the LLM connection is working"""
        try:
            response = self.generate_response(
                "Hello, this is a test message.",
                max_tokens=10
            )
            return bool(response)
        except Exception as e:
            logger.error(f"LLM connection test failed: {e}")
            return False
    
    def get_model_info(self) -> dict:
        """Get information about the current model"""
        return {
            "model_name": self.model_name,
            "provider": "groq",
            "connection_status": self.test_connection()
        } 