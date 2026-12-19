import sqlite3
import chromadb

# 1. Create a sample SQLite database (company.db)
conn = sqlite3.connect("company.db")
cur = conn.cursor()

cur.execute("""
CREATE TABLE IF NOT EXISTS products (
    product_id INTEGER PRIMARY KEY,
    product_name TEXT,
    category TEXT,
    price INTEGER
)
""")

cur.execute("""
CREATE TABLE IF NOT EXISTS orders (
    order_id INTEGER PRIMARY KEY,
    customer_city TEXT,
    product_id INTEGER,
    delivery_days INTEGER,
    order_amount INTEGER
)
""")

cur.executemany(
    "INSERT OR REPLACE INTO products VALUES (?, ?, ?, ?)",
    [
        (101, "Laptop", "Electronics", 55000),
        (102, "Mobile", "Electronics", 18000),
        (103, "Headphones", "Accessories", 3500),
    ]
)

cur.executemany(
    "INSERT OR REPLACE INTO orders VALUES (?, ?, ?, ?, ?)",
    [
        (1, "Chennai", 101, 7, 55000),
        (2, "Thanjavur", 102, 3, 18000),
        (3, "Coimbatore", 103, 6, 3500),
    ]
)

conn.commit()
conn.close()
print("✅ Created company.db with products and orders tables.")

# 2. Create a local ChromaDB vector database (./chroma_db)
chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection("policy_docs")

collection.upsert(
    ids=["sla_rule", "tier_rule", "tax_rule"],
    documents=[
        "SLA Policy: Standard delivery must be completed within 5 days. Any order delivered in more than 5 days misses the SLA and incurs a 10% late delivery penalty.",
        "Product Tier Rule: Any product priced at 15000 INR or above is classified as a 'Premium Tier' item.",
        "Pricing Rule: All prices and order amounts in the database are recorded in INR excluding 18% GST."
    ]
)
print("✅ Created ./chroma_db with 3 business policy rules.")