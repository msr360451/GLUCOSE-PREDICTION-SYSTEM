import numpy as np
import os
import pickle

# Absolute base directory (backend/)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Important paths
MODEL_DIR = os.path.join(BASE_DIR, "models")
ML_MODELS_DIR = os.path.join(BASE_DIR, "ml_models")

import sys
sys.path.append(ML_MODELS_DIR)

try:
    from ensemble_model import EnsembleGlucoseModel
except ImportError as e:
    print(f"⚠️ Failed to import EnsembleGlucoseModel: {e}")
    EnsembleGlucoseModel = None


class MLPredictionService:
    def __init__(self):
        self.ensemble = None
        self.scaler = None
        self.models_loaded = False

    def load_models(self):
        """Load all trained models and scaler"""
        print("\n" + "=" * 60)
        print("🤖 LOADING ML MODELS")
        print("=" * 60)

        try:
            if EnsembleGlucoseModel is None:
                print("⚠️ Ensemble model not available.")
                return False

            # Load ensemble (which loads LSTM, CNN, GRU, Transformer)
            self.ensemble = EnsembleGlucoseModel(model_dir=MODEL_DIR)
            success = self.ensemble.load_all_models()

            if not success:
                print("⚠️ Models not found. Please train models first!")
                return False

            # Load scaler
            scaler_path = os.path.join(MODEL_DIR, "scaler.pkl")
            if os.path.exists(scaler_path):
                with open(scaler_path, "rb") as f:
                    self.scaler = pickle.load(f)
                print("✓ Scaler loaded")
            else:
                print("⚠️ Scaler not found. Using default scaling.")
                from sklearn.preprocessing import StandardScaler
                self.scaler = StandardScaler()

            self.models_loaded = True
            print("\n✅ All ML models loaded successfully!")
            print("=" * 60)
            return True

        except Exception as e:
            print(f"❌ Error loading models: {e}")
            self.models_loaded = False
            return False

    def prepare_input(self, glucose_readings):
        if len(glucose_readings) < 24:
            raise ValueError(f"Need at least 24 readings, got {len(glucose_readings)}")

        X = np.array(glucose_readings[-24:]).reshape(1, 24, 1)

        if self.scaler:
            X2 = X.reshape(-1, 1)
            Xn = self.scaler.transform(X2)
            X = Xn.reshape(1, 24, 1)

        return X

    def denormalize_predictions(self, predictions):
        if self.scaler:
            p2 = predictions.reshape(-1, 1)
            return self.scaler.inverse_transform(p2).flatten()
        return predictions.flatten()

    def predict_glucose(self, glucose_readings, model_type="ensemble"):
        if not self.models_loaded:
            raise Exception("Models not loaded")

        X = self.prepare_input(glucose_readings)
        preds = self.ensemble.predict(X)

        if model_type in preds:
            pred = preds[model_type][0]
        else:
            pred = preds["ensemble"][0]

        result = self.denormalize_predictions(pred)
        return np.clip(result, 40, 400).tolist()

    def simple_prediction(self, glucose_readings):
        values = glucose_readings[-24:]
        trend = np.mean(values[-5:]) - np.mean(values)

        preds = []
        last = values[-1]
        for i in range(1, 7):
            v = last + trend * i * 0.5 + np.random.uniform(-2, 2)
            preds.append(round(np.clip(v, 40, 400), 1))
        return preds


ml_service = MLPredictionService()
