"""How flat is a US state? Our own measurement from USGS 3DEP elevation (2026-12-13).

    python tools/terrain_stats.py "West Virginia" Ohio [--res 0.001] [--thresholds 2,5,10]

Prints, per state, the share of its land area with a slope under each threshold, the mean slope and the median
elevation. Area-weighted (pixels shrink with latitude); Great Lakes and other Natural Earth lakes are left out.
The same --res must be used for every state in a comparison: slopes read lower on coarser grids.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from shapely.geometry import box
from shapely.ops import unary_union

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "pipeline"))
import dem  # noqa: E402
import geo  # noqa: E402


def state_geom(name: str):
    for props, g in geo.ne_geoms("ne_10m_admin_1_states_provinces"):
        if props.get("iso_a2") == "US" and props.get("name") == name:
            lakes = [lg for _, lg in geo.ne_geoms("ne_10m_lakes") if lg.intersects(box(*g.bounds))]
            return g.difference(unary_union(lakes)) if lakes else g
    raise SystemExit(f"no US state called {name!r} in Natural Earth admin-1")


def measure(name: str, res: float, thresholds: list[float]) -> dict:
    g = state_geom(name)
    w, s, e, n = g.bounds
    bbox = (w - 0.01, s - 0.01, e + 0.01, n + 0.01)
    z = dem.fetch(bbox, res)
    sl = dem.slope_deg(z, bbox, res)
    m = dem.rasterize(g, z.shape, bbox, res) & np.isfinite(z) & np.isfinite(sl)
    wgt = np.broadcast_to(np.cos(np.radians(dem.pixel_lats(z, bbox, res)))[:, None], z.shape)[m]
    sv = sl[m]
    return {"state": name, "pixels": int(m.sum()), "mean_slope": float(np.average(sv, weights=wgt)),
            "median_elev": float(np.median(z[m])),
            "under": {t: float(wgt[sv < t].sum() / wgt.sum()) for t in thresholds}}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("states", nargs="+")
    ap.add_argument("--res", type=float, default=0.001, help="pixel size in degrees (0.001 ~ 90-110 m)")
    ap.add_argument("--thresholds", default="2,5,10", help="slope thresholds in degrees")
    a = ap.parse_args()
    th = [float(x) for x in a.thresholds.split(",")]
    for name in a.states:
        r = measure(name, a.res, th)
        shares = "; ".join(f"under {t:g} deg {100 * v:.1f} %" for t, v in r["under"].items())
        print(f"{r['state']}: {r['pixels']:,} px at {a.res:g} deg | mean slope {r['mean_slope']:.1f} deg | {shares} | "
              f"median elevation {r['median_elev']:.0f} m")


if __name__ == "__main__":
    main()
