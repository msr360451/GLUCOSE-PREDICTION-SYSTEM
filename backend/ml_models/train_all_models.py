import numpy as np
from pathlib import Path

from generate_synthetic_data import generate_synthetic_glucose_data
from preprocess_data import GlucoseDataPreprocessor
from lstm_model import LSTMGlucoseModel
from cnn_model import CNNGlucoseModel
from gru_model import GRUGlucoseModel
from transformer_model import TransformerGlucoseModel
from ensemble_model import EnsembleGlucoseModel


def train_all_models():
    """Complete training pipeline for all models"""

    print("\n" + "=" * 80)
    print("🎯 GLUCOPREDICT ML TRAINING PIPELINE")
    print("=" * 80 + "\n")

    # Create directories
    Path("../data").mkdir(exist_ok=True)
    Path("../models").mkdir(exist_ok=True)

    # Step 1: Generate synthetic data
    print("STEP 1: Generating synthetic data...")
    data_path = "../data/synthetic_glucose_data.csv"

    if (not Path(data_path).exists()) or Path(data_path).stat().st_size == 0:
        print("⚠️ Synthetic data missing or empty — regenerating...")
        generate_synthetic_glucose_data(
            num_patients=10,
            days_per_patient=30
        )
    else:
        print("✓ Synthetic data already exists")

    # Step 2: Preprocess data
    print("\nSTEP 2: Preprocessing data...")
    preprocessor = GlucoseDataPreprocessor()
    (X_train, y_train), (X_val, y_val), (X_test, y_test) = (
        preprocessor.prepare_data_pipeline(data_path)
    )

    # Step 3: Train LSTM Model
    print("\n" + "=" * 60)
    print("STEP 3: Training LSTM Model")
    print("=" * 60)

    lstm_model = LSTMGlucoseModel()
    lstm_model.build_model()
    lstm_model.train(
        X_train, y_train,
        X_val, y_val,
        epochs=30,
        batch_size=32
    )
    lstm_model.evaluate(X_test, y_test)
    lstm_model.save_model()
    lstm_model.plot_training_history()

    # Step 4: Train CNN Model
    print("\n" + "=" * 60)
    print("STEP 4: Training CNN Model")
    print("=" * 60)

    cnn_model = CNNGlucoseModel()
    cnn_model.build_model()
    cnn_model.train(
        X_train, y_train,
        X_val, y_val,
        epochs=30,
        batch_size=32
    )
    cnn_model.evaluate(X_test, y_test)
    cnn_model.save_model()
    cnn_model.plot_training_history()

    # Step 5: Train GRU Model
    print("\n" + "=" * 60)
    print("STEP 5: Training GRU Model")
    print("=" * 60)

    gru_model = GRUGlucoseModel()
    gru_model.build_model()
    gru_model.train(
        X_train, y_train,
        X_val, y_val,
        epochs=30,
        batch_size=32
    )
    gru_model.evaluate(X_test, y_test)
    gru_model.save_model()
    gru_model.plot_training_history()

    # Step 6: Train Transformer Model
    print("\n" + "=" * 60)
    print("STEP 6: Training Transformer Model")
    print("=" * 60)

    transformer_model = TransformerGlucoseModel()
    transformer_model.build_model()
    transformer_model.train(
        X_train, y_train,
        X_val, y_val,
        epochs=30,
        batch_size=32
    )
    transformer_model.evaluate(X_test, y_test)
    transformer_model.save_model()
    transformer_model.plot_training_history()

    # Step 7: Evaluate Ensemble
    print("\n" + "=" * 60)
    print("STEP 7: Evaluating Ensemble")
    print("=" * 60)

    ensemble = EnsembleGlucoseModel()
    ensemble.load_all_models()
    ensemble.evaluate_ensemble(X_test, y_test)

    print("\n" + "=" * 80)
    print("✅ ALL MODELS TRAINED SUCCESSFULLY!")
    print("=" * 80)
    print("\n📁 Files created:")
    print("   - ../models/lstm_model.h5")
    print("   - ../models/cnn_model.h5")
    print("   - ../models/gru_model.h5")
    print("   - ../models/transformer_model.h5")
    print("   - ../models/scaler.pkl")
    print("\n🚀 You can now start the Flask backend!")
    print("   Run: python app.py")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    train_all_models()
