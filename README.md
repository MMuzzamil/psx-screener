# PSX Multi Screener

Installable web app (PWA) for screening Pakistan Stock Exchange stocks with multi-select include/exclude filters for indices and sectors, a Shariah-compliant (mosque) marker, number ranges and saved screens.

- `index.html`: the app. It loads `data/market.json` and falls back to built-in sample data.
- `scripts/fetch_psx.py` + `.github/workflows/fetch.yml`: fetch PSX Market Watch every 15 minutes during trading hours and commit `data/market.json`.
- Hosted with GitHub Pages (deploy from the `main` branch, root folder).

Install on a phone: open the Pages link, then "Add to Home screen" (Chrome menu on Android, Share menu in Safari on iPhone).
