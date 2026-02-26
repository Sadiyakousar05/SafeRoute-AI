# SafeRoute AI - Women's Safety Navigation System

SafeRoute AI is an AI-powered navigation system that prioritizes user safety over speed. It uses machine learning to predict crime risk based on historical data, time of day, and live incident reports.

## 🚀 Features
- **Safest Route Calculation**: Weighted Dijkstra-based algorithm.
- **AI Crime Risk Prediction**: RandomForestClassifier trained on crime datasets.
- **Real-Time GPS Tracking**: Continuous location updates stored in MongoDB.
- **Emergency SOS System**: Instant SMS & Email alerts with location links.
- **Follow Me Feature**: Secure live tracking links for trusted contacts.
- **Incident Reporting**: Crowd-sourced crime reporting with admin moderation.
- **AI Analytics Dashboard**: Visualization of crime trends and model performance.
- **Predictive Forecasting**: Forecasting high-risk hours for proactive safety.

## 🛠 Tech Stack
- **Backend**: Django, Django REST Framework
- **Databases**: SQLite (Auth), MongoDB (Tracking/Crimes)
- **Frontend**: Bootstrap 5, Leaflet.js, OpenStreetMap, Chart.js
- **AI**: Scikit-Learn, Pandas, NumPy
- **APIs**: Twilio (SMS), SMTP (Email)

## 📦 Setup Guide

1. **Clone the repository**
2. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```
3. **Configure Environment Variables**
   Create a `.env` file in the root directory:
   ```env
   SECRET_KEY=your_secret_key
   DEBUG=True
   MONGODB_URI=mongodb://localhost:27017/saferoute_ai
   TWILIO_ACCOUNT_SID=...
   TWILIO_AUTH_TOKEN=...
   ```
4. **Run Migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```
5. **Generate Synthetic Data & Train Model**
   ```bash
   python crime_dataset/generate_data.py
   python apps/ai_engine/train_model.py
   ```
6. **Start the Server**
   ```bash
   python manage.py runserver
   ```
