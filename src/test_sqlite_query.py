import sqlite3

conn = sqlite3.connect("bluestock_mf.db")

query = """
SELECT
    d.year,
    d.month,
    d.month_name,
    ROUND(AVG(n.nav), 4) AS average_nav
FROM fact_nav n
JOIN dim_date d
    ON n.date_key = d.date_key
GROUP BY d.year, d.month, d.month_name
ORDER BY d.year, d.month;
"""

cursor = conn.cursor()
cursor.execute(query)

print("\nAVERAGE NAV PER MONTH\n")

for row in cursor.fetchall():
    print(row)

conn.close()