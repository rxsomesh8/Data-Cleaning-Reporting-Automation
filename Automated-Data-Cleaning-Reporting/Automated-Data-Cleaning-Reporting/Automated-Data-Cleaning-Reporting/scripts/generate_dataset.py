"""
generate_dataset.py
--------------------
Generates a realistic, messy E-Commerce Sales dataset for the
Automated Data Cleaning & Reporting System project.

This script is NOT part of the production pipeline (main.py) — it's a
one-time utility used to create data/raw/raw_sales_data.csv, which then
acts as the "raw data dump" the rest of the project cleans and analyzes.

Run once:
    python scripts/generate_dataset.py
"""

import random
import string
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd

# ----------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------
random.seed(42)
np.random.seed(42)

N_RECORDS = 8000
BASE_DIR = Path(__file__).resolve().parent.parent
RAW_PATH = BASE_DIR / "data" / "raw" / "raw_sales_data.csv"

# ----------------------------------------------------------------------
# Reference data
# ----------------------------------------------------------------------
FIRST_NAMES = ["Aarav", "Vivaan", "Aditya", "Ananya", "Diya", "Ishaan", "Kabir",
               "Meera", "Priya", "Rohan", "Saanvi", "Tara", "Arjun", "Kavya",
               "Nikhil", "Pooja", "Rahul", "Sneha", "Varun", "Zara", "John",
               "Emily", "Michael", "Sarah", "David", "Laura", "James", "Anita"]
LAST_NAMES = ["Sharma", "Verma", "Gupta", "Iyer", "Nair", "Reddy", "Singh",
              "Patel", "Rao", "Menon", "Kumar", "Das", "Chatterjee", "Mehta",
              "Kapoor", "Smith", "Johnson", "Brown", "Williams", "Jones"]

CATEGORY_MAP = {
    "Electronics": ["Mobiles", "Laptops", "Headphones", "Cameras", "Accessories"],
    "Fashion": ["Men's Wear", "Women's Wear", "Footwear", "Watches", "Bags"],
    "Home & Kitchen": ["Cookware", "Furniture", "Storage", "Decor", "Appliances"],
    "Sports": ["Fitness", "Outdoor", "Team Sports", "Cycling"],
    "Beauty": ["Skincare", "Haircare", "Makeup", "Fragrance"],
    "Books": ["Fiction", "Non-Fiction", "Academic", "Children"],
}

# Deliberately inconsistent capitalization/spacing variants used when
# writing "messy" values into the raw file (this simulates how real
# operational data looks before cleaning).
CATEGORY_VARIANTS = {
    "Electronics": ["Electronics", "electronics", "ELECTRONICS", " Electronics", "Electronic"],
    "Fashion": ["Fashion", "fashion", "FASHION", "Fashion "],
    "Home & Kitchen": ["Home & Kitchen", "home & kitchen", "Home and Kitchen", " Home & Kitchen"],
    "Sports": ["Sports", "sports", "SPORTS"],
    "Beauty": ["Beauty", "beauty", " Beauty"],
    "Books": ["Books", "books", "BOOKS "],
}

