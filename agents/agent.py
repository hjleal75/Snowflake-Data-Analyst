"""
Snowflake Data Analyst Agent - Main Agent Module
Orchestrates the modular components for data analysis
"""

import os
import logging
from typing import Dict, Any, Optional

from .llm import LLMHandler
from .graph import SnowflakeGraph
from db.connectors import SnowflakeConnector

logger = logging.getLogger(__name__)

class SnowflakeAgent:
    """Main Snowflake data analyst agent"""
    
    def __init__(self):
        self.llm_handler = LLMHandler()
        self.snowflake_connector = SnowflakeConnector()
        self.graph = SnowflakeGraph(self.llm_handler, self.snowflake_connector)
    
    async def process_query(self, client_id: str, portfolio_id: Optional[str], 
                          user_query: str) -> Dict[str, Any]:
        """Process a user query through the agent workflow"""
        try:
            logger.info(f"Processing query for client {client_id}, portfolio {portfolio_id}")
            
            # Process the query through the graph workflow
            result = await self.graph.process_query(client_id, portfolio_id, user_query)
            
            return result
            
        except Exception as e:
            logger.error(f"Error in process_query: {e}")
            return {
                "error": f"Failed to process query: {e}",
                "client_id": client_id,
                "portfolio_id": portfolio_id,
                "user_query": user_query
            }
    
    def test_connections(self) -> Dict[str, bool]:
        """Test both Groq and Snowflake connections"""
        results = {}
        
        # Test Groq connection
        results["groq"] = self.llm_handler.test_connection()
        
        # Test Snowflake connection
        results["snowflake"] = self.snowflake_connector.test_connection()
        
        return results
    
    def close(self):
        """Close all connections"""
        self.snowflake_connector.close_connection()
        logger.info("Snowflake agent connections closed") 