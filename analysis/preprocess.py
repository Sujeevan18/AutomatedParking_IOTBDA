import pandas as pd

def preprocess_slots(df):
    if df.empty:
        print("No slot data available.")
        return df

    # Convert timestamp safely
    df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")

    # Drop rows with invalid timestamp
    df = df.dropna(subset=["timestamp"])

    # Standardize status values
    df["status"] = df["status"].str.upper()

    # Map status to numeric
    df["status_num"] = df["status"].map({
        "FREE": 0,
        "OCCUPIED": 1
    }).fillna(0)

    # Time features
    df["hour"] = df["timestamp"].dt.hour
    df["day_of_week"] = df["timestamp"].dt.dayofweek
    df["date"] = df["timestamp"].dt.date

    # Sort by time (VERY IMPORTANT for 1 slot system)
    df = df.sort_values(by="timestamp")

    return df


def preprocess_alerts(df):
    if df.empty:
        print("No alert data available.")
        return df

    # Convert datetime safely
    df["createdAt"] = pd.to_datetime(df["createdAt"], errors="coerce")

    # Drop invalid timestamps
    df = df.dropna(subset=["createdAt"])

    # Time features
    df["hour"] = df["createdAt"].dt.hour
    df["day_of_week"] = df["createdAt"].dt.dayofweek

    return df