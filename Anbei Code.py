import streamlit as st
import pandas as pd
import plotly.express as px
import datetime

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="Interactive Business Insights",
    page_icon="📈",
    layout="wide"
)

# --- MOCK DATA GENERATION ---
# (In production, replace this with: df = pd.read_csv("your_data.csv"))
@st.cache_data
def get_data():
    data = {
        "Date": pd.date_range(start="2026-01-01", end="2026-05-15", freq="D").repeat(3),
        "Region": ["North", "East", "West"] * 135,
        "Product_Category": ["Electronics", "Apparel", "Home & Kitchen", "Office Supplies", "Books"] * 81,
        "Sales": [round(x, 2) for x in (pd.Series(range(405)) * 1.5 + 100).sample(frac=1).tolist()],
        "Profit": [round(x, 2) for x in (pd.Series(range(405)) * 0.4 + 20).sample(frac=1).tolist()],
        "Satisfaction_Score": [round(x, 1) for x in (pd.Series(range(405)) % 5 + 1).sample(frac=1).tolist()]
    }
    return pd.DataFrame(data)

df = get_data()

# --- SIDEBAR / FILTER CONTROLS ---
st.sidebar.header("📊 Filter Dashboard")

# Date Range Filter
min_date = df["Date"].min().to_pydatetime()
max_date = df["Date"].max().to_pydatetime()
date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# Region Multi-select
regions = st.sidebar.multiselect(
    "Select Region(s)",
    options=df["Region"].unique(),
    default=df["Region"].unique()
)

# Product Category Dropdown
categories = st.sidebar.multiselect(
    "Select Product Category",
    options=df["Product_Category"].unique(),
    default=df["Product_Category"].unique()
)

# Filter Logic Application
# Safely handle incomplete date selections during user typing
if len(date_range) == 2:
    start_date, end_date = date_range
    mask = (
        (df["Date"].dt.date >= start_date) & 
        (df["Date"].dt.date <= end_date) & 
        (df["Region"].isin(regions)) & 
        (df["Product_Category"].isin(categories))
    )
    filtered_df = df[mask]
else:
    filtered_df = df[df["Region"].isin(regions) & df["Product_Category"].isin(categories)]

# --- MAIN DASHBOARD INTERFACE ---
st.title("📈 Executive Performance Dashboard")
st.markdown("Interact with the filters in the sidebar to dynamically change the visualizations.")
st.markdown("---")

# --- KPI METRICS ---
st.subheader("Key Metrics")
kpi1, kpi2, kpi3, kpi4 = st.columns(4)

total_sales = filtered_df["Sales"].sum()
total_profit = filtered_df["Profit"].sum()
profit_margin = (total_profit / total_sales) * 100 if total_sales > 0 else 0
avg_satisfaction = filtered_df["Satisfaction_Score"].mean()

with kpi1:
    st.metric(label="Total Sales", value=f"${total_sales:,.2f}")
with kpi2:
    st.metric(label="Total Profit", value=f"${total_profit:,.2f}")
with kpi3:
    st.metric(label="Profit Margin", value=f"{profit_margin:.1f}%")
with kpi4:
    st.metric(label="Avg Customer Satisfaction", value=f"{avg_satisfaction:.2f} / 5.0")

st.markdown("---")

# --- VISUALIZATIONS ---
st.subheader("Deep Dive Analysis")
col1, col2 = st.columns(2)

with col1:
    st.markdown("#### Sales Trend Over Time")
    # Group by date to show a clean line chart timeline
    timeline_df = filtered_df.groupby("Date")["Sales"].sum().reset_index()
    fig_line = px.line(
        timeline_df, 
        x="Date", 
        y="Sales", 
        title="Daily Revenue Projection",
        template="plotly_white"
    )
    st.plotly_chart(fig_line, use_container_width=True)

with col2:
    st.markdown("#### Sales Breakdown by Category")
    fig_bar = px.bar(
        filtered_df, 
        x="Product_Category", 
        y="Sales", 
        color="Region",
        barmode="group",
        title="Category Revenue by Region",
        template="plotly_white"
    )
    st.plotly_chart(fig_bar, use_container_width=True)

# --- DATA VIEW EXPANDER ---
st.markdown("---")
with st.expander("👀 View Filtered Raw Dataset"):
    st.dataframe(filtered_df, use_container_width=True)