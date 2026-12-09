
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return """
    <h1>Welcome to GreenOps!</h1>
    <h2>Energy-Efficient CI/CD Deployment Framework</h2>
    <p>Our application is running successfully.</p>
    """

@app.route("/health")
def health():
    return {"status": "healthy"}

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
