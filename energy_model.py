
import numpy as np
from sklearn.ensemble import RandomForestRegressor
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error
import joblib

# Sample CPU and memory usage data
X = np.array([
    [10, 20], [20, 30], [30, 40],
    [40, 50], [50, 60], [60, 70],
    [70, 80], [80, 90], [90, 95],
    [15, 25], [35, 45], [55, 65],
    [75, 85], [25, 35], [65, 75],
    [85, 90], [45, 55], [95, 98]
])

# Sample energy consumption values
y = np.array([
    12, 18, 25, 32, 40, 48,
    57, 68, 78, 15, 29, 45,
    63, 22, 53, 73, 36, 82
])

# Divide data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.25, random_state=42
)

# Create and train the ML model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)

model.fit(X_train, y_train)

# Validate model performance
predictions = model.predict(X_test)
mae = mean_absolute_error(y_test, predictions)

print("Model training completed!")
print("Mean Absolute Error:", round(mae, 2))

# Save the trained model
joblib.dump(model, "energy_model.pkl")

print("Model saved successfully!")
