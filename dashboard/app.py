import sys
import os
import json
from pathlib import Path
from datetime import datetime, timezone

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from utils.market_data import COINS, fetch_market
from ml.analytics import forecast_asset, allocate
from utils.blockchain_utils import read_sepolia_logs
from utils.news import fetch_news

st.set_page_config(page_title="NeuroChain DNA Agent", layout="wide", page_icon="🪙")


def setting(name):
    # Only owner-provided read-only settings are accessed. Never load .env.
    value = os.environ.get(name)
    if value:
        return value
    try:
        return str(st.secrets.get(name, ""))
    except (FileNotFoundError, st.errors.StreamlitSecretNotFoundError):
        return ""


@st.cache_data(ttl=300, max_entries=4, show_spinner=False)
def market_bundle(mode):
    return fetch_market(mode, setting("COINGECKO_API_KEY"))


@st.cache_data(ttl=600, max_entries=40, show_spinner=False)
def cached_forecast(history):
    return forecast_asset(history)


@st.cache_data(ttl=300, max_entries=1, show_spinner=False)
def cached_news():
    return fetch_news()


@st.cache_data(ttl=300, max_entries=1, show_spinner=False)
def chain_logs():
    return read_sepolia_logs(setting("ALCHEMY_SEPOLIA_RPC"), setting("CONTRACT_ADDRESS"))


st.markdown("""
<style>
    .stApp { background-color: #0e1117; color: white; }
    .main-title {
        text-align: center; font-size: 3.5rem; font-weight: 800;
        background: -webkit-linear-gradient(45deg, #00b3a6, #7b00ff);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
        margin-bottom: 10px;
    }
    .sub-title { text-align: center; color: #8b949e; font-size: 1.2rem; margin-bottom: 40px; }
    div[data-testid="stMetricValue"] {
        background: rgba(255, 255, 255, 0.05); backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 12px;
        padding: 15px; box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1); color: white !important;
    }
    div[data-testid="stMetricValue"]:hover { border-color: #00b3a6; transition: 0.3s; }
    .stMetric label { color: #8b949e !important; }
    .stButton > button {
        background-color: #238636; color: white; border: none; border-radius: 6px; font-weight: bold;
    }
    .stButton > button:hover { background-color: #2ea043; transform: scale(1.02); }
</style>
""", unsafe_allow_html=True)

st.markdown('<div class="main-title">NeuroChain DNA Agent</div>', unsafe_allow_html=True)
st.markdown('<div class="sub-title">Crypto Analytics • Prophet Forecasts • RL Research • Read-only Sepolia</div>', unsafe_allow_html=True)

with st.sidebar:
    st.header("⚙️ Agent Settings")
    data_mode = st.selectbox("Market data", ["Demo", "Live read-only"])
    risk_level = st.select_slider("Risk Tolerance", options=["Low", "Medium", "High", "Very high"], value="High")
    risk_map = {"Low": 0.03, "Medium": 0.015, "High": 0.005, "Very high": 0.0001}
    threshold = risk_map[risk_level]
    st.caption(f"Experimental Buy threshold: {threshold*100:.2f}% forecast change")
    auto_refresh = st.checkbox("Auto-Refresh Data", value=False)
    refresh_rate = st.slider("Refresh Rate (seconds)", 30, 300, 60)
    st.caption("Shared market data is cached for 5 minutes to respect free API limits.")
    if st.button("Reset session"):
        for key in ("messages", "decision_log", "last_pred_coin"):
            st.session_state.pop(key, None)
        st.rerun()
    st.divider()
    st.markdown("### 🔗 Network Status")
    st.caption("Market and Sepolia status are reported after an actual check.")
    st.success("Transactions: disabled")


def record_decision(weights, signals, source):
    entry = {"timestamp": datetime.now(timezone.utc).isoformat(), "type": "simulation",
             "data_source": source, "executed": False, "weights": weights, "signals": signals}
    logs = st.session_state.setdefault("decision_log", [])
    logs.append(entry)
    st.session_state.decision_log = logs[-25:]
    return entry


