from django.shortcuts import render
from rest_framework.decorators import api_view
from rest_framework.response import Response
from .routing_logic import get_safest_route_api

from django.contrib.auth.decorators import login_required

def home_view(request):
    return render(request, 'dashboard/home.html')

@login_required
def dashboard_view(request):
    return render(request, 'dashboard/dashboard.html')

@api_view(['POST'])
def calculate_safest_route_view(request):
    # Proxy to the routing logic
    return get_safest_route_api(request)
