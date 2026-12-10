
from flask import Flask, request, jsonify, render_template
import numpy as np
import joblib
import os
import logging

app = Flask(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)
logger.info("GreenOps application started")

MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "energy_model.pkl"
)


# Homepage - Display GreenOps Dashboard
@app.route("/")
def home():
    return render_template("index.html")


# Application Health Check
@app.route("/health")
def health():
    return {"status": "healthy"}


# Application Version
@app.route("/version")
def version():
    return {
        "application": "GreenOps",
        "version": os.getenv("APP_VERSION", "unknown")
    }


# ML Energy Prediction API
@app.route("/predict-energy", methods=["POST"])
def predict_energy():
    try:
        data = request.get_json()

        if not isinstance(data, dict):
            raise ValueError("Invalid JSON")

        cpu = float(data["cpu_usage"])
        memory = float(data["memory_usage"])

        if not (
            np.isfinite(cpu) and np.isfinite(memory)
            and 0 <= cpu <= 100
            and 0 <= memory <= 100
        ):
            return jsonify({
                "error": "Values must be between 0 and 100"
            }), 400

        model = joblib.load(MODEL_PATH)

        sample = np.array([[cpu, memory]])
        prediction = model.predict(sample)[0]

        logger.info(
            "Energy prediction completed: CPU=%s%%, Memory=%s%%, Energy=%s",
            cpu, memory, round(float(prediction), 2)
        )

        return jsonify({
            "cpu_usage": cpu,
            "memory_usage": memory,
            "predicted_energy": round(float(prediction), 2)
        })

    except (KeyError, TypeError, ValueError):
        logger.warning("Invalid energy prediction request")
        return jsonify({
            "error": "Provide valid CPU and memory values"
        }), 400


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5002, debug=False)
