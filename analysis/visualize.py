from fetch_data import connect_to_mongodb, get_slots_df
from preprocess import preprocess_slots
import matplotlib.pyplot as plt

connect_to_mongodb()

df = get_slots_df()
df = preprocess_slots(df)

if df.empty:
    print("No slot history data found.")
    exit()

hourly_avg = df.groupby("hour")["status_num"].mean()

plt.figure(figsize=(8, 5))
plt.plot(hourly_avg.index, hourly_avg.values, marker="o")
plt.xlabel("Hour of Day")
plt.ylabel("Average Occupancy Rate")
plt.title("Average Parking Slot Occupancy by Hour")
plt.grid(True)
plt.show()