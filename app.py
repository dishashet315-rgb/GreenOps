from flask import Flask, request, jsonify, render_template
import numpy as np
import joblib
import os
import logging
import json
import urllib.parse
import urllib.request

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

# Prometheus configuration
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


def prometheus_value(query):
    """Run a Prometheus query and return its numeric result."""
    params = urllib.parse.urlencode({"query": query})
    url = f"{PROMETHEUS_URL}/api/v1/query?{params}"

    with urllib.request.urlopen(url, timeout=5) as response:
        payload = json.loads(response.read().decode("utf-8"))

    if payload.get("status") != "success":
        raise RuntimeError("Prometheus query failed")

    results = payload.get("data", {}).get("result", [])
    if not results:
        raise RuntimeError("Prometheus returned no container metrics")

    return float(results[0]["value"][1])


# Live Docker container monitoring through Prometheus and cAdvisor
@app.route("/api/monitoring")
def monitoring():
    try:
        cpu_usage = prometheus_value(
            'sum(rate(container_cpu_usage_seconds_total'
            '{id=~"/docker/.*",cpu="total"}[1m])) * 100'
        )

        memory_usage = prometheus_value(
            'sum(container_memory_working_set_bytes'
            '{id=~"/docker/.*"}) / 1024 / 1024'
        )

        logger.info("Container metrics collected successfully")

        return jsonify({
            "status": "success",
            "source": "Docker containers via Prometheus/cAdvisor",
            "cpu_usage_percent": round(cpu_usage, 2),
            "memory_usage_mb": round(memory_usage, 2)
        })

    except Exception:
        logger.exception("Unable to collect container metrics")

        return jsonify({
            "status": "unavailable",
            "message": "Unable to collect container metrics"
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