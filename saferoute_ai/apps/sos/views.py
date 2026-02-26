import os
import datetime
from django.conf import settings
from rest_framework.decorators import api_view
from rest_framework.response import Response
from twilio.rest import Client
from django.core.mail import send_mail

# MongoDB Connection (with short timeout for resilience)
try:
    mongo_client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'), serverSelectionTimeoutMS=2000)
    db = mongo_client['saferoute_ai']
    sos_collection = db['sos_history']
    mongo_client.server_info()
    MONGO_AVAILABLE = True
except Exception:
    MONGO_AVAILABLE = False

from apps.tracking.models import TrackingLink
from apps.tracking.follow_logic import generate_tracking_link
import json

def send_emergency_alerts(user, lat, lon):
    # Try to get or generate a live tracking link
    try:
        tlink = TrackingLink.objects.filter(user=user).first()
        if not tlink:
            # Generate one on the fly if missing
            import uuid
            token = str(uuid.uuid4())
            tlink = TrackingLink.objects.create(user=user, token=token)
        
        live_link = f"{settings.SITE_URL}/tracking/follow/{tlink.token}/"

        # Sync this emergency location to the tracking system immediately
        if MONGO_AVAILABLE:
            try:
                from apps.tracking.views import tracking_collection
                tracking_collection.update_one(
                    {'user_id': user.id},
                    {'$set': {
                        'user_id': user.id,
                        'username': user.username,
                        'latitude': lat,
                        'longitude': lon,
                        'timestamp': datetime.datetime.now()
                    }},
                    upsert=True
                )
            except Exception:
                pass
    except Exception:
        live_link = "Look for live updates in dashboard"

    google_maps_link = f"https://www.google.com/maps?q={lat},{lon}"
    
    message_body = (
        f"🚨 EMERGENCY ALERT: {user.username} is in danger!\n\n"
        f"📍 Last Known Location: {google_maps_link}\n"
        f"🔴 LIVE TRACKING: {live_link}\n\n"
        f"SafeRoute AI - Women Safety System"
    )
    
    # ---------------------------------------------------------
    # DEVELOPER CONSOLE FALLBACK (MOCK MODE)
    # ---------------------------------------------------------
    print("\n" + "!"*60)
    print("📢 SOS ALERT SYSTEM (MOCK MODE - LIVE LINK ENABLED)")
    print(f"User: {user.username}")
    print(f"Static Location: {google_maps_link}")
    print(f"Live Tracking Link: {live_link}")
    print("="*60 + "\n")
    # ---------------------------------------------------------

    # Send SMS (Twilio)
    from .utils import send_twilio_sms
    send_twilio_sms(user.emergency_contact_phone, message_body)

    # Send Email
    if user.email and settings.EMAIL_HOST_USER and "your" not in settings.EMAIL_HOST_USER:
        try:
            send_mail(
                '🚨 SOS ALERT - SafeRoute AI',
                message_body,
                settings.EMAIL_HOST_USER,
                [user.email], 
                fail_silently=False,
            )
            print(f"✅ SUCCESS: Email Alert sent to {user.email}")
        except Exception as e:
            print(f"❌ ERROR: Email Failed: {e}")
    else:
        print("ℹ️ INFO: Real Email skipped (Credentials are placeholders).")

@api_view(['POST'])
def trigger_sos_api(request):
    if not request.user.is_authenticated:
        return Response({'error': 'Unauthorized'}, status=401)
    
    lat = request.data.get('latitude')
    lon = request.data.get('longitude')
    
    # Store in MongoDB if available
    if MONGO_AVAILABLE:
        try:
            sos_id = sos_collection.insert_one(sos_data).inserted_id
            sos_id_str = str(sos_id)
        except Exception as e:
            print(f"SOS MongoDB Error: {e}")
            sos_id_str = "local_only"
    else:
        sos_id_str = "local_only"
    
    # Send alerts
    send_emergency_alerts(request.user, lat, lon)
    
    return Response({'message': 'SOS Alerts Sent', 'sos_id': sos_id_str})

@api_view(['GET'])
def sos_history_view(request):
    if not request.user.is_authenticated:
        return Response({'error': 'Unauthorized'}, status=401)
        
    history = list(sos_collection.find({'user_id': request.user.id}).sort('timestamp', -1))
    for item in history:
        item['_id'] = str(item['_id'])
    return Response(history)
