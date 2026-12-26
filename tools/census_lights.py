"""Golden lights for a map: one light for every N people, where they live (2020 Census blocks, public domain).

python tools/census_lights.py <slug> <name> --states MO AR ... [--box W S E N] [--counties 05009 29203 ...] [--per 100] [--move LON0 LAT0 LON LAT]
    -> episodes/<slug>/geo/lights_<name>.npz: lon, lat (float32) and t (0-1: when the light comes on, outward from the big cities)

Along a curve that keeps neighbours together (Hilbert) a light stands at every N-th person, so any stretch of land has as many lights as it has
people, and each one lies in the block of the person it stands for. --move lays a place beside another one at the same scale (geo/make_sizes.py)."""
import argparse
import json
import math
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
CENSUS = ROOT / ".cache" / "census"


def hilbert(x: np.ndarray, y: np.ndarray, bits: int = 16) -> np.ndarray:
    """The place of each point along a Hilbert curve; x, y in 0-1."""
    n = 1 << bits
    x, y = (np.clip((v * n).astype(np.int64), 0, n - 1) for v in (x, y))
    d, s = np.zeros_like(x), n >> 1
    while s:
        rx, ry = ((x & s) > 0).astype(np.int64), ((y & s) > 0).astype(np.int64)
        d += s * s * ((3 * rx) ^ ry)
        flip = (ry == 0) & (rx == 1)
        x, y = np.where(flip, n - 1 - x, x), np.where(flip, n - 1 - y, y)
        x, y = np.where(ry == 0, y, x), np.where(ry == 0, x, y)
        s >>= 1
    return d


def main() -> None:
    a = argparse.ArgumentParser()
    a.add_argument("slug"), a.add_argument("name")
    a.add_argument("--states", nargs="+", required=True), a.add_argument("--box", nargs=4, type=float), a.add_argument("--counties", nargs="+")
    a.add_argument("--per", type=int, default=100), a.add_argument("--move", nargs=4, type=float), a.add_argument("--cities", type=int, default=60_000)
    a = a.parse_args()
    got = [np.load(CENSUS / f"blocks2020_{s.lower()}.npz") for s in a.states]
    lon, lat, pop, county = (np.concatenate([g[k] for g in got]).astype(t) for k, t in (("lon", "f8"), ("lat", "f8"), ("pop", "i8"), ("county", "i8")))
    keep = np.ones(len(pop), bool)
    if a.box:
        keep &= (lon > a.box[0]) & (lat > a.box[1]) & (lon < a.box[2]) & (lat < a.box[3])
    if a.counties:
        keep &= np.isin(county, [int(c) for c in a.counties])
    lon, lat, pop = lon[keep], lat[keep], pop[keep]
    span = max(np.ptp(lon), np.ptp(lat)) or 1
    way = np.argsort(hilbert((lon - lon.min()) / span, (lat - lat.min()) / span), kind="stable")
    lon, lat, pop = lon[way], lat[way], pop[way]
    whole = int(pop.sum())
    at = np.searchsorted(np.cumsum(pop), (np.arange(whole // a.per) + 0.5) * a.per)
    x, y = lon[at], lat[at]
    towns = [p for s in a.states for p in json.loads((CENSUS / f"places2020_{s.lower()}.json").read_text(encoding="utf-8")) if p[3] >= a.cities]
    towns = [p for p in towns if x.min() - 1 < p[1] < x.max() + 1 and y.min() - 1 < p[2] < y.max() + 1]
    if towns:  # outward from the cities; the last lights are those farthest from any of them
        k = math.cos(math.radians(float(y.mean())))
        far = np.min([np.hypot((x - p[1]) * k, y - p[2]) for p in towns], axis=0)
        t = far / max(np.percentile(far, 97), 1e-6)
    else:
        t = np.hypot(x - x.mean(), y - y.mean()); t /= t.max()
    t = np.clip(t + np.random.default_rng(7).normal(0, 0.05, len(t)), 0, 0.999)
    if a.move:
        x0, y0, x1, y1 = a.move
        x, y = x1 + (x - x0) * math.cos(math.radians(y0)) / math.cos(math.radians(y1)), y + (y1 - y0)
    out = ROOT / "episodes" / a.slug / "geo" / f"lights_{a.name}.npz"
    np.savez_compressed(out, lon=x.astype("f4"), lat=y.astype("f4"), t=t.astype("f2"), per=a.per, people=whole)
    print(f"{out.name}: {len(x):,} lights for {whole:,} people, {out.stat().st_size / 1e3:,.0f} KB, {len(towns)} cities")


if __name__ == "__main__":
    main()
