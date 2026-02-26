import os
import pickle
import numpy as np

model_path = r'c:\Users\SADIYA KOUSAR\OneDrive\Desktop\BankLoan\Women safety\saferoute_ai\apps\ai_engine\models\crime_model.pkl'

try:
    with open(model_path, 'rb') as f:
        model = pickle.load(f)
    print("Model loaded successfully")
    
    # Test prediction
    features = np.array([[12.9716, 77.5946, 22, 0]])
    prediction = model.predict(features)
    print(f"Prediction: {prediction}")
    
except Exception as e:
    print(f"Error: {e}")
    import traceback
    traceback.print_exc()
