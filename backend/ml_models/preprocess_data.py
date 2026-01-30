import pandas as pd
import numpy as np
from sklearn.preprocessing import StandardScaler
import pickle
from pathlib import Path

class GlucoseDataPreprocessor:
    def __init__(self):
        self.scaler = StandardScaler()
        
    def load_data(self, file_path):
        """Load glucose data from CSV"""
        print(f"\n📂 Loading data from {file_path}...")
        df = pd.read_csv(file_path)
        df['timestamp'] = pd.to_datetime(df['timestamp'])
        print(f"✓ Loaded {len(df)} records")
        return df
    
    def create_sequences(self, data, sequence_length=24, prediction_horizon=6):
        """Create sequences for training"""
        print(f"\n🔄 Creating sequences...")
        print(f"   - Sequence length: {sequence_length} readings (2 hours)")
        print(f"   - Prediction horizon: {prediction_horizon} readings (30 minutes)")
        
        X, y = [], []
        
        for patient_id in data['patient_id'].unique():
            patient_data = data[data['patient_id'] == patient_id].sort_values('timestamp')
            glucose_values = patient_data['glucose'].values
            
            for i in range(len(glucose_values) - sequence_length - prediction_horizon + 1):
                X.append(glucose_values[i:i+sequence_length])
                y.append(glucose_values[i+sequence_length:i+sequence_length+prediction_horizon])
        
        X = np.array(X)
        y = np.array(y)
        
        print(f"✓ Created {len(X)} sequences")
        print(f"   - X shape: {X.shape}")
        print(f"   - y shape: {y.shape}")
        
        return X, y
    
    def normalize_data(self, X_train, X_val, X_test):
        """Normalize data using StandardScaler"""
        print("\n📊 Normalizing data...")
        
        n_samples_train, n_timesteps, n_features = X_train.shape
        X_train_reshaped = X_train.reshape(-1, n_features)
        X_val_reshaped = X_val.reshape(-1, n_features)
        X_test_reshaped = X_test.reshape(-1, n_features)
        
        X_train_scaled = self.scaler.fit_transform(X_train_reshaped)
        X_val_scaled = self.scaler.transform(X_val_reshaped)
        X_test_scaled = self.scaler.transform(X_test_reshaped)
        
        X_train_scaled = X_train_scaled.reshape(X_train.shape)
        X_val_scaled = X_val_scaled.reshape(X_val.shape)
        X_test_scaled = X_test_scaled.reshape(X_test.shape)
        
        print("✓ Data normalized")
        
        return X_train_scaled, X_val_scaled, X_test_scaled
    
    def save_scaler(self, path='../models/scaler.pkl'):
        """Save the fitted scaler"""
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        with open(path, 'wb') as f:
            pickle.dump(self.scaler, f)
        print(f"✓ Scaler saved to {path}")
    
    def split_data(self, X, y, train_ratio=0.7, val_ratio=0.15):
        """Split data into train, validation, and test sets"""
        print("\n✂️  Splitting data...")
        
        n_samples = len(X)
        train_size = int(n_samples * train_ratio)
        val_size = int(n_samples * val_ratio)
        
        X_train = X[:train_size]
        y_train = y[:train_size]
        
        X_val = X[train_size:train_size+val_size]
        y_val = y[train_size:train_size+val_size]
        
        X_test = X[train_size+val_size:]
        y_test = y[train_size+val_size:]
        
        print(f"✓ Train: {len(X_train)} samples")
        print(f"✓ Validation: {len(X_val)} samples")
        print(f"✓ Test: {len(X_test)} samples")
        
        return (X_train, y_train), (X_val, y_val), (X_test, y_test)
    
    def prepare_data_pipeline(self, data_path):
        """Complete preprocessing pipeline"""
        print("\n" + "="*60)
        print("🔧 DATA PREPROCESSING PIPELINE")
        print("="*60)
        
        df = self.load_data(data_path)
        X, y = self.create_sequences(df)
        X = X.reshape(X.shape[0], X.shape[1], 1)
        
        (X_train, y_train), (X_val, y_val), (X_test, y_test) = self.split_data(X, y)
        X_train, X_val, X_test = self.normalize_data(X_train, X_val, X_test)
        
        self.save_scaler()
        
        print("\n✅ Data preprocessing complete!")
        
        return (X_train, y_train), (X_val, y_val), (X_test, y_test)

if __name__ == "__main__":
    preprocessor = GlucoseDataPreprocessor()
    data_path = '../data/synthetic_glucose_data.csv'
    
    (X_train, y_train), (X_val, y_val), (X_test, y_test) = preprocessor.prepare_data_pipeline(data_path)
    
    np.save('../data/X_train.npy', X_train)
    np.save('../data/y_train.npy', y_train)
    np.save('../data/X_val.npy', X_val)
    np.save('../data/y_val.npy', y_val)
    np.save('../data/X_test.npy', X_test)
    np.save('../data/y_test.npy', y_test)
    
    print("\n💾 Preprocessed data saved!")