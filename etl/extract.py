import pandas as pd
import os

# Path config
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RAW_DIR = os.path.join(BASE_DIR, 'data', 'raw')

def extract_data():
    print("Extracting data...")
    app_df = pd.read_csv(os.path.join(RAW_DIR, 'application_train.csv'))
    install_df = pd.read_csv(os.path.join(RAW_DIR, 'installments_payments.csv'))
    bureau_df = pd.read_csv(os.path.join(RAW_DIR, 'bureau.csv'))
    return app_df, install_df, bureau_df