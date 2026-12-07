"""Small interactive dashboard for the retail analytics case study."""

from pathlib import Path

import duckdb
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed" / "sales.parquet"

st.set_page_config(page_title="Retail sales and repeat customers", page_icon="📊", layout="wide")
st.title("Retail sales and repeat customers")
st.caption("A portfolio case study using UCI Online Retail transactions. Sales exclude cancellations, returns and invalid lines.")

if not DATA.exists():
    st.warning("The prepared dataset is missing. From the project folder, run `python src/prepare_data.py` and then refresh this page.")
    st.stop()

@st.cache_data
def load_data(path: str):
    con = duckdb.connect()
    return {
        "monthly": con.execute("SELECT date_trunc('month', invoicedate)::DATE AS sales_month, sum(revenue_gbp) AS revenue, count(DISTINCT invoice_no) AS orders, count(DISTINCT customerid) AS customers FROM read_parquet(?) GROUP BY 1 ORDER BY 1", [path]).df(),
        "products": con.execute("SELECT any_value(description) description, sum(quantity) units, sum(revenue_gbp) revenue FROM read_parquet(?) GROUP BY stockcode ORDER BY revenue DESC LIMIT 12", [path]).df(),
        "customers": con.execute("SELECT customerid, sum(revenue_gbp) revenue, count(DISTINCT invoice_no) orders, max(invoicedate) last_order FROM read_parquet(?) GROUP BY customerid", [path]).df(),
        "countries": con.execute("SELECT country, sum(revenue_gbp) revenue FROM read_parquet(?) GROUP BY country ORDER BY revenue DESC LIMIT 12", [path]).df(),
    }

d = load_data(str(DATA))
total = d["monthly"].revenue.sum()
repeat = (d["customers"].orders >= 2).mean() * 100
customers = len(d["customers"])
c1, c2, c3 = st.columns(3)
c1.metric("Recorded sales", f"£{total:,.0f}", help="Gross sales value after the documented cleaning rules; not profit.")
c2.metric("Identified customers", f"{customers:,}")
c3.metric("Customers with 2+ orders", f"{repeat:.1f}%")

left, right = st.columns(2)
with left:
    st.subheader("Monthly sales")
    st.plotly_chart(px.line(d["monthly"], x="sales_month", y="revenue", markers=True, labels={"sales_month": "Month", "revenue": "Sales (£)"}), use_container_width=True)
with right:
    st.subheader("Top products by sales")
    chart = d["products"].sort_values("revenue")
    st.plotly_chart(px.bar(chart, x="revenue", y="description", orientation="h", labels={"revenue": "Sales (£)", "description": "Product"}), use_container_width=True)

left, right = st.columns(2)
with left:
    st.subheader("Customer order frequency")
    order_counts = d["customers"].orders.value_counts().sort_index().rename_axis("orders").reset_index(name="customers")
    order_counts["orders"] = order_counts["orders"].astype(str)
    st.plotly_chart(px.bar(order_counts, x="orders", y="customers", labels={"orders": "Orders per customer", "customers": "Customers"}), use_container_width=True)
with right:
    st.subheader("Sales by country")
    st.plotly_chart(px.bar(d["countries"].sort_values("revenue"), x="revenue", y="country", orientation="h", labels={"revenue": "Sales (£)", "country": "Country"}), use_container_width=True)

st.caption("This is historical data from a single retailer (2010–2011). Sales are not profit, and patterns do not establish cause and effect.")
