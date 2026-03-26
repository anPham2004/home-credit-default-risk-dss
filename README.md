# Credit Risk Decision Support System (DSS) & Data Warehouse

![Architecture](https://img.shields.io/badge/Architecture-ETL%20%7C%20Data%20Warehouse%20%7C%20DSS-blue)
![Docker](https://img.shields.io/badge/Docker-Enabled-2496ED?logo=docker)
![ClickHouse](https://img.shields.io/badge/ClickHouse-OLAP-FFCC01?logo=clickhouse)
![Apache Airflow](https://img.shields.io/badge/Airflow-Orchestration-017CEE?logo=apache-airflow)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?logo=streamlit)

## Project Overview
This project builds a **Data Warehouse (DW)** and a **Decision Support System (DSS)** specific to the Digital Banking domain. It tackles the Home Credit Default Risk dataset (from Kaggle) by designing an automated ETL pipeline, leveraging a high-speed columnar data warehouse and visualizing the key risk insights into an interactive dashboard.

## Architecture and Technologies
1. **Orchestration**: **Apache Airflow** schedules and monitors the Python-based ETL pipeline.
2. **Data Processing (ETL)**: **Python (Pandas)** extracts massive raw CSV files, applies data cleansing, standardizes logic (e.g., data calculations) and denormalizes the dataset.
3. **Data Warehouse**: **ClickHouse** is configured with Wide-Table (Denormalized) schema to guarantee fast analytical queries over large aggregated credit data.
4. **Dashboard / DSS**: **Streamlit** alongside **Plotly** connects to ClickHouse to provide real-time interactive business insights (KPIs, default rates, demographics correlation).

## Project Structure
```text
credit_risk_dss/
├── app/                  # Streamlit application (Dashboard)
├── data/                 # Data volumes (Ignored in Git) -> raw/, clickhouse_data/, postgres_data/
├── etl/                  # Airflow DAGs and ETL scripts (extract, transform, load)
├── sql/                  # ClickHouse DDL initialization scripts
├── docker-compose.yml    # Main Docker services configuration
├── Dockerfile.airflow    # Custom Airflow image with specific libs
├── requirements*.txt     # Python dependencies
└── README.md
```

## Data Schema Design (ClickHouse Way)
Instead of a traditional normalized Star/Galaxy Schema, this data warehouse holds **Denormalization (Wide Tables)** optimized for ClickHouse's columnar engine. Dimension attributes (Demographics, Income Type) are embedded into the Fact tables (`fact_current_applications`, `fact_installment_payments`, `fact_bureau_credits`) to avoid costly `JOIN` operations, which maximizes querying throughput.

## How To Run The Project (Locally via Docker)
### Prerequisites
- Docker and Docker Compose installed.
- At least 8GB of RAM allocated to Docker.

### Step 1: Clone and configure environments
Clone the repository, then copy the `.env.example` file to create your own `.env` file to manage database credentials and Airflow logins.
```bash
cp .env.example .env
```
*(Update the `.env` file with your secure passwords if needed).*

### Step 2: Prepare the dataset
Since raw data is not uploaded to GitHub, you need to download the **Home Credit Default Risk** dataset from Kaggle and place the `.csv` files inside the `data/raw/` directory.

### Step 3: Build and start services
Run the following command from the root directory to build images and initialize all containers (Airflow, Postgres, ClickHouse, Streamlit):
```bash
docker-compose up -d --build
```
*(Note: ClickHouse metadata and tables will be automatically initialized over the first startup as the DDL scripts mounted at `/docker-entrypoint-initdb.d/`).*

### Step 4: Run the ETL pipeline (Airflow)
#### 1. Go to Airflfow UI: [http://localhost:8080](http://localhost:8080) (Credentials: `admin` / `admin`).
#### 2. Locate the DAG named `credit_risk_etl_pipeline`.
#### 3. Unpause the DAG and click the **Trigger DAG** button. Wait until the tasks finish.

### Step 5: Explore the dashboard
Navigate to [http://localhost:8501](http://localhost:8501) to access the interactive DSS Streamlit Dashboard.