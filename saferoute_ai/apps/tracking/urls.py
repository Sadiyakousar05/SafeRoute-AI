from django.urls import path
from . import views

app_name = 'tracking'

urlpatterns = [
    path('update-location/', views.update_location_api, name='update_location'),
    path('get-link/', views.get_tracking_link_api, name='get_link'),
    path('follow/<str:tracking_id>/', views.live_tracking_view, name='live_tracking'),
]
