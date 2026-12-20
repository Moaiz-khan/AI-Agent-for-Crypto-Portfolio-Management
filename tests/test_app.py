import math
from pathlib import Path
from unittest.mock import Mock

import numpy as np
import pandas as pd
import pytest
import requests
from streamlit.testing.v1 import AppTest

from utils.market_data import COINS, demo_market, fetch_market
from utils.blockchain_utils import log_decision, read_sepolia_logs
from ml.analytics import allocate, forecast_asset

ROOT = Path(__file__).resolve().parents[1]


def test_demo_does_not_use_network(monkeypatch):
    def denied(*args, **kwargs):
        pytest.fail("Demo mode must not contact an API")
    monkeypatch.setattr(requests, "get", denied)
    market = fetch_market("Demo")
    assert market["source"] == "simulated"
    assert set(market["histories"]) == set(COINS)
    for coin, history in market["histories"].items():
        assert len(history) == 120
        assert np.isfinite(history.price).all()
        assert market["prices"][coin] > 0
        pd.testing.assert_frame_equal(history, demo_market()["histories"][coin])


@pytest.mark.parametrize("failure", [requests.Timeout(), ValueError("Malformed response")])
def test_live_api_failure_is_labeled_and_consistent(monkeypatch, failure):
    monkeypatch.setattr(requests, "get", Mock(side_effect=failure))
    market = fetch_market("Live read-only")
    assert market["source"] == "simulated"
    assert "all assets" in market["reason"]
    for coin, frame in market["histories"].items():
        assert market["prices"][coin] == frame.price.iloc[-1]


def test_invalid_live_price_falls_back(monkeypatch):
    response = Mock()
    response.json.return_value = {coin: {"usd": float("nan")} for coin in COINS}
    monkeypatch.setattr(requests, "get", Mock(return_value=response))
    assert fetch_market("Live read-only")["source"] == "simulated"


def test_prophet_returns_complete_forecast():
    result = forecast_asset(demo_market()["histories"]["bitcoin"])
    forecast = result["predictions"]
    assert len(forecast) == 7
    assert set(forecast) == {"ds", "yhat", "yhat_lower", "yhat_upper"}
    assert np.isfinite(forecast[["yhat", "yhat_lower", "yhat_upper"]]).all().all()
    assert 0 <= result["accuracy_score"] <= 100
    assert result["mae"] >= 0
    assert 0 <= result["rsi"] <= 100


def test_invalid_forecast_history_is_rejected():
    frame = demo_market()["histories"]["bitcoin"].head(10)
    with pytest.raises(ValueError):
        forecast_asset(frame)


def test_allocation_remains_normalized_at_zero_volatility():
    prices = {coin: 100. for coin in COINS}
    results = {coin: {"final_pred": 100., "volatility": 0., "rsi": 50., "accuracy_score": 0., "mae": 0.} for coin in COINS}
    weights, signals, metrics = allocate(prices, results, .01)
    assert math.isclose(sum(weights.values()), 1.)
    assert all(math.isfinite(w) and w >= 0 for w in weights.values())
    assert set(signals.values()) == {"Hold"}


def test_public_blockchain_writes_are_disabled():
    with pytest.raises(PermissionError):
        log_decision({"signal": "Buy"})
    assert read_sepolia_logs("", "")["status"] == "unconfigured"


def test_wrong_chain_is_rejected(monkeypatch):
    import web3
    client = Mock()
    client.eth.chain_id = 1
    factory = Mock(return_value=client)
    factory.HTTPProvider = Mock()
    monkeypatch.setattr(web3, "Web3", factory)
    result = read_sepolia_logs("https://example.invalid/rpc", "0x" + "1"*40)
    assert result["status"] == "unavailable"
    client.eth.contract.assert_not_called()


def test_dashboard_main_features_without_credentials(monkeypatch):
    def denied(*args, **kwargs):
        raise AssertionError("Default dashboard must stay offline")
    monkeypatch.setattr(requests, "get", denied)
    monkeypatch.setenv("PRIVATE_KEY", "must-not-be-read-or-used")
    app = AppTest.from_file(str(ROOT / "dashboard" / "app.py"), default_timeout=120).run()
    assert not app.exception
    assert not app.error, [item.value for item in app.error]
    assert any("SIMULATED DATA" in item.value for item in app.warning)
    assert len(app.tabs) == 4
    assert app.metric
    for label in ["Preview Rebalance", "Analyze Current Portfolio", "Generate Forecast", "Scan Markets", "Read Sepolia logs"]:
        next(button for button in app.button if label in button.label).click().run()
        assert not app.exception, [item.message for item in app.exception]
        assert not app.error
    assert app.session_state["decision_log"][-1]["executed"] is False
    assert app.session_state["decision_log"][-1]["data_source"] == "simulated"
    app.chat_input[0].set_value("Analyze BTC").run()
    assert not app.exception
    assert "7-day model forecast" in app.session_state["messages"][-1]["content"]
    app.chat_input[0].set_value("Rebalance").run()
    assert not app.exception
    assert "No trades were executed" in app.session_state["messages"][-1]["content"]


def test_runtime_has_no_wallet_signing_or_dotenv_loading():
    files = [ROOT/"dashboard/app.py", ROOT/"utils/blockchain_utils.py", ROOT/"utils/market_data.py", ROOT/"agents/agent.py"]
    for path in files:
        code = path.read_text(encoding="utf-8")
        for forbidden in ("send_raw_transaction", "sign_transaction", "build_transaction", "load_dotenv", 'getenv("PRIVATE_KEY")', "weights_only=False"):
            assert forbidden not in code, (path.name, forbidden)
