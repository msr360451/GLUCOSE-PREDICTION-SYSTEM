import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import GRU, Dense, Dropout, BatchNormalization
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
import matplotlib.pyplot as plt

class GRUGlucoseModel:
    def __init__(self, sequence_length=24, prediction_horizon=6, n_features=1):
        self.sequence_length = sequence_length
        self.prediction_horizon = prediction_horizon
        self.n_features = n_features
        self.model = None
        self.history = None
        
    def build_model(self):
        """Build GRU architecture"""
        print("\n🏗️  Building GRU Model...")
        
        self.model = Sequential([
            GRU(128, return_sequences=True, input_shape=(self.sequence_length, self.n_features)),
            BatchNormalization(),
            Dropout(0.2),
            GRU(64, return_sequences=True),
            BatchNormalization(),
            Dropout(0.2),
            GRU(32, return_sequences=False),
            Dropout(0.2),
            Dense(64, activation='relu'),
            Dense(32, activation='relu'),
            Dense(self.prediction_horizon)
        ])
        
        self.model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        
        print("✓ GRU Model built successfully!")
        return self.model
    
    def train(self, X_train, y_train, X_val, y_val, epochs=50, batch_size=32):
        """Train the model"""
        print("\n🚀 Training GRU Model...")
        
        callbacks = [
            EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True),
            ModelCheckpoint('../models/gru_best.h5', save_best_only=True, monitor='val_loss')
        ]
        
        self.history = self.model.fit(
            X_train, y_train,
            validation_data=(X_val, y_val),
            epochs=epochs,
            batch_size=batch_size,
            callbacks=callbacks,
            verbose=1
        )
        
        print("\n✅ Training complete!")
        return self.history
    
    def evaluate(self, X_test, y_test):
        """Evaluate model performance"""
        print("\n📊 Evaluating GRU Model...")
        loss, mae = self.model.evaluate(X_test, y_test, verbose=0)
        print(f"✓ Test Loss (MSE): {loss:.4f}")
        print(f"✓ Test MAE: {mae:.4f} mg/dL")
        return loss, mae
    
    def predict(self, X):
        """Make predictions"""
        return self.model.predict(X)
    
    def save_model(self, path='../models/gru_model.h5'):
        """Save trained model"""
        self.model.save(path)
        print(f"✓ Model saved to {path}")
    
    def load_model(self, path='../models/gru_model.h5'):
        """Load trained model"""
        self.model = tf.keras.models.load_model(path)
        print(f"✓ Model loaded from {path}")
    
    def plot_training_history(self):
        """Plot training history"""
        if self.history is None:
            return
        
        plt.figure(figsize=(12, 4))
        
        plt.subplot(1, 2, 1)
        plt.plot(self.history.history['loss'], label='Train Loss')
        plt.plot(self.history.history['val_loss'], label='Val Loss')
        plt.title('GRU Model Loss')
        plt.xlabel('Epoch')
        plt.ylabel('MSE')
        plt.legend()
        plt.grid(True)
        
        plt.subplot(1, 2, 2)
        plt.plot(self.history.history['mae'], label='Train MAE')
        plt.plot(self.history.history['val_mae'], label='Val MAE')
        plt.title('GRU Model MAE')
        plt.xlabel('Epoch')
        plt.ylabel('MAE (mg/dL)')
        plt.legend()
        plt.grid(True)
        
        plt.tight_layout()
        plt.savefig('../models/gru_training_history.png')
        print("✓ Training history saved")