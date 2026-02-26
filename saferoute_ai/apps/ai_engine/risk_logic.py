import datetime

def get_predictive_risk_weight(current_hour):
    """
    Dynamically increase risk weight at night (danger hours).
    """
    # Danger hours are typically 8 PM to 4 AM
    if current_hour >= 20 or current_hour <= 4:
        return 2.5 # High risk weight during night
    elif current_hour >= 17 or current_hour < 20:
        return 1.5 # Evening transition
    else:
        return 1.0 # Daytime risk weight

def forecast_high_risk_hours(latitude, longitude, model):
    """
    Predict risk for the next 24 hours to show a forecast graph.
    """
    forecast = []
    current_day = datetime.datetime.now().weekday()
    
    for h in range(24):
        features = [[float(latitude), float(longitude), h, current_day]]
        risk_score = model.predict(features)[0]
        forecast.append({'hour': h, 'risk_score': int(risk_score)})
    
    return forecast
