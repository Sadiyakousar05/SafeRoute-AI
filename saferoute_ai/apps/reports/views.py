import os
import datetime
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from pymongo import MongoClient
from django.shortcuts import render
from .models import Incident, PoliceStation
from django.views.decorators.csrf import csrf_exempt
from django.http import HttpResponse

# MongoDB Connection (with short timeout)
try:
    mongo_client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'), serverSelectionTimeoutMS=2000)
    db = mongo_client['saferoute_ai']
    incidents_collection = db['incidents']
    mongo_client.server_info()
    MONGO_AVAILABLE = True
except Exception:
    MONGO_AVAILABLE = False

@api_view(['POST', 'GET'])
def report_incident_view(request):
    if request.method == 'POST':
        if not request.user.is_authenticated:
            return Response({'error': 'Unauthorized'}, status=401)
        
        # Use request.data (best for DRF) or fallback to request.POST
        data = request.data if request.data else request.POST
        crime_type = data.get('crime_type')
        lat_str = data.get('latitude')
        lon_str = data.get('longitude')
        desc = data.get('description')

        # Robust coordinate conversion
        try:
            if not lat_str or not lon_str:
                raise ValueError("Location not detected. Please allow location access and try again.")
            lat = float(lat_str)
            lon = float(lon_str)
        except ValueError as e:
            return render(request, 'reports/incident_form.html', {'error': str(e)})
        
        # Save to SQLite (Reliable)
        try:
            Incident.objects.create(
                user=request.user,
                crime_type=crime_type,
                latitude=lat,
                longitude=lon,
                description=desc,
                approved=True
            )
        except Exception as e:
            print(f"Local storage error: {e}")
        
        # Sync to MongoDB (Best effort)
        if MONGO_AVAILABLE:
            try:
                incident_data = {
                    'user_id': request.user.id,
                    'username': request.user.username,
                    'crime_type': crime_type,
                    'latitude': lat,
                    'longitude': lon,
                    'description': desc,
                    'timestamp': datetime.datetime.now(),
                    'approved': True
                }
                incidents_collection.insert_one(incident_data)
            except Exception:
                pass

        return render(request, 'reports/thank_you.html')
    
    return render(request, 'reports/incident_form.html')

@api_view(['GET'])
def incident_list_api(request):
    # Fetch from SQLite
    incidents = Incident.objects.filter(approved=True).order_by('-timestamp')[:10]
    data = []
    for inc in incidents:
        data.append({
            'id': inc.id,
            'username': inc.user.username,
            'crime_type': inc.crime_type,
            'latitude': inc.latitude,
            'longitude': inc.longitude,
            'description': inc.description,
            'timestamp': inc.timestamp.strftime("%Y-%m-%d %H:%M")
        })
    return Response(data)

@api_view(['GET'])
def police_station_list_api(request):
    """
    Fetch all approved police stations.
    """
    stations = PoliceStation.objects.all()
    data = []
    for station in stations:
        data.append({
            'id': station.id,
            'name': station.name,
            'address': station.address,
            'latitude': station.latitude,
            'longitude': station.longitude,
            'contact_number': station.contact_number
        })
    return Response(data)

@csrf_exempt
@api_view(['POST'])
def twilio_sms_webhook(request):
    """
    Handle incoming SMS from Twilio to report incidents.
    Format expected: "Type: [CrimeType], Lat: [Lat], Lon: [Lon], Desc: [Description]"
    Example: "Type: Harassment, Lat: 12.9716, Lon: 77.5946, Desc: Someone following me"
    """
    from django.contrib.auth import get_user_model
    User = get_user_model()
    
    # Twilio sends data in POST body
    body = request.data.get('Body', '')
    from_number = request.data.get('From', '')
    
    print(f"📲 Received SMS from {from_number}: {body}")
    
    try:
        # Simple parsing logic
        parts = {p.split(':')[0].strip().lower(): p.split(':')[1].strip() for p in body.split(',') if ':' in p}
        
        crime_type = parts.get('type', 'Other')
        lat = float(parts.get('lat', 0))
        lon = float(parts.get('lon', 0))
        desc = parts.get('desc', body) # Fallback to full body if desc missing
        
        # Find user by phone number if possible
        user = User.objects.filter(phone_number__icontains=from_number[-10:]).first()
        if not user:
            # Fallback to a system user or first user for demo
            user = User.objects.first()
            
        if lat != 0 and lon != 0:
            Incident.objects.create(
                user=user,
                crime_type=crime_type,
                latitude=lat,
                longitude=lon,
                description=f"[SMS Report] {desc}",
                approved=True
            )
            message = "Thank you. Your report has been logged in SafeRoute AI."
        else:
            message = "Error: Invalid coordinates. Format: Type: [Type], Lat: [Lat], Lon: [Lon], Desc: [Desc]"
            
    except Exception as e:
        print(f"SMS Processing Error: {e}")
        message = "Error processing your report. Please check the format."

    # Return Twilio XML response
    twiml = f'<?xml version="1.0" encoding="UTF-8"?><Response><Message>{message}</Message></Response>'
    return HttpResponse(twiml, content_type='text/xml')
