from django.urls import path
from . import views

app_name = 'ai_engine'

urlpatterns = [
    path('predict-risk/', views.predict_risk_api, name='predict_risk'),
    path('train-model/', views.train_model_api, name='train_model'),
    path('forecast/', views.crime_forecast_api, name='crime_forecast'),
]
