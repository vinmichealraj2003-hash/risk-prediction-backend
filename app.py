from flask import Flask, request, jsonify
from flask_cors import CORS
import pickle
import os

app = Flask(__name__)
CORS(app)

MODEL_PATH = os.path.join(os.path.dirname(__file__), "model", "student_model.pkl")


def load_model():
    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(
            f"Model file not found at {MODEL_PATH}. "
            "Place your trained model at backend/model/student_model.pkl"
        )
    with open(MODEL_PATH, "rb") as f:
        return pickle.load(f)


try:
    model = load_model()
except Exception as e:
    model = None
    model_error = str(e)


@app.get("/health")
def health():
    if model is None:
        return jsonify({"status": "error", "detail": model_error}), 500
    return jsonify({"status": "ok"})


@app.post("/api/predict")
def api_predict():
    if model is None:
        return jsonify({"error": "model_not_loaded", "detail": model_error}), 500

    data = request.get_json(force=True)

    attendance = float(data["attendance"])
    internal_marks = float(data["internal_marks"])
    previous_result = float(data["previous_result"])
    hours_studied = float(data["hours_studied"])
    sleep_hours = float(data["sleep_hours"])
    practice_papers = float(data["practice_papers"])
    extracurricular = int(data["extracurricular"])

    prediction = model.predict([[
        attendance,
        internal_marks,
        previous_result,
        hours_studied,
        sleep_hours,
        extracurricular,
        practice_papers
    ]])

    result = round(float(prediction[0]), 2)
    if result >= 75:
        risk = "Low"
    elif result >= 50:
        risk = "Medium"
    else:
        risk = "High"

    return jsonify({
        "predicted_score": result,
        "risk_level": risk
    })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
