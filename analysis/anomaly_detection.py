from fetch_data import connect_to_mongodb, get_slots_df, get_alerts_df
from preprocess import preprocess_slots, preprocess_alerts
from sklearn.ensemble import IsolationForest
import pandas as pd
import os

os.makedirs("outputs", exist_ok=True)

# Connect to MongoDB first
connect_to_mongodb()

# Fetch and preprocess data
slots = preprocess_slots(get_slots_df())
alerts = preprocess_alerts(get_alerts_df())

slot_anomalies = pd.DataFrame()
alert_anomalies = pd.DataFrame()

# Detect anomalies in slot data
if not slots.empty:
    required_slot_cols = ["distance", "status_num", "hour"]
    missing_slot_cols = [col for col in required_slot_cols if col not in slots.columns]

    if missing_slot_cols:
        print(f"Missing slot columns for anomaly detection: {missing_slot_cols}")
    else:
        slot_features = slots[["distance", "status_num", "hour"]].fillna(0)

        slot_model = IsolationForest(contamination=0.05, random_state=42)
        slots["anomaly"] = slot_model.fit_predict(slot_features)

        slot_anomalies = slots[slots["anomaly"] == -1]
        slot_anomalies.to_csv("outputs/slot_anomalies.csv", index=False)

# Detect anomalies in alert data
if not alerts.empty:
    required_alert_cols = ["value", "hour"]
    missing_alert_cols = [col for col in required_alert_cols if col not in alerts.columns]

    if missing_alert_cols:
        print(f"Missing alert columns for anomaly detection: {missing_alert_cols}")
    else:
        alert_features = alerts[["value", "hour"]].fillna(0)

        alert_model = IsolationForest(contamination=0.1, random_state=42)
        alerts["anomaly"] = alert_model.fit_predict(alert_features)

        alert_anomalies = alerts[alerts["anomaly"] == -1]
        alert_anomalies.to_csv("outputs/alert_anomalies.csv", index=False)

print("Anomaly detection completed.")
print("Slot anomalies:", len(slot_anomalies))
print("Alert anomalies:", len(alert_anomalies))