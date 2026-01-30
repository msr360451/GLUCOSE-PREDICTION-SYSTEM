import numpy as np
import pandas as pd
from datetime import datetime, timedelta

def generate_synthetic_glucose_data(num_patients=10, days_per_patient=30):
    """Generate realistic synthetic glucose data for training"""
    
    print("\n" + "="*60)
    print("🔬 GENERATING SYNTHETIC GLUCOSE DATA")
    print("="*60 + "\n")
    
    all_data = []
    
    for patient_id in range(1, num_patients + 1):
        print(f"Generating data for Patient {patient_id}...")
        
        baseline_glucose = np.random.uniform(100, 140)
        glucose_volatility = np.random.uniform(10, 30)
        
        start_time = datetime.now() - timedelta(days=days_per_patient)
        timestamps = [start_time + timedelta(minutes=5*i) for i in range(days_per_patient * 288)]
        
        glucose_values = []
        
        for i, ts in enumerate(timestamps):
            hour = ts.hour
            
            if 6 <= hour < 9:
                circadian_effect = 20
            elif 12 <= hour < 14:
                circadian_effect = 30
            elif 18 <= hour < 20:
                circadian_effect = 35
            elif 0 <= hour < 6:
                circadian_effect = -15
            else:
                circadian_effect = 0
            
            if i == 0:
                glucose = baseline_glucose
            else:
                prev_glucose = glucose_values[-1]
                mean_reversion = 0.1 * (baseline_glucose - prev_glucose)
                random_change = np.random.normal(0, glucose_volatility / 10)
                glucose = prev_glucose + mean_reversion + random_change + (circadian_effect * 0.1)
            
            if ts.minute == 0 and ts.hour in [7, 13, 19]:
                glucose += np.random.uniform(30, 60)
            
            glucose = np.clip(glucose, 40, 400)
            glucose_values.append(glucose)
        
        patient_data = pd.DataFrame({
            'patient_id': patient_id,
            'timestamp': timestamps,
            'glucose': glucose_values
        })
        
        all_data.append(patient_data)
    
    df = pd.concat(all_data, ignore_index=True)
    
    output_path = '../data/synthetic_glucose_data.csv'
    df.to_csv(output_path, index=False)
    
    print(f"\n✅ Generated {len(df)} glucose readings")
    print(f"✅ Saved to: {output_path}")
    print(f"\n📊 Statistics:")
    print(f"   - Mean: {df['glucose'].mean():.1f} mg/dL")
    print(f"   - Std: {df['glucose'].std():.1f} mg/dL")
    print(f"   - Min: {df['glucose'].min():.1f} mg/dL")
    print(f"   - Max: {df['glucose'].max():.1f} mg/dL")
    
    return df

if __name__ == "__main__":
    generate_synthetic_glucose_data()