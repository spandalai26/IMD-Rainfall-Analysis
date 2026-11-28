"""Merge per-year clipped files into one NetCDF per variable for a state.

Usage:
    python analysis/combine_state.py <slug> <data_dir>
"""
import sys
from pathlib import Path

import xarray as xr

slug = sys.argv[1]
data_dir = Path(sys.argv[2])
clip_dir = data_dir / "_clipped"
stems = {"rain": f"{slug}_rain_0p25", "tmax": f"{slug}_tmax_1p0", "tmin": f"{slug}_tmin_1p0"}

for var, stem in stems.items():
    files = sorted(clip_dir.glob(f"{var}_*.nc"))
    if not files:
        continue
    for old in data_dir.glob(f"{stem}_*.nc"):
        old.unlink()
    ds = xr.concat([xr.open_dataset(f).load() for f in files], dim="time").sortby("time")
    y0, y1 = int(ds.time.dt.year.min()), int(ds.time.dt.year.max())
    out = data_dir / f"{stem}_{y0}_{y1}.nc"
    ds.to_netcdf(out, encoding={var: {"zlib": True, "complevel": 4}})
    print(var, len(files), "files ->", out.name, f"{out.stat().st_size/1e6:.1f} MB")
