"""
Robust IMD downloader for any Indian state: POST per year with timeouts and
retries, limited concurrency, then clip to the state's padded bounding box.

Usage:
    python analysis/fetch_state.py --geo analysis/himachal.geojson --out analysis/data_himachal [--workers 4] [--end 2025]
"""
import argparse
import calendar
import math
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import geopandas as gpd
import imdlib
import numpy as np
import requests

URLS = {
    "rain": ("https://imdpune.gov.in/cmpg/Griddata/rainfall.php", "rain", ".grd", (129, 135)),
    "tmax": ("https://imdpune.gov.in/cmpg/Griddata/maxtemp.php", "maxtemp", ".GRD", (31, 31)),
    "tmin": ("https://imdpune.gov.in/cmpg/Griddata/mintemp.php", "mintemp", ".GRD", (31, 31)),
}
START = {"rain": 1901, "tmax": 1951, "tmin": 1951}
SENTINEL = {"rain": -999.0, "tmax": 99.9, "tmin": 99.9}


def download(raw_dir: Path, var: str, year: int, tries: int = 5):
    url, key, ext, (nlat, nlon) = URLS[var]
    days = 366 if calendar.isleap(year) else 365
    expected = days * nlat * nlon * 4
    dest = raw_dir / var / f"{year}{ext}"
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists() and dest.stat().st_size == expected:
        return dest
    last = None
    for attempt in range(tries):
        try:
            r = requests.post(url, data={key: year}, timeout=(20, 240))
            r.raise_for_status()
            if len(r.content) == 0:
                return None  # not published
            if len(r.content) != expected:
                raise ValueError(f"size {len(r.content)} != {expected}")
            tmp = dest.with_suffix(dest.suffix + ".part")
            tmp.write_bytes(r.content)
            tmp.replace(dest)
            return dest
        except Exception as exc:  # noqa: BLE001
            last = exc
            if "NameResolutionError" in str(exc) or "getaddrinfo failed" in str(exc):
                raise RuntimeError(f"{var} {year}: {exc}") from exc
            time.sleep(5 * (attempt + 1))
    raise RuntimeError(f"{var} {year}: {last}")


def clip(raw_dir: Path, clip_dir: Path, lat_slice: slice, lon_slice: slice, var: str, year: int):
    out = clip_dir / f"{var}_{year}.nc"
    if out.exists():
        return "cached"
    p = download(raw_dir, var, year)
    if p is None:
        return "unpublished"
    ds = imdlib.open_data(var, year, year, "yearwise", str(raw_dir)).get_xarray()
    da = ds[var].sel(lat=lat_slice, lon=lon_slice)
    da = da.where(~np.isclose(da, SENTINEL[var], atol=0.05)).where(da > -900)
    tmp = clip_dir / f".{var}_{year}.nc.part"
    da.to_dataset(name=var).to_netcdf(tmp)
    tmp.replace(out)
    p.unlink()
    return "ok"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--geo", required=True, help="Path to state GeoJSON")
    ap.add_argument("--out", required=True, help="Output data directory")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--end", type=int, default=2025)
    a = ap.parse_args()

    poly = gpd.read_file(a.geo).geometry.union_all()
    minx, miny, maxx, maxy = poly.bounds
    # Round outward to whole degrees and pad by 1.0 deg so 1-deg temperature grid cells overlapping the boundary are captured
    lat_slice = slice(math.floor(miny) - 1.0, math.ceil(maxy) + 1.0)
    lon_slice = slice(math.floor(minx) - 1.0, math.ceil(maxx) + 1.0)
    print(f"State bounds: lat {miny:.2f}..{maxy:.2f}, lon {minx:.2f}..{maxx:.2f}", flush=True)
    print(f"Clip box:     lat {lat_slice.start}..{lat_slice.stop}, lon {lon_slice.start}..{lon_slice.stop}", flush=True)

    out_dir = Path(a.out)
    raw_dir = out_dir / "_raw"
    clip_dir = out_dir / "_clipped"
    clip_dir.mkdir(parents=True, exist_ok=True)

    jobs = [(v, y) for v in ("rain", "tmax", "tmin") for y in range(START[v], a.end + 1)]
    t0 = time.time()
    failures = []
    with ThreadPoolExecutor(a.workers) as ex:
        futs = {ex.submit(clip, raw_dir, clip_dir, lat_slice, lon_slice, v, y): (v, y) for v, y in jobs}
        done = 0
        for f in as_completed(futs):
            v, y = futs[f]
            done += 1
            try:
                status = f.result()
            except Exception as exc:  # noqa: BLE001
                status = f"FAIL {exc}"
                failures.append((v, y, str(exc)))
            if done % 15 == 0 or done == len(jobs) or status.startswith("FAIL") or status == "unpublished":
                print(f"[{done}/{len(jobs)} {time.time()-t0:.0f}s] {v} {y} {status}", flush=True)
    shutil.rmtree(raw_dir, ignore_errors=True)
    print(f"Finished {len(jobs)} jobs in {time.time()-t0:.1f}s; failures={len(failures)}", flush=True)
    if failures:
        for item in failures:
            print("  FAILED:", item, flush=True)
        sys.exit(1)

    # Verify no interior year gaps exist in clipped files
    gap_errors = []
    for v in ("rain", "tmax", "tmin"):
        present = sorted(int(p.stem.split("_")[1]) for p in clip_dir.glob(f"{v}_*.nc"))
        if not present:
            gap_errors.append(f"{v}: no clipped files found")
            continue
        expected = set(range(START[v], max(present) + 1))
        missing = sorted(expected - set(present))
        if missing:
            gap_errors.append(f"{v}: missing years {missing}")
    if gap_errors:
        print("ERROR: Incomplete year coverage:", flush=True)
        for msg in gap_errors:
            print(" ", msg, flush=True)
        sys.exit(1)


if __name__ == "__main__":
    main()
