import streamlit as st
import clickhouse_connect
import pandas as pd
import plotly.express as px
import os

# Page Config
st.set_page_config(page_title="Credit Risk Dashboard", layout="wide")

# Connect to ClickHouse (Using cache to speed up connections)
@st.cache_resource
def get_client():
    return clickhouse_connect.get_client(
        host='clickhouse',
        port=8123,
        username=os.getenv('CLICKHOUSE_USER', 'default'),
        password=os.getenv('CLICKHOUSE_PASSWORD', ''),
        database=os.getenv('CLICKHOUSE_DB', 'credit_risk_dw')
    )
client = get_client()

# Sidebar Filters
st.sidebar.title("Interactive Filters")
# Fetch the Income_Type list to filter
income_types = client.query_df("SELECT DISTINCT NAME_INCOME_TYPE FROM fact_current_applications ORDER BY NAME_INCOME_TYPE")['NAME_INCOME_TYPE'].tolist()
income_types.insert(0, 'All Groups')
selected_income = st.sidebar.selectbox("Source of Income", income_types)

gender_filter = st.sidebar.selectbox("Gender", ['All', 'M', 'F'])

where_clauses = []
if selected_income != 'All Groups':
    where_clauses.append(f"NAME_INCOME_TYPE = '{selected_income}'")
if gender_filter != 'All':
    where_clauses.append(f"CODE_GENDER = '{gender_filter}'")
where_sql = "WHERE " + " AND ".join(where_clauses) if where_clauses else ""

# Main Dashboard
st.title("Credit Risk and Customer Behavior Analysis Dashboard")

# Add tabs
tab1, tab2 = st.tabs(["Macro View (Management)", "Micro View (Individual Analysis)"])

