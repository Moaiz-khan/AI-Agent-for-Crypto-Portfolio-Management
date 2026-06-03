import numpy as np

def calculate_sharpe_ratio(returns, risk_free_rate=0.01):
    if len(returns) < 2: return 0.0
    mean_return = np.mean(returns)
    std_return = np.std(returns)
    if std_return == 0: return 0.0
    return (mean_return - risk_free_rate) / std_return

def optimize_portfolio_v2(predictions, historical_volatility):
    # Reward based on Risk-Adjusted Returns (Sharpe Ratio Logic)
    scores = {}
    for asset, pred_return in predictions.items():
        vol = historical_volatility.get(asset, 0.01)
        scores[asset] = pred_return / vol # Basic Risk-Adjusted score
    
    total = sum(scores.values())
    if total <= 0: return {a: 1.0/len(predictions) for a in predictions}
    return {a: s/total for a, s in scores.items()}