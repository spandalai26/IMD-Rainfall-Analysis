"""Merge per-year clipped files into one NetCDF per variable for a state.

Refuses to run if any year between the expected IMD start year and the latest
available year is missing, or if any year has an incomplete day count.

Usage:
    python analysis/combine_state.py <slug> <data_dir>
"""
import calendar
import re
import sys
from pathlib import Path

import pandas as pd
import xarray as xr

EXPECTED_START = {"rain": 1901, "tmax": 1951, "tmin": 1951}


def validate_and_merge(slug: str, data_dir: Path) -> None:
    clip_dir = data_dir / "_clipped"
    stems = {"rain": f"{slug}_rain_0p25", "tmax": f"{slug}_tmax_1p0", "tmin": f"{slug}_tmin_1p0"}

    # Validate year completeness across all variables before writing any NetCDF
    plan = []
    errors = []
    for var, stem in stems.items():
        files = sorted(clip_dir.glob(f"{var}_*.nc"))
        if not files:
            errors.append(f"{var}: no clipped files found in {clip_dir}")
            continue
        year_map = {}
        for f in files:
            m = re.fullmatch(rf"{var}_(\d{{4}})", f.stem)
            if m:
                year_map[int(m.group(1))] = f
        if not year_map:
            errors.append(f"{var}: could not parse any years in {clip_dir}")
            continue
        y_min, y_max = min(year_map), max(year_map)
        expected_start = EXPECTED_START[var]
        if y_min > expected_start:
            missing_head = list(range(expected_start, y_min))
            errors.append(f"{var}: starts at {y_min}, missing early years {missing_head[:10]}"
                          + ("..." if len(missing_head) > 10 else ""))
        missing = sorted(set(range(y_min, y_max + 1)) - set(year_map))
        if missing:
            errors.append(f"{var}: missing years {missing}")
        else:
            plan.append((var, stem, [year_map[y] for y in range(y_min, y_max + 1)], y_min, y_max))

    if errors:
        print("ERROR: Refusing to combine NetCDF files due to missing years:", file=sys.stderr)
        for err in errors:
            print(" ", err, file=sys.stderr)
        sys.exit(1)

    # Load and validate daily coverage for ALL variables before writing any NetCDF
    ready = []
    day_errors = []
    for var, stem, files, y0, y1 in plan:
        datasets = []
        for f in files:
            with xr.open_dataset(f) as ds_yr:
                datasets.append(ds_yr.load())
        ds = xr.concat(datasets, dim="time").sortby("time")

        times = pd.DatetimeIndex(ds.time.values)
        bad_days = []
        for y in range(y0, y1 + 1):
            expected_days = 366 if calendar.isleap(y) else 365
            actual_days = int((times.year == y).sum())
            if actual_days != expected_days:
                bad_days.append(f"{y} ({actual_days}/{expected_days} days)")
        if bad_days:
            day_errors.append(f"{var}: incomplete years {', '.join(bad_days)}")
        else:
            ready.append((var, stem, ds, len(files), y0, y1))

    if day_errors:
        print("ERROR: Refusing to combine NetCDF files due to incomplete daily coverage:", file=sys.stderr)
        for err in day_errors:
            print(" ", err, file=sys.stderr)
        sys.exit(1)

    for var, stem, ds, n_files, y0, y1 in ready:
        out = data_dir / f"{stem}_{y0}_{y1}.nc"
        tmp = data_dir / f".{out.name}.part"
        ds.to_netcdf(tmp, encoding={var: {"zlib": True, "complevel": 4}})
        for old in data_dir.glob(f"{stem}_*.nc"):
            if old != out:
                old.unlink()
        tmp.replace(out)
        print(var, n_files, "files ->", out.name, f"{out.stat().st_size/1e6:.1f} MB")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python analysis/combine_state.py <slug> <data_dir>", file=sys.stderr)
        sys.exit(2)
    validate_and_merge(sys.argv[1], Path(sys.argv[2]))