with tab1:
    # Retrieving Overview Data
    query_kpi = f"""
        SELECT
            COUNT(*) as total_apps,
            AVG(TARGET) * 100 as default_rate,
            AVG(AMT_CREDIT) as avg_credit
        FROM fact_current_applications
        {where_sql}
    """
    df_kpi = client.query_df(query_kpi)
    # Display KPIs
    col_kpi1, col_kpi2, col_kpi3 = st.columns(3)
    col_kpi1.metric("Total Applications", f"{df_kpi['total_apps'][0]:,.0f}")
    col_kpi2.metric("General Default Rate (%)", f"{df_kpi['default_rate'][0]:.2f}%")
    col_kpi3.metric("Average Credit Amount", f"${df_kpi['avg_credit'][0]:,.0f}")
    st.divider()

    # Graph 1: Classify Risk by Income
    st.subheader("Analyzing Default Status by Income Source")
    query_default_rate = f"""
        SELECT
            NAME_INCOME_TYPE,
            COUNT(*) as Total_Customers,
            AVG(TARGET) * 100 as Default_Rate_Percentage
        FROM fact_current_applications {where_sql}
        GROUP BY NAME_INCOME_TYPE ORDER BY Total_Customers DESC
    """
    df_risk = client.query_df(query_default_rate)

    fig_risk = px.bar(
        df_risk, x='NAME_INCOME_TYPE', y='Default_Rate_Percentage', color='Default_Rate_Percentage',
        text_auto='.2f', color_continuous_scale='Reds', 
        labels={
            'NAME_INCOME_TYPE': 'Income Source Groups',
            'Default_Rate_Percentage': 'Default Rate (%)'
        }
    )
    st.plotly_chart(fig_risk, use_container_width=True)

    # Graph 2: Analyzing Customer Groups by Education and Family Status
    st.subheader("Impacts of Education and Family Status on Risk")
    query_edu = f"""
        SELECT
            NAME_EDUCATION_TYPE,
            NAME_FAMILY_STATUS,
            COUNT(*) as Total_Customers,
            AVG(TARGET) * 100 as Default_Rate
        FROM fact_current_applications {where_sql}
        GROUP BY NAME_EDUCATION_TYPE, NAME_FAMILY_STATUS
        HAVING Total_Customers > 100
    """
    df_edu = client.query_df(query_edu)

    fig_edu = px.treemap(
        df_edu, path=['NAME_EDUCATION_TYPE', 'NAME_FAMILY_STATUS'], values='Total_Customers', 
        color='Default_Rate', color_continuous_scale='RdYlGn_r',
        labels={'Default_Rate': 'Default Rate (%)', 'Total_Customers': 'Number of Customers'}
    )
    fig_edu.update_layout(margin=dict(t=20, l=10, r=10, b=10))
    st.plotly_chart(fig_edu, use_container_width=True)

    # Graph 3: Analyzing Credit Limit and Risk by Income Segments
    st.subheader("Credit Amount and Risk by Income Segments")
    query_income_band = f"""
        SELECT
            CASE
                WHEN AMT_INCOME_TOTAL < 100000 THEN 'Under 100K'
                WHEN AMT_INCOME_TOTAL >= 100000 AND AMT_INCOME_TOTAL < 200000 THEN '100K-200K'
                WHEN AMT_INCOME_TOTAL >= 200000 AND AMT_INCOME_TOTAL < 300000 THEN '200K-300K'
                ELSE 'Over 300K'
            END AS Income_Band,
            AVG(AMT_CREDIT) as Avg_Credit,
            AVG(TARGET) * 100 as Default_Rate
        FROM fact_current_applications {where_sql}
        GROUP BY Income_Band
        ORDER BY Income_Band
    """
    df_income_band = client.query_df(query_income_band)

    col3_1, col3_2 = st.columns(2)
    with col3_1:
        fig_avg_credit = px.bar(
            df_income_band, x='Income_Band', y='Avg_Credit', 
            text_auto='.0s', color='Income_Band',
            title="Average Credit Amount",
            labels={'Income_Band': 'Income Band ($)', 'Avg_Credit': 'Average Credit Amount ($)'},
            color_discrete_sequence=px.colors.qualitative.Pastel
        )
        fig_avg_credit.update_layout(showlegend=False)
        st.plotly_chart(fig_avg_credit, use_container_width=True)

    with col3_2:
        fig_band_risk = px.line(
            df_income_band, x='Income_Band', y='Default_Rate', markers=True,
            title="Default Rate (%)",
            labels={'Income_Band': 'Income Band ($)', 'Default_Rate': 'Default Rate (%)'}
        )
        fig_band_risk.update_traces(line_color='red', line_width=3, marker=dict(size=10, color='darkred'))
        st.plotly_chart(fig_band_risk, use_container_width=True)

    # Graph 4: Installment Payment History
    st.subheader("Late Installment Payment Behavior by Age")
    query_late = f"""
        SELECT
            CASE
                WHEN AGE_YEARS < 30 THEN 'Under 30'
                WHEN AGE_YEARS BETWEEN 30 AND 50 THEN '30-50'
                ELSE 'Over 50'
            END AS Age_Group,
            AVG(DAYS_LATE) as Avg_Days_Late,
            AVG(IS_UNDERPAID) * 100 as Underpaid_Percentage
        FROM fact_installment_payments
        WHERE DAYS_LATE > 0
        GROUP BY Age_Group
        ORDER BY Avg_Days_Late DESC
    """
    df_late = client.query_df(query_late)

    col1, col2 = st.columns(2)
    with col1:
        fig_late = px.line(df_late, x='Age_Group', y='Avg_Days_Late', markers=True,
                        labels={'Age_Group': 'Age Group', 'Avg_Days_Late': 'Average Late Days'}
        )
        st.plotly_chart(fig_late, use_container_width=True)
    with col2:
        fig_under = px.bar(df_late, x='Age_Group', y='Underpaid_Percentage', color='Age_Group',
                        labels={'Age_Group': 'Age Group', 'Underpaid_Percentage': 'Underpaid Installments Rate (%)'}
        )
        st.plotly_chart(fig_under, use_container_width=True)

    # Graph 5: Financial Structure and Bad Debt Rate
    st.subheader("Asset Ownership Structure (House/Car) and Accompanying Risk")
    query_assets = f"""
        SELECT
            CASE
                WHEN FLAG_OWN_CAR = 'Y' AND FLAG_OWN_REALTY = 'Y' THEN 'House & Car Owners'
                WHEN FLAG_OWN_CAR = 'N' AND FLAG_OWN_REALTY = 'Y' THEN 'House Owners Only'
                WHEN FLAG_OWN_CAR = 'Y' AND FLAG_OWN_REALTY = 'N' THEN 'Car Owners Only'
                ELSE 'Neither'
            END AS Asset_Profile,
            COUNT(*) as Total_Customers,
            AVG(TARGET) * 100 as Default_Rate
        FROM fact_current_applications {where_sql}
        GROUP BY Asset_Profile
        ORDER BY Asset_Profile
    """
    df_assets = client.query_df(query_assets)

    col5_1, col5_2 = st.columns(2)
    with col5_1:
        fig_pie = px.pie(
            df_assets, values='Total_Customers', names='Asset_Profile',
            hole=0.4,
            title="Customer Distribution by Asset Profile",
            color_discrete_sequence=px.colors.sequential.Teal_r
        )
        fig_pie.update_traces(textposition='inside', textinfo='percent+label')
        fig_pie.update_layout(showlegend=False)
        st.plotly_chart(fig_pie, use_container_width=True)

    with col5_2:
        fig_asset_risk = px.bar(
            df_assets, x='Asset_Profile', y='Default_Rate',
            text_auto='.2f', color='Asset_Profile',
            title="Default Rate (%) by Asset Profile",
            labels={'Asset_Profile': 'Asset Profile', 'Default_Rate': 'Default Rate (%)'}
        )
        fig_asset_risk.update_layout(showlegend=False)
        st.plotly_chart(fig_asset_risk, use_container_width=True)

