from rest_framework.decorators import api_view
from rest_framework.response import Response
import pickle
import os
import numpy as np

# Lazy load model
model = None

def load_crime_model():
    global model
    if model is None:
        model_path = os.path.join(os.path.dirname(__file__), 'models', 'crime_model.pkl')
        if os.path.exists(model_path):
            with open(model_path, 'rb') as f:
                model = pickle.load(f)
    return model

@api_view(['POST'])
def predict_risk_api(request):
    lat = request.data.get('latitude')
    lon = request.data.get('longitude')
    hour = request.data.get('hour')
    day_of_week = request.data.get('day_of_week')
    
    if not all([lat, lon, hour, day_of_week]):
        return Response({'error': 'Missing parameters'}, status=400)
    
    loaded_model = load_crime_model()
    if not loaded_model:
        return Response({'error': 'Model not trained'}, status=500)
    
    # Preprocess and predict
    features = np.array([[float(lat), float(lon), int(hour), int(day_of_week)]])
    prediction = loaded_model.predict(features)[0]
    probabilities = loaded_model.predict_proba(features)[0]
    
    risk_categories = {0: 'Low', 1: 'Medium', 2: 'High'}
    
    return Response({
        'risk_score': int(prediction),
        'risk_category': risk_categories.get(prediction, 'Unknown'),
        'probability': float(np.max(probabilities))
    })

@api_view(['GET'])
def train_model_api(request):
    from .train_model import train_model
    try:
        train_model()
        return Response({'message': 'Model trained successfully'})
    except Exception as e:
        return Response({'error': str(e)}, status=500)

@api_view(['POST'])
def crime_forecast_api(request):
    lat = request.data.get('latitude')
    lon = request.data.get('longitude')
    
    if not lat or not lon:
        return Response({'error': 'Missing coordinates'}, status=400)
    
    loaded_model = load_crime_model()
    if not loaded_model:
        return Response({'error': 'Model not trained'}, status=500)
    
    from .risk_logic import forecast_high_risk_hours
    forecast = forecast_high_risk_hours(lat, lon, loaded_model)
    
    return Response({'forecast': forecast})
