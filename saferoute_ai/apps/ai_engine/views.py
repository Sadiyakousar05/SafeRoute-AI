# Mocked AI engine views to bypass library crashes
import os
import random
from rest_framework.decorators import api_view
from rest_framework.response import Response

# Lazy load model (Mocked)
model = "MockedModel"

def load_crime_model():
    return model

@api_view(['POST'])
def predict_risk_api(request):
    lat = request.data.get('latitude')
    lon = request.data.get('longitude')
    hour = request.data.get('hour')
    day_of_week = request.data.get('day_of_week')
    
    if not all([lat, lon, hour, day_of_week]):
        return Response({'error': 'Missing parameters'}, status=400)
    
    # Mock prediction logic
    import random
    prediction = random.choice([0, 1, 2])
    probabilities = [0.8, 0.15, 0.05]
    
    risk_categories = {0: 'Low', 1: 'Medium', 2: 'High'}
    
    return Response({
        'risk_score': prediction,
        'risk_category': risk_categories.get(prediction, 'Unknown'),
        'probability': 0.85
    })

@api_view(['GET'])
def train_model_api(request):
    return Response({'message': 'Model training bypassed (Mock Mode enabled)'})

@api_view(['POST'])
def crime_forecast_api(request):
    lat = request.data.get('latitude')
    lon = request.data.get('longitude')
    
    if not lat or not lon:
        return Response({'error': 'Missing coordinates'}, status=400)
    
    # Mock forecast
    forecast = [
        {'hour': (i + 12) % 24, 'risk_score': random.randint(0, 2)}
        for i in range(24)
    ]
    
    return Response({'forecast': forecast})
