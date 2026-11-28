"""Download an Indian state's boundary from DataMeet maps and emit GeoJSON + simplified outline JSON.

Usage:
    python analysis/fetch_boundary.py "Himachal Pradesh" himachal
"""
import json
import sys
from pathlib import Path

import geopandas as gpd
import requests

GEOJSON_URL = "https://raw.githubusercontent.com/datameet/maps/master/website/docs/data/geojson/states.geojson"
SHP_BASE = "https://raw.githubusercontent.com/datameet/maps/master/States/"


def load_states_gdf(cache_dir: Path) -> gpd.GeoDataFrame:
    cache_dir.mkdir(parents=True, exist_ok=True)
    gj = cache_dir / "datameet_states.geojson"
    if not gj.exists():
        r = requests.get(GEOJSON_URL, timeout=60)
        if r.ok:
            gj.write_bytes(r.content)
        else:
            # Fallback to Admin2 shapefile components
            for ext in ("shp", "shx", "dbf", "prj"):
                p = cache_dir / f"Admin2.{ext}"
                if not p.exists():
                    rr = requests.get(f"{SHP_BASE}Admin2.{ext}", timeout=60)
                    rr.raise_for_status()
                    p.write_bytes(rr.content)
            return gpd.read_file(cache_dir / "Admin2.shp")
    return gpd.read_file(gj)


def main():
    state_name = sys.argv[1]
    slug = sys.argv[2]
    here = Path(__file__).parent
    gdf = load_states_gdf(here / "_geo_cache")
    name_col = next(c for c in ("ST_NM", "st_nm", "NAME_1", "state", "name") if c in gdf.columns)
    sub = gdf[gdf[name_col].str.lower() == state_name.lower()].copy()
    if sub.empty:
        print("Available states:", sorted(gdf[name_col].dropna().unique()))
        sys.exit(1)
    if sub.crs is None:
        sub = sub.set_crs("EPSG:4326")
    else:
        sub = sub.to_crs("EPSG:4326")

    out_gj = here / f"{slug}.geojson"
    sub[[name_col, "geometry"]].rename(columns={name_col: "ST_NM"}).to_file(out_gj, driver="GeoJSON")

    poly = sub.geometry.union_all()
    simp = poly.simplify(0.015, preserve_topology=True)
    polys = [simp] if simp.geom_type == "Polygon" else list(simp.geoms)
    rings = [[[round(x, 3), round(y, 3)] for x, y in p.exterior.coords] for p in polys]
    out_outline = here / f"{slug}_outline.json"
    out_outline.write_text(json.dumps(rings))

    minx, miny, maxx, maxy = poly.bounds
    print(f"Saved {out_gj.name} and {out_outline.name} ({sum(len(r) for r in rings)} vertices)")
    print(f"Bounds: lon {minx:.3f}..{maxx:.3f}, lat {miny:.3f}..{maxy:.3f}")


if __name__ == "__main__":
    main()
