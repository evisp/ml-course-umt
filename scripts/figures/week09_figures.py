#!/usr/bin/env python3
"""Figures for the Week 09 page on clustering.

    docs/04-representation-systems/week-09-clustering.md

    python scripts/figures/week09_figures.py

Writes a light and a dark SVG of each into
docs/assets/images/04-representation-systems/:

    w09-kmeans-steps   start, assign, move, repeat: k-means on three groups of points
    w09-scaling        the same customers clustered on raw numbers and on scaled ones
    w09-choose-k       what the silhouette measures, and the two guides on the wholesale clients
    w09-methods        k-means, Ward and DBSCAN on two shapes of data

w09-choose-k draws the wholesale numbers from the Week 09 notebook (log + scaled,
k-means with 20 restarts). The other figures use small synthetic data, because
the idea needs points you can see one by one; they say so on their face.

Every assignment and centre is computed here with scikit-learn or NumPy, not
sketched. Shares the palette and primitives of model_intuition_figures.py.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from sklearn.cluster import DBSCAN, AgglomerativeClustering, KMeans
from sklearn.datasets import make_blobs, make_moons
from sklearn.preprocessing import StandardScaler

import lecture_svg as L
from lecture_svg import line, rect
from model_intuition_figures import Axes, circle, document, fit_size, panel, polyline, text

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "assets" / "images" / "04-representation-systems"

# Three or four cluster colours per theme: slate, terracotta, and two quieter ones.
EXTRA = {
    "light": {"SKY": "#8fa9c8", "SAGE": "#6b8f71", "NOISE": "#b9b4ab"},
    "dark": {"SKY": "#5f7fa6", "SAGE": "#8fbf97", "NOISE": "#5b6472"},
}
THEME = {"name": "light"}


def colours():
    e = EXTRA[THEME["name"]]
    return [L.SLATE, L.ACCENT, e["SAGE"], e["SKY"]]


def noise_colour():
    return EXTRA[THEME["name"]]["NOISE"]


def dot(ax, x, y, fill, r=5.2):
    return circle(ax.X(x), ax.Y(y), r, fill, L.SURFACE, 1.4)


def centre(ax, x, y, fill, r=11):
    """A cluster centre: a ring with a cross, in the cluster's colour."""
    cx, cy = ax.X(x), ax.Y(y)
    return (circle(cx, cy, r, L.SURFACE, fill, 3.2)
            + line(cx - r * 0.55, cy, cx + r * 0.55, cy, fill, 2.6)
            + line(cx, cy - r * 0.55, cx, cy + r * 0.55, fill, 2.6))


def arrowhead(x1, y1, x2, y2, fill, size=10):
    """A small filled triangle at (x2, y2), pointing away from (x1, y1)."""
    a = np.arctan2(y2 - y1, x2 - x1)
    p = [(x2, y2),
         (x2 - size * np.cos(a - 0.45), y2 - size * np.sin(a - 0.45)),
         (x2 - size * np.cos(a + 0.45), y2 - size * np.sin(a + 0.45))]
    pts = " ".join(f"{x:.1f},{y:.1f}" for x, y in p)
    return f'<polygon points="{pts}" fill="{fill}" />'


# ---------------------------------------------------------------------------
# 1 · k-means, step by step
# ---------------------------------------------------------------------------


def kmeans_data():
    X, _ = make_blobs(n_samples=66, centers=[(-2.6, -1.6), (2.4, -1.4), (0.1, 2.5)],
                      cluster_std=0.85, random_state=4)
    # a poor start, on purpose, so that every centre has somewhere to move
    start = np.array([[0.2, -3.2], [3.8, 1.2], [-1.0, -0.4]])
    return X, start


def assign(X, C):
    return np.argmin(((X[:, None, :] - C[None, :, :]) ** 2).sum(-1), axis=1)


