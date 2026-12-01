# State Climate Pipeline

Seasonal ETCCDI-style rainfall and temperature indices for any Indian state from IMD gridded daily data, computed both per grid cell and on the state-average series.

## Setup
```bash
uv sync
```

## Run for a state (example: Himachal Pradesh)
```bash
uv run python analysis/fetch_boundary.py "Himachal Pradesh" himachal
uv run python analysis/fetch_state.py --geo analysis/himachal.geojson --out analysis/data_himachal --workers 5 --end 2025
uv run python analysis/combine_state.py himachal analysis/data_himachal
uv run python analysis/analyze_state.py himachal analysis/data_himachal analysis/himachal.geojson analysis/himachal.json
uv run python analysis/page/build_state.py analysis/himachal.json analysis/himachal_outline.json analysis/page/himachal_narrative.html analysis/page/himachal_config.json HimachalPradesh/index.html
```

## Rebuild Kerala from scratch
```bash
uv run python analysis/fetch_state.py --geo analysis/kerala.geojson --out analysis/data_kerala --workers 5 --end 2025
uv run python analysis/combine_state.py kerala analysis/data_kerala
uv run python analysis/analyze_state.py kerala analysis/data_kerala analysis/kerala.geojson analysis/kerala.json
uv run python analysis/page/build_state.py analysis/kerala.json analysis/kerala_outline.json analysis/page/kerala_narrative.html analysis/page/kerala_config.json Kerala/index.html
```

## Safeguards
- `fetch_state.py` exits non-zero if any year fails to download or leaves an interior gap.
- `combine_state.py` refuses to merge if any year between the expected start (`1901` rain, `1951` tmax/tmin) and the latest year is missing, or if any year has an incomplete day count.
- `analyze_state.py` verifies contiguous calendar years before computing trends and uses time-indexed pairwise slopes if interior `NaN` values occur.
