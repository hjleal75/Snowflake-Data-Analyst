"""
FastAPI backend for Snowflake Data Analyst Agent
Provides REST endpoints for query processing and analysis
"""

import os
import asyncio
from typing import Optional, Dict, Any
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from db.schemas import QueryRequest, QueryResponse, HealthResponse
from dotenv import load_dotenv
import logging

# Load environment variables
load_dotenv()

# Import the agent
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from agents.agent import SnowflakeAgent

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Snowflake Data Analyst Agent API",
    description="AI-powered data analysis for Snowflake using natural language queries",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize the agent
agent = None

@app.on_event("startup")
async def startup_event():
    """Initialize the Snowflake agent on startup"""
    global agent
    try:
        agent = SnowflakeAgent()
        logger.info("Snowflake agent initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize Snowflake agent: {e}")
        raise

# Models are now imported from .models

@app.get("/", response_model=HealthResponse)
async def root():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        message="Snowflake Data Analyst Agent API is running",
        agent_ready=agent is not None
    )

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint"""
    return HealthResponse(
        status="healthy",
        message="Snowflake Data Analyst Agent API is running",
        agent_ready=agent is not None
    )

@app.post("/analyze", response_model=QueryResponse)
async def analyze_query(request: QueryRequest):
    """
    Process a natural language query and return analysis results
    
    Args:
        request: QueryRequest containing client_id, portfolio_id (optional), and user_query
        
    Returns:
        QueryResponse with analysis results, SQL query, insights, and visualizations
    """
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    try:
        logger.info(f"Processing query for client {request.client_id}, portfolio {request.portfolio_id}")
        
        # Process the query through the agent
        result = await agent.process_query(
            client_id=request.client_id,
            portfolio_id=request.portfolio_id,
            user_query=request.user_query
        )
        
        # Check for errors
        if result.get("error"):
            raise HTTPException(status_code=400, detail=result["error"])
        
        return QueryResponse(**result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {str(e)}")

@app.post("/analyze/async")
async def analyze_query_async(request: QueryRequest, background_tasks: BackgroundTasks):
    """
    Process a query asynchronously (for long-running queries)
    
    Args:
        request: QueryRequest containing client_id, portfolio_id (optional), and user_query
        background_tasks: FastAPI background tasks
        
    Returns:
        Task ID for tracking the async operation
    """
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    # Generate a task ID
    task_id = f"task_{request.client_id}_{hash(request.user_query)}"
    
    # Add the task to background processing
    background_tasks.add_task(process_query_async, task_id, request)
    
    return {"task_id": task_id, "status": "processing", "message": "Query submitted for processing"}

async def process_query_async(task_id: str, request: QueryRequest):
    """Background task to process queries asynchronously"""
    try:
        result = await agent.process_query(
            client_id=request.client_id,
            portfolio_id=request.portfolio_id,
            user_query=request.user_query
        )
        
        # Store the result (in a real implementation, you'd use Redis or a database)
        logger.info(f"Async task {task_id} completed successfully")
        
    except Exception as e:
        logger.error(f"Async task {task_id} failed: {e}")

@app.get("/schema/{client_id}")
async def get_schema_info(client_id: str, portfolio_id: Optional[str] = None):
    """
    Get schema information for a client/portfolio
    
    Args:
        client_id: The client ID
        portfolio_id: Optional portfolio ID
        
    Returns:
        Schema information as a string
    """
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    try:
        schema_info = agent.snowflake_connector.get_schema_info(client_id, portfolio_id)
        return {"schema_info": schema_info}
    except Exception as e:
        logger.error(f"Error getting schema info: {e}")
        raise HTTPException(status_code=500, detail=f"Error retrieving schema: {str(e)}")

@app.get("/portfolios/{client_id}")
async def get_portfolios(client_id: str):
    """
    Get all portfolios for a given client
    
    Args:
        client_id: The client ID
        
    Returns:
        List of portfolios with their IDs and names
    """
    if agent is None:
        raise HTTPException(status_code=503, detail="Agent not initialized")
    
    try:
        portfolios = agent.snowflake_connector.get_portfolios_for_client(client_id)
        return {"client_id": client_id, "portfolios": portfolios}
    except Exception as e:
        logger.error(f"Error getting portfolios for client {client_id}: {e}")
        raise HTTPException(status_code=500, detail=f"Error retrieving portfolios: {str(e)}")

@app.get("/examples")
async def get_example_queries():
    """Get example queries for users"""
    examples = [
        {
            "category": "Portfolio Performance",
            "queries": [
                "Show me the total portfolio value for client C001",
                "What is the performance of portfolio P001 over the last 12 months?",
            ]
        },
        {
            "category": "Asset Allocation",
            "queries": [
                "What is the current asset allocation for portfolio P001?",
                "Show me the top 10 holdings by value for client C001",
                "What percentage is invested in technology stocks?"
            ]
        },
        {
            "category": "Risk Analysis",
            "queries": [
                "Calculate the volatility of portfolio P001",
                "What is the maximum drawdown for client C001?"
            ]
        },
        {
            "category": "Transaction Analysis",
            "queries": [
                "Show me all transactions for portfolio P001 in the last month",
                "What are the largest trades made for client C001?",
                "Calculate the average trade size by asset class"
            ]
        }
    ]
    
    return {"examples": examples}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000) 