import pandas as pd
import numpy as np
import os

def generate_synthetic_data(num_samples=1000):
    np.random.seed(42)
    
    data = {
        'latitude': np.random.uniform(12.8, 13.2, num_samples),
        'longitude': np.random.uniform(77.4, 77.8, num_samples),
        'hour': np.random.randint(0, 24, num_samples),
        'day_of_week': np.random.randint(0, 7, num_samples),
        'crime_type': np.random.choice(['Theft', 'Assault', 'Harassment', 'Safe'], num_samples, p=[0.2, 0.1, 0.2, 0.5]),
    }
    
    df = pd.DataFrame(data)
    
    # Logic for risk: Night hours (20-04) and specific areas are higher risk
    def calculate_risk(row):
        risk_score = 0
        if row['hour'] >= 20 or row['hour'] <= 4:
            risk_score += 2
        if row['crime_type'] != 'Safe':
            risk_score += 3
        
        if risk_score >= 4:
            return 2 # High
        elif risk_score >= 2:
            return 1 # Medium
        else:
            return 0 # Low

    df['risk_level'] = df.apply(calculate_risk, axis=1)
    
    os.makedirs('crime_dataset', exist_ok=True)
    df.to_csv('crime_dataset/crime_data.csv', index=False)
    print("Synthetic crime dataset generated.")

if __name__ == "__main__":
    generate_synthetic_data()
