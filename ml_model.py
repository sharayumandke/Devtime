# ml_model.py
import json
from pathlib import Path
import joblib
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.linear_model import LinearRegression
# You can swap with RandomForestRegressor later if you want:
# from sklearn.ensemble import RandomForestRegressor

base = Path(__file__).resolve().parent

# 1) Load ML dataset
ml_df = pd.read_csv(base / "tasks_ml_dataset.csv")

# 2) Split target (y) and features (X)
y = ml_df["duration_min"]
X = ml_df.drop(columns=["duration_min"])

# 3) Keep the exact feature column order for inference later
feature_cols = list(X.columns)

# 4) Train/test split
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# 5) Pick a model and train
model = LinearRegression()
# model = RandomForestRegressor(n_estimators=200, random_state=42)  # optional
model.fit(X_train, y_train)

# 6) Evaluate
y_pred = model.predict(X_test)
mae = mean_absolute_error(y_test, y_pred)
r2  = r2_score(y_test, y_pred)

print(f"Test MAE (minutes): {mae:.2f}")
print(f"Test R^2: {r2:.3f}")

# 7) Save model + metadata (feature order) for the API
joblib.dump(model, base / "model.pkl")

meta = {
    "feature_cols": feature_cols
}
with open(base / "model_meta.json", "w") as f:
    json.dump(meta, f)

print("Saved model.pkl and model_meta.json")
