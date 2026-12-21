# Streamlit Community Cloud deployment

The app is compatible with Streamlit Community Cloud's free shared hosting. It starts with simulated market data and requires no secrets or wallet. The existing GitHub repository is already public; the owner approved publishing the prepared changes, which are now on `main`. Linux CI passed. The owner has also confirmed the Streamlit account is ready, so continue at step 3.

## Live application

[https://moaiz-crypto.streamlit.app/](https://moaiz-crypto.streamlit.app/) is deployed publicly and passed independent demo-feature browser checks. The steps below document how to repeat the deployment.

## 1. Create the account

1. Open [share.streamlit.io](https://share.streamlit.io/).
2. Click **Continue to sign-in**, then **Continue with GitHub**.
3. Sign in as **Moaiz-khan** and complete authentication directly on GitHub.
4. Personally review and accept any account terms and authorization request.
5. Connect the GitHub account if prompted. Public-repository access is sufficient for this app; do not add private-repository access unnecessarily.
6. Return to the Community Cloud workspace. Do not enter a card, enable billing or choose paid services.

See the [official account guide](https://docs.streamlit.io/deploy/streamlit-community-cloud/get-started/create-your-account).

## 2. Publish reviewed source changes

After the owner approves publishing changes to the existing public repository, push the prepared commit to `main` and wait for GitHub Actions to pass its Linux tests. Do not create a second repository or change visibility. Local `.env`, secrets files, activation notes, reports, videos, datasets and checkpoints must remain excluded.

## 3. Deploy

1. Click **Create app** (or **New app**) in the Streamlit workspace.
2. Choose deployment from GitHub.
3. Select repository `Moaiz-khan/AI-Agent-for-Crypto-Portfolio-Management`.
4. Set branch to `main`.
5. Set **Main file path** to `dashboard/app.py`.
6. In **Advanced settings**, select **Python 3.12**. Leave **Secrets** empty.
7. Choose an available app subdomain if offered; the app name should describe the application, such as `neurochain-agent`.
8. Click **Deploy** and wait for the dependency build and application to finish loading.
9. Copy the actual public `https://...streamlit.app` URL from the provider. Do not infer or advertise an unverified hostname.

No system packages, Node.js, GPU, paid AI API or blockchain funds are required. Do not paste the existing `.env`: it includes a wallet private-key variable that the public app must never receive.

## 4. Verify the public app

1. Confirm the page shows **SIMULATED DATA** and **Transactions: disabled**.
2. Check that the sample basket and five-asset model error table populate.
3. Click **Preview Rebalance**: confirm it produces normalized allocation percentages and explicitly says no trades were executed.
4. Open **Predictions & Charts**, choose an asset and click **Generate Forecast**. Confirm the chart and interval/RSI metrics appear without errors.
5. Open **Agent & Logs**, click **Scan Markets**, and inspect the signals.
6. Enter **Analyze BTC** and **Rebalance** in Analyst Commands; confirm meaningful analysis and a simulation-only response.
7. Click **Read Sepolia logs** without secrets: expect an honest unconfigured message, never a fake connection or transaction.
8. Optionally try **Live read-only** mode. If the provider fails, verify the simulated-data warning remains visible and all assets consistently use the fallback.
9. Verify there is no wallet-connect flow, transaction confirmation, real order placement, or blockchain write action.
10. Share the actual URL for independent browser verification before marking deployment complete.

## 5. Optional data connections

After the basic app works, an owner may add only `COINGECKO_API_KEY`, `ALCHEMY_SEPOLIA_RPC`, and `CONTRACT_ADDRESS` using Community Cloud secrets. These are optional. The Sepolia chain ID must be `11155111` and the application only reads `getLogs()`. Do not add private keys, exchange trading keys or mnemonic phrases.

## Operations and free-host limitations

Community Cloud is free shared hosting, not guaranteed continuously running infrastructure. Resource limits, sleep/cold starts, third-party rate limits and provider policy changes apply. Review [current platform limits](https://docs.streamlit.io/deploy/streamlit-community-cloud/status). Do not add keep-alive jobs to evade sleep policies. Logs and decision previews are session-local and disappear with sessions/restarts; no paid database is configured.

Pushes to the connected branch redeploy the app. Keep CI passing and review dependency updates. Do not run RL training or the large order-book backtest on the free web host. Existing contract deployment scripts are local owner tools and are never invoked by the public app.
