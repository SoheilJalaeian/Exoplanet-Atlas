# Dashboard

Launch with `python -m app.server --open` from the project root after [setup](../README.md). Static HTML, CSS, JavaScript and a loopback Python server replace the proposed Streamlit and Plotly front end. The table uses keyboard-accessible cells and embedded graphics, with no external asset requests. Source links open only when selected.

The default view pins the reference system above the alphabetic list. Search accepts planet and host substrings. Filters cover radius limit, host group, radius provenance, temperature source, evidence quality and positive matches. Only growth has comparable intervals. Evidence and Methods explain other endpoints. Compare mode shares order and scale across scenarios. Scroll horizontally on narrow screens. CSV and Parquet include all selected pages.

The server verifies the bundle's checksums before loading. It serves only named assets and read-only views. Keep it local. For an optional front-end test with Node 25 and the server running on port 8765, run the following in PowerShell.

```powershell
npm.cmd install --prefix outputs/ui-check --ignore-scripts jsdom@29.1.1
$env:NODE_PATH = (Resolve-Path outputs/ui-check/node_modules).Path
node tests/dashboard.cjs
```

This DOM test checks rendered content and actions, including a real CSV response. It does not check browser layout or canvas pixels.
