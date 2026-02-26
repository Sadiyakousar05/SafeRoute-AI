from django.urls import path
from . import views

app_name = 'reports'

urlpatterns = [
    path('report-incident/', views.report_incident_view, name='report_incident'),
    path('incident-list/', views.incident_list_api, name='incident_list'),
    path('police-stations/', views.police_station_list_api, name='police_stations'),
    path('twilio-webhook/', views.twilio_sms_webhook, name='twilio_webhook'),
]
