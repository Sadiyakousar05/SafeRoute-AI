from django.shortcuts import render
from django.contrib.auth.decorators import user_passes_test

@user_passes_test(lambda u: u.is_superuser)
def analytics_dashboard_view(request):
    # Mock data for Chart.js
    context = {
        'accuracy': 0.54,
        'labels': ['Safe', 'Theft', 'Assault', 'Harassment'],
        'data': [500, 200, 100, 200], # Trend data
    }
    return render(request, 'analytics/dashboard.html', context)
