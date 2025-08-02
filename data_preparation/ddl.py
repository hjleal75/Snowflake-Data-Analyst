import os
import snowflake.connector
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Snowflake connection using environment variables
conn = snowflake.connector.connect(
    user=os.getenv('SNOWFLAKE_USER'),
    password=os.getenv('SNOWFLAKE_PASSWORD'),
    account=os.getenv('SNOWFLAKE_ACCOUNT'),
    warehouse=os.getenv('SNOWFLAKE_WAREHOUSE'),
    database=os.getenv('SNOWFLAKE_DATABASE'),
    schema=os.getenv('SNOWFLAKE_SCHEMA')
)

cursor = conn.cursor()

# Step 1: Create database and schema
cursor.execute("CREATE DATABASE IF NOT EXISTS SUMMIT_CAPITAL_DB;")
cursor.execute("CREATE SCHEMA IF NOT EXISTS SUMMIT_CAPITAL_DB.CORE;")
cursor.execute("USE DATABASE SUMMIT_CAPITAL_DB;")
cursor.execute("USE SCHEMA CORE;")

# Step 2: Create tables
ddl_statements = [

    # CLIENTS
    """
    CREATE OR REPLACE TABLE CLIENTS (
        CLIENT_ID STRING PRIMARY KEY,
        CLIENT_NAME STRING,
        RISK_PROFILE STRING,
        TIME_HORIZON STRING,
        LIQUIDITY_NEEDS STRING
    );
    """,

    # PORTFOLIOS
    """
    CREATE OR REPLACE TABLE PORTFOLIOS (
        CLIENT_ID STRING,
        PORTFOLIO_ID STRING,
        PORTFOLIO_NAME STRING,
        OBJECTIVE STRING,
        STRATEGY STRING,
        PRIMARY KEY (PORTFOLIO_ID),
        FOREIGN KEY (CLIENT_ID) REFERENCES CLIENTS(CLIENT_ID)
    );
    """,

    

    # PERFORMANCE_METRICS
    """
    CREATE OR REPLACE TABLE PERFORMANCE_METRICS (
        CLIENT_ID STRING,
        PORTFOLIO_ID STRING,
        AS_OF_DATE DATE,
        PERIOD STRING,
        PORTFOLIO_RETURN FLOAT,
        BENCHMARK_RETURN FLOAT,
        EXCESS_RETURN FLOAT,
        SHARPE_RATIO FLOAT,
        ALPHA FLOAT,
        BETA FLOAT,
        VOLATILITY FLOAT,
        MAX_DRAWDOWN FLOAT
    );
    """,

    # HOLDINGS
    """
    CREATE OR REPLACE TABLE HOLDINGS (
        CLIENT_ID STRING,
        PORTFOLIO_ID STRING,
        HOLDING_ID STRING,
        AS_OF_DATE DATE,
        TICKER STRING,
        ASSET_NAME STRING,
        SECTOR STRING,
        REGION STRING,
        ASSET_CLASS STRING,
        UNITS FLOAT,
        MARKET_VALUE FLOAT,
        COST_BASIS FLOAT
    );
    """,

    # TRANSACTIONS
    """
    CREATE OR REPLACE TABLE TRANSACTIONS (
        CLIENT_ID STRING,
        PORTFOLIO_ID STRING,
        TRANSACTION_ID STRING,
        TRANSACTION_DATE DATE,
        TRANSACTION_TYPE STRING,
        TICKER STRING,
        ASSET_NAME STRING,
        UNITS FLOAT,
        PRICE FLOAT,
        AMOUNT FLOAT
    );
    """,

    # ATTRIBUTION_ANALYSIS
    """
    CREATE OR REPLACE TABLE ATTRIBUTION_ANALYSIS (
        CLIENT_ID STRING,
        PORTFOLIO_ID STRING,
        ATTRIBUTION_ID STRING,
        AS_OF_DATE DATE,
        SELECTION_EFFECT FLOAT,
        ALLOCATION_EFFECT FLOAT,
        INTERACTION_EFFECT FLOAT,
        REGION_CONTRIBUTION VARIANT,
        SECTOR_CONTRIBUTION VARIANT,
        TOP_CONTRIBUTORS VARIANT,
        TOP_DETRACTORS VARIANT
    );
    """,

    # FEES
    """
    CREATE OR REPLACE TABLE FEES (
        CLIENT_ID STRING,
        PORTFOLIO_ID STRING,
        FEE_ID STRING,
        PERIOD_START DATE,
        PERIOD_END DATE,
        MANAGEMENT_FEE FLOAT,
        ADMINISTRATIVE_FEE FLOAT,
        TRADING_COSTS FLOAT,
        CUSTODY_FEE FLOAT,
        TOTAL_FEE FLOAT,
        PORTFOLIO_NAV FLOAT
    );
    """,

    # COMPLIANCE_METRICS
    """
    CREATE OR REPLACE TABLE COMPLIANCE_METRICS (
        CLIENT_ID STRING,
        PORTFOLIO_ID STRING,
        COMPLIANCE_ID STRING,
        CHECK_TYPE STRING,
        VALUE FLOAT,
        THRESHOLD FLOAT,
        STATUS STRING,
        IMPACT STRING,
        CHECKED_AT TIMESTAMP
    );
    """
]

# Execute DDLs
for ddl in ddl_statements:
    cursor.execute(ddl)
    print("✅ Executed:", ddl.split("(")[0].strip())

# Close connection
cursor.close()
conn.close()
