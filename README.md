# IMD Rainfall Analysis

**Live site:** https://spandalai26.github.io/IMD-Rainfall-Analysis/

State-by-state seasonal rainfall (1901–2025) and temperature (1951–2025) trends from India Meteorological Department gridded daily data, comparing per-grid-cell and state-average ETCCDI-style indices.

## Repository layout

- `index.html`: landing page with an interactive India map (rainfall change, warming, and wet-spell toggles), state cards, and a responsive cross-state comparison table
- `states.js`: state catalog read by `index.html`
- `india_map.js`: simplified 36-state India SVG boundary dataset built from DataMeet Maps (`analysis/build_india_map.py`)
- `Kerala/index.html`: published Kerala climate record
- `HimachalPradesh/index.html`: published Himachal Pradesh climate record (including winter frost-day & snow-season trends)
- `analysis/`: reusable scripts (`fetch_boundary.py`, `fetch_state.py`, `combine_state.py`, `analyze_state.py`, `build_india_map.py`, `page/build_state.py`) to download IMD data, compute indices, and rebuild state pages

## Adding another state

1. Follow `analysis/README.md` to download the IMD grid for the state's bounding box, compute its seasonal indices, and author `analysis/page/<slug>_narrative.html` and `analysis/page/<slug>_config.json`.
2. Build and publish the self-contained HTML report to `<State>/index.html` via `uv run python analysis/page/build_state.py ...`.
3. Append one entry for the state to `states.js` (using the commented schema at the top of the file; `build_state.py` automatically cross-checks key catalog figures). The homepage India map highlight, state cards, and comparison table update automatically; search, sort, and region filter controls activate automatically once 5 or more states are published.

Data: India Meteorological Department, Pune. Rainfall grid: Pai et al. (2014), *Mausam* 65(1).
