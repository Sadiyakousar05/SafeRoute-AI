import os
import django
import sys

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'saferoute_ai.settings')
django.setup()

from apps.dashboard.routing_logic import calculate_route_risk
from apps.reports.models import Incident
from django.contrib.auth import get_user_model

def test_routing_avoidance():
    User = get_user_model()
    user = User.objects.first()
    
    # 1. Create a dummy incident
    incident_lat = 12.9716
    incident_lon = 77.5946
    
    print(f"--- Testing Routing Avoidance ---")
    print(f"Creating test incident at {incident_lat}, {incident_lon}...")
    
    Incident.objects.create(
        user=user,
        crime_type='Theft',
        latitude=incident_lat,
        longitude=incident_lon,
        description='Test Incident',
        approved=True
    )
    
    # 2. Define a route passing through the incident area
    route_near = [[12.9710, 77.5940], [12.9716, 77.5946], [12.9720, 77.5950]]
    
    # 3. Define a route far from the incident area
    route_far = [[13.0, 77.6], [13.01, 77.61]]
    
    # 4. Calculate risks
    risk_near = calculate_route_risk(route_near, None)
    risk_far = calculate_route_risk(route_far, None)
    
    print(f"Risk for route NEAR incident: {risk_near}")
    print(f"Risk for route FAR from incident: {risk_far}")
    
    if risk_near > risk_far:
        print("✅ SUCCESS: Routing logic correctly penalizes routes near incidents.")
    else:
        print("❌ FAILURE: Routing logic did not penalize route near incident.")

if __name__ == "__main__":
    test_routing_avoidance()
