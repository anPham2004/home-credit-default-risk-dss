CREATE DATABASE IF NOT EXISTS credit_risk_dw;

USE credit_risk_dw;

-- Create current applications table
CREATE TABLE IF NOT EXISTS fact_current_applications (
    SK_ID_CURR Int32,
    TARGET Int8,
    CODE_GENDER String,
    FLAG_OWN_CAR String,
    FLAG_OWN_REALTY String,
    CNT_CHILDREN Int32,
    AMT_INCOME_TOTAL Float64,
    AMT_CREDIT Float64,
    AMT_ANNUITY Float64,
    NAME_INCOME_TYPE String,
    NAME_EDUCATION_TYPE String,
    NAME_FAMILY_STATUS String,
    AGE_YEARS Float32, -- Will be calculated from DAYS_BIRTH
    EMPLOYMENT_YEARS Float32, -- Will be calculated from DAYS_EMPLOYED
    EXT_SOURCE_1 Float64,
    EXT_SOURCE_2 Float64,
    EXT_SOURCE_3 Float64
) ENGINE = MergeTree()
ORDER BY (SK_ID_CURR, TARGET);

-- Create history installments table
CREATE TABLE IF NOT EXISTS fact_installment_payments (
    SK_ID_CURR Int32,
    SK_ID_PREV Int32,
    CODE_GENDER String, -- Embedded from application
    AGE_YEARS Float32, -- Embedded from application
    NUM_INSTALMENT_NUMBER Int32,
    DAYS_INSTALMENT Float32, -- Installment due date
    DAYS_ENTRY_PAYMENT Float32, -- Actual payment date
    AMT_INSTALMENT Float64, -- Amount paid
    AMT_PAYMENT Float64, -- Actual amount paid
    DAYS_LATE Float32, -- Derived as DAYS_ENTRY_PAYMENT - DAYS_INSTALMENT
    IS_UNDERPAID Int8 -- Derived as 1 if AMT_PAYMENT < AMT_INSTALMENT else 0
) ENGINE = MergeTree()
ORDER BY (SK_ID_CURR, SK_ID_PREV);

-- Create CIC data / external organizations table
CREATE TABLE IF NOT EXISTS fact_bureau_credits (
    SK_ID_CURR Int32,
    SK_ID_BUREAU Int32,
    CODE_GENDER String, -- Embedded from application
    CREDIT_ACTIVE String, -- Status: Closed, Active, Sold, Bad debt
    CREDIT_CURRENCY String,
    DAYS_CREDIT Float32, -- Days since credit was taken
    CREDIT_DAY_OVERDUE Int32, -- Number of days overdue
    AMT_CREDIT_SUM Float64, -- Total amount of credit taken
    AMT_CREDIT_SUM_DEBT Float64, -- Current debt amount
    AMT_CREDIT_SUM_OVERDUE Float64, -- Amount overdue
    CREDIT_TYPE String
) ENGINE = MergeTree()
ORDER BY (SK_ID_CURR, SK_ID_BUREAU);