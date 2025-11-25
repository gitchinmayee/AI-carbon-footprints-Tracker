import time
import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import LabelEncoder
from codecarbon import EmissionsTracker
import os

print("\n🔥 Running Finance Model Test...")
os.makedirs("data", exist_ok=True)

# ------------------------------------------------------------
# 1. Load dataset
# ------------------------------------------------------------
df = pd.read_csv("business_models/credit_score.csv", low_memory=False)
print("Dataset loaded.")

# Encode target label
label_encoder = LabelEncoder()
df["Credit_Score"] = label_encoder.fit_transform(df["Credit_Score"])

# Clean missing values
df = df.fillna(df.median(numeric_only=True))

X = df.drop("Credit_Score", axis=1)
y = df["Credit_Score"]

# Split dataset
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ------------------------------------------------------------
# 2. Start CodeCarbon Tracker
# ------------------------------------------------------------
tracker = EmissionsTracker(
    output_file="data/emissions_finance.csv",
    save_to_file=True,
    logging_logger=None,
    on_csv_write="append"
)

tracker.start()

# ------------------------------------------------------------
# 3. Train model
# ------------------------------------------------------------
print("Training RandomForest Classifier...")
model = RandomForestClassifier(n_estimators=80, random_state=42)
model.fit(X_train, y_train)

# ------------------------------------------------------------
# 4. Simulate Inference Loop
# ------------------------------------------------------------
for i in range(20):
    model.predict(X_test[:50])
    time.sleep(0.3)

# ------------------------------------------------------------
# 5. Stop tracker safely
# ------------------------------------------------------------
emissions = tracker.stop()

if emissions is None:
    print("\n⚠ Warning: CodeCarbon could NOT compute emissions.")
else:
    print(f"\nTotal CO₂ Emitted: {emissions:.8f} kg")

print("\nFinance Model Test Completed!")
