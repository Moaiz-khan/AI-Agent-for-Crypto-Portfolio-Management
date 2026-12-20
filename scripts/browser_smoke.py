"""Verify a running local or deployed Streamlit app in an isolated browser."""
import argparse
import json
from pathlib import Path
from playwright.sync_api import sync_playwright


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("url")
    parser.add_argument("--browser")
    parser.add_argument("--output", default=".local/browser-check")
    args = parser.parse_args()
    output = Path(args.output)
    output.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as runner:
        options = {"headless": True}
        if args.browser:
            options["executable_path"] = args.browser
        browser = runner.chromium.launch(**options)
        page = browser.new_page(viewport={"width": 1440, "height": 1100})
        errors = []
        page.on("pageerror", lambda error: errors.append(str(error)))
        page.goto(args.url, wait_until="domcontentloaded")
        page.get_by_text("Sample Basket Value", exact=True).wait_for(timeout=150000)
        assert page.get_by_text("SIMULATED DATA", exact=False).count()
        assert page.get_by_text("Transactions: disabled", exact=False).count()
        page.get_by_role("button", name="🚀 Preview Rebalance", exact=True).click()
        page.get_by_text("Simulation ready. No trades were executed.", exact=True).wait_for(timeout=60000)
        page.get_by_role("tab", name="📈 Predictions & Charts", exact=True).click()
        page.get_by_role("button", name="Generate Forecast", exact=True).click()
        page.get_by_text("Predicted High", exact=True).wait_for(timeout=60000)
        page.get_by_role("tab", name="🧠 Agent & Logs", exact=True).click()
        page.get_by_role("button", name="📡 Scan Markets", exact=True).click()
        page.get_by_text("Analysis complete. Signals are previews only.", exact=True).wait_for(timeout=60000)
        page.get_by_role("button", name="Read Sepolia logs", exact=True).click()
        page.get_by_text("Read-only Sepolia connection is not configured", exact=True).wait_for(timeout=60000)
        field = page.get_by_placeholder("Analyze BTC, Rebalance, or Help")
        field.fill("Analyze BTC")
        field.press("Enter")
        page.get_by_text("7-day model forecast", exact=False).wait_for(timeout=60000)
        assert not page.locator('[data-testid="stException"]').count()
        assert not errors, errors
        page.screenshot(path=str(output/"dashboard.png"), full_page=True)
        report={"url": args.url, "checks": ["simulated data labeling", "disabled transactions", "rebalance preview", "seven-day forecast", "market analysis", "honest unconfigured Sepolia status", "analyst command"], "page_errors": errors}
        (output/"results.json").write_text(json.dumps(report, indent=2))
        print("PASS:", json.dumps(report))
        browser.close()


if __name__ == "__main__":
    main()
