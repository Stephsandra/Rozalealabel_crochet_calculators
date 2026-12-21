# Basketweave cardigan stitch calculator

A mobile-friendly static website powered by **Python in the browser (Pyodide)**. Deployable on GitHub Pages with no backend, database, or Python hosting service. User measurements are not uploaded to a server. An internet connection is needed for the Pyodide CDN.

## Contents
- `index.html` — form and results page
- `style.css` — pink theme and responsive layout
- `app.js` — form, cm/in conversions, Python bridge, and text download
- `calculator.py` — pure Python calculation rules
- `test_calculator.py` — Python unit tests
- `logo.jpg` — **replace this placeholder with your JPEG logo** (keep filename or change the image `src` in `index.html`)
- `.nojekyll` — disable Jekyll processing

## Test locally

1. Unzip the project and open a terminal in the extracted folder.
2. Run `python -m unittest -v` (or `python3 -m unittest -v`) to test the Python calculation logic.
3. Run `python -m http.server 8008` (or `python3 -m http.server 8008`).
4. Open `http://localhost:8008` in a browser with internet access.
5. Try the sample inputs, switch to inches and back, change a measurement, calculate again, and download the summary.
6. Stop the server with Ctrl+C.

Do not open `index.html` directly with `file://`; Pyodide loads `calculator.py` using HTTP.

## Deploy to GitHub Pages

1. Create a public GitHub repository, e.g. `cardigan-stitch-calculator`.
2. Upload the **contents** of this folder to the repository root, including `.nojekyll`, then commit to `main`.
3. Open repository **Settings → Pages → Build and deployment**.
4. Choose **Deploy from a branch**, branch **main**, folder **/(root)**, then **Save**.
5. After publishing, GitHub displays the live website URL in the Pages settings. Copy **that exact URL** into your pattern PDF as a clickable link or QR code. Do not assume the URL until GitHub confirms it.
6. To update the site, commit updated files to `main`.

## Pattern rules and important assumptions

- A = (max(shoulders, chest if provided) + body ease) / 2.
- B = desired cardigan length − 9 cm.
- C = (upper arm + sleeve ease) / 2.
- D = underarm-to-wrist length − optional reduction (0 for balloon, 3–4 cm for classic). The 8 cm ribbing is separate and **not** included in panel rows.
- E = (neck + neckline ease) / 2.
- Blocked swatch spans 18 pattern stitches and 15 rows. Width and height are entered independently.
- Back pattern stitches: nearest multiple of 6 to A's width; foundation chain adds 2.
- Front pattern stitches: half the **back pattern stitch count**, rounded **down** to a multiple of 6; foundation chain adds 2.
- Sleeve panel pattern stitches: nearest multiple of 6 to **2 × C** (the full sleeve circumference); foundation chain adds 2. This reproduces the example 72 + 2, whereas using C alone would produce 36 + 2.
- Body and sleeve row counts: nearest multiple of 5 rows based on gauge (to keep 5-row post-stitch blocks). This is a design assumption; adjust if your pattern uses different row repeats.
- Neckline end stitch count: multiple of 6 rounded down from `(A − E) / 2` based on gauge, capped at front panel width. Neckline decreases are evenly distributed across the last N rows, where N defaults to 15. Mirror shaping for the other front panel.
- Example input yields back **90 + 2 chains, 60 rows**, front **42 + 2 chains, 60 rows**, sleeve **72 + 2 chains, 75 rows**, neckline **42 → 24 stitches** over 15 rows.
- Counts are mathematical planning estimates, not a complete construction pattern. Check how increases/decreases are worked within basketweave clusters and confirm row direction, seaming, cuff and neckline finishing against your written pattern.

## Branding

Replace `logo.jpg` with your own JPEG (ideally square, at least 300 × 300 pixels). All colours are defined in `style.css`: `#EE8FAF`, `#FE89B1`, `#E65066`, `#FCE5EC`, `#FFF9F4`, `#FFFFFF`.