PRODUCT_NAMES = {
    "Mobiles": ["Galaxy Smartphone", "Pixel Phone", "iPhone Clone X1", "Nova Smartphone"],
    "Laptops": ["UltraBook Pro", "GameMaster Laptop", "SlimBook Air", "Workstation 15"],
    "Headphones": ["BassBoost Wireless", "StudioSound Pro", "AirBuds Lite", "NoiseCancel Max"],
    "Cameras": ["ClickShot DSLR", "ActionCam 4K", "PhotoPro Mirrorless"],
    "Accessories": ["FastCharge Cable", "PowerBank 20000mAh", "Wireless Mouse"],
    "Men's Wear": ["Cotton Shirt", "Denim Jeans", "Formal Blazer"],
    "Women's Wear": ["Floral Dress", "Silk Saree", "Casual Top"],
    "Footwear": ["Running Shoes", "Leather Sandals", "Sports Sneakers"],
    "Watches": ["Chrono Sports Watch", "Classic Analog Watch"],
    "Bags": ["Travel Backpack", "Leather Handbag"],
    "Cookware": ["Non-Stick Pan Set", "Steel Pressure Cooker"],
    "Furniture": ["Wooden Bookshelf", "Ergonomic Office Chair"],
    "Storage": ["Plastic Storage Boxes", "Wardrobe Organizer"],
    "Decor": ["Wall Art Frame", "LED Fairy Lights"],
    "Appliances": ["Mixer Grinder", "Electric Kettle"],
    "Fitness": ["Yoga Mat", "Adjustable Dumbbells"],
    "Outdoor": ["Camping Tent", "Hiking Backpack"],
    "Team Sports": ["Football", "Basketball"],
    "Cycling": ["Mountain Bike Helmet", "Bicycle Lights"],
    "Skincare": ["Vitamin C Serum", "Moisturizing Cream"],
    "Haircare": ["Argan Oil Shampoo", "Hair Straightener"],
    "Makeup": ["Matte Lipstick Set", "Foundation Kit"],
    "Fragrance": ["Eau de Parfum", "Body Mist"],
    "Fiction": ["Mystery Novel", "Fantasy Epic"],
    "Non-Fiction": ["Self-Help Guide", "Biography"],
    "Academic": ["Data Science Handbook", "Python Programming Guide"],
    "Children": ["Picture Storybook", "Activity Book"],
}

PAYMENT_VARIANTS = ["Credit Card", "credit card", "CREDIT CARD", "Debit Card", "debit card",
                     "UPI", "upi", "Net Banking", "net banking", "Cash on Delivery",
                     "cash on delivery", "COD", "Wallet"]
PAYMENT_CANONICAL = ["Credit Card", "Debit Card", "UPI", "Net Banking", "Cash on Delivery", "Wallet"]

ORDER_STATUS = ["Delivered", "Shipped", "Processing", "Cancelled", "Returned"]

STATE_CITY_REGION = [
    ("Maharashtra", "Mumbai", "West"), ("Maharashtra", "Pune", "West"),
    ("Karnataka", "Bengaluru", "South"), ("Karnataka", "Mysuru", "South"),
    ("Tamil Nadu", "Chennai", "South"), ("Tamil Nadu", "Coimbatore", "South"),
    ("Delhi", "New Delhi", "North"), ("Uttar Pradesh", "Lucknow", "North"),
    ("Uttar Pradesh", "Noida", "North"), ("West Bengal", "Kolkata", "East"),
    ("West Bengal", "Howrah", "East"), ("Gujarat", "Ahmedabad", "West"),
    ("Gujarat", "Surat", "West"), ("Telangana", "Hyderabad", "South"),
    ("Rajasthan", "Jaipur", "North"), ("Punjab", "Ludhiana", "North"),
    ("Kerala", "Kochi", "South"), ("Bihar", "Patna", "East"),
    ("Madhya Pradesh", "Indore", "Central"), ("Madhya Pradesh", "Bhopal", "Central"),
]

CITY_CASE_VARIANTS = lambda c: random.choice([c, c.upper(), c.lower(), f" {c}", f"{c} "])

START_DATE = datetime(2023, 1, 1)
END_DATE = datetime(2024, 12, 31)


def random_date():
    delta_days = (END_DATE - START_DATE).days
    return START_DATE + timedelta(days=random.randint(0, delta_days))


def make_customer_pool(n_customers=1800):
    pool = []
    for i in range(1, n_customers + 1):
        name = f"{random.choice(FIRST_NAMES)} {random.choice(LAST_NAMES)}"
        gender = random.choice(["Male", "Female"])
        age = random.randint(18, 65)
        pool.append({"Customer_ID": f"CUST{i:05d}", "Customer_Name": name,
                     "Gender": gender, "Age": age})
    return pool


def messy_name(name):
    """Randomly apply spacing/casing noise to simulate manual data entry."""
    r = random.random()
    if r < 0.12:
        return f"  {name}  "
    if r < 0.18:
        return name.upper()
    if r < 0.24:
        return name.lower()
    return name


