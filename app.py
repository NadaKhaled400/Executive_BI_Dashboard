import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(page_title="Executive BI Dashboard", layout="wide")
st.title("Executive BI Dashboard")

@st.cache_data
def load_data():
    data = pd.read_csv("Data/SampleSuperstore.csv")
    data.columns = data.columns.str.strip()
    return data

df = load_data()
all_df = df.copy()

st.sidebar.header("Filters")
regions = ["All"] + sorted(df["Region"].dropna().unique().tolist())
region = st.sidebar.selectbox("Region", regions)

if region != "All":
    df = df[df["Region"] == region]

segments = ["All"] + sorted(df["Segment"].dropna().unique().tolist())
segment = st.sidebar.selectbox("Segment", segments)

if segment != "All":
    df = df[df["Segment"] == segment]

if df.empty:
    st.warning("No data matches these filters.")
    st.stop()

sales = df["Sales"].sum()
profit = df["Profit"].sum()
orders = len(df)
quantity = df["Quantity"].sum()
profit_margin = (profit / sales * 100) if sales else 0

overall_sales = all_df["Sales"].sum()
overall_profit = all_df["Profit"].sum()
overall_orders = len(all_df)
overall_quantity = all_df["Quantity"].sum()
overall_margin = (overall_profit / overall_sales * 100) if overall_sales else 0

sales_share = (sales / overall_sales * 100) if overall_sales else 0
profit_share = (profit / overall_profit * 100) if overall_profit else 0
orders_share = (orders / overall_orders * 100) if overall_orders else 0
quantity_share = (quantity / overall_quantity * 100) if overall_quantity else 0

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Total Sales", f"${sales:,.0f}", f"{sales_share:.1f}% of total")
col2.metric("Total Profit", f"${profit:,.0f}", f"{profit_share:.1f}% of total")
col3.metric("Transactions", f"{orders:,}", f"{orders_share:.1f}% of total")
col4.metric("Units Sold", f"{quantity:,}", f"{quantity_share:.1f}% of total")
col5.metric(
    "Profit Margin",
    f"{profit_margin:.1f}%",
    f"{profit_margin - overall_margin:+.1f} pts vs overall"
)


sales_by_category = df.groupby("Category")["Sales"].sum()
profit_by_region = df.groupby("Region")["Profit"].sum()

st.info(
    f"Insight: {sales_by_category.idxmax()} has the highest sales, "
    f"and {profit_by_region.idxmax()} has the highest profit."
)

st.download_button(
    label="Download Filtered Data as CSV",
    data=df.to_csv(index=False).encode("utf-8-sig"),
    file_name="filtered_superstore.csv",
    mime="text/csv"
)

st.subheader("Sales by Category")
category_sales = df.groupby("Category", as_index=False)["Sales"].sum()
fig1 = px.bar(category_sales, x="Category", y="Sales", color="Category")
st.plotly_chart(fig1, width="stretch")



st.subheader("Top 5 Sub-Categories by Sales")

top_subcategories = (
    df.groupby("Sub-Category", as_index=False)["Sales"]
    .sum()
    .nlargest(5, "Sales")
)

fig_top = px.bar(
    top_subcategories,
    x="Sales",
    y="Sub-Category",
    orientation="h",
    color="Sales"
)

st.plotly_chart(fig_top, width="stretch")

left, right = st.columns(2)

with left:
    st.subheader("Profit by Region")
    region_profit = df.groupby("Region", as_index=False)["Profit"].sum()
    fig2 = px.bar(region_profit, x="Region", y="Profit", color="Region")
    st.plotly_chart(fig2, width="stretch")

with right:
    st.subheader("Sales and Profit")
    fig3 = px.scatter(
        df, x="Sales", y="Profit", color="Category",
    
    )
    st.plotly_chart(fig3, width="stretch")

    categories = ["All"] + sorted(df["Category"].dropna().unique().tolist())
category = st.sidebar.selectbox("Category", categories)

if category != "All":
    df = df[df["Category"] == category]