def fig_kmeans_steps():
    W, H = 1200, 460
    X, C0 = kmeans_data()
    lab1 = assign(X, C0)
    C1 = np.array([X[lab1 == k].mean(0) for k in range(3)])
    C, steps = C1, 1
    while True:
        lab = assign(X, C)
        new = np.array([X[lab == k].mean(0) for k in range(3)])
        steps += 1
        if np.allclose(new, C):
            break
        C = new
    final = assign(X, C)
    col = colours()
    xlim, ylim = (-5.2, 5.2), (-4.4, 5.0)

    body = [text(8, 30, "K-means, step by step", 23, L.INK, "bold"),
            text(8, 58, "Synthetic points in two dimensions. Each step uses only the step before it.",
                 18, L.MUTED)]
    m, gap = 8, 14
    pw = (W - 2 * m - 3 * gap) / 4
    ph = pw * (ylim[1] - ylim[0]) / (xlim[1] - xlim[0])
    top = 128
    titles = [("1 · Start", "three centres, placed at random"),
              ("2 · Assign", "each point to its nearest centre"),
              ("3 · Move", "each centre to the mean of its points"),
              (f"4 · Repeat", f"until nothing moves: {steps} rounds here")]
    for i, (t1, t2) in enumerate(titles):
        px = m + i * (pw + gap)
        ax = Axes(px + 10, top + 10, pw - 20, ph - 20, xlim, ylim)
        body.append(panel(px, top, pw, ph))
        body.append(text(px + 2, top - 40, t1, 20, L.INK, "bold"))
        body.append(text(px + 2, top - 14, t2, fit_size(t2, pw - 4, 16), L.MUTED))
        if i == 0:
            body += [dot(ax, a, b, L.LINE_STRONG) for a, b in X]
            body += [centre(ax, *c, col[k]) for k, c in enumerate(C0)]
        elif i == 1:
            body += [dot(ax, a, b, col[k]) for (a, b), k in zip(X, lab1)]
            body += [centre(ax, *c, col[k]) for k, c in enumerate(C0)]
        elif i == 2:
            body += [dot(ax, a, b, col[k]) for (a, b), k in zip(X, lab1)]
            for k in range(3):
                x1, y1, x2, y2 = ax.X(C0[k, 0]), ax.Y(C0[k, 1]), ax.X(C1[k, 0]), ax.Y(C1[k, 1])
                d = np.hypot(x2 - x1, y2 - y1)
                if d > 22:
                    ex, ey = x2 - (x2 - x1) / d * 14, y2 - (y2 - y1) / d * 14
                    body.append(line(x1, y1, ex, ey, L.INK, 2.4, dash="6 5"))
                    body.append(arrowhead(x1, y1, ex, ey, L.INK))
                body.append(circle(x1, y1, 8, "none", L.FAINT, 2.0))
            body += [centre(ax, *c, col[k]) for k, c in enumerate(C1)]
        else:
            body += [dot(ax, a, b, col[k]) for (a, b), k in zip(X, final)]
            body += [centre(ax, *c, col[k]) for k, c in enumerate(C)]
    y = top + ph + 40
    body.append(text(8, y, "K-means makes the total squared distance from points to their centres "
                     "(the inertia) smaller at every step.", 17, L.MUTED))
    body.append(text(8, y + 26, "A bad start can still end badly, so it is run from several starts and "
                     "the best result is kept.", 17, L.MUTED))
    return document(body, W, H, "K-means in four steps: start, assign, move, repeat")


# ---------------------------------------------------------------------------
# 2 · scaling decides what "close" means
# ---------------------------------------------------------------------------


def scaling_data():
    rng = np.random.default_rng(7)
    visits = np.concatenate([rng.normal(m, 0.8, 30) for m in (2, 6, 10)])
    spend = np.concatenate([rng.normal(m, 220, 30) for m in (1100, 1900, 1100)])
    return np.column_stack([visits, spend])


