import uuid
from django.shortcuts import render
from django.http import JsonResponse
from apps.accounts.models import User
from pymongo import MongoClient
import os

try:
    mongo_client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'), serverSelectionTimeoutMS=2000)
    db = mongo_client['saferoute_ai']
    mongo_client.server_info()
    MONGO_AVAILABLE = True
except Exception:
    MONGO_AVAILABLE = False

from .models import TrackingLink

def generate_tracking_link(request):
    if not request.user.is_authenticated:
        return JsonResponse({'error': 'Login required'}, status=401)
    
    # Use SQLite for reliable token storage
    token = str(uuid.uuid4())
    tlink, created = TrackingLink.objects.update_or_create(
        user=request.user,
        defaults={'token': token}
    )
    
    # Sync to MongoDB if available (best effort)
    if MONGO_AVAILABLE:
        try:
            db['tracking_links'].update_one(
                {'user_id': request.user.id},
                {'$set': {'token': token, 'username': request.user.username}},
                upsert=True
            )
        except Exception:
            pass # Suppress mongo errors for this feature

    link = request.build_absolute_uri(f"/tracking/follow/{token}/")
    return JsonResponse({'link': link})

def follow_me_view(request, token):
    # Try SQLite first
    try:
        tlink = TrackingLink.objects.get(token=token)
        username = tlink.user.username
        user_id = tlink.user.id
    except TrackingLink.DoesNotExist:
        # Fallback to MongoDB
        if MONGO_AVAILABLE:
            link_data = db['tracking_links'].find_one({'token': token})
            if not link_data:
                return render(request, 'tracking_error.html', {'message': 'Tracking link expired or invalid'})
            username = link_data['username']
            user_id = link_data['user_id']
        else:
            return render(request, 'tracking_error.html', {'message': 'Tracking link expired or invalid'})
    
    # Get latest position (Prefer MongoDB, Fallback to SQLite)
    latest_pos = None
    if MONGO_AVAILABLE:
        try:
            latest_pos = db['live_tracking'].find_one({'user_id': user_id})
        except Exception:
            pass

    if not latest_pos:
        # Fallback to SQLite data we just added to the User model
        try:
            # Re-fetch user to get latest fields
            user = User.objects.get(id=user_id)
            if user.last_lat and user.last_lng:
                latest_pos = {
                    'latitude': user.last_lat,
                    'longitude': user.last_lng,
                    'timestamp': user.last_location_update or "Recently"
                }
        except Exception as e:
            print(f"Position Fallback Error: {e}")
    
    return render(request, 'tracking/follow_me.html', {
        'username': username,
        'latest_pos': latest_pos
    })
