from rest_framework.decorators import api_view
from rest_framework.response import Response
import requests

from apps.reports.models import Incident

def calculate_route_risk(points, model):
    import numpy as np
    total_risk = 0
    
    # Factor 1: AI Model Prediction (General Risk)
    for lat, lon in points:
        if model:
            features = np.array([[float(lat), float(lon), 22, 0]]) 
            pred = model.predict(features)[0]
            total_risk += int(pred)
        else:
            total_risk += 1.0 # Default base risk
            
    # Factor 2: Real Reported Incidents (Recent/Specific Risk)
    # We check if any incident is within 500m of any point in the route
    for lat, lon in points:
        nearby_incidents = Incident.objects.filter(
            latitude__gte=lat-0.005, latitude__lte=lat+0.005,
            longitude__gte=lon-0.005, longitude__lte=lon+0.005,
            approved=True
        ).count()
        
        if nearby_incidents > 0:
            # Significant penalty for real incidents - force rerouting
            total_risk += (nearby_incidents * 10.0) 
            
    return float(total_risk)

def get_safest_route_api(request):
    try:
        origin = request.data.get('origin')
        destination = request.data.get('destination')
        
        if not origin or not destination:
            return Response({'error': 'Origin and destination required'}, status=400)

        # Convert to standard python floats immediately
        try:
            o_lat, o_lon = float(origin[0]), float(origin[1])
            d_lat, d_lon = float(destination[0]), float(destination[1])
            origin = [o_lat, o_lon]
            destination = [d_lat, d_lon]
        except (ValueError, TypeError, IndexError) as e:
            return Response({'error': f'Invalid coordinates format: {str(e)}'}, status=400)

        # Simulated alternative paths with different profiles
        # Route A: Safest (slightly longer, lower risk)
        route_a_points = [origin, [o_lat + 0.003, o_lon + 0.001], [o_lat + 0.005, o_lon + 0.003], destination]
        
        # Route B: Balanced (medium length, medium risk)
        route_b_points = [origin, [o_lat + 0.001, o_lon + 0.004], [o_lat - 0.001, o_lon + 0.006], destination]
        
        # Route C: Direct/Standard (shortest, potentially higher risk)
        route_c_points = [origin, [o_lat - 0.002, o_lon + 0.002], destination]

        from apps.ai_engine.views import load_crime_model
        model = load_crime_model()
        
        risk_a = calculate_route_risk(route_a_points, model) if model else 1.2
        risk_b = calculate_route_risk(route_b_points, model) if model else 2.5
        risk_c = calculate_route_risk(route_c_points, model) if model else 4.8
            
        # Scoring logic: combination of risk and distance
        # For simulation, we'll assign types
        routes = [
            {'id': 'safest', 'name': 'Safest Route', 'points': route_a_points, 'risk': float(risk_a), 'distance': 5.8, 'color': '#2ecc71'},
            {'id': 'balanced', 'name': 'Balanced Route', 'points': route_b_points, 'risk': float(risk_b), 'distance': 5.2, 'color': '#1a73e8'},
            {'id': 'fastest', 'name': 'Standard Route', 'points': route_c_points, 'risk': float(risk_c), 'distance': 4.5, 'color': '#95a5a6'}
        ]
        
        # Recommendation: Pick the one with lowest risk as safest
        recommended = min(routes, key=lambda x: x['risk'])
        
        return Response({
            'recommended_id': recommended['id'],
            'routes': routes,
            'origin': origin,
            'destination': destination
        })
    except Exception as e:
        import traceback
        return Response({
            'error': 'Routing Logic Failure',
            'detail': str(e),
            'traceback': traceback.format_exc()
        }, status=500)
