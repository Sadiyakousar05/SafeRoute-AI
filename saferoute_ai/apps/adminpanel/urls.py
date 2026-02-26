from django.urls import path
from . import views

app_name = 'adminpanel'

urlpatterns = [
    path('dashboard/', views.admin_dashboard_view, name='dashboard'),
    path('approve-incident/<str:incident_id>/', views.approve_incident_api, name='approve_incident'),
]
