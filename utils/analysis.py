import numpy as np
import pandas as pd

REQUIRED = ["order_id", "order_date", "category", "product_name", "quantity", "total_amount"]

def clean_orders(df):
    missing = [c for c in REQUIRED if c not in df.columns]
    if missing:
        raise ValueError("Missing required columns: " + ", ".join(missing))
    out = df.copy()
    out["order_date"] = pd.to_datetime(out["order_date"], errors="coerce")
    out["quantity"] = pd.to_numeric(out["quantity"], errors="coerce").fillna(0)
    out["total_amount"] = pd.to_numeric(out["total_amount"], errors="coerce").fillna(0)
    out = out.dropna(subset=["order_date", "order_id"])
    out["category"] = out["category"].fillna("Others").astype(str)
    out["product_name"] = out["product_name"].fillna("Unknown product").astype(str)
    if "customer_id" not in out.columns:
        out["customer_id"] = out["order_id"].astype(str)
    out["customer_id"] = out["customer_id"].fillna("Unknown").astype(str)
    out["order_date"] = out["order_date"].dt.tz_localize(None)
    return out

def summary_stats(df):
    return {
        "revenue": float(df.total_amount.sum()),
        "orders": int(df.order_id.nunique()),
        "customers": int(df.customer_id.nunique()),
        "units": int(df.quantity.sum()),
        "aov": float(df.groupby("order_id").total_amount.sum().mean()) if len(df) else 0.0
    }

def category_counts(df):
    out = df.groupby("category").agg(orders=("order_id","nunique"), revenue=("total_amount","sum"), units=("quantity","sum")).reset_index()
    return out.sort_values("orders", ascending=False)

def top_products(df, metric="revenue", n=10):
    out = df.groupby("product_name").agg(revenue=("total_amount","sum"), units=("quantity","sum")).reset_index()
    col = "units" if metric in ("units", "units sold") else "revenue"
    return out.nlargest(n, col).rename(columns={col:"value"})

def order_growth(df):
    daily = df.groupby(pd.Grouper(key="order_date", freq="MS")).order_id.nunique()
    out = daily.rename("orders").reset_index()
    out["cumulative"] = out.orders.cumsum()
    return out

def hour_weekday_matrix(df):
    x = df.copy()
    x["weekday"] = x.order_date.dt.day_name()
    x["hour"] = x.order_date.dt.hour
    order_rows = x.drop_duplicates("order_id")
    days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    return order_rows.pivot_table(index="weekday", columns="hour", values="order_id", aggfunc="count", fill_value=0).reindex(index=days, columns=range(24), fill_value=0)

def calendar_matrix(df):
    x = df.drop_duplicates("order_id").copy()
    x["weekday"] = x.order_date.dt.day_name()
    x["week"] = x.order_date.dt.to_period("W").astype(str)
    days = ["Monday","Tuesday","Wednesday","Thursday","Friday","Saturday","Sunday"]
    p = x.pivot_table(index="weekday", columns="week", values="order_id", aggfunc="count", fill_value=0).reindex(days, fill_value=0)
    return p.iloc[:, -13:] if p.shape[1] > 13 else p

def peak_shopping_time(df):
    hours = df.drop_duplicates("order_id").order_date.dt.hour.value_counts()
    hour = int(hours.idxmax()) if len(hours) else 0
    if 5 <= hour <= 11: label = "Morning browser"
    elif 12 <= hour <= 17: label = "Afternoon shopper"
    elif 18 <= hour <= 22: label = "Evening peak buyer"
    else: label = "Late-night shopper"
    return label, hour

def performance_score(df):
    s = summary_stats(df)
    repeat_rate = (df.groupby("customer_id").order_id.nunique().gt(1).mean() if len(df) else 0)
    categories = df.category.nunique()
    recent_cutoff = df.order_date.max() - pd.Timedelta(days=90)
    recent_orders = df[df.order_date >= recent_cutoff].order_id.nunique()
    sales_points = 30 * min(np.log10(s["orders"] + 1) / np.log10(5001), 1)
    repeat_points = 15 * min(repeat_rate / 0.45, 1)
    variety_points = 15 * min(categories / 8, 1)
    aov_points = 15 * min(s["aov"] / 2500, 1)
    velocity_points = 25 * min(recent_orders / 1000, 1)
    parts = [
        ("Sales volume", sales_points, 30),
        ("Repeat customers", repeat_points, 15),
        ("Category variety", variety_points, 15),
        ("Average order value", aov_points, 15),
        ("Recent velocity", velocity_points, 25),
    ]
    score = float(sum(p[1] for p in parts))
    level = "Early stage store" if score < 25 else "Growing marketplace" if score < 50 else "Established performer" if score < 75 else "Market leader"
    return score, parts, level

def compare_categories(df, a, b):
    x = df[df.category.isin([a,b])]
    return x.groupby("category").agg(revenue=("total_amount","sum"), orders=("order_id","nunique"), units=("quantity","sum")).reset_index()