with tab2:
    st.header("Applicant Profiling for Credit Approval")

    col_search1, col_search2, col_blank = st.columns([2, 1, 3])
    with col_search1:
        search_id = st.number_input("Enter Applicant ID (SK_ID_CURR)", min_value=100000, step=1, value=100002)
    with col_search2:
        st.markdown("<div style='margin-top: 28px;'></div>", unsafe_allow_html=True)
        search_btn = st.button("🔍 Analyze", type="primary", use_container_width=True)

    if search_btn or search_id:
        # Fetching basic applicant info
        query_app_info = f"SELECT * FROM fact_current_applications WHERE SK_ID_CURR = {search_id}"
        df_app_info = client.query_df(query_app_info)

        if df_app_info.empty:
            st.error(f"Applicant ID {search_id} not found in the database.")
        else:
            st.success(f"Applicant Data Retrieved for ID: {search_id}")

            # Personal Information Card
            st.subheader("1. General Profile")
            p_col1, p_col2, p_col3, p_col4 = st.columns(4)
            p_col1.metric("Gender", df_app_info['CODE_GENDER'][0])
            p_col2.metric("Age (Years)", f"{df_app_info['AGE_YEARS'][0]:.1f}")
            p_col3.metric("Income Source", df_app_info['NAME_INCOME_TYPE'][0])
            p_col4.metric("Total Income", f"${df_app_info['AMT_INCOME_TOTAL'][0]:,.0f}")

            p_col5, p_col6, p_col7, p_col8 = st.columns(4)
            p_col5.metric("Requested Credit", f"${df_app_info['AMT_CREDIT'][0]:,.0f}")
            p_col6.metric("Employmment (Years)", f"{df_app_info['EMPLOYMENT_YEARS'][0]:.1f}")
            p_col7.metric("Own Realty", df_app_info['FLAG_OWN_REALTY'][0])
            p_col8.metric("Own Car", df_app_info['FLAG_OWN_CAR'][0])

            st.divider()

            # Historical Installment Payments
            st.subheader("2. Internal Installment Payment History")
            query_ind_install = f"""
                SELECT DAYS_INSTALMENT, AMT_INSTALMENT, AMT_PAYMENT, DAYS_LATE, IS_UNDERPAID
                FROM fact_installment_payments
                WHERE SK_ID_CURR = {search_id}
                ORDER BY DAYS_INSTALMENT DESC
            """
            df_ind_install = client.query_df(query_ind_install)

            if df_ind_install.empty:
                st.info("No internal installment history found.")
            else:
                total_late = df_ind_install[df_ind_install['DAYS_LATE'] > 0].shape[0]
                st.write(f"**Found {len(df_ind_install)} past payments. {total_late} were paid late.**")

                fig_ind_late = px.bar(
                    df_ind_install, x='DAYS_INSTALMENT', y='DAYS_LATE',
                    title="Late Days Trend Over Time (Negative means early, Positive means late)",
                    labels={'DAYS_INSTALMENT': 'Days Since Application', 'DAYS_LATE': 'Days Late'}
                )
                fig_ind_late.add_hline(y=0, line_dash="dash", line_color="green")
                st.plotly_chart(fig_ind_late, use_container_width=True)

            # CIC Data / External Credit History
            st.subheader("3. External Bureau Credit History")
            query_ind_bureau = f"""
                SELECT CREDIT_ACTIVE, CREDIT_TYPE, CREDIT_CURRENCY, AMT_CREDIT_SUM, AMT_CREDIT_SUM_DEBT
                FROM fact_bureau_credits
                WHERE SK_ID_CURR = {search_id}
            """
            df_ind_bureau = client.query_df(query_ind_bureau)

            if df_ind_bureau.empty:
                st.info("No external bureau credit records found.")
            else:
                st.dataframe(df_ind_bureau, use_container_width=True)