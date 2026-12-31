import pandas as pd
from utils.analysis import clean_orders, summary_stats, category_counts, top_products, hour_weekday_matrix, performance_score

def sample():
    return pd.DataFrame([
        {"order_id":"1","customer_id":"A","order_date":"2026-01-01 19:00","category":"Books","product_name":"Book","quantity":2,"total_amount":500},
        {"order_id":"2","customer_id":"A","order_date":"2026-01-02 20:00","category":"Books","product_name":"Book","quantity":1,"total_amount":250},
        {"order_id":"3","customer_id":"B","order_date":"2026-01-03 10:00","category":"Fashion","product_name":"Shirt","quantity":1,"total_amount":800},
    ])

def test_summary_and_categories():
    df = clean_orders(sample())
    s = summary_stats(df)
    assert s["orders"] == 3
    assert s["revenue"] == 1550
    assert category_counts(df).orders.sum() == 3

def test_top_products():
    df = clean_orders(sample())
    assert top_products(df).iloc[0].product_name == "Shirt"

def test_heatmap_total():
    df = clean_orders(sample())
    assert hour_weekday_matrix(df).to_numpy().sum() == 3

def test_score_range():
    score, parts, _ = performance_score(clean_orders(sample()))
    assert 0 <= score <= 100
    assert abs(score - sum(p[1] for p in parts)) < 1e-8
