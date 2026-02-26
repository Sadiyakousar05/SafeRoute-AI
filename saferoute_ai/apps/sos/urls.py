from django.urls import path
from . import views

app_name = 'sos'

urlpatterns = [
    path('trigger/', views.trigger_sos_api, name='trigger_sos'),
    path('history/', views.sos_history_view, name='sos_history'),
]
