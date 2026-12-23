#!/usr/bin/env python3
"""Figures for the Week 11 page on unlabeled data in a real city.

    docs/04-representation-systems/week-11-unlabeled-data.md

    python scripts/figures/week11_figures.py --data ../ml-course-labs/data/raw/athens/listings.csv.gz

Writes a light and a dark SVG of each into
docs/assets/images/04-representation-systems/:

    w11-isolation   why an unusual point is isolated in a few random cuts and a typical one is not
    w11-segments    the four kinds of listing on the map of Athens
    w11-unusual     price against guests: what the isolation forest flags, and what a simple rule finds

w11-isolation uses synthetic points. The other two use the Inside Airbnb Athens
listings of 22 September 2026, with the same columns, k-means and isolation
forest as the Week 11 notebook.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

import lecture_svg as L
from lecture_svg import line, rect
from model_intuition_figures import Axes, circle, document, panel, text

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "assets" / "images" / "04-representation-systems"
DATA = ROOT.parent / "ml-course-labs" / "data" / "raw" / "athens" / "listings.csv.gz"
THEME = {"name": "light"}
FOUR = {"light": ["#3d5a80", "#c05d3e", "#6b8f71", "#d1a03b"],
        "dark": ["#8fb0d4", "#e0855f", "#8fbf97", "#e3bb5f"]}
BACKGROUND = {"light": "#d9d4ca", "dark": "#3a404a"}


def dots(points, r, fill, opacity=None):
    """Many small dots as one path of tiny squares: far smaller than one element per dot."""
    w = round(2 * r * 0.9, 1)
    d = "".join(f"M{x - w / 2:.0f} {y - w / 2:.0f}h{w}v{w}h-{w}z" for x, y in points)
    extra = f' opacity="{opacity}"' if opacity is not None else ""
    return f'<path d="{d}" fill="{fill}"{extra} />'


def four():
    return FOUR[THEME["name"]]


def background():
    return BACKGROUND[THEME["name"]]


# ---------------------------------------------------------------------------
# data: the notebook's load function, columns, segments and forest
# ---------------------------------------------------------------------------

_CACHE = {}


def athens(path: Path):
    if _CACHE:
        return _CACHE
    raw = pd.read_csv(path, low_memory=False)
    d = pd.DataFrame({"latitude": raw["latitude"], "longitude": raw["longitude"],
                      "accommodates": raw["accommodates"], "bedrooms": raw["bedrooms"]})
    d["price"] = raw["price"].str.replace(r"[^\d.]", "", regex=True).astype(float)
    baths = raw["bathrooms_text"].fillna("").str.lower()
    d["bathrooms"] = np.where(baths.str.contains("half"), 0.5, baths.str.extract(r"([\d.]+)")[0].astype(float))
    d["amenities"] = raw["amenities"].fillna("[]").apply(json.loads).apply(len)
    d["minimum_nights"] = raw["minimum_nights"]
    d["reviews"] = raw["number_of_reviews"]
    d["days_available"] = raw["availability_365"]
    d["booked_nights"] = raw["estimated_occupancy_l365d"]
    d["host_listings"] = raw["calculated_host_listings_count"]
    d = d[d["price"].notna()].reset_index(drop=True)
    table = pd.DataFrame({
        "log_price": np.log(d["price"]), "accommodates": d["accommodates"], "bedrooms": d["bedrooms"],
        "bathrooms": d["bathrooms"], "amenities": d["amenities"],
        "log_minimum_nights": np.log(d["minimum_nights"]), "log_reviews": np.log1p(d["reviews"]),
        "days_available": d["days_available"], "log_host_listings": np.log(d["host_listings"]),
        "booked_nights": d["booked_nights"]})
    table = table.fillna(table.median())
    Z = StandardScaler().fit_transform(table)
    labels = KMeans(n_clusters=4, n_init=10, random_state=0).fit_predict(Z)
    order = pd.Series(labels).value_counts().index
    d["segment"] = pd.Series(labels).map({old: new for new, old in enumerate(order)})
    forest = IsolationForest(n_estimators=300, contamination=0.01, random_state=0).fit(Z)
    d["flagged"] = forest.predict(Z) == -1
    d["rule"] = (d["price"] > 3000) & (d["accommodates"] <= 4)
    _CACHE["d"] = d
    return _CACHE


# ---------------------------------------------------------------------------
# 1 · isolation: few cuts for the unusual, many for the typical
# ---------------------------------------------------------------------------


def isolate(P, target, rng, lim):
    """Random axis-aligned cuts until `target` is alone. Returns the cuts and the final box."""
    box = [list(lim[0]), list(lim[1])]
    inside = np.ones(len(P), bool)
    cuts = []
    while inside.sum() > 1:
        f = rng.integers(2)
        lo, hi = P[inside, f].min(), P[inside, f].max()
        if hi - lo < 1e-9:
            break
        v = rng.uniform(lo, hi)
        cuts.append((f, v, [list(box[0]), list(box[1])]))
        if P[target, f] < v:
            box[f][1] = v
            inside &= P[:, f] < v
        else:
            box[f][0] = v
            inside &= P[:, f] >= v
    return cuts, box


def fig_isolation(_):
    W, H = 1200, 520
    rng = np.random.default_rng(3)
    P = rng.normal((0, 0), 1.0, (60, 2))
    P = np.vstack([P, [[3.6, 2.9]]])
    odd, typical = len(P) - 1, int(np.argmin(np.linalg.norm(P - P.mean(0), axis=1)))
    lim = ((-3.4, 4.4), (-3.0, 3.8))
    # average number of cuts over many random trees, for the two points
    def mean_cuts(t, trees=300):
        r = np.random.default_rng(10)
        return np.mean([len(isolate(P, t, r, lim)[0]) for _ in range(trees)])
    avg_odd, avg_typ = mean_cuts(odd), mean_cuts(typical)

    body = [text(8, 30, "How an isolation forest finds the unusual", 23, L.INK, "bold"),
            text(8, 58, "Synthetic points. Cut the space at random, again and again, until one point "
                 "is alone. Count the cuts.", 18, L.MUTED)]
    top, ph, gap = 128, 300, 40
    pw = (W - 16 - gap) / 2
    for i, (target, title, avg, seed) in enumerate([
            (odd, "An unusual point", avg_odd, 1), (typical, "A typical point", avg_typ, 4)]):
        x = 8 + i * (pw + gap)
        cuts, box = isolate(P, target, np.random.default_rng(seed), lim)
        body.append(panel(x, top, pw, ph))
        body.append(text(x + 2, top - 44, title, 20, L.INK, "bold"))
        word = "cut" if len(cuts) == 1 else "cuts"
        body.append(text(x + 2, top - 16, f"alone after {len(cuts)} {word} in this tree; "
                         f"{avg:.1f} on average over 300 trees", 16, L.MUTED))
        ax = Axes(x + 12, top + 12, pw - 24, ph - 24, *lim)
        (bx0, bx1), (by0, by1) = box
        body.append(rect(ax.X(bx0), ax.Y(by1), ax.X(bx1) - ax.X(bx0), ax.Y(by0) - ax.Y(by1),
                         L.ACCENT_TINT))
        for k, (f, v, b) in enumerate(cuts):
            (x0, x1), (y0, y1) = b
            shade = L.ACCENT if k == len(cuts) - 1 else L.LINE_STRONG
            if f == 0:
                body.append(line(ax.X(v), ax.Y(y0), ax.X(v), ax.Y(y1), shade, 1.8))
            else:
                body.append(line(ax.X(x0), ax.Y(v), ax.X(x1), ax.Y(v), shade, 1.8))
        for j, (a, b) in enumerate(P):
            if j == target:
                continue
            body.append(circle(ax.X(a), ax.Y(b), 5, L.SLATE, L.SURFACE, 1.3))
        body.append(circle(ax.X(P[target, 0]), ax.Y(P[target, 1]), 8, L.ACCENT, L.SURFACE, 2))
    body.append(text(8, top + ph + 36, "Fewer cuts on average means more unusual. Averaging over hundreds of "
                     "random trees means no lucky cut decides.", 17, L.MUTED))
    body.append(text(8, top + ph + 62, "It needs no labels and no idea of what \"unusual\" looks like, only "
                     "that unusual rows are few and different.", 17, L.MUTED))
    return document(body, W, H, "An unusual point isolated after a few random cuts, and a typical point "
                    "after many")


# ---------------------------------------------------------------------------
# 2 · the four kinds of listing on the map
# ---------------------------------------------------------------------------

NAMES = ["Quiet listings of big operators", "Busy, well-run flats", "Occasional hosts", "Large homes"]


def fig_segments(data):
    W, H = 1200, 520
    d = data["d"]
    lon, lat = (d["longitude"].quantile([0.01, 0.99]).to_numpy(), d["latitude"].quantile([0.01, 0.99]).to_numpy())
    within = d["longitude"].between(*lon) & d["latitude"].between(*lat)
    sample = d[within].sample(n=4000, random_state=0)
    body = [text(8, 30, "Four kinds of listing, all over the city", 23, L.INK, "bold"),
            text(8, 58, "Athens, 22 September 2026. Each map: one kind in colour, the others in grey "
                 "(4,000 listings drawn).", 18, L.MUTED)]
    top, gap = 128, 16
    pw = (W - 16 - 3 * gap) / 4
    ph = 330
    for s in range(4):
        x = 8 + s * (pw + gap)
        body.append(panel(x, top, pw, ph))
        count = int((d["segment"] == s).sum())
        body.append(text(x + 2, top - 40, NAMES[s], 17, L.INK, "bold"))
        body.append(text(x + 2, top - 16, f"{count:,} listings", 15, L.MUTED))
        # one degree of longitude is about 0.79 of a degree of latitude at Athens
        span_lon, span_lat = (lon[1] - lon[0]) * 0.79, lat[1] - lat[0]
        scale = min((pw - 40) / span_lon, (ph - 40) / span_lat)
        cx, cy = x + pw / 2, top + ph / 2
        def X(v):
            return cx + (v - lon.mean()) * 0.79 * scale
        def Y(v):
            return cy - (v - lat.mean()) * scale
        grey = sample[sample["segment"] != s]
        mine = sample[sample["segment"] == s]
        body.append(dots([(X(a), Y(b)) for a, b in zip(grey["longitude"], grey["latitude"])], 1.6, background()))
        body.append(dots([(X(a), Y(b)) for a, b in zip(mine["longitude"], mine["latitude"])], 1.9, four()[s]))
    body.append(text(8, top + ph + 38, "Busy flats and large homes crowd the historic centre; occasional hosts "
                     "spread into the residential north and east.", 17, L.MUTED))
    return document(body, W, H, "The four kinds of Airbnb listing in Athens, each drawn on the map of the city")


# ---------------------------------------------------------------------------
# 3 · what the forest flags, and what a rule finds
# ---------------------------------------------------------------------------


def fig_unusual(data):
    W, H = 1200, 560
    d = data["d"]
    rng = np.random.default_rng(0)
    jitter = rng.uniform(-0.28, 0.28, len(d))
    body = [text(8, 30, "Unusual, two ways", 23, L.INK, "bold"),
            text(8, 58, "Every priced listing in Athens: price per night against the number of guests "
                 "(log scale).", 18, L.MUTED)]
    top, ph = 96, 360
    body.append(panel(8, top, W - 16, ph))
    ax = Axes(100, top + 20, W - 470, ph - 76, (0.3, 16.7), (1.0, 4.8))
    for v, lab in ((1, "€10"), (2, "€100"), (3, "€1,000"), (4, "€10,000")):
        body.append(line(ax.x, ax.Y(v), ax.x + ax.w, ax.Y(v), L.LINE, 1.2))
        body.append(text(ax.x - 12, ax.Y(v) + 6, lab, 14, L.MUTED, anchor="end"))
    for g in (1, 4, 8, 12, 16):
        body.append(text(ax.X(g), ax.y + ax.h + 26, str(g), 14, L.MUTED, anchor="middle"))
    body.append(text(ax.x + ax.w / 2, ax.y + ax.h + 48, "guests", 15, L.MUTED, anchor="middle"))
    logp = np.log10(d["price"].to_numpy())
    guests = d["accommodates"].to_numpy() + jitter
    plain = ~(d["flagged"] | d["rule"]).to_numpy()
    idx = np.flatnonzero(plain)
    idx = rng.choice(idx, 7000, replace=False)
    body.append(dots([(ax.X(guests[i]), ax.Y(logp[i])) for i in idx], 2.2, background()))
    for i in np.flatnonzero(d["flagged"].to_numpy()):
        body.append(circle(ax.X(guests[i]), ax.Y(logp[i]), 5, L.ACCENT, L.SURFACE, 1.2))
    for i in np.flatnonzero(d["rule"].to_numpy()):
        body.append(circle(ax.X(guests[i]), ax.Y(logp[i]), 7.5, "none", L.SLATE, 2.6))
    lx = ax.x + ax.w + 40
    flagged, rule = int(d["flagged"].sum()), int(d["rule"].sum())
    caught = int((d["flagged"] & d["rule"]).sum())
    body.append(circle(lx, top + 50, 6, L.ACCENT, L.SURFACE, 1.2))
    body.append(text(lx + 16, top + 56, f"forest: {flagged} flagged", 16, L.INK, "bold"))
    body.append(text(lx + 16, top + 80, "unusual in combination:", 15, L.MUTED))
    body.append(text(lx + 16, top + 100, "villas, whole buildings,", 15, L.MUTED))
    body.append(text(lx + 16, top + 120, "very cheap rooms", 15, L.MUTED))
    body.append(circle(lx, top + 160, 7.5, "none", L.SLATE, 2.6))
    body.append(text(lx + 16, top + 166, f"a rule: {rule} broken", 16, L.INK, "bold"))
    body.append(text(lx + 16, top + 190, "over €3,000 a night for", 15, L.MUTED))
    body.append(text(lx + 16, top + 210, "at most four guests;", 15, L.MUTED))
    body.append(text(lx + 16, top + 230, f"the forest flagged {caught}", 15, L.MUTED))
    body.append(text(8, top + ph + 36, "The forest finds rows that are odd across many columns at once. A flat "
                     "normal in nine columns", 17, L.MUTED))
    body.append(text(8, top + ph + 62, "and absurd in one slips through, so plain rules for impossible values "
                     "still belong beside it.", 17, L.MUTED))
    return document(body, W, H, "Athens listings, price against guests, with the listings flagged by an isolation "
                    "forest and those broken by a simple price rule")


FIGURES = {
    "w11-isolation": fig_isolation,
    "w11-segments": fig_segments,
    "w11-unusual": fig_unusual,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--data", default=str(DATA))
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    data = athens(Path(args.data))
    for name, build in FIGURES.items():
        if args.only and name not in args.only:
            continue
        for theme in ("light", "dark"):
            L.set_theme(theme)
            THEME["name"] = theme
            svg = build(data)
            path = out / f"{name}-{theme}.svg"
            path.write_text(svg, encoding="utf-8")
            print(f"wrote {path.name}  ({len(svg.encode()) / 1024:.0f} KB)")
    L.set_theme("light")
    THEME["name"] = "light"


if __name__ == "__main__":
    main()
