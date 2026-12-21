# NeuroChain DNA Agent

**Live application:** [moaiz-crypto.streamlit.app](https://moaiz-crypto.streamlit.app/)

A read-only cryptocurrency analytics application combining market data, seven-day Prophet forecasts, risk-adjusted allocation previews, and optional Ethereum Sepolia audit-log inspection.

The Streamlit dashboard retains four views: market overview, price predictions, RL research examples, and agent analysis/logs. It starts with clearly labeled simulated data and requires no credentials to run. Public users cannot execute orders, sign transactions, connect a wallet, or transfer funds.

## Features

- BTC, ETH, SOL, ADA and XRP market overview with a sample basket valuation.
- Seven-day Prophet forecasts with prediction intervals, RSI, realized volatility, holdout mean absolute error and observed direction accuracy.
- Risk-threshold controls and normalized allocation previews using the original relative-performance/volatility scoring approach.
- Read-only CoinGecko integration with validated prices/history and a consistent simulated fallback if the provider is unavailable or rate limited.
- RSS headline keyword sentiment in live mode; simulated context is labeled in Demo mode.
- Analyst commands: `Analyze BTC`, `Analyze ETH`, `Rebalance`, and `Help`. The command interpreter is local and deterministic; it is not a language model.
- Session-local simulation logs and JSON download. Every decision record is marked `executed: false`.
- Optional read-only inspection of the existing `PortfolioLogger` contract on Sepolia.
- Original DQN training, factor-mining, evaluation and Solidity sources remain available for local research.

## Data and model transparency

**Demo mode** generates deterministic example histories. Displayed prices are not current market prices. Prophet genuinely fits those example histories, but its forecasts and metrics describe simulated inputs.

**Live read-only mode** uses CoinGecko market data. If any required asset data is invalid or unavailable, the whole snapshot falls back to simulated data and displays a warning. It does not silently combine live quotes with synthetic histories. Snapshots are cached for five minutes and forecasts for ten minutes.

The **RL tab is explicitly simulated**: its three votes are fixed examples and its factor chart is illustrative. The public deployment does not load a trained RL policy or run training. The original dashboard already used mocked votes; these are now visible as examples rather than represented as live inference. The separate `get_ensemble_signal` research helper uses a momentum heuristic, not full trained-ensemble inference.

Direction accuracy is measured on a chronological 30-day holdout and is no longer given an artificial minimum. The interval score is a transformation of forecast interval width, not a calibrated probability of a profitable trade. None of these outputs guarantees future results or constitutes financial advice.

## Architecture

```mermaid
flowchart LR
    UI[Streamlit dashboard] --> Data[Validated market snapshot]
    Data --> Demo[Labeled generated histories]
    Data --> API[Read-only CoinGecko API]
    Data --> Forecast[Prophet forecasts and holdout metrics]
    Forecast --> Allocation[Allocation and signal previews]
    Allocation --> Session[Session simulation log]
    UI --> News[Read-only RSS sentiment]
    UI --> Chain[Read-only Sepolia contract calls]
```

The public execution path contains no wallet account creation, key loading, signing, transaction submission or exchange order placement. Blockchain integration is limited to checking Sepolia chain ID `11155111` and calling the contract's `getLogs()` view method. The existing Solidity contract stores decision strings; it is not an exchange or asset-management vault.

## Technology stack

| Layer | Technology |
| --- | --- |
| Application | Python 3.12, Streamlit |
| Data processing | pandas, NumPy, Requests |
| Forecasting | Prophet / CmdStan |
| Visualization | Plotly |
| Blockchain reads | Web3.py, Ethereum Sepolia |
| Local RL research | PyTorch, DQN variants, factor-mining modules |
| Contract tooling | Solidity, Hardhat, ethers.js; local use only |
| Deployment and checks | Streamlit Community Cloud, GitHub Actions, pytest, Streamlit AppTest |

## Installation

Clone the repository and create a Python 3.12 environment:

```powershell
git clone https://github.com/Moaiz-khan/AI-Agent-for-Crypto-Portfolio-Management.git
cd AI-Agent-for-Crypto-Portfolio-Management
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run dashboard/app.py
```

Open the local address printed by Streamlit, normally `http://localhost:8501`. On Linux/macOS, substitute `.venv/bin/python` for `.\.venv\Scripts\python.exe`.

No API key, blockchain account, dataset download or Node.js installation is needed for the default application. The cloud requirements exclude the RL training stack and direct Windows-only package pins. `.streamlit/config.toml` supplies headless hosting, security and theme settings.

## Optional read-only configuration

The application reads a small allowlist of owner-managed environment variables or Streamlit secrets. It deliberately does **not** load the existing local `.env` file.

```toml
COINGECKO_API_KEY = ""
ALCHEMY_SEPOLIA_RPC = ""
CONTRACT_ADDRESS = ""
```

For local use, copy `.streamlit/secrets.toml.example` to the ignored `.streamlit/secrets.toml` and fill only the optional read-only fields. For Community Cloud, use its secrets settings. Leave secrets blank to run Demo mode.

**Never paste the project's existing `.env` into Cloud:** it contains a private-key variable used by separate local contract tools. Never store wallet private keys, recovery phrases, exchange trading credentials or passwords in the public app or repository. RPC/API values are not printed in application errors.

The **Read Sepolia logs** button reports a connection only after an actual read. If configuration is missing, the app says so. Simulation logs remain local to the visitor's Streamlit session and are never represented as blockchain transactions.

## Command-line analysis

```powershell
.\.venv\Scripts\python.exe agents/agent.py --mode demo
```

Available modes are `demo`, `live`, and `dataset`. Dataset mode expects owner-provided daily `Date`/`Close` CSVs for the five assets; it explicitly falls back to simulated data if they are absent. Add `--watch` to repeat read-only analysis every five minutes. The CLI writes the ignored `latest_decision.json` locally and never broadcasts transactions.

For existing offline research modules, install `requirements-training.txt` in a separate environment. Large order-book datasets and model checkpoints stay outside Git and the cloud deployment. Full training/evaluation requires compatible local data and compute; it is not run automatically or claimed as a verified live RL service. Do not load untrusted checkpoint files.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

Tests cover deterministic simulated data, API failures, complete Prophet forecasts, invalid data, normalized allocations, disabled blockchain writes, wrong-chain rejection, and dashboard forecasting, analysis, rebalance previews and analyst commands. GitHub Actions runs on Linux/Python 3.12 and checks the Streamlit health endpoint. See [docs/VERIFICATION.md](docs/VERIFICATION.md) for completed checks and remaining limitations.

## Deployment

[Linux/Python 3.12 tests and application health checks](https://github.com/Moaiz-khan/AI-Agent-for-Crypto-Portfolio-Management/actions/runs/50619423527) passed. The public app at [moaiz-crypto.streamlit.app](https://moaiz-crypto.streamlit.app/) passed independent browser checks for forecasts, allocation previews, market analysis, analyst commands, simulated-data labels and disabled transactions.

Deploy on **Streamlit Community Cloud** using repository `Moaiz-khan/AI-Agent-for-Crypto-Portfolio-Management`, branch `main`, entry point `dashboard/app.py`, and Python `3.12`. Leave secrets empty for the initial Demo deployment. See [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) for exact signup and deployment steps.

No billing, paid APIs, wallet funding or blockchain deployment is required. The owner configured the short application URL [moaiz-crypto.streamlit.app](https://moaiz-crypto.streamlit.app/).

## Limitations

- Free shared hosting has CPU/memory limits and may sleep or require a cold start. It is not an always-running autonomous trading service.
- CoinGecko and RSS feeds may rate limit or reject shared-host traffic. Demo mode works without them.
- Session logs are temporary and are not a durable database or immutable on-chain audit trail.
- Sample basket values represent one unit of each asset, not a user's actual holdings.
- RL votes and the micro-momentum chart in the public dashboard are explicitly simulated.
- Forecasts and technical indicators are experimental analytics with no trading or financial-performance guarantee.
- Original training/evaluation code is retained for local research; the large training pipeline has not been run as part of cloud deployment.

## Project layout

```text
dashboard/app.py             Streamlit entry point and original four-tab interface
utils/market_data.py         Validated live data and generated fallback
utils/news.py                Read-only RSS sentiment
utils/blockchain_utils.py    Sepolia reads; blockchain writes disabled
ml/analytics.py              Prophet forecasting and allocation logic
ml/finrl/                   Original RL training/evaluation research
agents/agent.py              Read-only command-line analysis
contracts/                  Existing Solidity contract and local tooling
tests/                      Functional and safety regression tests
.streamlit/                 Cloud configuration and secrets example
```
