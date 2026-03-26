import pandas as pd

def transform_application(app_df):
    print("Transforming application data...")
    df = app_df.copy()

    # Transform time features: DAYS_BIRTH and DAYS_EMPLOYED to years
    df['AGE_YEARS'] = (df['DAYS_BIRTH'] / -365.25).fillna(0).astype('float32')
    df['EMPLOYMENT_YEARS'] = (df['DAYS_EMPLOYED'] / -365.25).apply(lambda x: x if x > 0 else 0).astype('float32')

    # Handle missing values
    cols_to_fill_str = ['CODE_GENDER', 'FLAG_OWN_CAR', 'FLAG_OWN_REALTY', 'NAME_INCOME_TYPE', 'NAME_EDUCATION_TYPE', 'NAME_FAMILY_STATUS']
    df[cols_to_fill_str] = df[cols_to_fill_str].fillna('Unknown')

    cols_to_fill_num = ['AMT_INCOME_TOTAL', 'AMT_CREDIT', 'AMT_ANNUITY', 'EXT_SOURCE_1', 'EXT_SOURCE_2', 'EXT_SOURCE_3']
    df[cols_to_fill_num] = df[cols_to_fill_num].fillna(0)

    # Only keep relevant columns for modeling
    keep_cols = ['SK_ID_CURR', 'TARGET', 'CODE_GENDER', 'FLAG_OWN_CAR', 'FLAG_OWN_REALTY', 'CNT_CHILDREN',
                 'AMT_INCOME_TOTAL', 'AMT_CREDIT', 'AMT_ANNUITY', 'NAME_INCOME_TYPE', 'NAME_EDUCATION_TYPE',
                 'NAME_FAMILY_STATUS', 'AGE_YEARS', 'EMPLOYMENT_YEARS', 'EXT_SOURCE_1', 'EXT_SOURCE_2', 'EXT_SOURCE_3']
    return df[keep_cols]

def transform_installments(install_df, app_dim_df):
    print("Transforming installments data...")
    df = install_df.copy()

    # Handle NULL values
    df = df.fillna(0)

    # Feature engineering
    df['DAYS_LATE'] = (df['DAYS_ENTRY_PAYMENT'] - df['DAYS_INSTALMENT']).astype('float32') # If > 0 then late
    df['IS_UNDERPAID'] = (df['AMT_PAYMENT'] < df['AMT_INSTALMENT']).astype('int8')

    # Denormalizing
    df = df.merge(app_dim_df[['SK_ID_CURR', 'CODE_GENDER', 'AGE_YEARS']], on='SK_ID_CURR', how='inner')

    keep_cols = ['SK_ID_CURR', 'SK_ID_PREV', 'CODE_GENDER', 'AGE_YEARS', 'NUM_INSTALMENT_NUMBER', 
                 'DAYS_INSTALMENT', 'DAYS_ENTRY_PAYMENT', 'AMT_INSTALMENT', 'AMT_PAYMENT', 'DAYS_LATE', 'IS_UNDERPAID']
    return df[keep_cols]

def transform_bureau(bureau_df, app_dim_df):
    print("Transforming bureau data...")
    df = bureau_df.copy()
    df = df.fillna(0)

    # Handle NULL string values
    df['CREDIT_ACTIVE'] = df['CREDIT_ACTIVE'].astype(str)
    df['CREDIT_CURRENCY'] = df['CREDIT_CURRENCY'].astype(str)
    df['CREDIT_TYPE'] = df['CREDIT_TYPE'].astype(str)

    # Denormalizing
    df = df.merge(app_dim_df[['SK_ID_CURR', 'CODE_GENDER']], on='SK_ID_CURR', how='inner')

    keep_cols = ['SK_ID_CURR', 'SK_ID_BUREAU', 'CODE_GENDER', 'CREDIT_ACTIVE', 'CREDIT_CURRENCY', 
                 'DAYS_CREDIT', 'CREDIT_DAY_OVERDUE', 'AMT_CREDIT_SUM', 'AMT_CREDIT_SUM_DEBT', 
                 'AMT_CREDIT_SUM_OVERDUE', 'CREDIT_TYPE']
    return df[keep_cols]