import clickhouse_connect
import os

def load_to_clickhouse(app_wide, install_wide, bureau_wide):
    print("Loading data to ClickHouse...")
    # Connect to ClickHouse
    client = clickhouse_connect.get_client(
        host='clickhouse', 
        port=8123, 
        username=os.getenv('CLICKHOUSE_USER', 'default'),
        password=os.getenv('CLICKHOUSE_PASSWORD', ''),
        database=os.getenv('CLICKHOUSE_DB', 'credit_risk_dw')
    )

    print("Inserting application data...")
    client.insert_df('fact_current_applications', app_wide)

    print("Inserting installments data...")
    client.insert_df('fact_installment_payments', install_wide)

    print("Inserting bureau data...")
    client.insert_df('fact_bureau_credits', bureau_wide)
    print("ETL job completed successfully!")