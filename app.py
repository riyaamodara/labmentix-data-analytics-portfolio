import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# ---------------------------------------------------------
# E-commerce Sales & Revenue Analytics Dashboard
# Portfolio project built with Streamlit, Pandas and Plotly
# ---------------------------------------------------------

st.set_page_config(
    page_title="E-commerce Sales Analytics",
    page_icon="📊",
    layout="wide"
)

st.title("📊 E-commerce Sales & Revenue Analytics")
st.markdown(
    "An interactive portfolio dashboard to explore sales, revenue, "
    "profitability, customers, products and sales channels."
)

st.warning(
    "Dataset disclosure: this dashboard uses 5,000 synthetically generated "
    "practice orders. It is not real company or retailer data."
)

# Load the CSV stored in the same GitHub repository folder as this app.py.
@st.cache_data
def load_data():
    csv_path = Path(__file__).parent / "ecommerce_orders.csv"

    if not csv_path.exists():
        raise FileNotFoundError(
            "ecommerce_orders.csv was not found. Upload the CSV into the "
            "same repository folder as app.py."
        )

    data = pd.read_csv(csv_path, parse_dates=["Order_Date"])

    # Handle missing categorical values.
    for column in ["Region", "Payment_Method"]:
        if column in data.columns:
            data[column] = data[column].fillna("Unknown")

    # Ensure expected numeric columns are numeric.
    numeric_columns = [
        "Units_Sold", "Unit_Price", "Discount_Rate",
        "Revenue", "Cost", "Profit"
    ]
    for column in numeric_columns:
        if column in data.columns:
            data[column] = pd.to_numeric(data[column], errors="coerce")

    data = data.dropna(subset=["Order_Date", "Revenue", "Profit"])
    return data


try:
    df = load_data()
except Exception as error:
    st.error(f"Could not load the dataset: {error}")
    st.info(
        "Check that ecommerce_orders.csv is uploaded beside app.py "
        "in the GitHub repository."
    )
    st.stop()

# -------------------------- Filters --------------------------

st.sidebar.header("Dashboard filters")

minimum_date = df["Order_Date"].min().date()
maximum_date = df["Order_Date"].max().date()

selected_dates = st.sidebar.date_input(
    "Order date range",
    value=(minimum_date, maximum_date),
    min_value=minimum_date,
    max_value=maximum_date
)

all_regions = sorted(df["Region"].dropna().unique().tolist())
all_categories = sorted(df["Category"].dropna().unique().tolist())
all_channels = sorted(df["Sales_Channel"].dropna().unique().tolist())

selected_regions = st.sidebar.multiselect(
    "Region", all_regions, default=all_regions
)
selected_categories = st.sidebar.multiselect(
    "Category", all_categories, default=all_categories
)
selected_channels = st.sidebar.multiselect(
    "Sales channel", all_channels, default=all_channels
)

filtered = df.copy()

if isinstance(selected_dates, (tuple, list)) and len(selected_dates) == 2:
    start_date, end_date = selected_dates
    filtered = filtered[
        filtered["Order_Date"].dt.date.between(start_date, end_date)
    ]

filtered = filtered[
    filtered["Region"].isin(selected_regions)
    & filtered["Category"].isin(selected_categories)
    & filtered["Sales_Channel"].isin(selected_channels)
]

if filtered.empty:
    st.warning("No records match these filters. Change the selections in the sidebar.")
    st.stop()

# -------------------------- KPIs --------------------------

total_orders = filtered["Order_ID"].nunique()
unique_customers = filtered["Customer_ID"].nunique()
total_units = int(filtered["Units_Sold"].sum())
total_revenue = filtered["Revenue"].sum()
total_profit = filtered["Profit"].sum()
profit_margin = total_profit / total_revenue if total_revenue else 0
average_order_value = (
    filtered.groupby("Order_ID")["Revenue"].sum().mean()
)

st.subheader("Business performance at a glance")