def fig_scaling():
    W, H = 1200, 520
    X = scaling_data()
    raw = KMeans(3, n_init=20, random_state=0).fit_predict(X)
    scaled = KMeans(3, n_init=20, random_state=0).fit_predict(StandardScaler().fit_transform(X))

    def order(labels, by):
        means = [X[labels == k, by].mean() for k in range(3)]
        rank = {k: r for r, k in enumerate(np.argsort(means))}
        return np.array([rank[k] for k in labels])

    raw, scaled = order(raw, 1), order(scaled, 0)
    col = colours()
    xlim, ylim = (0, 12.5), (300, 2700)
    body = [text(8, 30, "The same customers, two meanings of \"close\"", 23, L.INK, "bold"),
            text(8, 58, "Synthetic: 90 customers in three groups. Two of them differ only in how "
                 "often they visit.", 18, L.MUTED)]
    m, gap = 8, 40
    pw = (W - 2 * m - gap) / 2
    ph = 300
    top = 140
    panels = [("Raw numbers", "spend runs to thousands, visits to ten: spend decides", raw),
              ("Each column scaled", "both columns count equally: the three real groups appear", scaled)]
    for i, (t1, t2, labels) in enumerate(panels):
        px = m + i * (pw + gap)
        ax = Axes(px + 66, top + 14, pw - 86, ph - 64, xlim, ylim)
        body.append(panel(px, top, pw, ph))
        body.append(text(px + 2, top - 44, t1, 20, L.INK, "bold"))
        body.append(text(px + 2, top - 16, t2, fit_size(t2, pw - 4, 16), L.MUTED))
        for v in (500, 1500, 2500):
            body.append(line(ax.x, ax.Y(v), ax.x + ax.w, ax.Y(v), L.LINE, 1.2))
            body.append(text(ax.x - 10, ax.Y(v) + 6, f"€{v:,}", 14, L.MUTED, anchor="end"))
        for v in (0, 4, 8, 12):
            body.append(text(ax.X(v), ax.y + ax.h + 26, str(v), 14, L.MUTED, anchor="middle"))
        body.append(text(ax.x + ax.w / 2, ax.y + ax.h + 48, "visits per month", 15, L.MUTED,
                         anchor="middle"))
        body += [dot(ax, a, b, col[k], 6) for (a, b), k in zip(X, labels)]
    y = top + ph + 34
    body.append(text(8, y, "On the left, k-means cuts the customers into bands of spending: €300 "
                     "outweighs any difference in visits.", 17, L.MUTED))
    body.append(text(8, y + 26, "The algorithm is not wrong. It used the units it was given. Choosing "
                     "the scaling is choosing what \"similar\" means.", 17, L.MUTED))
    return document(body, W, H, "The same customers clustered on raw numbers and on scaled numbers")


# ---------------------------------------------------------------------------
# 3 · choosing k: what the silhouette measures, and two guides on real clients
# ---------------------------------------------------------------------------

# From the Week 09 notebook: wholesale clients, log + scaled, k-means with 20 restarts.
SILHOUETTE = {2: 0.290, 3: 0.259, 4: 0.188, 5: 0.192, 6: 0.193, 7: 0.198, 8: 0.196}
STABILITY = {2: 0.90, 3: 0.73, 4: 0.53, 5: 0.54, 6: 0.54}


