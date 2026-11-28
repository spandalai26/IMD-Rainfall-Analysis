# IMD Rainfall Analysis

**Live site:** https://spandalai26.github.io/IMD-Rainfall-Analysis/

State-by-state seasonal rainfall (1901–2025) and temperature (1951–2025) trends from India Meteorological Department gridded daily data, comparing per-grid-cell and state-average ETCCDI-style indices.

## Repository layout

- `index.html`: landing page with state cards, region/search/sort controls, and a cross-state comparison table
- `states.js`: state catalog read by `index.html`
- `Kerala/index.html`: published Kerala climate record
- `HimachalPradesh/index.html`: published Himachal Pradesh climate record (including winter frost-day & snow-season trends)
- `analysis/`: reusable scripts (`fetch_boundary.py`, `fetch_state.py`, `combine_state.py`, `analyze_state.py`, `page/build_state.py`) to download IMD data, compute indices, and rebuild state pages

## Adding another state

1. Follow `analysis/README.md` to download the IMD grid for the state's bounding box, compute its seasonal indices, and build the self-contained HTML page.
2. Save the generated page to `<State>/index.html`.
3. Add an entry for the state to `states.js` (using the commented template at the top of the file). The landing page cards, filters, and comparison table update automatically.

Data: India Meteorological Department, Pune. Rainfall grid: Pai et al. (2014), *Mausam* 65(1).
