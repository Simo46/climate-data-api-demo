"""
Script per addestrare il modello di predizione temperatura.

Genera un dataset sintetico con correlazioni realistiche tra:
- Temperatura attuale, umidità, pressione, vento → Temperatura futura (24h)
"""
import numpy as np
import pandas as pd
from sklearn.linear_model import LinearRegression
from sklearn.model_selection import train_test_split
from sklearn.metrics import mean_absolute_error, r2_score
import joblib
from pathlib import Path

def generate_synthetic_data(n_samples=500):
    """
    Genera dataset sintetico per training.

    Correlazioni simulate:
    - Temperatura futura ≈ temperatura attuale + rumore
    - Umidità alta → temperatura leggermente più bassa
    - Pressione alta → temperatura leggermente più alta
    - Vento influenza marginalmente
    """
    # Fissa il generatore di numeri casuali a uno stato iniziale.
    # Perché serve

    # # SENZA seed
    # np.random.uniform(0, 10, 3)  # → [7.2, 3.1, 9.5]
    # np.random.uniform(0, 10, 3)  # → [1.8, 5.9, 2.3]  ← Diverso!

    # # CON seed
    # np.random.seed(42)
    # np.random.uniform(0, 10, 3)  # → [3.745, 9.507, 7.319]

    # np.random.seed(42)  # Reset allo stesso seed
    # np.random.uniform(0, 10, 3)  # → [3.745, 9.507, 7.319]  ← Identico!
    np.random.seed(42)

    # Features base
    temperature = np.random.uniform(15, 40, n_samples)  # 15-40°C
    humidity = np.random.uniform(30, 95, n_samples)     # 30-95%
    pressure = np.random.uniform(990, 1030, n_samples)  # 990-1030 hPa
    wind_speed = np.random.uniform(0, 50, n_samples)    # 0-50 km/h

    # Target: temperatura futura (24h) con correlazioni
    # Questa formula non è "vera" - è solo per addestrare il modello su dati finti ma plausibili.
    temperature_future = (
        temperature * 1.05                          # Trend base (+5%)
        - (humidity - 60) * 0.05                   # Umidità alta → temp più bassa
        + (pressure - 1013) * 0.02                 # Pressione alta → temp più alta
        - wind_speed * 0.01                         # Vento → raffreddamento
        + np.random.normal(0, 2, n_samples)        # Rumore realistico
    )

    # Crea DataFrame
    df = pd.DataFrame({
        'temperature': temperature,
        'humidity': humidity,
        'pressure': pressure,
        'wind_speed': wind_speed,
        'temperature_future': temperature_future
    })

    return df

def train_and_save_model(output_path: str = "app/models/temperature_model.joblib"):
    """Addestra e salva il modello LinearRegression"""

    print("🔧 Generazione dataset sintetico...")
    df = generate_synthetic_data(n_samples=500)

    # Split features/target
    X = df[['temperature', 'humidity', 'pressure', 'wind_speed']]
    y = df['temperature_future']

    # Train/test split
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )

    print(f"📊 Training set: {len(X_train)} samples")
    print(f"📊 Test set: {len(X_test)} samples")

    # Training
    print("\n🤖 Addestramento LinearRegression...")
    model = LinearRegression()
    model.fit(X_train, y_train)

    # Evaluation
    y_pred = model.predict(X_test)
    mae = mean_absolute_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)

    print(f"\n✅ Modello addestrato!")
    print(f"   MAE (Mean Absolute Error): {mae:.2f}°C")
    print(f"   R² Score: {r2:.3f}")
    print(f"   Coefficienti: {model.coef_}")
    print(f"   Intercept: {model.intercept_:.2f}")

    # Salva modello
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(model, output_path)
    print(f"\n💾 Modello salvato in: {output_path}")

    return model, mae, r2

if __name__ == "__main__":
    train_and_save_model()
