
import numpy as np
import tensorflow as tf
from tensorflow.keras.models import Model
from tensorflow.keras.layers import (Input, Dense, Dropout, LayerNormalization, 
                                     MultiHeadAttention, GlobalAveragePooling1D)
from tensorflow.keras.callbacks import EarlyStopping, ModelCheckpoint
import matplotlib.pyplot as plt

class TransformerGlucoseModel:
    

    def __init__(self, sequence_length=24, prediction_horizon=6, n_features=1):
        self.sequence_length = sequence_length
        self.prediction_horizon = prediction_horizon
        self.n_features = n_features
        self.model = None
        self.history = None
        
    def transformer_encoder(self, inputs, head_size, num_heads, ff_dim, dropout=0.1):
        """Transformer encoder block"""
        # Multi-head attention
        attention_output = MultiHeadAttention(
            key_dim=head_size, num_heads=num_heads, dropout=dropout
        )(inputs, inputs)
        attention_output = Dropout(dropout)(attention_output)
        attention_output = LayerNormalization(epsilon=1e-6)(inputs + attention_output)
        
        # Feed-forward network
        ff_output = Dense(ff_dim, activation="relu")(attention_output)
        ff_output = Dropout(dropout)(ff_output)
        ff_output = Dense(inputs.shape[-1])(ff_output)
        ff_output = Dropout(dropout)(ff_output)
        
        return LayerNormalization(epsilon=1e-6)(attention_output + ff_output)
    
    def build_model(self):
        """Build Transformer architecture"""
        print("\n🏗️  Building Transformer Model...")
        
        inputs = Input(shape=(self.sequence_length, self.n_features))
        
        # Embedding
        x = Dense(64)(inputs)
        
        # Transformer blocks
        x = self.transformer_encoder(x, head_size=64, num_heads=4, ff_dim=128, dropout=0.1)
        x = self.transformer_encoder(x, head_size=64, num_heads=4, ff_dim=128, dropout=0.1)
        
        # Global pooling and output
        x = GlobalAveragePooling1D()(x)
        x = Dropout(0.2)(x)
        x = Dense(128, activation="relu")(x)
        x = Dropout(0.2)(x)
        x = Dense(64, activation="relu")(x)
        outputs = Dense(self.prediction_horizon)(x)
        
        self.model = Model(inputs=inputs, outputs=outputs)
        self.model.compile(optimizer='adam', loss='mse', metrics=['mae'])
        
        print("✓ Transformer Model built successfully!")
        return self.model
    
    def train(self, X_train, y_train, X_val, y_val, epochs=50, batch_size=32):
        """Train the model"""
        print("\n🚀 Training Transformer Model...")
        
        callbacks = [
            EarlyStopping(monitor='val_loss', patience=10, restore_best_weights=True),
            ModelCheckpoint('../models/transformer_best.h5', save_best_only=True, monitor='val_loss')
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
        print("\n📊 Evaluating Transformer Model...")
        loss, mae = self.model.evaluate(X_test, y_test, verbose=0)
        print(f"✓ Test Loss (MSE): {loss:.4f}")
        print(f"✓ Test MAE: {mae:.4f} mg/dL")
        return loss, mae
    
    def predict(self, X):
        """Make predictions"""
        return self.model.predict(X)
    
    def save_model(self, path='../models/transformer_model.h5'):
        """Save trained model"""
        self.model.save(path)
        print(f"✓ Model saved to {path}")
    
    def load_model(self, path='../models/transformer_model.h5'):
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
        plt.title('Transformer Model Loss')
        plt.xlabel('Epoch')
        plt.ylabel('MSE')
        plt.legend()
        plt.grid(True)
        
        plt.subplot(1, 2, 2)
        plt.plot(self.history.history['mae'], label='Train MAE')
        plt.plot(self.history.history['val_mae'], label='Val MAE')
        plt.title('Transformer Model MAE')
        plt.xlabel('Epoch')
        plt.ylabel('MAE (mg/dL)')
        plt.legend()
        plt.grid(True)
        
        plt.tight_layout()
        plt.savefig('../models/transformer_training_history.png')
        print("✓ Training history saved")