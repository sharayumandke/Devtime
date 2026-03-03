from flask import Flask, request, jsonify
import sqlite3, time
import joblib, json, numpy as np
from pathlib import Path


app = Flask(__name__)
@app.route('/')
def home():
    return "✅ DevTime Flask API is running! Use /tasks, /start, /stop, or /predict routes."

BASE = Path(__file__).resolve().parent

# Load trained ML model
MODEL = joblib.load(BASE / "model.pkl")

# Load model metadata (feature columns)
with open("model_meta.json", "r") as f:
    meta = json.load(f)
feature_cols = meta["feature_cols"]

current_task = {}

# ----------- START TASK -----------
@app.route('/start', methods=['POST'])
def start_task():
    data = request.get_json()
    if not data or 'task_name' not in data:
        return jsonify({"error": "task_name is required"}), 400

    task_name = data['task_name']
    current_task['name'] = task_name
    current_task['start'] = time.time()

    return jsonify({"message": f"Task '{task_name}' started."})

# ----------- STOP TASK -----------
@app.route('/stop', methods=['POST'])
def stop_task():
    if 'start' not in current_task:
        return jsonify({"error": "No task running"}), 400

    end_time = time.time()
    duration = round(end_time - current_task['start'], 2)

    conn = sqlite3.connect("devtime.db")
    c = conn.cursor()
    c.execute(
        "INSERT INTO tasks (task_name, start_time, end_time, duration) VALUES (?,?,?,?)",
        (current_task['name'], current_task['start'], end_time, duration)
    )
    conn.commit()
    conn.close()

    finished_task = current_task['name']
    current_task.clear()
    return jsonify({"message": f"Task '{finished_task}' stopped.", "duration": duration})

# ----------- LIST TASKS -----------
@app.route('/tasks', methods=['GET'])
def get_tasks():
    conn = sqlite3.connect("devtime.db")
    c = conn.cursor()
    c.execute("SELECT task_name, duration FROM tasks")
    data = c.fetchall()
    conn.close()
    return jsonify(data)

# ----------- PREDICT TASK DURATION -----------
@app.route('/predict', methods=['POST'])
def predict_duration():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input provided"}), 400

    try:
        # Build feature vector in correct order
        X = np.array([[data.get(col, 0) for col in feature_cols]])
        pred = MODEL.predict(X)[0]
        return jsonify({"predicted_duration_min": round(pred, 2)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=True)
