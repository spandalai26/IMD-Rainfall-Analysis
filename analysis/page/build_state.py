"""Assemble a self-contained state report HTML from state_template.html, narrative, config, outline, and results JSON.

Usage:
    python analysis/page/build_state.py <results.json> <outline.json> <narrative.html> <config.json> <out.html>
"""
import json
import math
import sys
from pathlib import Path


def clean(o):
    if isinstance(o, float):
        return None if math.isnan(o) else round(o, 4)
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [clean(v) for v in o]
    return o


def main():
    results_p, outline_p, narr_p, cfg_p, out_p = [Path(p) for p in sys.argv[1:6]]
    results = clean(json.loads(results_p.read_text(encoding="utf-8").replace("NaN", "null")))
    outline = json.loads(outline_p.read_text(encoding="utf-8"))
    narr = narr_p.read_text(encoding="utf-8")
    cfg = json.loads(cfg_p.read_text(encoding="utf-8"))

    # Auto-compute tight map bounds covering both outline and rain cells if not explicitly set
    if "mapBounds" not in cfg:
        lons = [pt[0] for ring in outline for pt in ring] + [c["lon"] for c in results["meta"]["rain_cell_list"]]
        lats = [pt[1] for ring in outline for pt in ring] + [c["lat"] for c in results["meta"]["rain_cell_list"]]
        cfg["mapBounds"] = {
            "lon0": round(min(lons) - 0.2, 2),
            "lon1": round(max(lons) + 0.2, 2),
            "lat0": round(min(lats) - 0.2, 2),
            "lat1": round(max(lats) + 0.2, 2),
        }

    here = Path(__file__).parent
    html = (here / "state_template.html").read_text(encoding="utf-8")
    html = html.replace("__PAGE_TITLE__", cfg["pageTitle"])
    html = html.replace("__OG_TITLE__", cfg["ogTitle"])
    html = html.replace("__META_DESC__", cfg["metaDesc"])
    html = html.replace("/*CONFIG*/", json.dumps(cfg, separators=(",", ":")))
    html = html.replace("/*DATA*/", json.dumps(results, separators=(",", ":")))
    html = html.replace("/*OUTLINE*/", json.dumps(outline, separators=(",", ":")))
    html = html.replace("<!--NARRATIVE-->", narr)

    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(html, encoding="utf-8")
    print(f"Wrote {out_p} ({out_p.stat().st_size / 1e6:.2f} MB)")


if __name__ == "__main__":
    main()
