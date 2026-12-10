# GreenOps – Energy-Efficient CI/CD Deployment Framework

An energy-efficient CI/CD deployment framework with ML-based energy prediction, automated testing, security scanning, Blue-Green deployment, rollback, and resource monitoring.

## 1. Project Overview

GreenOps is designed to improve the software deployment process by combining Continuous Integration and Continuous Deployment (CI/CD) with machine learning-based energy prediction.

The framework helps identify deployment issues through automated testing, supports safer application releases using Blue-Green deployment, and monitors container resource usage.

## 2. Objectives

- Automate application testing using GitHub Actions.
- Validate the machine learning model during CI.
- Identify security issues in source code and dependencies.
- Support Blue-Green deployment and rollback.
- Monitor container CPU and memory usage.
- Predict energy consumption using a machine learning model.
- Deploy the Flask application to a live server.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Application and ML development |
| Flask | Web application and REST API |
| Scikit-learn | Energy prediction model |
| Git and GitHub | Version control |
| GitHub Actions | CI/CD automation |
| Pytest | Application and ML testing |
| Bandit | Python security scanning |
| pip-audit | Dependency vulnerability scanning |
| Docker | Containerization |
| Docker Compose | Multi-container management |
| Nginx | Traffic routing |
| Prometheus | Monitoring |
| cAdvisor | Container resource metrics |
| Render | Live application hosting |

## 4. System Workflow

1. Developer creates a feature branch.
2. Code is pushed to GitHub.
3. A Pull Request is created.
4. GitHub Actions runs application tests and ML model validation.
5. Security checks run using Bandit and pip-audit.
6. After successful checks, code is merged into the dev branch.
7. The approved dev changes are merged into main.
8. Render automatically deploys the latest main branch commit.

## 5. Machine Learning Energy Prediction

GreenOps uses a Random Forest Regression model to predict energy consumption based on CPU and memory usage.

**Input parameters:**
- CPU usage
- Memory usage

**API endpoint:**

`POST /predict-energy`

Example request:

```json
{
  "cpu_usage": 50,
  "memory_usage": 60
}
```

Example response:

```json
{
  "cpu_usage": 50.0,
  "memory_usage": 60.0,
  "predicted_energy": 39.48
}
```

The model is trained using sample data. Its predictions are estimates and are not direct measurements of real-world electricity consumption.

## 6. Blue-Green Deployment and Rollback

The project demonstrates Blue-Green deployment using Docker and Nginx.

- Blue represents the existing application environment.
- Green represents the updated application environment.
- Nginx routes traffic to the selected environment.
- Health checks verify application availability.
- The deployment script supports switching traffic back to the previous environment if the health check fails.

## 7. Monitoring and Logging

The local Docker setup uses:

- Prometheus for collecting monitoring metrics.
- cAdvisor for container CPU and memory statistics.
- Centralized application access logs.
- A resource watchdog script to monitor resource usage and record warnings when configured thresholds are exceeded.

## 8. Testing and Security

GitHub Actions runs automated checks, including:

- Flask application tests.
- ML model validation tests.
- Bandit source-code security scanning.
- pip-audit dependency vulnerability scanning.

## 9. Application Endpoints

| Endpoint | Method | Purpose |
|---|---|---|
| `/` | GET | Home page |
| `/health` | GET | Application health check |
| `/version` | GET | Application version information |
| `/predict-energy` | POST | Predict energy consumption |

## 10. Run Locally

Clone the repository:

```bash
git clone https://github.com/dishashet315-rgb/GreenOps.git
cd GreenOps
```

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Train the ML model:

```bash
python energy_model.py
```

Run the Flask application:

```bash
python app.py
```

Run tests:

```bash
pytest -v
```

## 11. Live Deployment

**GitHub Repository:**  
https://github.com/dishashet315-rgb/GreenOps

**Live Application:**  
https://greenops-app-cx5x.onrender.com

**Health Check:**  
https://greenops-app-cx5x.onrender.com/health

The Flask application and prediction API are hosted on Render. The Docker-based Blue-Green deployment and monitoring components are demonstrated in the local environment.

## 12. Conclusion

GreenOps combines CI/CD automation, machine learning-based energy prediction, automated testing, security scanning, deployment strategies, and resource monitoring into one framework. It demonstrates how software deployment can be made more reliable, observable, and efficient.
