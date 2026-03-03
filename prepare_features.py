from pathlib import Path
import pandas as pd
from datetime import datetime
import numpy as np

base = Path(__file__).resolve().parent
raw_path = base / "tasks_raw.csv"

# 1) Load raw
df = pd.read_csv(raw_path)

# 2) Basic cleaning
df = df.drop_duplicates()
df = df.dropna(subset=["task_name", "start_time", "end_time", "duration"])

# 3) Convert epoch seconds -> datetime
def to_dt(x):
    try:
        return datetime.fromtimestamp(float(x))
    except Exception:
        return pd.NaT

df["start_dt"] = df["start_time"].apply(to_dt)
df["end_dt"]   = df["end_time"].apply(to_dt)

# Recompute duration if needed
df["duration_sec_calc"] = (df["end_dt"] - df["start_dt"]).dt.total_seconds()
df["duration_sec"] = np.where(
    (df["duration_sec_calc"].notna()) & (df["duration_sec_calc"] > 0),
    df["duration_sec_calc"],
    df["duration"]
)
df["duration_min"] = (df["duration_sec"] / 60).round(2)

# 4) Feature engineering
df["start_hour"]  = df["start_dt"].dt.hour
df["day_of_week"] = df["start_dt"].dt.dayofweek
df["is_weekend"]  = (df["day_of_week"] >= 5).astype(int)

def map_type(name: str) -> str:
    n = str(name).lower()
    if "bug" in n or "fix" in n: 
        return "bugfix"
    if "review" in n:            
        return "review"
    if "test" in n:              
        return "testing"
    if "doc" in n:               
        return "docs"
    if "refactor" in n:          
        return "refactor"
    if "feature" in n or "dev" in n: 
        return "feature"
    return "other"

df["task_type"] = df["task_name"].apply(map_type)
df = pd.get_dummies(df, columns=["task_type"], prefix="type")

# 5) ML dataset
ml_cols = ["duration_min","start_hour","day_of_week","is_weekend"] + \
          [c for c in df.columns if c.startswith("type_")]
ml_df = df[ml_cols].dropna()

# 6) Save
out1 = base / "tasks_clean_with_features.csv"
out2 = base / "tasks_ml_dataset.csv"
df.to_csv(out1, index=False)
ml_df.to_csv(out2, index=False)

print(f"Saved {len(df)} rows to: {out1}")
print(f"Saved {len(ml_df)} rows to: {out2}")
