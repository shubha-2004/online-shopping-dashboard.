import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from utils.data_loader import demo_orders, load_orders
from utils.analysis import (
    clean_orders, summary_stats, category_counts, top_products,
    order_growth, hour_weekday_matrix, calendar_matrix,
    performance_score, peak_shopping_time, compare_categories
)

st.set_page_config(page_title="ShopPulse | Sales Analytics", page_icon="🛍️", layout="wide")

st.markdown("""
<style>
    .stApp { background: #f5f7fb; }
    [data-testid="stSidebar"] { background: #101b35; }
    [data-testid="stSidebar"] * { color: #f5f7ff !important; }
    .main-title {font-size: 2.1rem; font-weight: 800; color:#172554; margin-bottom:0;}
    .sub-title {color:#64748b; margin-top:0.2rem;}
    div[data-testid="stMetric"] {background:white; border:1px solid #e6eaf2; padding:16px; border-radius:14px;}
    .small-note {color:#64748b; font-size:0.85rem;}
</style>
""", unsafe_allow_html=True)

st.sidebar.title("🛍️ ShopPulse")
st.sidebar.caption("Online Shopping Sales Analysis")
mode = st.sidebar.radio("Data source", ["Demo data", "Upload CSV"])
uploaded = None
if mode == "Upload CSV":
    uploaded = st.sidebar.file_uploader("Upload orders CSV", type=["csv"])
    st.sidebar.caption("Required columns: order_id, order_date, category, product_name, quantity, total_amount. customer_id is optional.")

if mode == "Upload CSV" and uploaded is not None:
    try:
        raw = load_orders(uploaded)
        data_label = "Uploaded dataset"
    except Exception as exc:
        st.error(f"Could not read this file: {exc}")
        st.stop()
elif mode == "Upload CSV":
    st.info("Upload an orders CSV, or select Demo data in the sidebar to explore the dashboard.")
    st.stop()
else:
    raw = demo_orders()
    data_label = "Demo data"

try:
    df = clean_orders(raw)
except Exception as exc:
    st.error(f"Data validation error: {exc}")
    st.stop()

st.sidebar.divider()
st.sidebar.caption(f"Source: {data_label}")
min_date, max_date = df["order_date"].min().date(), df["order_date"].max().date()
date_range = st.sidebar.date_input("Order date range", value=(min_date, max_date), min_value=min_date, max_value=max_date)
if isinstance(date_range, tuple) and len(date_range) == 2:
    start, end = date_range
    df = df[(df.order_date.dt.date >= start) & (df.order_date.dt.date <= end)]
if df.empty:
    st.warning("No orders found for the selected date range.")
    st.stop()

st.markdown('<p class="main-title">Sales Analytics Dashboard</p>', unsafe_allow_html=True)
st.markdown(f'<p class="sub-title">Understand revenue, product demand and shopping activity · {data_label}</p>', unsafe_allow_html=True)

stats = summary_stats(df)
score, parts, level = performance_score(df)
peak_label, peak_hour = peak_shopping_time(df)

c1, c2, c3, c4, c5 = st.columns(5)
c1.metric("Total Revenue", f"₹{stats['revenue']:,.0f}")
c2.metric("Total Orders", f"{stats['orders']:,}")
c3.metric("Customers", f"{stats['customers']:,}")
c4.metric("Units Sold", f"{stats['units']:,}")
c5.metric("Average Order Value", f"₹{stats['aov']:,.0f}")

tabs = st.tabs(["Overview", "Categories", "Top Products", "Activity", "Compare"])

