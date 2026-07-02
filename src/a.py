from src.db import get_connection

conn = get_connection()

with conn.cursor() as cur:
    cur.execute("SELECT current_database();")
    print(cur.fetchone())

conn.close()