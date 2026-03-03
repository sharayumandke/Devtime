# features.py
import json
from pathlib import Path
import numpy as np
import pandas as pd

base = Path(__file__).resolve().parent

# Load feature order saved during training
with open(base / "model_meta.json", "r") as f:
    META = json.load(f)
FEATURE_COLS = META["feature_cols"]

# task_name -> coarse type (same logic as prepare_features.py)
def map_type(name: str) -> str:
    n = str(name).lower()
    if "bug" in n or "fix" in n:
        return "bugfix"
    if "review" in n:            
        return "review"
    if "test" in n:              
        return "testing"
    if "doc" in n or "documentation" in n:               
        return "docs"
    if "refactor" in n:          
        return "refactor"
    if "feature" in n or "dev" in n: 
        return "feature"
    return "other"

def build_feature_vector(task_name: str, start_hour: int, day_of_week: int):
    is_weekend = 1 if day_of_week >= 5 else 0
    # Start with base numeric features
    row = {
        "start_hour": start_hour,
        "day_of_week": day_of_week,
        "is_weekend": is_weekend,
    }
    # One-hot for task type
    t = map_type(task_name)
    onehots = {
        "type_bugfix": 0, "type_review": 0, "type_testing": 0,
        "type_docs": 0, "type_refactor": 0, "type_feature": 0,
        "type_other": 0
    }
    key = f"type_{t}"
    if key in onehots:
        onehots[key] = 1

    # Merge
    row.update(onehots)
    # Build DataFrame with all columns in training order; missing ones = 0
    df = pd.DataFrame([{c: row.get(c, 0) for c in FEATURE_COLS}])
    return df