with tabs[0]:
    left, right = st.columns([1.5, 1])
    with left:
        st.subheader("Revenue and order trend")
        monthly = df.set_index("order_date").resample("MS").agg(revenue=("total_amount","sum"), orders=("order_id","nunique")).reset_index()
        fig = px.area(monthly, x="order_date", y="revenue", markers=True, title="Monthly revenue (₹)")
        fig.update_layout(height=350, margin=dict(l=10,r=10,t=50,b=10), plot_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        st.subheader("Store Performance Score")
        st.metric("Performance score", f"{score:.1f} / 100", level)
        st.progress(int(score))
        st.caption("Project-defined indicator, not an official industry rating.")
        for name, val, maximum in parts:
            st.write(f"**{name}** · {val:.1f}/{maximum}")
            st.progress(int(val / maximum * 100) if maximum else 0)
    st.subheader("Order growth")
    growth = order_growth(df)
    if not growth.empty:
        fig = px.line(growth, x="order_date", y="cumulative", markers=True, title="Cumulative orders over time")
        fig.update_layout(height=300, plot_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
    else:
        st.info("Not enough order history to show growth.")

with tabs[1]:
    st.subheader("Sales distribution by category")
    cats = category_counts(df)
    col1, col2 = st.columns([1.2, 1])
    with col1:
        fig = px.pie(cats, names="category", values="orders", hole=0.55, title="Orders by category")
        fig.update_layout(height=390)
        st.plotly_chart(fig, use_container_width=True)
    with col2:
        st.dataframe(cats, use_container_width=True, hide_index=True)
    selected = st.selectbox("Explore a category", ["All categories"] + cats.category.tolist())
    filtered = df if selected == "All categories" else df[df.category == selected]
    st.metric(f"Revenue · {selected}", f"₹{filtered.total_amount.sum():,.0f}")

with tabs[2]:
    st.subheader("Top-selling products")
    metric_choice = st.radio("Rank products by", ["Revenue", "Units sold"], horizontal=True)
    products = top_products(df, metric_choice.lower())
    fig = px.bar(products.sort_values("value"), x="value", y="product_name", orientation="h",
                 title=f"Top 10 products by {metric_choice.lower()}", labels={"value": metric_choice, "product_name": "Product"})
    fig.update_layout(height=420, plot_bgcolor="white")
    st.plotly_chart(fig, use_container_width=True)
    st.dataframe(products, use_container_width=True, hide_index=True)

with tabs[3]:
    st.subheader("When do customers shop?")
    matrix = hour_weekday_matrix(df)
    fig = px.imshow(matrix, labels=dict(x="Hour (IST)", y="Weekday", color="Orders"),
                    x=list(range(24)), y=matrix.index, aspect="auto", title="Shopping activity by weekday and hour")
    fig.update_layout(height=350)
    st.plotly_chart(fig, use_container_width=True)
    st.success(f"Peak shopping pattern: **{peak_label}** (busiest hour: {peak_hour:02d}:00 IST)")
    st.subheader("Recent order calendar")
    cal = calendar_matrix(df)
    fig = px.imshow(cal, labels=dict(x="Week", y="Weekday", color="Orders"), aspect="auto",
                    title="Order volume by week and weekday")
    fig.update_layout(height=300)
    st.plotly_chart(fig, use_container_width=True)

with tabs[4]:
    st.subheader("Compare two product categories")
    categories = sorted(df.category.unique())
    if len(categories) < 2:
        st.info("At least two categories are required for comparison.")
    else:
        a, b = st.columns(2)
        cat_a = a.selectbox("First category", categories, index=0)
        cat_b = b.selectbox("Second category", categories, index=1)
        comp = compare_categories(df, cat_a, cat_b)
        fig = px.bar(comp, x="category", y=["revenue", "orders", "units"], barmode="group",
                     title="Category comparison", labels={"value":"Total","variable":"Measure"})
        fig.update_layout(height=380, plot_bgcolor="white")
        st.plotly_chart(fig, use_container_width=True)
        st.dataframe(comp, use_container_width=True, hide_index=True)

st.divider()
st.caption("ShopPulse is a read-only learning and analytics demo. Demo figures are synthetic; uploaded CSV figures are calculated from your file.")
