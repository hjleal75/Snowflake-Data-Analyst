"""
Graph module for Snowflake Data Analyst Agent
Defines the LangGraph workflow and node functions
"""

from typing import Dict, Any
from dataclasses import dataclass
import pandas as pd
import logging
import yaml
import os
from .llm import LLMHandler
from langgraph.graph import StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
import uuid
import re

from utils.prompts import SnowflakePrompts
from db.connectors import SnowflakeConnector
from utils.analyzers import QueryAnalyzer, VisualizationGenerator

logger = logging.getLogger(__name__)

@dataclass
class AgentState:
    """State for the Snowflake data analyst agent"""
    client_id: str
    insights: list
    visualizations: list
    portfolio_id: str | None = None
    user_query: str = ""
    sql_query: str = ""
    query_results: pd.DataFrame | None = None
    analysis: str = ""
    error: str | None = None
    
    def __post_init__(self):
        if not hasattr(self, 'insights') or self.insights is None:
            self.insights = []
        if not hasattr(self, 'visualizations') or self.visualizations is None:
            self.visualizations = []

class SnowflakeGraph:
    """LangGraph workflow for Snowflake data analysis"""
    
    def __init__(self, llm_handler: LLMHandler, snowflake_connector: SnowflakeConnector):
        self.llm_handler = llm_handler
        self.snowflake_connector = snowflake_connector
        self.query_analyzer = QueryAnalyzer(llm_handler)
        self.viz_generator = VisualizationGenerator(self.llm_handler)
        self.prompts = SnowflakePrompts()
        self.semantic_model = self._load_semantic_model()
        self.workflow = self._create_workflow()
    
    def _load_semantic_model(self) -> str:
        """Load and format the semantic model for SQL generation"""
        try:
            semantic_model_path = os.path.join(os.path.dirname(__file__), '..', 'utils', 'semantic_model.yml')
            with open(semantic_model_path, 'r') as file:
                model_data = yaml.safe_load(file)
            
            # Format the semantic model for the prompt
            formatted_model = f"""
Database: {model_data['database']['name']} - {model_data['database']['description']}

Tables and Relationships:
"""
            
            for schema in model_data['schemas']:
                formatted_model += f"\nSchema: {schema['name']} - {schema['description']}\n"
                for table in schema['tables']:
                    formatted_model += f"  Table: {table['name']} - {table['description']}\n"
                    for column in table['columns']:
                        pk_fk = ""
                        if column.get('primary_key'):
                            pk_fk = " (Primary Key)"
                        elif column.get('foreign_key'):
                            pk_fk = f" (Foreign Key: {column['foreign_key']})"
                        formatted_model += f"    - {column['name']} ({column['type']}): {column['description']}{pk_fk}\n"
            
            # Add business context
            formatted_model += f"\nBusiness Context:\n"
            formatted_model += f"Common Queries: {', '.join(model_data['business_context']['common_queries'])}\n"
            formatted_model += f"Key Metrics: {', '.join(model_data['business_context']['key_metrics'])}\n"
            formatted_model += f"Time Periods: {', '.join(model_data['business_context']['time_periods'])}\n"
            
            return formatted_model
        except Exception as e:
            logger.warning(f"Could not load semantic model: {e}")
            return "Semantic model not available"
    
    def _create_workflow(self) -> StateGraph:
        """Create the LangGraph workflow"""
        
        workflow = StateGraph(AgentState)
        
        # Add nodes
        workflow.add_node("analyze_query", self._analyze_query)
        workflow.add_node("generate_sql", self._generate_sql)
        workflow.add_node("execute_query", self._execute_query)
        workflow.add_node("analyze_results", self._analyze_results)
        workflow.add_node("generate_insights", self._generate_insights)
        workflow.add_node("create_visualizations", self._create_visualizations)
        
        # Define edges
        workflow.set_entry_point("analyze_query")
        workflow.add_edge("analyze_query", "generate_sql")
        workflow.add_edge("generate_sql", "execute_query")
        workflow.add_edge("execute_query", "analyze_results")
        workflow.add_edge("analyze_results", "generate_insights")
        workflow.add_edge("generate_insights", "create_visualizations")
        workflow.add_edge("create_visualizations", END)
        
        # Add error handling
        workflow.add_conditional_edges(
            "execute_query",
            self._check_error,
            {
                "error": END,
                "continue": "analyze_results"
            }
        )
        
        return workflow.compile()
    
    def _analyze_query(self, state: AgentState) -> AgentState:
        """Analyze the user query to understand intent"""
        try:
            prompt = self.prompts.get_query_analysis_prompt(
                state.user_query, 
                state.client_id, 
                state.portfolio_id
            )
            
            state.analysis = self.llm_handler.generate_response(prompt, max_tokens=200)
            return state
        except Exception as e:
            state.error = f"Error analyzing query: {e}"
            return state
    
    def _generate_sql(self, state: AgentState) -> AgentState:
        """Generate SQL query from natural language"""
        try:
            # Get schema information
            schema_info = self.snowflake_connector.get_schema_info(
                state.client_id, 
                state.portfolio_id
            )
            
            prompt = self.prompts.get_sql_generation_prompt(
                state.user_query,
                state.client_id,
                state.portfolio_id,
                schema_info,
                self.semantic_model
            )
            
            state.sql_query = self.llm_handler.generate_response(prompt, max_tokens=500)
            # Replace backticks with double quotes for Snowflake compatibility
            state.sql_query = state.sql_query.replace('`', '"')
            # Remove leading/trailing triple quotes and whitespace
            state.sql_query = re.sub(r'^[\'\"]{3}|[\'\"]{3}$', '', state.sql_query.strip()).strip()
            # Extract only the SQL statement (remove any leading text before SELECT or WITH)
            sql = state.sql_query
            match = re.search(r'(?i)(select|with)\b', sql)
            if match:
                state.sql_query = sql[match.start():].strip()
            else:
                state.sql_query = sql.strip()
            
            # Post-process to fix common generic column name issues
            state.sql_query = self._fix_generic_column_names(state.sql_query, schema_info)
            return state
        except Exception as e:
            state.error = f"Error generating SQL: {e}"
            return state
    
    def _execute_query(self, state: AgentState) -> AgentState:
        """Execute the generated SQL query"""
        try:
            if not state.sql_query:
                state.error = "No SQL query generated"
                return state
            
            state.query_results = self.snowflake_connector.execute_query(state.sql_query)
            return state
        except Exception as e:
            state.error = f"Error executing query: {e}"
            return state
    
    def _analyze_results(self, state: AgentState) -> AgentState:
        """Analyze the query results"""
        try:
            if state.query_results is None or state.query_results.empty:
                state.analysis += "\nNo data returned from query."
                return state
            
            # Add basic analysis
            state.analysis += f"\n\nQuery returned {len(state.query_results)} records."
            state.analysis += f"\nColumns: {', '.join(state.query_results.columns.tolist())}"
            
            return state
        except Exception as e:
            state.error = f"Error analyzing results: {e}"
            return state
    
    def _generate_insights(self, state: AgentState) -> AgentState:
        """Generate insights from the data"""
        try:
            if state.query_results is not None and not state.query_results.empty:
                # Create a summary of the DataFrame for the LLM
                df_summary = state.query_results.describe(include='all').to_string()
                prompt = self.prompts.get_insights_generation_prompt(df_summary, state.user_query)
                insights_text = self.llm_handler.generate_response(prompt, max_tokens=400)
                # Split the LLM output into bullet points (lines starting with '-')
                insights = [line.strip('- ').strip() for line in insights_text.split('\n') if line.strip().startswith('-')]
                state.insights = insights
            return state
        except Exception as e:
            state.error = f"Error generating insights: {e}"
            return state
    
    def _create_visualizations(self, state: AgentState) -> AgentState:
        """Create visualizations for the data (no LLM suggestion)"""
        try:
            if state.query_results is not None and not state.query_results.empty:
                state.visualizations = self.viz_generator.create_visualizations(
                    state.query_results,
                    state.user_query
                )
            return state
        except Exception as e:
            state.error = f"Error creating visualizations: {e}"
            return state
    
    def _check_error(self, state: AgentState) -> str:
        """Check if there's an error in the state"""
        return "error" if state.error else "continue"
    
    def _fix_generic_column_names(self, sql_query: str, schema_info: str) -> str:
        """Fix common generic column names in SQL queries"""
        try:
            # Common generic column name replacements
            replacements = {
                r'\bDATE\b': 'AS_OF_DATE',  # Most common date column
                r'\bTIME\b': 'CREATED_DATE',
                r'\bVALUE\b': 'TOTAL_VALUE',
                r'\bAMOUNT\b': 'BALANCE',
                r'\bPRICE\b': 'MARKET_VALUE',
                r'\bQUANTITY\b': 'SHARES',
                r'\bNAME\b': 'SECURITY_NAME',
                r'\bTYPE\b': 'SECURITY_TYPE',
                r'\bCATEGORY\b': 'ASSET_CLASS'
            }
            
            # Apply replacements
            for pattern, replacement in replacements.items():
                sql_query = re.sub(pattern, replacement, sql_query, flags=re.IGNORECASE)
            
            return sql_query
        except Exception as e:
            logger.warning(f"Error fixing generic column names: {e}")
            return sql_query
    
    async def process_query(self, client_id: str, portfolio_id: str | None, 
                          user_query: str) -> Dict[str, Any]:
        """Process a user query through the agent workflow"""
        try:
            # Initialize state
            state = AgentState(
                client_id=client_id,
                portfolio_id=portfolio_id,
                user_query=user_query,
                insights=[],
                visualizations=[]
            )
            
            # Generate a unique thread_id for the workflow
            thread_id = str(uuid.uuid4())
            # Run workflow
            result = await self.workflow.ainvoke(state)
            
            # Prepare response
            response = {
                "client_id": result['client_id'],
                "portfolio_id": result['portfolio_id'],
                "user_query": result['user_query'],
                "sql_query": result['sql_query'],
                "analysis": result['analysis'],
                "insights": result['insights'],
                "error": result['error'],
                "data": result['query_results'].to_dict('records') if result['query_results'] is not None else None,
                "visualizations": [
                    {
                        "type": viz["type"],
                        "title": viz["title"],
                        "figure_json": viz["figure"].to_json()
                    }
                    for viz in result['visualizations']
                ] if result['visualizations'] else []
            }
            
            return response
            
        except Exception as e:
            logger.error(f"Error in process_query: {e}")
            return {
                "error": f"Failed to process query: {e}",
                "client_id": client_id,
                "portfolio_id": portfolio_id,
                "user_query": user_query
            } 