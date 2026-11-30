# AGENTS.md

## Project Overview
Zero-build static climate analysis site hosted on GitHub Pages, powered by a Python 3.14 (`uv`) geospatial and statistical pipeline processing India Meteorological Department (IMD) gridded datasets.

## Architecture & Directory Structure
- `index.html` & `states.js`: Landing page and central catalog of published state reports.
- `<StateName>/index.html` (e.g., `Kerala/index.html`, `HimachalPradesh/index.html`): Self-contained published state reports with JSON data, outline, and narrative HTML embedded inline.
- `pyproject.toml`: Python 3.14 project dependencies managed with `uv`.
- `analysis/`: Data pipeline, boundaries, and intermediate outputs (keeps the GitHub Pages root clean):
  - `analysis/fetch_boundary.py`: Pulls state polygons from DataMeet Maps (`datameet/maps`) and writes `analysis/<slug>.geojson` + simplified `analysis/<slug>_outline.json`.
  - `analysis/fetch_state.py`: Downloads yearly IMD `.grd` binaries (0.25° rainfall 1901–2025; 1° tmax/tmin 1951–2025) and clips them to the state's padded bounding box under `analysis/data_<slug>/_clipped/`.
  - `analysis/combine_state.py`: Merges yearly clipped binaries into compressed NetCDF (`.nc`) files under `analysis/data_<slug>/`.
  - `analysis/analyze_state.py`: Computes $\cos(\text{lat})$-adjusted area-overlap weights, seasonal ETCCDI-style indices (per-cell and area-weighted state averages, including cold-season `tnn`, `tn10p`, and `fd` frost days), Sen's slope, and Hamed–Rao modified Mann–Kendall tests, outputting `analysis/<slug>.json`.
  - `analysis/page/state_template.html`: Reusable HTML/CSS/JS template used for Himachal Pradesh and new state reports.
  - `analysis/page/build_state.py`: Injects `<slug>.json`, `<slug>_outline.json`, `<slug>_narrative.html`, and `<slug>_config.json` into `analysis/page/state_template.html` to output `<StateName>/index.html`.
  - Legacy Kerala-specific files: `analysis/fetch_robust.py`, `analysis/combine.py`, `analysis/analyze_kerala.py`, `analysis/page/template.html`, `analysis/page/narrative.html`, `analysis/page/build.py`.

## Build, Run & Test Commands

### Frontend (Zero-Build Static Web)
- Local preview: Open `index.html` or `<StateName>/index.html` directly via `file://` or run `uv run python -m http.server 8000`.
- Deployment: Commit changes directly to `main` for GitHub Pages (no build step required).

### Python Pipeline (`uv` + Python 3.14)
- Sync/install dependencies: `uv sync`
- Run full pipeline for a new state (example: `Himachal Pradesh`, slug `himachal`, folder `HimachalPradesh`):
  1. Fetch boundary & outline:
     `uv run python analysis/fetch_boundary.py "Himachal Pradesh" himachal`
  2. Download & clip IMD grids (requires network; IMD Pune is slow):
     `uv run python analysis/fetch_state.py --geo analysis/himachal.geojson --out analysis/data_himachal --workers 5 --end 2025`
  3. Merge yearly clips to compressed NetCDF:
     `uv run python analysis/combine_state.py himachal analysis/data_himachal`
  4. Compute indices & trends:
     `uv run python analysis/analyze_state.py himachal analysis/data_himachal analysis/himachal.geojson analysis/himachal.json`
  5. Build static report HTML (after authoring `analysis/page/<slug>_narrative.html` and `analysis/page/<slug>_config.json`):
     `uv run python analysis/page/build_state.py analysis/himachal.json analysis/himachal_outline.json analysis/page/himachal_narrative.html analysis/page/himachal_config.json HimachalPradesh/index.html`
- Inspect script options before modifying CLI interfaces: `uv run python analysis/fetch_state.py --help`

## Code Standards & Conventions

### Frontend (HTML5, CSS3 & Vanilla ES6+)
- **Zero-Build & `file://` Compatibility:** Never introduce npm, Vite, Webpack, React, Vue, or external JS modules that require a bundler or fail over `file://` (avoid CORS-blocked `fetch()` calls for local data; keep report data embedded inline and state metadata in `states.js`).
- **Custom Inline SVG Charts & Maps:** Render all visualizations (seasonal small multiples, dual-method indicator explorer, hover tooltips, 0.25° spatial trend grids, state silhouettes) using pure Vanilla DOM/SVG (`document.createElementNS`). Do not add D3.js, Chart.js, or Leaflet.
- **Styling & Theming:** Use existing CSS custom properties (`--page`, `--accent`, `--wet`, `--dry`), CSS Grid, and `color-mix()` diverging scales. Maintain system-aware Light/Dark mode persisted via `localStorage` (`imd-theme`).
- **Typography:** Preserve **Courier Prime** for headings, stats, labels, charts, and tables, and **IBM Plex Sans** for body prose.

### Python Data Pipeline
- **Package Management:** Always use `uv` (`uv sync`, `uv add`, `uv run`) with Python 3.14 inside `.venv/`. Do not use raw `pip` or global Python interpreters.
- **Geospatial & Statistical Rigor:** Preserve exact $\cos(\text{lat})$-adjusted area-overlap cell weighting (`geopandas`, `shapely`), NetCDF compression (`xarray`, `netCDF4`, `imdlib`), and Hamed–Rao modified Mann–Kendall + Sen's slope calculations (`pymannkendall`, `scipy`, `numpy`, `pandas`).
- **Template & Catalog Integrity:** Never hand-edit generated `<StateName>/index.html` files for structural/UI changes—edit `analysis/page/state_template.html` (or `analysis/page/template.html` for Kerala) and regenerate via `analysis/page/build_state.py`. Always update `states.js` when adding or modifying a state report.

## Boundaries & Gotchas
- Never commit raw IMD `.grd` dumps, large `.nc` archives, intermediate `analysis/<slug>.json` results, `analysis/data_*/`, `analysis/_geo_cache/`, `.venv/`, or `.env` files (verify `.gitignore` covers them).
- Before editing CLI flags or data paths, check the top of each `.py` script (`argparse` / `sys.argv` / path constants) to match existing conventions.
- Verify that every modified or newly built `<StateName>/index.html` opens cleanly via `file://` with zero console errors, responsive inline SVGs, and working Light/Dark mode toggles.
