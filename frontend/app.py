"""
Streamlit Frontend for Snowflake Data Analyst Agent
Provides a user-friendly interface for natural language queries and data analysis
"""

import streamlit as st
import requests
import json
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import pandas as pd
from typing import Dict, Any, Optional, List
import time

# Page configuration
st.set_page_config(
    page_title="Snowflake Data Analyst Agent",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    body, .stApp {
        background-color: #f4f7fb;
    }
    .main-header {
        font-size: 2.5rem;
        font-weight: bold;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 1.2rem;
    }
    .main-header .emoji {
        font-size: 2.2rem;
        margin-right: 0.5rem;
    }
    .sub-header {
        font-size: 1.2rem;
        color: #666;
        text-align: center;
        margin-bottom: 1.2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 0.7rem 1rem 0.7rem 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
        margin-bottom: 0.7rem;
        margin-top: 0.2rem;
    }
    .sql-query-box {
        background-color: #f8f9fa;
        border-left: 4px solid #ff7f0e;
        padding: 0.5rem 0.8rem;
        border-radius: 0.5rem;
        margin-top: 0.5rem;
        margin-bottom: 0.5rem;
        font-family: 'Fira Mono', 'Consolas', monospace;
        font-size: 0.95rem;
        color: #222;
        position: relative;
    }
    .sql-query-box:hover {
        box-shadow: 0 4px 24px 0 rgba(255,127,14,0.13);
    }
    .copy-btn {
        position: absolute;
        top: 8px;
        right: 12px;
        background: #1f77b4;
        color: #fff;
        border: none;
        border-radius: 3px;
        padding: 2px 8px;
        font-size: 0.85rem;
        cursor: pointer;
    }
    .copy-btn:hover {
        background: #ff7f0e;
    }
    .stButton>button {
        background: #ff4b4b;
        color: #fff;
        border-radius: 2rem;
        font-size: 1.1rem;
        font-weight: 600;
        padding: 0.7rem 2.2rem;
        border: none;
        box-shadow: 0 2px 8px 0 rgba(255,75,75,0.10);
        transition: background 0.2s, box-shadow 0.2s;
    }
    .stButton>button:hover {
        background: #ff7f0e;
        box-shadow: 0 4px 16px 0 rgba(255,127,14,0.13);
    }
    .insight-box {
        background-color: #e8f4fd;
        padding: 0.7rem;
        border-radius: 0.5rem;
        border-left: 4px solid #ff7f0e;
        margin: 0.3rem 0;
    }
    .error-box {
        background-color: #ffe6e6;
        padding: 0.7rem;
        border-radius: 0.5rem;
        border-left: 4px solid #d62728;
        margin: 0.3rem 0;
    }
    .fade-in {
        animation: fadeIn 0.7s;
    }
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    .section-divider {
        border: none;
        border-top: 2px solid #e0e6ef;
        margin: 2rem 0 1.5rem 0;
    }
    section[data-testid="stSidebar"] {
        background-color: #f4f7fb !important;
    }
</style>
""", unsafe_allow_html=True)

# Configuration
API_BASE_URL = "http://localhost:8000"

def check_api_health() -> bool:
    """Check if the API is running and healthy"""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=5)
        return response.status_code == 200
    except:
        return False

def get_example_queries() -> Dict[str, list]:
    """Get example queries from the API"""
    try:
        response = requests.get(f"{API_BASE_URL}/examples")
        if response.status_code == 200:
            return response.json()["examples"]
        return []
    except:
        return []

def get_portfolios_for_client(client_id: str) -> List[Dict[str, str]]:
    """Get all portfolios for a given client"""
    try:
        response = requests.get(f"{API_BASE_URL}/portfolios/{client_id}")
        if response.status_code == 200:
            return response.json()["portfolios"]
        return []
    except:
        return []

def process_query(client_id: str, portfolio_id: Optional[str], user_query: str) -> Dict[str, Any]:
    """Process a query through the API"""
    try:
        payload = {
            "client_id": client_id,
            "user_query": user_query
        }
        if portfolio_id:
            payload["portfolio_id"] = portfolio_id
        
        response = requests.post(f"{API_BASE_URL}/analyze", json=payload, timeout=30)
        
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"API Error: {response.status_code} - {response.text}"}
    except Exception as e:
        return {"error": f"Connection Error: {str(e)}"}

def process_query_multiple_portfolios(client_id: str, portfolio_ids: List[str], user_query: str) -> Dict[str, Any]:
    """Process a query for multiple portfolios"""
    try:
        # For now, we'll process each portfolio separately and combine results
        # In a future enhancement, we could modify the backend to handle multiple portfolios
        all_results = []
        all_insights = []
        all_visualizations = []
        
        for portfolio_id in portfolio_ids:
            result = process_query(client_id, portfolio_id, user_query)
            if not result.get("error"):
                all_results.append(result)
                all_insights.extend(result.get("insights", []))
                all_visualizations.extend(result.get("visualizations", []))
        
        if all_results:
            # Combine results (simplified approach)
            combined_result = all_results[0].copy()
            combined_result["insights"] = all_insights
            combined_result["visualizations"] = all_visualizations
            combined_result["portfolio_id"] = f"Multiple portfolios: {', '.join(portfolio_ids)}"
            return combined_result
        else:
            return {"error": "No successful results from any portfolio"}
            
    except Exception as e:
        return {"error": f"Error processing multiple portfolios: {str(e)}"}

def display_visualizations(visualizations: list):
    """Display Plotly visualizations"""
    if not visualizations:
        st.info("No visualizations available for this data.")
        return
    
    st.subheader("📈 Data Visualizations")
    
    for i, viz in enumerate(visualizations):
        try:
            # Parse the figure JSON
            fig_data = json.loads(viz["figure_json"])
            
            # Create the figure
            if viz["type"] == "table":
                fig = go.Figure(data=fig_data["data"], layout=fig_data["layout"])
            else:
                fig = go.Figure(fig_data)
            
            # Display the figure
            st.plotly_chart(fig, use_container_width=True)
            
            # Add some spacing between visualizations
            if i < len(visualizations) - 1:
                st.markdown("---")
                
        except Exception as e:
            st.error(f"Error displaying visualization: {e}")

def display_insights(insights: list):
    """Display insights in a formatted way"""
    if not insights:
        st.info("No insights available for this data.")
        return
    
    st.subheader("🔍 Key Insights")
    
    for insight in insights:
        st.markdown(f"""
        <div class="insight-box">
            📊 {insight}
        </div>
        """, unsafe_allow_html=True)

def display_data_table(data: list):
    """Display data in a table format"""
    if not data:
        st.info("No data returned from the query.")
        return
    
    st.subheader("📋 Query Results")
    
    # Convert to DataFrame for better display
    df = pd.DataFrame(data)
    
    # Display the table
    st.dataframe(df, use_container_width=True)
    
    # Show basic statistics
    if len(df) > 0:
        st.subheader("📊 Data Summary")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Records", len(df))
        
        with col2:
            st.metric("Columns", len(df.columns))
        
        with col3:
            numeric_cols = df.select_dtypes(include=['number']).columns
            st.metric("Numeric Columns", len(numeric_cols))

def main():
    """Main application function"""
    
    # Header
    st.markdown('<h1 class="main-header"><span class="emoji">🤖</span> Natural Language Query</h1>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Enter your query in natural language:</p>', unsafe_allow_html=True)
    
    # Check API health
    if not check_api_health():
        st.error("⚠️ API is not running. Please start the FastAPI backend first.")
        st.stop()
    
    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")
        
        # Client ID input
        client_id = st.text_input(
            "Client ID",
            value="C001",
            help="Enter the client ID for the analysis"
        )
        
        # Portfolio selection (removed, only one portfolio per client)
        portfolios = get_portfolios_for_client(client_id) if client_id.strip() else []
        if portfolios:
            portfolio_id = portfolios[0]['portfolio_id']
        else:
            if client_id.strip():
                st.warning(f"No portfolios found for client {client_id}")
            portfolio_id = None
        
        # Example queries
        st.header("💡 Example Queries")
        examples = get_example_queries()
        
        if examples:
            for category in examples:
                with st.expander(category["category"]):
                    for query in category["queries"]:
                        if st.button(query, key=f"example_{hash(query)}", help=query, args=None):
                            st.session_state.user_query = query
                            st.rerun()
        
        # API Status
        st.header("🔗 API Status")
        if check_api_health():
            st.success("✅ API Connected")
        else:
            st.error("❌ API Disconnected")
    
    # Main content area
    col1, col2 = st.columns([3, 1])
    
    with col1:
        st.header("🤖 Natural Language Query")
        
        # Query input
        user_query = st.text_area(
            "Enter your query in natural language:",
            value=st.session_state.get("user_query", ""),
            height=100,
            placeholder="e.g., Show me the total portfolio value for client C001"
        )
        
        # Process button
        if st.button("🚀 Analyze Data", type="primary"):
            if not user_query.strip():
                st.error("Please enter a query.")
            elif not client_id.strip():
                st.error("Please enter a Client ID.")
            elif not portfolio_id:
                st.error("No portfolio found for this client.")
            else:
                with st.spinner("Processing your query..."):
                    result = process_query(
                        client_id=client_id.strip(),
                        portfolio_id=portfolio_id,
                        user_query=user_query.strip()
                    )
                    st.session_state.last_result = result
    
    with col2:
        st.markdown('<h2 style="font-size:2rem;display:flex;align-items:center;gap:0.5rem;"><span style="font-size:1.7rem;">📋</span> Query Info</h2>', unsafe_allow_html=True)
        
        if st.session_state.get("last_result"):
            result = st.session_state.last_result
            
            # Display query information
            st.markdown(f"""
            <div class="metric-card fade-in">
                <strong>Client ID:</strong> {result.get('client_id', 'N/A')}<br>
                <strong>Portfolio ID:</strong> {result.get('portfolio_id', 'All Portfolios')}<br>
                <strong>Query:</strong> {result.get('user_query', 'N/A')}
            </div>
            """, unsafe_allow_html=True)

            # Display generated SQL query if available
            sql_query = result.get('sql_query')
            if sql_query:
                st.markdown(f"""
                <div class='sql-query-box fade-in'>
                <strong>Generated SQL Query:</strong>
                <button class='copy-btn' onclick="navigator.clipboard.writeText(document.getElementById('sql-query').innerText);" title='Copy to clipboard'>📋</button><br>
                <code id='sql-query'>{sql_query}</code>
                </div>
                """, unsafe_allow_html=True)
                st.caption("You can copy and use this SQL directly in your database tools.")
    
    # Section divider before results
    st.markdown('<hr class="section-divider" />', unsafe_allow_html=True)

    # Display results
    if st.session_state.get("last_result"):
        result = st.session_state.last_result
        
        if result.get("error"):
            st.markdown(f"""
            <div class="error-box fade-in">
                ❌ Error: {result["error"]}
            </div>
            """, unsafe_allow_html=True)
        else:
            # Display data table
            display_data_table(result.get("data", []))
            # Display insights
            display_insights(result.get("insights", []))
            # Display visualizations
            display_visualizations(result.get("visualizations", []))
    
    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666;'>
            <p>Powered by LangGraph, Groq, and Streamlit | Snowflake Data Analyst Agent</p>
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main() 