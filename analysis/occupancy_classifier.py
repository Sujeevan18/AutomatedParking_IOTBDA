from fetch_data import connect_to_mongodb, get_slots_df
from preprocess import preprocess_slots
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
import pandas as pd
import joblib
import os

os.makedirs("outputs", exist_ok=True)

# Step 1: Connect to MongoDB
connect_to_mongodb()

# Step 2: Fetch and preprocess data
df = get_slots_df()
df = preprocess_slots(df)

if df.empty:
    print("No slot history data found.")
    exit()

required_cols = ["hour", "day_of_week", "status_num"]
missing_cols = [col for col in required_cols if col not in df.columns]

if missing_cols:
    print("Missing required columns:", missing_cols)
    exit()

# Step 3: Features and target
X = df[["hour", "day_of_week"]]
y = df["status_num"]

# Check class balance
print("Class distribution:")
print(y.value_counts())

if len(df) < 10:
    print("Not enough records to train a reliable classifier.")
    exit()

# Step 4: Split data
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

# Step 5: Train classifier
model = RandomForestClassifier(random_state=42)
model.fit(X_train, y_train)

# Step 6: Predict
y_pred = model.predict(X_test)

# Step 7: Evaluation
accuracy = accuracy_score(y_test, y_pred)
report = classification_report(y_test, y_pred, target_names=["FREE", "OCCUPIED"])
cm = confusion_matrix(y_test, y_pred)

# Step 8: Save outputs
joblib.dump(model, "outputs/occupancy_classifier.pkl")

results_df = X_test.copy()
results_df["actual"] = y_test.values
results_df["predicted"] = y_pred
results_df["actual_label"] = results_df["actual"].map({0: "FREE", 1: "OCCUPIED"})
results_df["predicted_label"] = results_df["predicted"].map({0: "FREE", 1: "OCCUPIED"})
results_df.to_csv("outputs/occupancy_predictions.csv", index=False)

with open("outputs/occupancy_classification_report.txt", "w") as f:
    f.write(f"Accuracy: {accuracy:.4f}\n\n")
    f.write("Classification Report:\n")
    f.write(report)
    f.write("\nConfusion Matrix:\n")
    f.write(str(cm))

print("Occupancy classification model trained successfully.")
print("Accuracy:", round(accuracy, 4))
print("\nClassification Report:\n", report)
print("Confusion Matrix:\n", cm)