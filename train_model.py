import pickle

import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split

FEATURES = ["temperature", "vibration", "pressure", "rpm", "humidity"]

df = pd.read_csv("historical_data.csv")
print("Loaded", len(df), "rows")
print("Missing values per column:")
print(df[FEATURES].isna().sum())

# fill blanks with the median of each column
# (we save these medians so the dashboard can use the same values)
medians = df[FEATURES].median()
df[FEATURES] = df[FEATURES].fillna(medians)

X = df[FEATURES]
y = df["failure_24h"]

# stratify keeps the same failure/normal ratio in train and test
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_train, y_train)

y_pred = model.predict(X_test)
print("\nAccuracy:", round(accuracy_score(y_test, y_pred), 3))
print(classification_report(y_test, y_pred, target_names=["normal", "failure"]))

print("Feature importance:")
for name, score in sorted(zip(FEATURES, model.feature_importances_), key=lambda x: -x[1]):
    print(f"  {name}: {score:.3f}")

# TODO: improve later - try XGBoost and compare, maybe add rolling averages as features
with open("model.pkl", "wb") as f:
    pickle.dump({"model": model, "medians": medians.to_dict()}, f)

print("\nSaved model.pkl")
