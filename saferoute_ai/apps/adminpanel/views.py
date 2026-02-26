from django.shortcuts import render, redirect
from apps.accounts.models import User
from pymongo import MongoClient
import os

mongo_client = MongoClient(os.getenv('MONGODB_URI', 'mongodb://localhost:27017/'))
db = mongo_client['saferoute_ai']

def admin_dashboard_view(request):
    if not request.user.is_authenticated or not request.user.is_superuser:
        return render(request, '403.html') # Simplified
        
    users_count = User.objects.count()
    sos_history = list(db['sos_history'].find().sort('timestamp', -1).limit(10))
    incidents = list(db['incidents'].find({'approved': False}))
    
    for item in sos_history: item['_id'] = str(item['_id'])
    for item in incidents: item['_id'] = str(item['_id'])
    
    context = {
        'users_count': users_count,
        'sos_history': sos_history,
        'incidents': incidents,
    }
    return render(request, 'adminpanel/dashboard.html', context)

def approve_incident_api(request, incident_id):
    from bson.objectid import ObjectId
    db['incidents'].update_one({'_id': ObjectId(incident_id)}, {'$set': {'approved': True}})
    return redirect('adminpanel:dashboard')
