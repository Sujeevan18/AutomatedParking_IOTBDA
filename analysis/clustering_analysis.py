from fetch_data import connect_to_mongodb, get_slots_df
from preprocess import preprocess_slots
from sklearn.cluster import KMeans
import pandas as pd
import os

os.makedirs("outputs", exist_ok=True)

# Connect first
connect_to_mongodb()

# Fetch and preprocess data
df = preprocess_slots(get_slots_df())

if df.empty:
    print("No slot history data found.")
    exit()

required_cols = ["hour", "status_num"]
missing_cols = [col for col in required_cols if col not in df.columns]

if missing_cols:
    print("Missing required columns:", missing_cols)
    exit()

# Create hourly summary for the single slot
hourly_summary = (
    df.groupby("hour")
    .agg(
        occupancy_rate=("status_num", "mean"),
        total_records=("status_num", "count")
    )
    .reset_index()
)

if len(hourly_summary) < 3:
    print("Not enough hourly groups for clustering.")
    print(hourly_summary)
    exit()

X = hourly_summary[["hour", "occupancy_rate", "total_records"]]

model = KMeans(n_clusters=3, random_state=42, n_init=10)
hourly_summary["cluster"] = model.fit_predict(X)

hourly_summary.to_csv("outputs/hourly_clusters.csv", index=False)

print("Clustering completed.")
print(hourly_summary)