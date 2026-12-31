"""Assemble a self-contained state report HTML from state_template.html, narrative, config, outline, and results JSON.

Also prints the canonical landing-page summary metrics and cross-checks them
against `states.js` (if present in the repository root) so hand-maintained
catalog numbers cannot silently drift.

Usage:
    python analysis/page/build_state.py <results.json> <outline.json> <narrative.html> <config.json> <out.html>
"""
import datetime as dt_mod
import html as html_mod
import json
import math
import re
import sys
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

SEASON_DAYS = {"winter": 59, "premonsoon": 92, "monsoon": 122, "postmonsoon": 92}


def clean(o):
    if isinstance(o, float):
        return None if math.isnan(o) else round(o, 4)
    if isinstance(o, dict):
        return {k: clean(v) for k, v in o.items()}
    if isinstance(o, list):
        return [clean(v) for v in o]
    return o


def compute_catalog_metrics(results: dict) -> dict:
    """Derive comparable landing-page summary metrics directly from results JSON."""
    rs = {(r["season"], r["index"]): r for r in results["rain_summary"]}
    m_pr = rs[("monsoon", "prcptot")]
    m_cwd = rs[("monsoon", "cwd")]
    metrics = {
        "gridCells": int(results["meta"]["rain_cells"]),
        "monsoonChangePct": int(round(m_pr["cell_change"])),
        "monsoonSig": bool(m_pr["cell_trend_full"]["p"] < 0.05),
        "wetSpell": f"{round(m_cwd['cell_early'])} → {round(m_cwd['cell_recent'])} days",
    }
    if results.get("temp_summary"):
        ts = {(r["season"], r["index"]): r for r in results["temp_summary"]}
        e_num = r_num = wsum = 0.0
        for s, days in SEASON_DAYS.items():
            tx, tn = ts[(s, "tmax_mean")], ts[(s, "tmin_mean")]
            e_num += days * 0.5 * (tx["cell_early"] + tn["cell_early"])
            r_num += days * 0.5 * (tx["cell_recent"] + tn["cell_recent"])
            wsum += days
        dt = round((r_num - e_num) / wsum, 2)
        sign = "+" if dt > 0 else ("−" if dt < 0 else "")
        metrics["tempChangeC"] = dt
        metrics["tempChangeLabel"] = f"{sign}{abs(dt):.2f}°C"
    return metrics


def verify_states_js(repo_root: Path, slug: str, metrics: dict) -> None:
    """Verify matching entry in states.js hasn't drifted from computed metrics."""
    states_js = repo_root / "states.js"
    if not states_js.exists():
        return
    src = states_js.read_text(encoding="utf-8")
    m = re.search(rf'slug:\s*"{re.escape(slug)}"(.*?)\n  \}},', src, re.S)
    if not m:
        print(f"Note: slug '{slug}' not found in states.js yet.")
        return
    block = m.group(1)
    mismatches = []
    checks = [
        ("gridCells", rf"gridCells:\s*(\d+)", int),
        ("monsoonChangePct", rf"monsoonChangePct:\s*(-?\d+(?:\.\d+)?)", lambda s: int(round(float(s)))),
        ("monsoonSig", rf"monsoonSig:\s*(true|false)", lambda s: s == "true"),
        ("wetSpell", rf'wetSpell:\s*"([^"]+)"', str),
        ("tempChangeC", rf"tempChangeC:\s*(-?\d+(?:\.\d+)?)", float),
    ]
    for key, pat, cast in checks:
        if key not in metrics:
            continue
        found = re.search(pat, block)
        if not found:
            mismatches.append(f"{key}: missing in states.js (expected {metrics[key]!r})")
            continue
        actual = cast(found.group(1))
        expected = metrics[key]
        if isinstance(expected, float):
            ok = abs(actual - expected) <= 0.011
        else:
            ok = actual == expected
        if not ok:
            mismatches.append(f"{key}: states.js has {actual!r}, data has {expected!r}")
    if mismatches:
        print(f"ERROR: states.js entry for '{slug}' drifted from computed data:", file=sys.stderr)
        for msg in mismatches:
            print(" ", msg, file=sys.stderr)
        sys.exit(1)
    print(f"Verified states.js entry for '{slug}' matches computed data.")


def format_date(iso_str: str) -> str:
    if not iso_str:
        return ""
    d = dt_mod.date.fromisoformat(iso_str)
    return f"{d.day} {d.strftime('%b %Y')}"


def main():
    results_p, outline_p, narr_p, cfg_p, out_p = [Path(p) for p in sys.argv[1:6]]
    results = clean(json.loads(results_p.read_text(encoding="utf-8")))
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
    pub_iso = cfg.get("published", "")
    upd_iso = cfg.get("updated", pub_iso)
    og_dates = ""
    if pub_iso:
        og_dates += f'<meta property="article:published_time" content="{html_mod.escape(pub_iso, quote=True)}">\n'
    if upd_iso:
        og_dates += f'<meta property="article:modified_time" content="{html_mod.escape(upd_iso, quote=True)}">'
    dateline_parts = []
    if pub_iso:
        dateline_parts.append(f'<span>Published <time datetime="{html_mod.escape(pub_iso, quote=True)}">{format_date(pub_iso)}</time></span>')
    if upd_iso:
        dateline_parts.append(f'<span>Last updated <time datetime="{html_mod.escape(upd_iso, quote=True)}">{format_date(upd_iso)}</time></span>')
    dateline_html = (
        '<div class="dateline">' + '<span class="sep" aria-hidden="true">·</span>'.join(dateline_parts) + "</div>"
        if dateline_parts else ""
    )
    if dateline_html and "</header>" in narr:
        narr = narr.replace("</header>", f"  {dateline_html}\n</header>", 1)

    html = html.replace("__PAGE_TITLE__", html_mod.escape(cfg["pageTitle"], quote=True))
    html = html.replace("__OG_TITLE__", html_mod.escape(cfg["ogTitle"], quote=True))
    html = html.replace("__META_DESC__", html_mod.escape(cfg["metaDesc"], quote=True))
    html = html.replace("<!--OG_DATES-->", og_dates)
    html = html.replace("/*CONFIG*/", json.dumps(cfg, separators=(",", ":")))
    html = html.replace("/*DATA*/", json.dumps(results, separators=(",", ":")))
    html = html.replace("/*OUTLINE*/", json.dumps(outline, separators=(",", ":")))
    html = html.replace("<!--NARRATIVE-->", narr)

    out_p.parent.mkdir(parents=True, exist_ok=True)
    out_p.write_text(html, encoding="utf-8")
    print(f"Wrote {out_p} ({out_p.stat().st_size / 1e6:.2f} MB)")

    metrics = compute_catalog_metrics(results)
    print("Catalog metrics:", json.dumps(metrics, ensure_ascii=False))
    verify_states_js(here.parent.parent, out_p.parent.name, metrics)


if __name__ == "__main__":
    main()