kpi1, kpi2, kpi3, kpi4, kpi5 = st.columns(5)
kpi1.metric("Total Orders", f"{total_orders:,}")
kpi2.metric("Unique Customers", f"{unique_customers:,}")
kpi3.metric("Units Sold", f"{total_units:,}")
kpi4.metric("Total Revenue", f"₹{total_revenue:,.0f}")
kpi5.metric("Profit Margin", f"{profit_margin:.1%}")

st.metric("Average Order Value", f"₹{average_order_value:,.2f}")

# -------------------------- Aggregations --------------------------

monthly = (
    filtered.assign(Month=filtered["Order_Date"].dt.to_period("M").astype(str))
    .groupby("Month", as_index=False)
    .agg(
        Revenue=("Revenue", "sum"),
        Profit=("Profit", "sum"),
        Orders=("Order_ID", "nunique")
    )
)

category_summary = (
    filtered.groupby("Category", as_index=False)
    .agg(
        Revenue=("Revenue", "sum"),
        Profit=("Profit", "sum"),
        Units=("Units_Sold", "sum")
    )
    .sort_values("Revenue", ascending=False)
)

region_summary = (
    filtered.groupby("Region", as_index=False)
    .agg(
        Revenue=("Revenue", "sum"),
        Orders=("Order_ID", "nunique")
    )
    .sort_values("Revenue", ascending=False)
)

channel_summary = (
    filtered.groupby("Sales_Channel", as_index=False)
    .agg(
        Revenue=("Revenue", "sum"),
        Orders=("Order_ID", "nunique")
    )
    .sort_values("Revenue", ascending=False)
)

product_summary = (
    filtered.groupby("Product", as_index=False)
    .agg(
        Revenue=("Revenue", "sum"),
        Units=("Units_Sold", "sum")
    )
    .sort_values("Revenue", ascending=False)
    .head(10)
)

# -------------------------- Charts --------------------------

st.subheader("Sales trends")

left, right = st.columns(2)

with left:
    st.plotly_chart(
        px.line(
            monthly, x="Month", y="Revenue",
            markers=True, title="Monthly Revenue"
        ),
        use_container_width=True
    )

with right:
    st.plotly_chart(
        px.line(
            monthly, x="Month", y="Profit",
            markers=True, title="Monthly Profit"
        ),
        use_container_width=True
    )

st.subheader("Product and regional performance")

left, right = st.columns(2)

with left:
    st.plotly_chart(
        px.bar(
            category_summary,
            x="Category",
            y="Revenue",
            color="Category",
            title="Revenue by Product Category"
        ),
        use_container_width=True
    )

with right:
    st.plotly_chart(
        px.bar(
            region_summary,
            x="Region",
            y="Revenue",
            color="Region",
            title="Revenue by Region"
        ),
        use_container_width=True
    )

st.subheader("Channel and product insights")

left, right = st.columns(2)

with left:
    st.plotly_chart(
        px.pie(
            channel_summary,
            names="Sales_Channel",
            values="Revenue",
            hole=0.45,
            title="Sales Channel Revenue Share"
        ),
        use_container_width=True
    )

with right:
    st.plotly_chart(
        px.bar(
            product_summary.sort_values("Revenue"),
            x="Revenue",
            y="Product",
            orientation="h",
            title="Top 10 Products by Revenue"
        ),
        use_container_width=True
    )

# -------------------------- Tables and download --------------------------

st.subheader("Category performance")
display_category = category_summary.copy()
st.dataframe(
    display_category.style.format({
        "Revenue": "₹{:,.2f}",
        "Profit": "₹{:,.2f}"
    }),
    use_container_width=True,
    hide_index=True
)

st.subheader("Filtered order records")
st.dataframe(filtered, use_container_width=True, hide_index=True)

csv_download = filtered.to_csv(index=False).encode("utf-8")
st.download_button(
    label="⬇️ Download filtered data as CSV",
    data=csv_download,
    file_name="filtered_ecommerce_orders.csv",
    mime="text/csv"
)

st.caption(
    "Portfolio demonstration only. The sample dataset is synthetic; "
    "the charts do not represent actual retailer performance. "
    "Discount comparisons are descriptive and do not establish causation."
)
