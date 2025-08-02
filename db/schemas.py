"""
Pydantic schemas for API validation
"""

from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field

class QueryRequest(BaseModel):
    """Request model for query processing"""
    client_id: str = Field(..., description="Client ID for the analysis")
    portfolio_id: Optional[str] = Field(None, description="Optional portfolio ID")
    user_query: str = Field(..., description="Natural language query")
    
    class Config:
        json_schema_extra = {
            "example": {
                "client_id": "C001",
                "portfolio_id": "P001",
                "user_query": "Show me the total portfolio value"
            }
        }

class QueryResponse(BaseModel):
    """Response model for query processing"""
    client_id: str
    portfolio_id: Optional[str]
    user_query: str
    sql_query: str
    analysis: str
    insights: List[str]
    error: Optional[str]
    data: Optional[List[Dict[str, Any]]]
    visualizations: List[Dict[str, Any]]
    
    class Config:
        json_schema_extra = {
            "example": {
                "client_id": "C001",
                "portfolio_id": "P001",
                "user_query": "Show me the total portfolio value",
                "sql_query": "SELECT SUM(total_value) FROM portfolios WHERE client_id = 'C001'",
                "analysis": "Query requests total portfolio value for client C001",
                "insights": ["Total portfolio value: $1,234,567.89"],
                "error": None,
                "data": [{"total_value": 1234567.89}],
                "visualizations": []
            }
        }

class HealthResponse(BaseModel):
    """Health check response model"""
    status: str = Field(..., description="Health status")
    message: str = Field(..., description="Status message")
    agent_ready: bool = Field(..., description="Whether the agent is ready")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "message": "Snowflake Data Analyst Agent API is running",
                "agent_ready": True
            }
        }

class ConnectionTestResponse(BaseModel):
    """Connection test response model"""
    groq: bool = Field(..., description="Groq connection status")
    snowflake: bool = Field(..., description="Snowflake connection status")
    
    class Config:
        json_schema_extra = {
            "example": {
                "groq": True,
                "snowflake": True
            }
        }

class SchemaInfoResponse(BaseModel):
    """Schema information response model"""
    schema_info: str = Field(..., description="Database schema information")
    
    class Config:
        json_schema_extra = {
            "example": {
                "schema_info": "TABLE_NAME | COLUMN_NAME | DATA_TYPE | IS_NULLABLE\nportfolios | client_id | STRING | NO"
            }
        } 