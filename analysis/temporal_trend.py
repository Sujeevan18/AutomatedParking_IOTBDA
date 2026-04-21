from fetch_data import connect_to_mongodb, get_slots_df
from preprocess import preprocess_slots
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
import pandas as pd
import joblib
import os

os.makedirs("outputs", exist_ok=True)

# Connect first
connect_to_mongodb()

# Fetch and preprocess data
df = get_slots_df()
df = preprocess_slots(df)

if df.empty:
    print("No slot history data found.")
    exit()

# Create hourly occupancy summary
hourly = (
    df.groupby(["date", "hour"])["status_num"]
    .mean()
    .reset_index()
    .rename(columns={"status_num": "occupancy_rate"})
)

if hourly.empty:
    print("No hourly occupancy data could be generated.")
    exit()

hourly["date"] = pd.to_datetime(hourly["date"], errors="coerce")
hourly = hourly.dropna(subset=["date"])
hourly["day_of_week"] = hourly["date"].dt.dayofweek

X = hourly[["hour", "day_of_week"]]
y = hourly["occupancy_rate"]

if len(hourly) < 5:
    print("Not enough hourly records to train a reliable model.")
    hourly.to_csv("outputs/hourly_occupancy.csv", index=False)
    print("Saved hourly occupancy data only.")
    exit()

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = RandomForestRegressor(random_state=42)
model.fit(X_train, y_train)

pred = model.predict(X_test)
mae = mean_absolute_error(y_test, pred)

joblib.dump(model, "outputs/temporal_model.pkl")
hourly.to_csv("outputs/hourly_occupancy.csv", index=False)

print("Temporal trend model trained successfully.")
print("Total hourly records:", len(hourly))
print("MAE:", mae)