@st.fragment(run_every=refresh_rate if auto_refresh else None)
def render_dashboard():
    market = market_bundle(data_mode)
    if market["source"] == "simulated":
        st.warning("SIMULATED DATA — prices and histories are generated examples. " + market["reason"])
    else:
        st.success("Live read-only market data from CoinGecko")
    st.caption(f"Data snapshot: {market['as_of']} • Analysis only. No wallets, order execution or transfers.")
    st.info("Forecasts and signals are experimental model outputs, not financial advice. RL examples below are simulated; no trained RL policy is running in this deployment.")
    with st.spinner("Preparing forecasts and analytics…"):
        try:
            forecasts = {coin: cached_forecast(history) for coin, history in market["histories"].items()}
        except Exception:
            st.error("The forecasting engine could not initialize. Please retry later; no transaction was attempted.")
            return

    def get_price(coin):
        return market["prices"][coin]

    def get_historical_data(coin_id="bitcoin", days=90):
        return market["histories"][coin_id].tail(days)

    def predict_and_vol(coin):
        return forecasts[coin]

    def get_market_sentiment():
        # Demo context is labeled; live mode retains the original RSS sources.
        if market["source"] == "simulated":
            return {"status": "Simulated", "score": 0,
                    "headlines": ["Simulated scenario: asset momentum is evaluated from the generated price histories."]}
        return cached_news()

    def run_optimizer(risk_threshold):
        weights, signals, metrics = allocate(market["prices"], forecasts, risk_threshold)
        for row in metrics:
            row["Asset"] = COINS[row["Asset"]]
            row["Price"] = f"${row['Price']:,.2f}"
            row["Trend Acc"] = f"{row['Trend Acc']:.1f}%"
            row["RSI"] = f"{row['RSI']:.1f}"
            row["MAE"] = f"{row['MAE']:,.3f}"
        return weights, signals, metrics

    def get_finrl_consensus():
        votes = ["Buy", "Hold", "Buy"]
        return "Buy", 2/3, votes

    tab1, tab2, tab3, tab4 = st.tabs(["📊 Overview", "📈 Predictions & Charts", "🤖 FinRL RL Engine", "🧠 Agent & Logs"])

    # === TAB 1: OVERVIEW ===
    with tab1:
        st.markdown("### ⚡ Market Overview")
        market_sentiment_data = get_market_sentiment()

        col1, col2, col3 = st.columns(3)
        with col1:
            portfolio_value = sum(get_price(coin_id) for coin_id in COINS)
            previous_value = sum(float(frame.price.iloc[-2]) for frame in market["histories"].values())
            change = (portfolio_value/previous_value-1)*100
            st.metric("Sample Basket Value", f"${portfolio_value:,.2f}", f"{change:+.2f}% vs previous daily close")
            st.caption("Illustrative basket: one unit of each asset; no wallet holdings are connected.")

        with col2:
            try:
                btc_data = predict_and_vol("bitcoin")
                current_btc = get_price("bitcoin")
                math_bullish = btc_data["final_pred"] > current_btc
                news_score = market_sentiment_data['score']

                if news_score == 0:
                    final_sentiment = "Bullish (Math)" if math_bullish else "Bearish (Math)"
                    delta_color = "normal" if math_bullish else "inverse"
                else:
                    if (math_bullish and news_score > 0):
                        final_sentiment = "Strong Bullish"; delta_color = "normal"
                    elif (not math_bullish and news_score < 0):
                        final_sentiment = "Strong Bearish"; delta_color = "inverse"
                    elif math_bullish:
                        final_sentiment = "Bullish (News Weak)"; delta_color = "off"
                    else:
                        final_sentiment = "Bearish (News Positive)"; delta_color = "off"

                st.metric("AI Market Sentiment", final_sentiment, f"Interval score: {btc_data['confidence_score']:.0f}/100", delta_color=delta_color)
            except:
                st.metric("AI Market Sentiment", "Neutral", "Confidence: --%")

        with col3:
            st.markdown("**Quick Actions**")
            if st.button("🚀 Preview Rebalance"):
                with st.spinner("Optimizing..."):
                    weights, signals, err_matrix = run_optimizer(threshold)
                    record_decision(weights, signals, market["source"])
                    st.success("Simulation ready. No trades were executed.")
                    st.table(pd.DataFrame({"Asset": list(COINS.values()), "Alloc": [f"{w*100:.1f}%" for w in weights.values()]}))

        st.divider()
        if market_sentiment_data['headlines']:
            st.markdown(f"**📰 Context:** *{market_sentiment_data['headlines'][0]}*")

        st.markdown("### 📉 Model Error Matrix")
        _, _, error_matrix_data = run_optimizer(threshold)
        df_error = pd.DataFrame(error_matrix_data)
        st.dataframe(df_error, width="stretch", hide_index=True)

        if st.button("📊 Analyze Current Portfolio"):
            with st.spinner("Crunching numbers..."):
                weights, signals, _ = run_optimizer(threshold)
                fig_pie = px.pie(values=list(weights.values()), names=list(COINS.values()), hole=0.4, title="Model Allocation Preview")
                fig_pie.update_layout(paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)", font_color="white")
                st.plotly_chart(fig_pie, width="stretch")

    # === TAB 2: PREDICTIONS ===
    with tab2:
        st.header("🔮 ML Price Prediction (7-Day Forecast)")
        col_sel, col_btn = st.columns([3,1])
        with col_sel:
            selected_coin = st.selectbox("Select Asset", list(COINS.keys()), format_func=lambda x: COINS[x])
        with col_btn:
            st.write(""); st.write("")
            predict_btn = st.button("Generate Forecast")

        if predict_btn:
            st.session_state.last_pred_coin = selected_coin
        if predict_btn or st.session_state.get('last_pred_coin') == selected_coin:
            with st.spinner(f"Running Prophet model on {COINS[selected_coin]}..."):
                data = predict_and_vol(selected_coin)
                pred_df = data["predictions"]
                hist_df = get_historical_data(selected_coin, days=90)

                fig_pred = go.Figure()
                if not hist_df.empty:
                    fig_pred.add_trace(go.Scatter(x=hist_df['timestamp'], y=hist_df['price'], mode='lines', name='Historical', line=dict(color='#8b949e', width=2)))

                fig_pred.add_trace(go.Scatter(x=pred_df['ds'], y=pred_df['yhat'], mode='lines', name='AI Forecast (7D)', line=dict(color='#00b3a6', width=3)))
                fig_pred.add_trace(go.Scatter(x=pd.concat([pred_df['ds'], pred_df['ds'][::-1]]),
                                             y=pd.concat([pred_df['yhat_upper'], pred_df['yhat_lower'][::-1]]),
                                             fill='toself', fillcolor='rgba(0,179,166,0.2)', line=dict(color='rgba(255,255,255,0)'),
                                             showlegend=False, hoverinfo="skip"))

                fig_pred.update_layout(title=f"{COINS[selected_coin]} 7-Day Price Trajectory",
                                       paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white',
                                       hovermode="x unified", xaxis=dict(showgrid=False), yaxis=dict(showgrid=True, gridcolor='#30363d'))
                st.plotly_chart(fig_pred, width="stretch")

                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Predicted High", f"${pred_df['yhat_upper'].max():,.2f}")
                m2.metric("Predicted Low", f"${pred_df['yhat_lower'].min():,.2f}")
                m3.metric("RSI (Momentum)", f"{data['rsi']:.1f}", help="<30: Oversold • >70: Overbought")
                m4.metric("Trend Accuracy", f"{data['accuracy_score']:.1f}%", help="Correct direction predictions (last 30 days)")

    # === TAB 3: FINRL RL ENGINE ===
    with tab3:
        st.header("🤖 AlphaSeek RL Cluster (FinRL Task-2)")
        st.info("SIMULATED RL demonstration: the three votes below are fixed examples, not predictions from trained agents. Offline DQN training modules remain in the source.")

        consensus, conf, individual_votes = get_finrl_consensus()

        col_ens1, col_ens2 = st.columns([1, 2])

        with col_ens1:
            st.markdown("### Ensemble Consensus")
            st.metric("Simulated Action", consensus, f"Example vote agreement: {conf*100:.1f}%")

            st.markdown("### Agent Votes")
            st.write(f"🔹 **DQN:** {individual_votes[0]}")
            st.write(f"🔹 **Double DQN:** {individual_votes[1]}")
            st.write(f"🔹 **Twin/Dueling DQN:** {individual_votes[2]}")

        with col_ens2:
            st.markdown("### Illustrative Micro-Momentum")
            factor_data = np.random.default_rng(2026).normal(size=100).cumsum() + 100
            dates = pd.date_range(end=datetime.now(), periods=100, freq='s')
            df_factor = pd.DataFrame({"Time": dates, "Alpha Momentum": factor_data})

            fig_factor = px.line(df_factor, x="Time", y="Alpha Momentum", title="Simulated signal example (1-sec)")
            fig_factor.update_layout(paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)', font_color='white')
            st.plotly_chart(fig_factor, width="stretch")

    # === TAB 4: AGENT & LOGS ===
    with tab4:
        st.header("🧠 Agent Neural Core")

        col_agent_1, col_agent_2 = st.columns(2)

        with col_agent_1:
            st.subheader("Read-only Signal Analysis")
            if st.button("📡 Scan Markets"):
                with st.spinner("Analyzing the selected data source..."):
                    weights, signals, _ = run_optimizer(threshold)

                    table_data = []
                    for coin, signal in signals.items():
                        reason = "Strong Trend + Healthy RSI" if signal == "Buy" else \
                                 "Weak Trend or Overbought" if signal == "Sell" else \
                                 "Consolidation Phase"
                        table_data.append({"Asset": COINS[coin], "Action": signal, "AI Reasoning": reason})

                    df_analysis = pd.DataFrame(table_data)
                    def color_action(val):
                        return f'color: {"#2ea043" if val=="Buy" else "#d73a49" if val=="Sell" else "#8b949e"}; font-weight: bold'

                    st.success("Analysis complete. Signals are previews only.")
                    st.dataframe(df_analysis.style.map(color_action, subset=['Action']), width="stretch", hide_index=True)

        with col_agent_2:
            st.subheader("Blockchain Logs (Sepolia, read-only)")
            st.caption("The public application cannot sign or submit transactions, including on testnets.")
            if st.button("Read Sepolia logs"):
                with st.spinner("Checking the read-only connection…"):
                    result = chain_logs()
                if result["status"] == "connected":
                    st.success(result["message"])
                    for entry in result["logs"]:
                        st.text(entry)
                    if not result["logs"]:
                        st.info("The contract contains no logs.")
                else:
                    st.info(result["message"])
            st.markdown("**Session simulation log**")
            entries = st.session_state.get("decision_log", [])
            if entries:
                st.json(entries[-1])
                st.download_button("Download simulation log", json.dumps(entries, indent=2),
                                   file_name="neurochain-simulation.json", mime="application/json")
            else:
                st.caption("Preview a rebalance to create a local simulation record. Nothing is written on-chain.")

        st.divider()
        st.subheader("💬 Analyst Commands")
        st.caption("Local command interpreter, not a language model. Try Analyze BTC, Rebalance, or Help.")
        if 'messages' not in st.session_state:
            st.session_state.messages = []
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.text(message["content"])
        if prompt := st.chat_input("Analyze BTC, Rebalance, or Help", max_chars=160):
            command = prompt.strip().lower()
            if command == "rebalance":
                weights, signals, _ = run_optimizer(threshold)
                record_decision(weights, signals, market["source"])
                response = "Simulation only — allocation preview: " + ", ".join(f"{COINS[c]} {w:.1%}" for c, w in weights.items()) + ". No trades were executed."
            elif command.startswith("analyze "):
                asset = command.split(maxsplit=1)[1].upper()
                coin = next((c for c, symbol in COINS.items() if symbol == asset), None)
                if coin:
                    data = forecasts[coin]
                    response = f"{asset}: latest {market['source']} price ${get_price(coin):,.4f}; 7-day model forecast ${data['final_pred']:,.4f}; RSI {data['rsi']:.1f}; holdout direction accuracy {data['accuracy_score']:.1f}%. Analysis only."
                else:
                    response = "Supported assets: BTC, ETH, SOL, ADA, XRP."
            else:
                response = "Commands: Analyze BTC (or ETH/SOL/ADA/XRP), Rebalance, Help. This application cannot execute trades or transfers."
            st.session_state.messages.extend([{"role": "user", "content": prompt}, {"role": "assistant", "content": response}])
            st.session_state.messages = st.session_state.messages[-40:]
            with st.chat_message("user"):
                st.text(prompt)
            with st.chat_message("assistant"):
                st.text(response)

        st.caption(f"System Time: {datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S UTC')} • NeuroChain DNA Agent • No transaction execution")


render_dashboard()
