import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
import joblib
import pickle
import os

def train_model():
    dataset_path = 'crime_dataset/crime_data.csv'
    if not os.path.exists(dataset_path):
        print("Dataset not found. Run generate_data.py first.")
        return

    df = pd.read_csv(dataset_path)
    
    X = df[['latitude', 'longitude', 'hour', 'day_of_week']]
    y = df['risk_level']
    
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    
    accuracy = model.score(X_test, y_test)
    print(f"Model trained with accuracy: {accuracy:.2f}")
    
    os.makedirs('apps/ai_engine/models', exist_ok=True)
    with open('apps/ai_engine/models/crime_model.pkl', 'wb') as f:
        pickle.dump(model, f)
    
    print("Model saved to apps/ai_engine/models/crime_model.pkl")

if __name__ == "__main__":
    train_model()
