"""Build a lightweight, file://-friendly SVG map dataset (`india_map.js`) of Indian states and UTs.

Reads the cached DataMeet states GeoJSON (downloaded automatically if missing via
`fetch_boundary.load_states_gdf`), projects coordinates with a mid-latitude cos(lat)
aspect ratio, simplifies polygons while retaining every state and major island chain,
and writes `window.INDIA_MAP` to the repository root as `india_map.js`.

Usage:
    uv run python analysis/build_india_map.py
"""
import json
import math
from pathlib import Path

from fetch_boundary import load_states_gdf

# Normalize DataMeet spelling quirks to standard display names
NAME_MAP = {
    "Arunanchal Pradesh": "Arunachal Pradesh",
    "Dadara & Nagar Havelli": "Dadra & Nagar Haveli",
    "Andaman & Nicobar Island": "Andaman & Nicobar Islands",
    "NCT of Delhi": "Delhi",
}


def ring_to_path(coords, proj) -> str:
    pts = [proj(x, y) for x, y in coords]
    if len(pts) < 3:
        return ""
    # Drop consecutive identical rounded points
    cleaned = [pts[0]]
    for pt in pts[1:]:
        if pt != cleaned[-1]:
            cleaned.append(pt)
    if len(cleaned) < 3:
        return ""
    head = f"M{cleaned[0][0]:.1f},{cleaned[0][1]:.1f}"
    body = "".join(f"L{x:.1f},{y:.1f}" for x, y in cleaned[1:])
    return head + body + "Z"


def main():
    here = Path(__file__).parent
    repo_root = here.parent
    gdf = load_states_gdf(here / "_geo_cache")
    name_col = next(c for c in ("ST_NM", "st_nm", "NAME_1", "state", "name") if c in gdf.columns)
    if gdf.crs is None:
        gdf = gdf.set_crs("EPSG:4326")
    else:
        gdf = gdf.to_crs("EPSG:4326")

    minx, miny, maxx, maxy = gdf.total_bounds
    mid_lat = (miny + maxy) / 2.0
    cos_lat = math.cos(math.radians(mid_lat))

    # Project into a clean SVG canvas
    pad = 16.0
    target_h = 580.0
    scale = (target_h - 2 * pad) / (maxy - miny)
    canvas_w = round((maxx - minx) * cos_lat * scale + 2 * pad, 1)
    canvas_h = round(target_h, 1)

    def proj(lon: float, lat: float) -> tuple[float, float]:
        x = round(pad + (lon - minx) * cos_lat * scale, 1)
        y = round(pad + (maxy - lat) * scale, 1)
        return x, y

    features = []
    for _, row in gdf.iterrows():
        raw_name = str(row[name_col]).strip()
        name = NAME_MAP.get(raw_name, raw_name)
        geom = row.geometry
        if geom is None or geom.is_empty:
            continue

        polys = [geom] if geom.geom_type == "Polygon" else list(geom.geoms)
        polys.sort(key=lambda p: p.area, reverse=True)
        main_poly = polys[0]

        # Keep largest polygon plus any non-tiny islands (e.g. Andaman & Nicobar)
        kept = [p for i, p in enumerate(polys) if i == 0 or p.area >= 0.015]
        # Slightly finer simplification for very small states/UTs
        tol = 0.012 if main_poly.area < 0.25 else 0.038

        parts = []
        for p in kept:
            simp = p.simplify(tol, preserve_topology=True)
            if simp.is_empty:
                simp = p
            sub_polys = [simp] if simp.geom_type == "Polygon" else list(simp.geoms)
            for sp in sub_polys:
                d = ring_to_path(sp.exterior.coords, proj)
                if d:
                    parts.append(d)

        if not parts:
            continue

        rp = main_poly.representative_point()
        cx, cy = proj(rp.x, rp.y)
        features.append({
            "name": name,
            "d": "".join(parts),
            "cx": cx,
            "cy": cy,
        })

    features.sort(key=lambda f: f["name"])
    payload = {
        "viewBox": f"0 0 {canvas_w} {canvas_h}",
        "width": canvas_w,
        "height": canvas_h,
        "states": features,
    }

    out_path = repo_root / "india_map.js"
    header = (
        "/**\n"
        " * Simplified vector boundaries of Indian states and UTs for the homepage map.\n"
        " * Generated from DataMeet Maps via `uv run python analysis/build_india_map.py`.\n"
        " */\n"
    )
    out_path.write_text(
        header + "window.INDIA_MAP = " + json.dumps(payload, separators=(",", ":"), ensure_ascii=False) + ";\n",
        encoding="utf-8",
    )
    print(f"Wrote {out_path.name}: {len(features)} states/UTs, {out_path.stat().st_size / 1024:.1f} KB, viewBox={payload['viewBox']}")


if __name__ == "__main__":
    main()