def fig_choose_k():
    W, H = 1200, 560
    col = colours()
    body = [text(8, 30, "How many groups?", 23, L.INK, "bold"),
            text(8, 58, "Left: what the silhouette measures for one point (synthetic). "
                 "Right: two guides on the 440 wholesale clients.", 18, L.MUTED)]
    top, ph = 132, 300

    # left panel: one point, its own cluster and the nearest other one
    lw = 470
    body.append(panel(8, top, lw, ph))
    body.append(text(10, top - 44, "The silhouette of one point", 20, L.INK, "bold"))
    body.append(text(10, top - 16, "near its own group and far from the next: close to 1", 16, L.MUTED))
    rng = np.random.default_rng(2)
    A = rng.normal((0, 0), 0.55, (12, 2))
    B = rng.normal((3.6, 0.4), 0.55, (12, 2))
    ax = Axes(30, top + 20, lw - 44, ph - 40, (-1.8, 5.2), (-2.5, 2.3))
    p = np.array([0.55, -0.15])
    for q in A:
        body.append(line(ax.X(p[0]), ax.Y(p[1]), ax.X(q[0]), ax.Y(q[1]), col[0], 1.3, dash="3 4"))
    for q in B:
        body.append(line(ax.X(p[0]), ax.Y(p[1]), ax.X(q[0]), ax.Y(q[1]), col[1], 1.1, dash="3 4"))
    body += [dot(ax, a, b, col[0], 6) for a, b in A] + [dot(ax, a, b, col[1], 6) for a, b in B]
    body.append(circle(ax.X(p[0]), ax.Y(p[1]), 10, L.INK, L.SURFACE, 2.4))
    a = np.linalg.norm(A - p, axis=1).mean()
    b = np.linalg.norm(B - p, axis=1).mean()
    s = (b - a) / max(a, b)
    body.append(text(ax.X(-1.6), ax.Y(-2.05), f"a = {a:.1f}  mean distance to its own group", 15, col[0], "bold"))
    body.append(text(ax.X(-1.6), ax.Y(-2.35) + 4, f"b = {b:.1f}  mean distance to the nearest other group",
                     15, col[1], "bold"))
    body.append(text(8, top + ph + 34, f"s = (b − a) / max(a, b) = {s:.2f} for this point.", 16, L.MUTED))
    body.append(text(8, top + ph + 60, "A clustering's silhouette is the average over all points.", 16, L.MUTED))

    # right panel: silhouette and stability by k
    rx = lw + 40
    rw = W - rx - 8
    body.append(panel(rx, top, rw, ph))
    body.append(text(rx + 2, top - 44, "Wholesale clients, k from 2 to 8", 20, L.INK, "bold"))
    body.append(text(rx + 2, top - 16, "both guides prefer two groups", 16, L.MUTED))
    ax = Axes(rx + 64, top + 24, rw - 96, ph - 74, (1.6, 8.4), (0, 1))
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        body.append(line(ax.x, ax.Y(v), ax.x + ax.w, ax.Y(v), L.LINE, 1.2))
        body.append(text(ax.x - 10, ax.Y(v) + 6, f"{v:.2f}", 14, L.MUTED, anchor="end"))
    for k in range(2, 9):
        body.append(text(ax.X(k), ax.y + ax.h + 26, str(k), 14, L.MUTED, anchor="middle"))
    body.append(text(ax.x + ax.w / 2, ax.y + ax.h + 48, "number of groups, k", 15, L.MUTED, anchor="middle"))
    body.append(rect(ax.X(3.6), ax.y, ax.X(4.4) - ax.X(3.6), ax.h, L.ACCENT_TINT))
    body.append(text(ax.X(4), ax.y + 20, "our choice", 14, L.ACCENT, "bold", anchor="middle"))
    for series, colour, name, label_k in ((STABILITY, col[0], "stability", 3),
                                          (SILHOUETTE, col[1], "silhouette", 6)):
        pts = [(ax.X(k), ax.Y(v)) for k, v in series.items()]
        body.append(polyline(pts, colour, 3.4))
        body += [circle(x, y, 6, colour, L.SURFACE, 1.6) for x, y in pts]
        lx, ly = ax.X(label_k), ax.Y(series[label_k])
        body.append(text(lx + 10, ly - 14, name, 16, colour, "bold"))
    body.append(text(rx, top + ph + 34, "Two groups: the safest answer, and the least useful one.", 16, L.MUTED))
    body.append(text(rx, top + ph + 60, "Four: more to act on, less stable. A choice you have to argue.", 16, L.MUTED))
    return document(body, W, H, "The silhouette of one point, and silhouette and stability by k "
                    "for the wholesale clients")