def build_dataset():
    customers = make_customer_pool()
    products = []
    for category, subcats in CATEGORY_MAP.items():
        for sub in subcats:
            for name in PRODUCT_NAMES[sub]:
                products.append({
                    "Product_ID": f"PRD{len(products) + 1:04d}",
                    "Product_Name": name,
                    "Category": category,
                    "Sub_Category": sub,
                    "Unit_Price": round(random.uniform(150, 45000), 2),
                })

    rows = []
    used_order_ids = set()
    order_counter = 1

    for i in range(N_RECORDS):
        cust = random.choice(customers)
        prod = random.choice(products)
        state, city, region = random.choice(STATE_CITY_REGION)

        # Order ID - normally unique, but inject ~1% duplicates on purpose
        if random.random() < 0.01 and used_order_ids:
            order_id = random.choice(list(used_order_ids))
        else:
            order_id = f"ORD{order_counter:06d}"
            order_counter += 1
        used_order_ids.add(order_id)

        quantity = random.randint(1, 8)
        unit_price = prod["Unit_Price"]
        discount = random.choice([0, 5, 10, 15, 20, 25, 30])
        sales = round(quantity * unit_price * (1 - discount / 100), 2)

        # --- inject data quality issues ---

        # 1) Missing values (customer info, age, discount, city)
        gender = cust["Gender"]
        age = cust["Age"]
        if random.random() < 0.03:
            gender = None
        if random.random() < 0.04:
            age = None
        if random.random() < 0.03:
            discount = None

        # 2) Invalid / out-of-range numeric values
        if random.random() < 0.015:
            quantity = random.choice([-2, 0])
        if random.random() < 0.01:
            unit_price = -abs(unit_price)
        if random.random() < 0.01:
            discount = random.choice([120, 150, -10])

        # 3) Sales inconsistent with formula (data entry / system glitch)
        if random.random() < 0.05:
            sales = round(sales * random.uniform(0.5, 1.5), 2)

        # 4) Invalid / missing dates
        order_date = random_date().strftime("%Y-%m-%d")
        r = random.random()
        if r < 0.01:
            order_date = "31-31-2023"        # malformed
        elif r < 0.02:
            order_date = ""                   # missing
        elif r < 0.025:
            order_date = "2025-13-45"         # invalid

        # 5) Text inconsistency
        category_display = random.choice(CATEGORY_VARIANTS[prod["Category"]])
        payment_display = random.choice(PAYMENT_VARIANTS)
        city_display = CITY_CASE_VARIANTS(city)
        customer_name_display = messy_name(cust["Customer_Name"])

        # 6) Occasionally blank/garbled customer name
        if random.random() < 0.015:
            customer_name_display = ""

        rows.append({
            "Order_ID": order_id,
            "Order_Date": order_date,
            "Customer_ID": cust["Customer_ID"],
            "Customer_Name": customer_name_display,
            "Gender": gender,
            "Age": age,
            "Product_ID": prod["Product_ID"],
            "Product_Name": prod["Product_Name"],
            "Category": category_display,
            "Sub_Category": prod["Sub_Category"],
            "Quantity": quantity,
            "Unit_Price": unit_price,
            "Discount": discount,
            "Sales": sales,
            "Payment_Method": payment_display,
            "City": city_display,
            "State": state,
            "Region": region,
            "Order_Status": random.choice(ORDER_STATUS),
        })

    df = pd.DataFrame(rows)

    # 7) Inject exact duplicate ROWS (not just duplicate order ids)
    dup_sample = df.sample(frac=0.02, random_state=42)
    df = pd.concat([df, dup_sample], ignore_index=True)

    # 8) Incorrect data types on purpose: store Age/Quantity as strings sometimes
    df["Age"] = df["Age"].apply(
        lambda x: str(int(x)) if pd.notna(x) and random.random() < 0.1 else x
    )

    # Shuffle rows so duplicates aren't obviously at the bottom
    df = df.sample(frac=1, random_state=7).reset_index(drop=True)

    return df


def main():
    RAW_PATH.parent.mkdir(parents=True, exist_ok=True)
    df = build_dataset()
    df.to_csv(RAW_PATH, index=False)
    print(f"Raw dataset generated: {RAW_PATH}")
    print(f"Rows: {len(df):,}  Columns: {len(df.columns)}")


if __name__ == "__main__":
    main()
