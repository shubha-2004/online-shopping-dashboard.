import pandas as pd
import numpy as np

def load_orders(file):
    return pd.read_csv(file)

def demo_orders(seed=42):
    rng = np.random.default_rng(seed)
    products = [
        ("Wireless Headphones Pro","Electronics",2499),
        ("Smart Fitness Watch","Electronics",3999),
        ("Bluetooth Speaker X","Electronics",1799),
        ("Cotton Casual Jacket","Fashion",2199),
        ("Running Shoes Ultra","Fashion",2899),
        ("Ergonomic Office Chair","Home & Kitchen",5499),
        ("LED Desk Lamp","Home & Kitchen",899),
        ("Stainless Water Bottle","Sports",599),
        ("Skincare Essentials Kit","Beauty",1299),
        ("Bestseller Novel","Books",499),
        ("Organic Grocery Pack","Groceries",799),
    ]

    customers = [f"C{i:04d}" for i in range(1, 251)]
    rows = []
    start = pd.Timestamp.today().normalize() - pd.Timedelta(days=89)

    for i in range(1200):
        day = start + pd.Timedelta(days=int(rng.integers(0, 90)))
        hour = int(np.clip(rng.normal(20, 3), 0, 23))
        day += pd.Timedelta(hours=hour, minutes=int(rng.integers(0, 60)))

        product, category, price = products[int(rng.integers(0, len(products)))]
        qty = int(rng.choice([1, 1, 1, 2, 2, 3]))

        rows.append({
            "order_id": f"ORD{i+1:05d}",
            "customer_id": customers[int(rng.integers(0, len(customers)))],
            "order_date": day.strftime("%Y-%m-%d %H:%M:%S"),
            "category": category,
            "product_name": product,
            "quantity": qty,
            "total_amount": round(price * qty * float(rng.uniform(.85, 1.15)), 2),
            "payment_method": str(rng.choice(["UPI", "Card", "Cash on delivery", "Net banking"])),
        })

    return pd.DataFrame(rows)

