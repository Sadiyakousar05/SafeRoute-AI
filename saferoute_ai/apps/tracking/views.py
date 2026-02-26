import os
import datetime
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from pymongo import MongoClient
from django.shortcuts import render
from .follow_logic import generate_tracking_link, follow_me_view

# MongoDB Connection (with short timeout for resilience)
try:
    mongo_client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'), serverSelectionTimeoutMS=2000)
    db = mongo_client['saferoute_ai']
    tracking_collection = db['live_tracking']
    mongo_client.server_info() # Trigger connection check
    MONGO_AVAILABLE = True
except Exception:
    MONGO_AVAILABLE = False

@api_view(['POST'])
def update_location_api(request):
    if not request.user.is_authenticated:
        return Response({'error': 'Unauthorized'}, status=401)
    
    lat = request.data.get('latitude')
    lon = request.data.get('longitude')
    
    if lat is None or lon is None:
        return Response({'error': 'Coordinates required'}, status=400)

    from django.utils import timezone
    now = timezone.now()

    location_data = {
        'user_id': request.user.id,
        'username': request.user.username,
        'latitude': lat,
        'longitude': lon,
        'timestamp': now
    }
    
    # Always update SQLite fallback for reliability
    try:
        user = request.user
        user.last_lat = float(lat)
        user.last_lng = float(lon)
        user.last_location_update = now
        user.save(update_fields=['last_lat', 'last_lng', 'last_location_update'])
    except (ValueError, TypeError) as e:
        return Response({'error': 'Invalid coordinate format'}, status=400)
    except Exception as e:
        print(f"SQLite Update Fallback Error: {e}")

    if not MONGO_AVAILABLE:
        return Response({'status': 'Location updated (local only - MongoDB down)'})

    try:
        tracking_collection.update_one(
            {'user_id': request.user.id},
            {'$set': location_data},
            upsert=True
        )
    except Exception as e:
        print(f"MongoDB Update Log Error: {e}")
    
    return Response({'status': 'Location Updated'})

@api_view(['GET'])
def get_tracking_link_api(request):
    response = generate_tracking_link(request)
    
    # If link was generated and user has emergency contact, send it automatically
    if response.status_code == 200:
        import json
        data = json.loads(response.content)
        link = data.get('link')
        user = request.user
        
        if link and user.emergency_contact_phone:
            from apps.sos.utils import send_twilio_sms
            message = f"SafeRoute AI Tracking: {user.username} has shared their live location with you. Follow here: {link}"
            send_twilio_sms(user.emergency_contact_phone, message)
            
    return response

def live_tracking_view(request, tracking_id):
    # This matches the follow_me_view from follow_logic
    return follow_me_view(request, tracking_id)
