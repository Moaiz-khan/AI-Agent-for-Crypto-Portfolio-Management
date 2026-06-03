import pandas as pd
from prophet import Prophet  # pip install prophet
import torch
import torch.nn as nn

# --- [KEEP EXISTING IMPORTS] ---
import numpy as np

# --- [EXTENDING EXISTING FactorRefiner] ---
class FactorRefiner(nn.Module):
    """
    RNN-based Strong Factor Aggregator (Task-2 Architecture).
    Captures temporal dependencies across the 101 Alpha vectors.
    """
    def __init__(self, input_dim=101, mid_dim=128, num_layers=4):
        super().__init__()
        self.encoder = nn.Linear(input_dim, mid_dim)
        
        # Branch A: LSTM for long-range sequence memory
        self.lstm = nn.LSTM(mid_dim, mid_dim, num_layers=num_layers, batch_first=True)
        # Branch B: GRU for efficient short-term gated memory
        self.gru = nn.GRU(mid_dim, mid_dim, num_layers=num_layers, batch_first=True)
        
        self.output_layer = nn.Sequential(
            nn.Linear(mid_dim * 2, 64),
            nn.ReLU(),
            nn.Linear(64, 1),
            nn.Tanh() # Normalizes output to [-1, 1] range
        )

    def forward(self, x):
        # x shape: (batch, seq_len, 101)
        x_enc = torch.relu(self.encoder(x))
        
        l_out, _ = self.lstm(x_enc)
        g_out, _ = self.gru(x_enc)
        
        # Concatenate final hidden states of both branches
        combined = torch.cat((l_out[:, -1, :], g_out[:, -1, :]), dim=1)
        return self.output_layer(combined)

# --- [RETAIN ALL EXISTING PROPHET HELPERS BELOW] ---


# Prophet (easy for time-series)
def predict_prices_prophet(data):
    df = pd.DataFrame({'ds': data['date'], 'y': data['price']})
    model = Prophet()
    model.fit(df)
    future = model.make_future_dataframe(periods=7)  # Predict 7 days
    forecast = model.predict(future)
    return forecast['yhat'].tail(7).values  # Predicted prices

# LSTM (using PyTorch)
class LSTMModel(nn.Module):
    def __init__(self):
        super().__init__()
        self.lstm = nn.LSTM(input_size=1, hidden_size=50, num_layers=1, batch_first=True)
        self.fc = nn.Linear(50, 1)
    
    def forward(self, x):
        out, _ = self.lstm(x)
        return self.fc(out[:, -1, :])

def predict_prices_lstm(data):
    # Preprocess: Assume data is a list of prices, normalize
    data = torch.tensor(data['price'].values).float().unsqueeze(1).unsqueeze(0)  # Shape for LSTM
    model = LSTMModel()
    # Train (simplified; in real, use optimizer and loop)
    # For demo, assume pre-trained or simple fit
    prediction = model(data)  # Forward pass
    return prediction.detach().numpy()  # Add real training in notebook

# XGBoost similar: Use xgboost.XGBRegressor()