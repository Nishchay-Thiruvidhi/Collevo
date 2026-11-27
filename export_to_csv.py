import sqlite3
import csv
import os

db_path = os.path.join(os.path.dirname(__file__), "collevo", "backend", "collevo.db")
output_dir = os.path.join(os.path.dirname(__file__), "db_csv_exports")
os.makedirs(output_dir, exist_ok=True)

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

tables = ["users", "posts", "connections", "connection_requests", "comments", "likes"]

for table in tables:
    cursor.execute(f"SELECT * FROM {table}")
    rows = cursor.fetchall()
    columns = [desc[0] for desc in cursor.description]

    csv_path = os.path.join(output_dir, f"{table}.csv")
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(columns)
        writer.writerows(rows)
    print(f"Exported {table} ({len(rows)} rows) -> {csv_path}")

conn.close()
print(f"\nAll tables exported! You can open them in Excel from the folder: '{output_dir}'")
