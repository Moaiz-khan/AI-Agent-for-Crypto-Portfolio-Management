# 🚀 AI Agent for Crypto Portfolio Management

![Python](https://img.shields.io/badge/Python-3.8%2B-blue.svg)
![Streamlit](https://img.shields.io/badge/Streamlit-App-FF4B4B.svg)
![Prophet](https://img.shields.io/badge/Prophet-Forecasting-yellow.svg)
![Solidity](https://img.shields.io/badge/Solidity-Smart%20Contracts-363636.svg)
![Ethereum Sepolia](https://img.shields.io/badge/Network-Sepolia-8A2BE2.svg)
![Web3.py](https://img.shields.io/badge/Web3.py-Integration-lightgrey.svg)

An autonomous AI-powered agent designed for real-time cryptocurrency portfolio management. This system fetches live market data, forecasts future price movements using machine learning, recommends optimal portfolio allocations, and immutably logs trading decisions to the Ethereum Sepolia blockchain. 

All insights and agent activities are visualised through an interactive Streamlit dashboard.

---

## ✨ Features

- **Real-Time Data Acquisition:** Fetches live crypto prices and market data using the CoinGecko API.
- **Machine Learning Price Forecasting:** Uses Facebook's **Prophet** model to predict short-term and long-term price trends for 5 major cryptocurrencies.
- **Intelligent Portfolio Allocation:** Generates risk-adjusted portfolio suggestions, outputting actionable buy/sell signals.
- **Blockchain Verification:** Securely logs all AI decisions and suggestions to the **Ethereum Sepolia testnet** using Web3.py and Hardhat, ensuring an immutable audit trail.
- **Interactive Dashboard:** A comprehensive Streamlit dashboard featuring multiple tabs for price tracking, ML predictions, agent analysis, and blockchain transaction logs.
- **Dual Execution Modes:**
  - `Live Mode`: Runs continuously, looping every 5 minutes and interacting with the blockchain.
- `Dataset Mode`: Runs historical backtesting on static datasets.

---

## 📸 Dashboard Previews

### Live Market Overview
![Live Market Overview](assets/overview.png)

### ML Price Prediction (7-Day Forecast)
![ML Price Prediction](assets/predictions.png)

### AlphaSeek RL Cluster (FinRL Task-2)
![AlphaSeek RL Cluster](assets/rl_cluster.png)

### Model Error Matrix
![Model Error Matrix](assets/error_matrix.png)

---

## 🏗️ Architecture & Technologies

- **Backend / AI:** Python, Pandas, Prophet
- **Frontend / Dashboard:** Streamlit
- **Blockchain:** Solidity, Web3.py, Hardhat, Alchemy (RPC Provider)
- **Data Source:** CoinGecko API, Kaggle Datasets

---

## 📂 Project Structure

```text
├── agents/                  # AI agent logic and execution scripts
├── contracts/               # Solidity smart contracts for Sepolia
├── dashboard/               # Streamlit application files
├── datasets/                # Historical market datasets (ignored in git)
├── ml/                      # Machine learning models and training scripts
├── utils/                   # Helper functions and API wrappers
├── backtest_results.csv     # Output of historical backtesting
├── hardhat.config.cjs       # Hardhat configuration for smart contracts
├── requirements.txt         # Python dependencies
└── package.json             # Node dependencies (for Hardhat)
```

---

## ⚙️ Setup & Installation

### 1. Clone the Repository
```bash
git clone https://github.com/Moaiz-khan/AI-Agent-for-Crypto-Portfolio-Management.git
cd AI-Agent-for-Crypto-Portfolio-Management
```

### 2. Install Python Dependencies
Create a virtual environment and install the required packages:
```bash
python -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Install Node.js Dependencies (For Hardhat)
```bash
npm install
```

### 4. Environment Variables
Create a `.env` file in the root directory and add the following keys:
```env
ALCHEMY_RPC_URL="your_alchemy_sepolia_rpc_url"
PRIVATE_KEY="your_wallet_private_key"
COINGECKO_API_KEY="your_coingecko_api_key_if_applicable"
```
*(Note: Never commit your `.env` file to version control. It is already included in `.gitignore`)*

### 5. Download Datasets
If you wish to run in `dataset` mode, download the relevant historical crypto datasets from Kaggle and place them in the `/datasets/` folder.

---

## 🚀 Usage

### Running the Dashboard
To start the interactive Streamlit dashboard:
```bash
streamlit run dashboard/app.py
```
This will open a local web server (usually `http://localhost:8501`) where you can view live prices, predictions, and blockchain logs.

### Running the AI Agent
The agent can be executed in two different modes:

**Live Mode:**
Runs continuously, looping every 5 minutes. Fetches live data and logs decisions to the blockchain.
```bash
python agents/agent.py --mode live
```

**Dataset Mode:**
Runs a single execution pass on historical data for backtesting purposes.
```bash
python agents/agent.py --mode dataset
```

---

## ⚠️ Disclaimer
**This project is for educational and demonstration purposes only.** It does not constitute financial advice. Cryptocurrency trading involves significant risk. Do not use this AI agent with real funds on the mainnet without extensive auditing and testing.

---
*Built for demonstration and portfolio purposes.*