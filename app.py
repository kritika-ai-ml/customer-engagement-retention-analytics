
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(
    page_title="Customer Retention Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("Customer Engagement & Product Utilization Analytics")
st.subheader("Customer Retention Strategy Dashboard")

df = pd.read_csv("European_Bank_Analytics_Final.csv")

# Interactive Filters
st.sidebar.header("Customer Filters")

geography_filter = st.sidebar.multiselect(
    "Select Geography",
    options=sorted(df['Geography'].unique()),
    default=sorted(df['Geography'].unique())
)

gender_filter = st.sidebar.multiselect(
    "Select Gender",
    options=sorted(df['Gender'].unique()),
    default=sorted(df['Gender'].unique())
)

engagement_filter = st.sidebar.multiselect(
    "Select Engagement Segment",
    options=sorted(df['EngagementSegment'].unique()),
    default=sorted(df['EngagementSegment'].unique())
)

product_filter = st.sidebar.slider(
    "Number of Products",
    min_value=int(df['NumOfProducts'].min()),
    max_value=int(df['NumOfProducts'].max()),
    value=(
        int(df['NumOfProducts'].min()),
        int(df['NumOfProducts'].max())
    )
)
salary_threshold = st.sidebar.slider(
    "Minimum Estimated Salary",
    min_value=int(df['EstimatedSalary'].min()),
    max_value=int(df['EstimatedSalary'].max()),
    value=int(df['EstimatedSalary'].median())
)
# Apply Filters
filtered_df = df[
    (df['Geography'].isin(geography_filter)) &
    (df['Gender'].isin(gender_filter)) &
    (df['EngagementSegment'].isin(engagement_filter)) &
    (df['NumOfProducts'].between(product_filter[0], product_filter[1])) &
    (df['EstimatedSalary'] >= salary_threshold)
]
if filtered_df.empty:
    st.warning("No customers match the selected filters.")
    st.stop()

# Calculate KPIs using filtered data
active_retention = (
    1 - filtered_df[filtered_df['IsActiveMember'] == 1]['Exited'].mean()
) * 100

inactive_retention = (
    1 - filtered_df[filtered_df['IsActiveMember'] == 0]['Exited'].mean()
) * 100

engagement_ratio = (
    active_retention / inactive_retention
    if inactive_retention > 0 else 0
)

product_depth = filtered_df['NumOfProducts'].mean()

high_balance = filtered_df[
    filtered_df['Balance'] > filtered_df['Balance'].mean()
]

high_balance_disengaged = high_balance[
    high_balance['IsActiveMember'] == 0
]

disengagement_rate = (
    len(high_balance_disengaged) / len(high_balance) * 100
    if len(high_balance) > 0 else 0
)

credit_customers = filtered_df[filtered_df['HasCrCard'] == 1]

credit_stickiness = (
    (credit_customers['Exited'] == 0).mean() * 100
    if len(credit_customers) > 0 else 0
)

relationship_strength = filtered_df[
    'RelationshipStrengthIndex'
].mean()

# KPI Cards
st.markdown("## Key Performance Indicators")

col1, col2, col3, col4, col5 = st.columns(5)

col1.metric("Engagement Retention Ratio", round(engagement_ratio, 2))
col2.metric("Product Depth Index", round(product_depth, 2))
col3.metric("High-Balance Disengagement", f"{disengagement_rate:.2f}%")
col4.metric("Credit Card Stickiness", f"{credit_stickiness:.2f}%")
col5.metric("Relationship Strength", round(relationship_strength, 2))

st.metric("Customers After Filtering", len(filtered_df))

# Churn and Engagement Analysis
st.markdown("## Customer Churn and Engagement Analysis")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Customer Churn Distribution")

    churn_counts = filtered_df['Exited'].value_counts().sort_index()

    fig, ax = plt.subplots()
    sns.barplot(x=churn_counts.index, y=churn_counts.values, ax=ax)

    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Stayed", "Exited"])
    ax.set_xlabel("Customer Status")
    ax.set_ylabel("Number of Customers")

    st.pyplot(fig)
    plt.close(fig)

with col2:
    st.subheader("Customer Engagement Distribution")

    engagement_counts = filtered_df['IsActiveMember'].value_counts().sort_index()

    fig, ax = plt.subplots()
    sns.barplot(x=engagement_counts.index, y=engagement_counts.values, ax=ax)

    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Inactive", "Active"])
    ax.set_xlabel("Engagement Status")
    ax.set_ylabel("Number of Customers")

    st.pyplot(fig)
    plt.close(fig)

# Product Utilization
st.markdown("## Product Utilization Analysis")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Customers by Number of Products")

    fig, ax = plt.subplots()
    sns.countplot(data=filtered_df, x='NumOfProducts', ax=ax)

    ax.set_xlabel("Number of Products")
    ax.set_ylabel("Number of Customers")

    st.pyplot(fig)
    plt.close(fig)

with col2:
    st.subheader("Churn Rate by Number of Products")

    product_churn = filtered_df.groupby('NumOfProducts')['Exited'].mean() * 100

    fig, ax = plt.subplots()
    sns.barplot(x=product_churn.index, y=product_churn.values, ax=ax)

    ax.set_xlabel("Number of Products")
    ax.set_ylabel("Churn Rate (%)")

    st.pyplot(fig)
    plt.close(fig)

# High-Value Disengaged Customer Detector
st.markdown("## High-Value Disengaged Customer Detector")

balance_threshold = st.slider(
    "Minimum Customer Balance",
    min_value=0,
    max_value=int(df['Balance'].max()),
    value=int(df['Balance'].mean())
)

high_value_customers = filtered_df[
    (filtered_df['Balance'] >= balance_threshold) &
    (filtered_df['IsActiveMember'] == 0)
]

st.metric("High-Value Disengaged Customers", len(high_value_customers))

st.dataframe(
    high_value_customers[
        ['CustomerId', 'Geography', 'Age', 'Balance',
         'NumOfProducts', 'Exited']
    ],
    use_container_width=True
)

# Retention Strength Analysis
st.markdown("## Retention Strength Analysis")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Relationship Strength by Customer Status")

    strength_data = filtered_df.groupby('Exited')[
        'RelationshipStrengthIndex'
    ].mean()

    fig, ax = plt.subplots()
    sns.barplot(x=strength_data.index, y=strength_data.values, ax=ax)

    ax.set_xticks([0, 1])
    ax.set_xticklabels(["Stayed", "Exited"])
    ax.set_xlabel("Customer Status")
    ax.set_ylabel("Average Relationship Strength")

    st.pyplot(fig)
    plt.close(fig)

with col2:
    st.subheader("Churn Rate by Engagement Segment")

    segment_churn = filtered_df.groupby(
        'EngagementSegment'
    )['Exited'].mean() * 100

    fig, ax = plt.subplots()
    sns.barplot(
        x=segment_churn.values,
        y=segment_churn.index,
        ax=ax
    )

    ax.set_xlabel("Churn Rate (%)")
    ax.set_ylabel("Engagement Segment")

    st.pyplot(fig)
    plt.close(fig)

# Salary-Balance Mismatch Analysis
st.markdown("## Salary-Balance Mismatch Analysis")

salary_reference = df['EstimatedSalary'].median()
balance_reference = df['Balance'].median()

salary_balance_mismatch = filtered_df[
    (filtered_df['EstimatedSalary'] >= salary_reference) &
    (filtered_df['Balance'] < balance_reference)
]

st.metric(
    "Higher-Salary / Lower-Balance Customers",
    len(salary_balance_mismatch)
)

st.dataframe(
    salary_balance_mismatch[
        ['CustomerId', 'Geography', 'EstimatedSalary',
         'Balance', 'IsActiveMember', 'Exited']
    ],
    use_container_width=True
)

# Filtered Dataset
st.markdown("## Filtered Customer Data")
st.dataframe(filtered_df, use_container_width=True)
