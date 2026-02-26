from rest_framework.decorators import api_view
from rest_framework.response import Response
import requests
import random

from apps.reports.models import Incident

def calculate_route_risk(points, model):
    # Mocked risk calculation to avoid numpy crashes
    total_risk = 0
    
    # Factor 1: AI Model Prediction (Mocked)
    for lat, lon in points:
        total_risk += random.uniform(0.1, 1.5)
            
    # Factor 2: Real Reported Incidents (Recent/Specific Risk)
    for lat, lon in points:
        nearby_incidents = Incident.objects.filter(
            latitude__gte=float(lat)-0.005, latitude__lte=float(lat)+0.005,
            longitude__gte=float(lon)-0.005, longitude__lte=float(lon)+0.005,
            approved=True
        ).count()
        
        if nearby_incidents > 0:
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
        route_a_points = [origin, [o_lat + 0.003, o_lon + 0.001], [o_lat + 0.005, o_lon + 0.003], destination]
        route_b_points = [origin, [o_lat + 0.001, o_lon + 0.004], [o_lat - 0.001, o_lon + 0.006], destination]
        route_c_points = [origin, [o_lat - 0.002, o_lon + 0.002], destination]

        # Use mock model
        model = "MockedModel"
        
        risk_a = calculate_route_risk(route_a_points, model)
        risk_b = calculate_route_risk(route_b_points, model)
        risk_c = calculate_route_risk(route_c_points, model)
            
        routes = [
            {'id': 'safest', 'name': 'Safest Route', 'points': route_a_points, 'risk': float(risk_a), 'distance': 5.8, 'color': '#2ecc71'},
            {'id': 'balanced', 'name': 'Balanced Route', 'points': route_b_points, 'risk': float(risk_b), 'distance': 5.2, 'color': '#1a73e8'},
            {'id': 'fastest', 'name': 'Standard Route', 'points': route_c_points, 'risk': float(risk_c), 'distance': 4.5, 'color': '#95a5a6'}
        ]
        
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
