# analyze_logs.py
import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import os

DB = os.path.join(os.path.dirname(__file__), "honeypot_logs.db")
conn = sqlite3.connect(DB)

df = pd.read_sql_query("SELECT ts, remote_ip, method, path, user_agent FROM requests", conn)

print(df.tail())  # last few logs

if df.empty:
    print("No logs found.")
else:
    # Top IPs
    top_ips = df['remote_ip'].value_counts().head(10)
    print("\nTop IPs:")
    print(top_ips)

    # Top Paths
    top_paths = df['path'].value_counts().head(10)
    print("\nTop Paths:")
    print(top_paths)

    # Plot Top IPs
    plt.figure(figsize=(8,4))
    top_ips.plot(kind='bar')
    plt.title("Top IPs")
    plt.tight_layout()
    plt.show()

conn.close()
