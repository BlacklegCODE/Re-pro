import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import accuracy_score, classification_report
import joblib

# Load dataset
data = pd.read_csv("interest_training_data.csv")

# Separate features (Q1–Q25) and target (DomainID)
X = data.drop(columns=["DomainID"])
y = data["DomainID"]

# Split dataset (80% train, 20% test)
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Initialize ML model
model = RandomForestClassifier(n_estimators=200, random_state=42)

# Train model
model.fit(X_train, y_train)

# Predict and evaluate
y_pred = model.predict(X_test)
print("✅ Model Accuracy:", accuracy_score(y_test, y_pred))
print("\nClassification Report:\n", classification_report(y_test, y_pred))

# Save model for Django use
joblib.dump(model, "interest_model.pkl")
print("💾 Model saved as interest_model.pkl")