# ---------------------------------------------------------------------------
# 4 · three methods, two shapes
# ---------------------------------------------------------------------------


def fig_methods():
    W, H = 1200, 790
    blobs, _ = make_blobs(n_samples=[70, 70, 24], centers=[(-2.2, 0.2), (1.8, 1.6), (1.6, -2.2)],
                          cluster_std=[0.55, 0.55, 1.15], random_state=3)
    moons, _ = make_moons(n_samples=160, noise=0.07, random_state=1)
    moons = moons * 2.4 - np.array([1.2, 0.6])
    shapes = [("Round groups, one of them spread out", blobs, 3, 0.55),
              ("Two curved shapes", moons, 2, 0.45)]
    methods = ["K-means", "Hierarchical (Ward)", "DBSCAN"]
    col = colours()
    lim = (-4.4, 4.6), (-5.6, 3.6)

    body = [text(8, 30, "Three methods, two shapes of data", 23, L.INK, "bold"),
            text(8, 58, "Synthetic points. Hollow grey points are the ones DBSCAN calls noise.",
                 18, L.MUTED)]
    m, gap, left = 8, 14, 196
    pw = (W - left - 2 * gap - m) / 3
    ph = 250
    top = 116
    for j, name in enumerate(methods):
        body.append(text(left + j * (pw + gap) + pw / 2, top - 14, name, 19, L.INK, "bold", anchor="middle"))
    for i, (title, X, k, eps) in enumerate(shapes):
        y0 = top + i * (ph + 52)
        words = title.split(", ")
        body.append(text(m, y0 + ph / 2 - 6, words[0] + ("," if len(words) > 1 else ""), 16, L.INK, "bold"))
        if len(words) > 1:
            body.append(text(m, y0 + ph / 2 + 18, words[1], 16, L.INK, "bold"))
        labels = [KMeans(k, n_init=20, random_state=0).fit_predict(X),
                  AgglomerativeClustering(k, linkage="ward").fit_predict(X),
                  DBSCAN(eps=eps, min_samples=5).fit_predict(X)]
        for j, lab in enumerate(labels):
            px = left + j * (pw + gap)
            body.append(panel(px, y0, pw, ph))
            ax = Axes(px + 10, y0 + 10, pw - 20, ph - 20, *lim)
            for (a, b), c in zip(X, lab):
                if c == -1:
                    body.append(circle(ax.X(a), ax.Y(b), 4.6, "none", noise_colour(), 1.8))
                else:
                    body.append(dot(ax, a, b, col[c % 4], 4.6))
            found = lab.max() + 1
            noise = int((lab == -1).sum())
            note = f"{found} groups" + (f", {noise} noise" if j == 2 else "")
            body.append(text(px + pw - 4, y0 + ph + 24, note, 15, L.MUTED, anchor="end"))
    y = top + 2 * ph + 52 + 74
    body.append(text(8, y, "K-means and Ward look for round groups. DBSCAN follows dense regions of "
                     "any shape, and leaves sparse points out.", 17, L.MUTED))
    body.append(text(8, y + 26, "No method wins on both. On real customers, one continuous cloud, "
                     "DBSCAN often finds almost nothing.", 17, L.MUTED))
    return document(body, W, H, "K-means, Ward and DBSCAN on round groups and on two curved shapes")


FIGURES = {
    "w09-kmeans-steps": fig_kmeans_steps,
    "w09-scaling": fig_scaling,
    "w09-choose-k": fig_choose_k,
    "w09-methods": fig_methods,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    for name, build in FIGURES.items():
        if args.only and name not in args.only:
            continue
        for theme in ("light", "dark"):
            L.set_theme(theme)
            THEME["name"] = theme
            svg = build()
            path = out / f"{name}-{theme}.svg"
            path.write_text(svg, encoding="utf-8")
            print(f"wrote {path.name}  ({len(svg.encode()) / 1024:.0f} KB)")
    L.set_theme("light")
    THEME["name"] = "light"


if __name__ == "__main__":
    main()
