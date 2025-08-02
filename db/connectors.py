"""
Connectors module for Snowflake Data Analyst Agent
Handles database connections and operations
"""

import os
import logging
import pandas as pd
import snowflake.connector
from typing import Optional

logger = logging.getLogger(__name__)

class SnowflakeConnector:
    """Handles Snowflake database connections and queries"""
    
    def __init__(self):
        self.conn = None
        self._connect()
    
    def _connect(self):
        """Establish connection to Snowflake"""
        try:
            self.conn = snowflake.connector.connect(
                user=os.getenv('SNOWFLAKE_USER'),
                password=os.getenv('SNOWFLAKE_PASSWORD'),
                account=os.getenv('SNOWFLAKE_ACCOUNT'),
                warehouse=os.getenv('SNOWFLAKE_WAREHOUSE'),
                database=os.getenv('SNOWFLAKE_DATABASE'),
                schema=os.getenv('SNOWFLAKE_SCHEMA')
            )
            logger.info("Successfully connected to Snowflake")
        except Exception as e:
            logger.error(f"Failed to connect to Snowflake: {e}")
            raise
    
    def execute_query(self, sql_query: str) -> pd.DataFrame:
        """Execute SQL query and return results as DataFrame"""
        try:
            if not self.conn:
                self._connect()
            
            cursor = self.conn.cursor()
            cursor.execute(sql_query)
            
            # Fetch results
            results = cursor.fetchall()
            columns = [desc[0] for desc in cursor.description]
            
            df = pd.DataFrame(results, columns=columns)
            cursor.close()
            
            return df
        except Exception as e:
            logger.error(f"Error executing query: {e}")
            raise
    
    def get_schema_info(self, client_id: str, portfolio_id: Optional[str] = None) -> str:
        """Get schema information for the client/portfolio"""
        try:
            schema_query = """
            SELECT 
                TABLE_NAME,
                COLUMN_NAME,
                DATA_TYPE,
                IS_NULLABLE
            FROM INFORMATION_SCHEMA.COLUMNS 
            WHERE TABLE_SCHEMA = CURRENT_SCHEMA()
            ORDER BY TABLE_NAME, ORDINAL_POSITION
            """
            
            df = self.execute_query(schema_query)
            return df.to_string()
        except Exception as e:
            logger.error(f"Error getting schema info: {e}")
            return "Unable to retrieve schema information"
    
    def test_connection(self) -> bool:
        """Test if the connection is working"""
        try:
            if not self.conn:
                self._connect()
            
            cursor = self.conn.cursor()
            cursor.execute("SELECT 1")
            cursor.close()
            return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
    
    def close_connection(self):
        """Close the database connection"""
        if self.conn:
            self.conn.close()
            self.conn = None
            logger.info("Snowflake connection closed")
    
    def get_portfolios_for_client(self, client_id: str) -> list:
        """Get all portfolio IDs for a given client"""
        try:
            query = f"""
            SELECT DISTINCT PORTFOLIO_ID, PORTFOLIO_NAME
            FROM SUMMIT_CAPITAL_DB.CORE.PORTFOLIOS
            WHERE CLIENT_ID = '{client_id}'
            ORDER BY PORTFOLIO_NAME
            """
            
            result = self.execute_query(query)
            if result is not None and not result.empty:
                portfolios = []
                for _, row in result.iterrows():
                    portfolios.append({
                        'portfolio_id': row['PORTFOLIO_ID'],
                        'portfolio_name': row['PORTFOLIO_NAME']
                    })
                return portfolios
            else:
                return []
        except Exception as e:
            logger.error(f"Error getting portfolios for client {client_id}: {e}")
            return [] 