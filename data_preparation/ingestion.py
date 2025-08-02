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

# Local path where CSVs are stored
csv_folder = '/home/vishal_patel/projects/database-agent/data_preparation/data'

# Table-to-file mapping
table_files = {
    'CLIENTS': 'clients.csv',
    'PORTFOLIOS': 'portfolios.csv',
    'PERFORMANCE_METRICS': 'performance_metrics.csv',
    'TRANSACTIONS': 'transactions.csv',
    'HOLDINGS': 'holdings.csv',
    'FEES': 'fees.csv',
    'COMPLIANCE_METRICS': 'compliance_metrics.csv',
}

# Create temporary internal stage
cursor.execute("CREATE OR REPLACE TEMPORARY STAGE local_stage;")
print("✅ Temporary stage created.")

# Upload CSVs to Snowflake stage and load into tables
for table, file_name in table_files.items():
    file_path = os.path.join(csv_folder, file_name)

    # Upload file
    put_command = f"PUT file://{file_path} @local_stage AUTO_COMPRESS=TRUE OVERWRITE=TRUE"
    cursor.execute(put_command)
    print(f"📤 Uploaded {file_name} to @local_stage")

    # Copy into table
    copy_command = f"""
        COPY INTO {table}
        FROM @local_stage/{file_name}.gz
        FILE_FORMAT = (TYPE = 'CSV' FIELD_OPTIONALLY_ENCLOSED_BY = '\"' SKIP_HEADER = 1)
        ON_ERROR = 'CONTINUE';
    """
    cursor.execute(copy_command)
    print(f"✅ Loaded data into {table}")

# Cleanup
cursor.close()
conn.close()
print("🎉 All CSVs uploaded and loaded into Snowflake tables.")
