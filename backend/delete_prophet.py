import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), 'aqi_platform.db')
if os.path.exists(db_path):
    conn = sqlite3.connect(db_path)
    c = conn.cursor()
    c.execute("DELETE FROM model_metrics WHERE model_name = 'prophet'")
    conn.commit()
    conn.close()
    print("Deleted prophet from database.")
else:
    print("Database not found.")
