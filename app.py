
from flask import Flask, request, jsonify, render_template
import numpy as np
import joblib
import os
import logging
import psutil

app = Flask(__name__)

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)
logger.info("GreenOps application started")

# Model configuration
MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "energy_model.pkl"
)

# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Health check
@app.route("/health")
def health():
    return {"status": "healthy"}


# Application version
@app.route("/version")
def version():
    return {
        "application": "GreenOps",
        "version": os.getenv("APP_VERSION", "unknown")
    }


# Live CPU and memory monitoring
@app.route("/api/monitoring")
def monitoring():

    try:
        # Get the current GreenOps application process
        process = psutil.Process(os.getpid())

        # Measure CPU usage
        cpu_usage = process.cpu_percent(interval=0.2)

        # Measure memory usage in MB
        memory_usage = (
            process.memory_info().rss / (1024 * 1024)
        )

        logger.info(
            "Monitoring metrics collected successfully"
        )

        return jsonify({
            "status": "success",
            "source": "GreenOps application process",
            "cpu_usage_percent": round(cpu_usage, 2),
            "memory_usage_mb": round(memory_usage, 2)
        })

    except Exception:
        logger.exception("Unable to collect monitoring metrics")

        return jsonify({
            "status": "unavailable",
            "message": "Unable to collect monitoring metrics"
        }), 503


# Energy prediction API
@app.route("/predict-energy", methods=["POST"])
def predict_energy():

    try:
        data = request.get_json()

        if not isinstance(data, dict):
            raise ValueError("Invalid JSON input")

        cpu = float(data["cpu_usage"])
        memory = float(data["memory_usage"])

        if not (
            np.isfinite(cpu)
            and np.isfinite(memory)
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
            "Energy prediction completed successfully"
        )

        return jsonify({
            "cpu_usage": cpu,
            "memory_usage": memory,
            "predicted_energy": round(float(prediction), 2)
        })

    except (KeyError, TypeError, ValueError):
        return jsonify({
            "error": "Please provide valid CPU and memory values"
        }), 400

    except Exception:
        logger.exception("Energy prediction failed")

        return jsonify({
            "error": "Unable to predict energy consumption"
        }), 500


if __name__ == "__main__":
    host = os.getenv("HOST", "127.0.0.1")

    app.run(
        host=host,
        port=int(os.environ.get("PORT", 5002)),
        debug=False
    )
