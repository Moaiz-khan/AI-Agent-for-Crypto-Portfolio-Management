"""Prophet forecasts and the dashboard's original risk-adjusted allocation logic."""
import numpy as np
import pandas as pd


def forecast_asset(history):
    from prophet import Prophet
    frame = history.rename(columns={"timestamp": "ds", "price": "y"})[["ds", "y"]].copy()
    frame["ds"] = pd.to_datetime(frame.ds).dt.tz_localize(None)
    frame["y"] = pd.to_numeric(frame.y)
    if len(frame) < 45 or not np.isfinite(frame.y).all() or (frame.y <= 0).any():
        raise ValueError("Forecast needs at least 45 valid daily prices")
    frame = frame.sort_values("ds").drop_duplicates("ds")
    delta = frame.y.diff()
    gain = delta.clip(lower=0).rolling(14).mean().iloc[-1]
    loss = (-delta.clip(upper=0)).rolling(14).mean().iloc[-1]
    rsi = 50. if gain == 0 and loss == 0 else 100. if loss == 0 else float(100 - 100/(1 + gain/loss))
    volatility = float(frame.y.pct_change().dropna().std())
    train, holdout = frame.iloc[:-30], frame.iloc[-30:]
    backtest = Prophet(daily_seasonality=False, weekly_seasonality=True, yearly_seasonality=False,
                       changepoint_prior_scale=.05, uncertainty_samples=0)
    backtest.fit(train, seed=2026)
    predicted = backtest.predict(holdout[["ds"]])
    comparison = holdout.merge(predicted[["ds", "yhat"]], on="ds")
    actual_change, forecast_change = comparison.y.diff().iloc[1:], comparison.yhat.diff().iloc[1:]
    accuracy = float(((actual_change * forecast_change) > 0).mean() * 100)
    mae = float((comparison.y-comparison.yhat).abs().mean())
    model = Prophet(daily_seasonality=False, weekly_seasonality=True, yearly_seasonality=False,
                    changepoint_prior_scale=.05, uncertainty_samples=100)
    model.fit(frame, seed=2026)
    future = model.make_future_dataframe(periods=7)
    prediction = model.predict(future).tail(7)[["ds", "yhat", "yhat_lower", "yhat_upper"]].copy()
    prediction[["yhat", "yhat_lower", "yhat_upper"]] = prediction[["yhat", "yhat_lower", "yhat_upper"]].clip(lower=0)
    final = prediction.iloc[-1]
    interval = (final.yhat_upper-final.yhat_lower)/max(float(final.yhat), 1e-9)
    score = float(np.clip(100-interval*100, 0, 100))
    return {"predictions": prediction, "final_pred": float(final.yhat),
            "volatility": max(volatility, 1e-8), "confidence_score": score,
            "confidence_level": "High" if score > 75 else "Medium", "mae": mae,
            "accuracy_score": accuracy, "rsi": rsi}


def allocate(prices, forecasts, threshold):
    returns = {coin: (forecasts[coin]["final_pred"]-price)/price for coin, price in prices.items()}
    minimum = min(returns.values())
    scores = {}
    signals = {}
    metrics = []
    for coin, value in returns.items():
        data = forecasts[coin]
        factor = .5 if data["rsi"] > 70 else 1.2 if data["rsi"] < 30 else 1.
        scores[coin] = ((value-minimum+.001)**2) * (data["accuracy_score"]/100) / max(data["volatility"], 1e-8) * factor
        signals[coin] = "Buy" if value > threshold and data["accuracy_score"] >= 50 and data["rsi"] < 70 else "Sell" if value < -threshold else "Hold"
        metrics.append({"Asset": coin, "Price": prices[coin], "Trend Acc": data["accuracy_score"], "RSI": data["rsi"], "MAE": data["mae"]})
    total = sum(scores.values())
    weights = {coin: value/total if total > 0 else 1/len(prices) for coin, value in scores.items()}
    return weights, signals, metrics
