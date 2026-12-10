
from flask import Flask, request, jsonify, render_template
import numpy as np
import joblib
import os
import logging
import requests

app = Flask(__name__)

# Logging configuration
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)
logger.info("GreenOps application started")

# Model and Prometheus configuration
MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "energy_model.pkl"
)

PROMETHEUS_URL = os.getenv(
    "PROMETHEUS_URL",
    "http://localhost:9090"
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


# Live Prometheus monitoring
@app.route("/api/monitoring")
def monitoring():

    queries = {
        "cpu_usage": "sum(rate(container_cpu_usage_seconds_total[1m])) * 100",
        "memory_usage": "sum(container_memory_usage_bytes) / 1024 / 1024"
    }

    try:
        metrics = {}

        for name, query in queries.items():

            response = requests.get(
                f"{PROMETHEUS_URL}/api/v1/query",
                params={"query": query},
                timeout=5
            )

            response.raise_for_status()
            result = response.json()

            if result.get("status") != "success":
                raise ValueError("Prometheus query failed")

            values = result["data"]["result"]

            metrics[name] = (
                round(float(values[0]["value"][1]), 2)
                if values else 0
            )

        logger.info("Live monitoring metrics fetched successfully")

        return jsonify({
            "status": "success",
            "source": "Prometheus",
            "cpu_usage_percent": metrics["cpu_usage"],
            "memory_usage_mb": metrics["memory_usage"]
        })

    except Exception:
        logger.exception("Unable to fetch Prometheus metrics")

        return jsonify({
            "status": "unavailable",
            "message": "Prometheus monitoring is not reachable"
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

        logger.info("Energy prediction completed successfully")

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
