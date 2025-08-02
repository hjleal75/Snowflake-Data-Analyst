"""
Analyzers module for Snowflake Data Analyst Agent
Handles data analysis and visualization generation
"""

import logging
from typing import List, Dict
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from agents.llm import LLMHandler

logger = logging.getLogger(__name__)

class QueryAnalyzer:
    """Analyzes user queries and generates insights"""
    
    def __init__(self, llm_handler: LLMHandler):
        self.llm_handler = llm_handler
    
    def generate_insights(self, df: pd.DataFrame, query: str) -> List[str]:
        """Generate insights from query results"""
        try:
            # Basic statistical analysis
            insights = []
            
            # Numeric columns analysis
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) > 0:
                for col in numeric_cols:
                    if df[col].notna().sum() > 0:
                        mean_val = df[col].mean()
                        max_val = df[col].max()
                        min_val = df[col].min()
                        insights.append(f"{col}: Mean={mean_val:.2f}, Max={max_val:.2f}, Min={min_val:.2f}")
            
            # Categorical columns analysis
            categorical_cols = df.select_dtypes(include=['object']).columns
            for col in categorical_cols:
                if df[col].nunique() <= 20:  # Only for columns with reasonable number of unique values
                    value_counts = df[col].value_counts()
                    top_values = value_counts.head(3)
                    insights.append(f"Top {col} values: {dict(top_values)}")
            
            # Row count insight
            insights.append(f"Total records returned: {len(df)}")
            
            return insights
        except Exception as e:
            logger.error(f"Error generating insights: {e}")
            return ["Unable to generate insights due to error"]

class VisualizationGenerator:
    """Generates data visualizations using Plotly (no LLM suggestion)"""
    def __init__(self, llm_handler):
        self.llm_handler = llm_handler

    def create_visualizations(self, df: pd.DataFrame, user_query: str) -> List[Dict]:
        """Create visualizations automatically based on data types"""
        visualizations = []
        try:
            if df.empty:
                return visualizations
            # Numeric columns: show line and bar charts for first two columns
            numeric_cols = df.select_dtypes(include=['number']).columns
            if len(numeric_cols) >= 2:
                fig = px.line(df, x=numeric_cols[0], y=numeric_cols[1], title=f"{numeric_cols[1]} over {numeric_cols[0]}")
                visualizations.append({'type': 'line', 'figure': fig, 'title': f'{numeric_cols[1]} over {numeric_cols[0]}'})
                fig = px.bar(df, x=numeric_cols[0], y=numeric_cols[1], title=f"{numeric_cols[1]} by {numeric_cols[0]}")
                visualizations.append({'type': 'bar', 'figure': fig, 'title': f'{numeric_cols[1]} by {numeric_cols[0]}'})
            elif len(numeric_cols) == 1:
                fig = px.histogram(df, x=numeric_cols[0], title=f"Distribution of {numeric_cols[0]}")
                visualizations.append({'type': 'histogram', 'figure': fig, 'title': f'Distribution of {numeric_cols[0]}'})
            # Categorical columns: show bar chart for top value counts
            categorical_cols = df.select_dtypes(include=['object']).columns
            for col in categorical_cols:
                value_counts = df[col].value_counts().head(10)
                fig = px.bar(x=value_counts.index, y=value_counts.values, title=f"Top {col} values")
                visualizations.append({'type': 'bar', 'figure': fig, 'title': f'Top {col} values'})
            # Fallback: summary statistics table
            if not visualizations:
                summary_stats = df.describe(include='all')
                fig = go.Figure(data=[go.Table(
                    header=dict(values=['Metric'] + list(summary_stats.columns)),
                    cells=dict(values=[summary_stats.index] + [summary_stats[col] for col in summary_stats.columns])
                )])
                fig.update_layout(title="Summary Statistics")
                visualizations.append({'type': 'table', 'figure': fig, 'title': 'Summary Statistics'})
        except Exception as e:
            logger.error(f"Error creating visualizations: {e}")
        return visualizations 