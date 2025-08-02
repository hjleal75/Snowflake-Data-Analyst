"""
Prompts module for Snowflake Data Analyst Agent
Contains all LLM prompts for SQL generation and analysis
"""

class SnowflakePrompts:
    """Collection of prompts for the Snowflake data analyst agent"""
    
    @staticmethod
    def get_query_analysis_prompt(user_query: str, client_id: str, portfolio_id: str | None = None) -> str:
        """Generate prompt for analyzing user query intent"""
        portfolio_info = portfolio_id if portfolio_id else 'All portfolios'
        
        return f"""
        Analyze the following user query for a financial data analysis system:
        Query: {user_query}
        Client ID: {client_id}
        Portfolio ID: {portfolio_info}
        
        Provide a brief analysis of what the user is asking for. Focus on:
        1. The type of financial data being requested
        2. The time period or scope of the analysis
        3. Any specific metrics or calculations needed
        4. Whether this is a portfolio-specific or client-wide analysis
        
        Keep the analysis concise and focused on the data requirements.
        """
    
    @staticmethod
    def get_sql_generation_prompt(user_query: str, client_id: str, portfolio_id: str | None = None, schema_info: str = "", semantic_model: str = "") -> str:
        """Generate prompt for converting natural language to SQL"""
        portfolio_filter = portfolio_id if portfolio_id else 'NULL (all portfolios)'
        
        return f"""
        You are a SQL expert for a financial data warehouse. Generate a SQL query based on the user's request.
        
        Database Schema Information:
        {schema_info}
        
        Semantic Model (Business Context):
        {semantic_model}
        
        User Query: {user_query}
        Client ID: {client_id}
        Portfolio ID: {portfolio_filter}
        
        Requirements:
        1. If portfolio_id is not specified, query should consider all portfolios for the client
        2. Use proper SQL syntax for Snowflake
        3. Do NOT use backticks (`) for table or column names. Use double quotes (") only if necessary.
        4. Include appropriate WHERE clauses for client_id and portfolio_id filtering
        5. Use meaningful column aliases for better readability
        6. Include proper ORDER BY clauses when appropriate
        7. Limit results to reasonable amounts (use LIMIT if needed)
        8. Handle date/time functions appropriately for Snowflake
        9. Use the semantic model to understand business context and relationships
        10. Consider common query patterns and key metrics from the semantic model
        11. Return only the SQL query, no explanations or markdown formatting
        12. Use standard Snowflake SQL syntax.
        13. Do NOT use DATE_SUB, DATE_ADD, or other MySQL/BigQuery date functions.
        14. Use Snowflake date arithmetic, e.g., DATEADD('day', -7, AS_OF_DATE) or AS_OF_DATE - INTERVAL '7 days'.
        15. CRITICAL: Do NOT use generic column names like DATE, TIME, VALUE, AMOUNT, etc. 
            You MUST use the exact column names from the schema information above.
            For date columns, use the actual column names like AS_OF_DATE, TRANSACTION_DATE, CREATED_DATE, etc.
            For value/amount columns, use the actual column names like TOTAL_VALUE, BALANCE, AMOUNT, etc.
        16. Always reference columns exactly as they appear in the schema information above.
        17. Before writing the query, identify the specific column names you need from the schema.
        18. If you need a date column, look for columns ending with _DATE or containing DATE in the schema.
        19. If you need a value/amount column, look for columns like TOTAL_VALUE, BALANCE, AMOUNT, etc. in the schema.
        
        SQL Query:
        """
    
    @staticmethod
    def get_insights_generation_prompt(df_summary: str, user_query: str) -> str:
        """Generate prompt for creating insights from data"""
        return f"""
        You are a senior financial portfolio analyst preparing a report for a client. Based on the following data summary and user query, generate key insights.

        User Query: {user_query}
        Data Summary: {df_summary}

        Generate 3-5 high-quality, professional, and actionable key insights that would be valuable to a client or portfolio manager.
        Each insight should:
        - Be a clear, concise bullet point
        - Focus on financial relevance, trends, risks, concentrations, diversification, outliers, or opportunities
        - Provide context or recommendations, not just statistics
        - Use professional language and avoid generic statements
        - Be written as if for a client portfolio review
        - Avoid repeating the data summary or stating the obvious

        Example insights:
        - The portfolio is heavily concentrated in technology stocks, increasing sector-specific risk.
        - There is a significant overweight in U.S. equities compared to the benchmark, which may impact performance in periods of international outperformance.
        - The top three holdings account for over 50% of the portfolio value, suggesting limited diversification.
        - Portfolio volatility has decreased over the past quarter, indicating improved risk management.
        - Consider rebalancing to reduce exposure to underperforming sectors.

        Format:
        - Each insight should be a separate bullet point (use "- " at the start)
        - Do not include explanations or extra text before or after the bullet points
        """
    
    @staticmethod
    def get_error_analysis_prompt(error_message: str, sql_query: str, user_query: str) -> str:
        """Generate prompt for analyzing SQL errors"""
        return f"""
        A SQL query failed to execute. Please analyze the error and suggest a fix.
        
        User Query: {user_query}
        Generated SQL: {sql_query}
        Error Message: {error_message}
        
        Please:
        1. Identify the likely cause of the error
        2. Suggest a corrected SQL query
        3. Explain what went wrong
        
        Focus on common Snowflake syntax issues and data type mismatches.
        """
    
    @staticmethod
    def get_data_summary_prompt(df_info: str) -> str:
        """Generate prompt for creating data summary"""
        return f"""
        Create a concise summary of the following dataset information:
        
        {df_info}
        
        Include:
        1. Number of records and columns
        2. Data types present
        3. Any notable characteristics
        4. Potential analysis opportunities
        
        Keep it brief and focused on what a financial analyst would find useful.
        """ 

    @staticmethod
    def get_visualization_prompt(df_summary: str, user_query: str) -> str:
        """Generate prompt for LLM to suggest the best visualization for the query and data"""
        return f"""
        You are a financial data visualization expert. Your job is to recommend the most analytically meaningful chart for a business user, based on the user's question and the data summary below.

        User Query: {user_query}
        Data Summary: {df_summary}

        Instructions:
        - Carefully analyze both the user's question and the structure of the data.
        - Dynamically select the most appropriate chart type (e.g., line, bar, scatter, area, pie, table, heatmap, etc.) for the specific analytical goal.
        - For trend, time series, or "over time" questions, the X-axis should represent time (week, month, or year) as appropriate for the query. Always use a date or time column for the X-axis in these cases, and select the time granularity (week, month, year) that best matches the query context.
        - For generic or ambiguous questions, if a date or time column is present, default to using a time-based X-axis (day, week, month, or year) and select the granularity that best fits the likely intent of the user query.
        - For comparison or breakdown questions, use the relevant category or group column for the X-axis.
        - For distribution or composition questions, select the chart type and axes that best reveal the insight (e.g., histogram, pie, stacked bar).
        - Never default to plotting the first two numeric columns. Always justify your choice of chart type and axes based on the user's question and the data.
        - If multiple chart types could be valid, select the one that provides the clearest business insight.
        - Specify exactly which columns to use for the x-axis, y-axis, and (if relevant) color/grouping.
        - Provide a one-sentence rationale for your choice, focused on business/financial insight and why this chart best answers the user's question.

        Output format (strictly follow this):
        Chart Type: <type>
        X-Axis: <column or description>
        Y-Axis: <column or description>
        Color/Group: <column or description, or 'None'>
        Rationale: <one sentence>
        """ 