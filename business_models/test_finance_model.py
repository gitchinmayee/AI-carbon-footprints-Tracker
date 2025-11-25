# business_models/test_finance_model.py

import pandas as pd
import numpy as np
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from codecarbon import EmissionsTracker
import os
import time

# ---- Ensure data directory exists ----
os.makedirs("data", exist_ok=True)

print("\n Running Finance Credit Score Model Test...")
print(" Emissions will be saved to: data/emissions_finance.csv\n")

tracker = EmissionsTracker(output_file="data/emissions_finance.csv")
tracker.start()


#  LOAD DATA

df = pd.read_csv("business_models/credit_score.csv") 

df = df.dropna()


#  LABEL ENCODING

le = LabelEncoder()
df["Credit_Score"] = le.fit_transform(df["Credit_Score"])

# Identify numeric columns
features = df.drop("Credit_Score", axis=1)
num_cols = features.select_dtypes(include=["int64", "float64"]).columns

X = df[num_cols]
y = df["Credit_Score"]


# TRAIN / TEST SPLIT

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# TRAIN MODEL


model = RandomForestClassifier(n_estimators=200)

print(" Training RandomForest Classifier...")
time.sleep(1)
model.fit(X_train, y_train)

# Simulate multiple predictions

for _ in range(15):
    model.predict(X_test[:10])
    time.sleep(0.2)


#  STOP TRACKING

emissions = tracker.stop()

print(f"\n Finance Model Test Completed!")
print(f"Total CO₂ Emitted: {emissions:.8f} kg")
print(" Saved to: data/emissions_finance.csv\n")
