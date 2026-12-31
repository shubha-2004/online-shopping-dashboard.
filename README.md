# ShopPulse — Online Shopping Sales Analysis Dashboard

A beginner-friendly, interactive e-commerce analytics website built with Python, Streamlit, Pandas, NumPy and Plotly.

## Features
- Demo mode with repeatable synthetic transactions (works offline after packages are installed)
- Upload your own orders CSV
- Date-range filtering
- KPI cards: revenue, orders, customers, units and average order value
- Overview: monthly revenue, cumulative order growth and Store Performance Score
- Categories: category distribution and category filter
- Top Products: ranking by revenue or units sold
- Activity: weekday/hour heatmap, recent order calendar and shopper-time label
- Compare: compare two categories
- Friendly CSV validation

## Run on Windows
1. Install Python 3.9 or later.
2. Extract this ZIP folder.
3. Open Command Prompt in the extracted `online_shopping_dashboard` folder.
4. Install packages:
   `py -m pip install -r requirements.txt`
5. Start the website:
   `py -m streamlit run app.py`
6. The browser opens the dashboard. If it does not, open the local address printed in Command Prompt (usually `http://localhost:8501`).

## CSV format
Required column names (spelling must match):
`order_id, order_date, category, product_name, quantity, total_amount`

Optional columns:
`customer_id, payment_method`

Example:
```csv
order_id,customer_id,order_date,category,product_name,quantity,total_amount
ORD001,C001,2026-12-01 19:30:00,Electronics,Wireless Headphones Pro,1,2499
ORD002,C002,2026-12-02 14:15:00,Fashion,Cotton Casual Jacket,2,4398
```

Each row represents an order line. If an order contains multiple products, use the same `order_id` on its product rows; the order count is calculated using unique order IDs. `total_amount` should be the line total for each row.

## Project structure
```
online_shopping_dashboard/
├── app.py
├── requirements.txt
├── README.md
├── data/
│   └── sample_orders.csv
├── utils/
│   ├── __init__.py
│   ├── analysis.py
│   └── data_loader.py
└── tests/
    └── test_analysis.py
```

## Store Performance Score
This educational score is a transparent heuristic from 0–100:
- Sales volume: 30 points; logarithmic scale, full at 5,000 orders
- Repeat customers: 15 points; full at 45% repeat-customer rate
- Category variety: 15 points; full at 8 active categories
- Average order value: 15 points; full at ₹2,500
- Recent velocity: 25 points; full at 1,000 orders in the most recent 90 days

Levels: 0–24 Early stage store; 25–49 Growing marketplace; 50–74 Established performer; 75–100 Market leader.

This score is created for this project and is not an official industry measure.

## Run tests
From the project folder:
`py -m pytest -q`

## Notes
- Demo records are synthetic, not real store sales.
- The app is read-only and does not access payment card details or private credentials.
- Uploaded data is processed by the local app session; do not upload sensitive customer information.
