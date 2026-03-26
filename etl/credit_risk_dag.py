from airflow import DAG
from airflow.operators.python import PythonOperator
from datetime import datetime, timedelta
import extract, transform, load

def run_etl_pipeline():
    app_raw, install_raw, bureau_raw = extract.extract_data()
    app_processed = transform.transform_application(app_raw)
    install_processed = transform.transform_installments(install_raw, app_processed)
    bureau_processed = transform.transform_bureau(bureau_raw, app_processed)
    load.load_to_clickhouse(app_processed, install_processed, bureau_processed)

default_args = {
    'owner': 'admin',
    'depends_on_past': False,
    'start_date': datetime(2023, 1, 1),
    'retries': 1,
    'retry_delay': timedelta(minutes=5),
}

with DAG('credit_risk_etl_pipeline', default_args=default_args, schedule_interval='@daily', catchup=False) as dag:

    run_etl_task = PythonOperator(
        task_id='run_full_etl',
        python_callable=run_etl_pipeline
    )