import numpy as np
import os
from lstm_model import LSTMGlucoseModel
from cnn_model import CNNGlucoseModel
from gru_model import GRUGlucoseModel
from transformer_model import TransformerGlucoseModel


class EnsembleGlucoseModel:
    def __init__(self, model_dir):
        """
        model_dir → absolute path to backend/models
        """
        self.model_dir = model_dir

        self.lstm_model = LSTMGlucoseModel()
        self.cnn_model = CNNGlucoseModel()
        self.gru_model = GRUGlucoseModel()
        self.transformer_model = TransformerGlucoseModel()

        self.weights = {
            'lstm': 0.30,
            'cnn': 0.25,
            'gru': 0.25,
            'transformer': 0.20
        }

    def load_all_models(self):
        """Load all trained models using absolute paths"""
        try:
            lstm_path = os.path.join(self.model_dir, "lstm_model.h5")
            cnn_path = os.path.join(self.model_dir, "cnn_model.h5")
            gru_path = os.path.join(self.model_dir, "gru_model.h5")
            transformer_path = os.path.join(self.model_dir, "transformer_model.h5")

            if os.path.exists(lstm_path):
                self.lstm_model.load_model(lstm_path)
                print("✓ LSTM model loaded")
            else:
                print("⚠️  LSTM model not found")
                return False

            if os.path.exists(cnn_path):
                self.cnn_model.load_model(cnn_path)
                print("✓ CNN model loaded")
            else:
                print("⚠️  CNN model not found")
                return False

            if os.path.exists(gru_path):
                self.gru_model.load_model(gru_path)
                print("✓ GRU model loaded")
            else:
                print("⚠️  GRU model not found")
                return False

            if os.path.exists(transformer_path):
                self.transformer_model.load_model(transformer_path)
                print("✓ Transformer model loaded")
            else:
                print("⚠️  Transformer model not found")
                return False

            return True

        except Exception as e:
            print(f"❌ Error loading models: {e}")
            return False

    def predict(self, X):
        """Make ensemble predictions"""
        predictions = {}

        lstm_pred = self.lstm_model.predict(X)
        cnn_pred = self.cnn_model.predict(X)
        gru_pred = self.gru_model.predict(X)
        transformer_pred = self.transformer_model.predict(X)

        predictions['lstm'] = lstm_pred
        predictions['cnn'] = cnn_pred
        predictions['gru'] = gru_pred
        predictions['transformer'] = transformer_pred

        predictions['ensemble'] = (
            self.weights['lstm'] * lstm_pred +
            self.weights['cnn'] * cnn_pred +
            self.weights['gru'] * gru_pred +
            self.weights['transformer'] * transformer_pred
        )

        return predictions
