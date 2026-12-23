#!/usr/bin/env python3
"""Figures for the Week 10 page on dimensionality reduction.

    docs/04-representation-systems/week-10-dimensionality-reduction.md

    python scripts/figures/week10_figures.py --data ../ml-course-labs/data/raw/fashion

Writes a light and a dark SVG of each into
docs/assets/images/04-representation-systems/:

    w10-pca-idea     two related measurements, the two directions PCA finds, and the points kept as one number
    w10-variance     how much of 784 pixels a few components keep (Fashion-MNIST)
    w10-components   the average picture and the first six components, drawn as pictures
    w10-rebuild      six pictures rebuilt from 2, 10, 50 and 150 numbers
    w10-maps         the same clusters on the first two components and on a t-SNE map, a picture at each centre

All but w10-pca-idea use the 10,000 Fashion-MNIST test images, with the same PCA
and the same k-means (10 clusters on 50 components, seeds as in the Week 10
notebook). Pictures are embedded as small PNGs, so each SVG stands alone.
"""

from __future__ import annotations

import argparse
import base64
import gzip
import io
from pathlib import Path

import numpy as np
from PIL import Image
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA
from sklearn.manifold import TSNE

import lecture_svg as L
from lecture_svg import line, rect
from model_intuition_figures import Axes, circle, document, panel, polyline, text

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "assets" / "images" / "04-representation-systems"
DATA = ROOT.parent / "ml-course-labs" / "data" / "raw" / "fashion"
THEME = {"name": "light"}

# ten cluster colours that hold up on both page colours
TEN = {
    "light": ["#3d5a80", "#c05d3e", "#6b8f71", "#d1a03b", "#8a5a9e", "#4f9fb0", "#b5617d", "#7c6a55", "#9aa33f", "#5f636d"],
    "dark": ["#8fb0d4", "#e0855f", "#8fbf97", "#e3bb5f", "#b88fcb", "#7cc3d3", "#d98aa6", "#b39d82", "#c3cc6a", "#a8abb4"],
}


def ten():
    return TEN[THEME["name"]]


# ---------------------------------------------------------------------------
# data, computed once
# ---------------------------------------------------------------------------

_CACHE = {}


def fashion(data_dir: Path):
    if "X" not in _CACHE:
        with gzip.open(data_dir / "t10k-images-idx3-ubyte.gz") as f:
            X = np.frombuffer(f.read(), np.uint8, offset=16).reshape(-1, 784) / 255.0
        full = PCA(random_state=0).fit(X)
        reducer = PCA(n_components=50, random_state=0).fit(X)
        Z = reducer.transform(X)
        km = KMeans(n_clusters=10, n_init=10, random_state=0).fit(Z)
        order = np.argsort(-np.bincount(km.labels_))
        renumber = {old: new for new, old in enumerate(order)}
        cluster = np.array([renumber[c] for c in km.labels_])
        centres = km.cluster_centers_[order]
        sample = np.random.default_rng(1).choice(len(X), 3000, replace=False)
        tsne = TSNE(n_components=2, perplexity=30, init="pca", random_state=0).fit_transform(Z[sample])
        _CACHE.update(X=X, full=full, reducer=reducer, Z=Z, cluster=cluster, centres=centres,
                      sample=sample, tsne=tsne)
    return _CACHE


def png(array, colour_map, scale=4):
    """A 28 x 28 array as an upscaled PNG data URI (nearest neighbour, so pixels stay sharp)."""
    rgb = colour_map(array.reshape(28, 28))
    image = Image.fromarray(rgb.astype(np.uint8), "RGB").resize((28 * scale, 28 * scale), Image.NEAREST)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buffer.getvalue()).decode()


def hex_rgb(h):
    h = h.lstrip("#")
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=float)


def grey_map(a):
    """Bright pixels dark, as the pictures are usually shown: white background, dark garment."""
    v = 255 - np.clip(a, 0, 1) * 235
    return np.stack([v, v, v], axis=-1)


def diverging_map(a):
    """Negative weights slate, positive terracotta, zero the panel colour."""
    limit = np.abs(a).max() or 1
    t = np.clip(a / limit, -1, 1)[..., None]
    mid, neg, pos = hex_rgb(L.SURFACE), hex_rgb(L.SLATE), hex_rgb(L.ACCENT)
    return np.where(t < 0, mid + (neg - mid) * (-t), mid + (pos - mid) * t)


def picture(x, y, size, uri, frame=None, sw=2.6):
    out = []
    if frame:
        out.append(rect(x - 3, y - 3, size + 6, size + 6, L.SURFACE, frame, r=5, sw=sw))
    out.append(f'<image x="{x:.1f}" y="{y:.1f}" width="{size:.1f}" height="{size:.1f}" '
               f'href="{uri}" preserveAspectRatio="none" style="image-rendering:pixelated" />')
    return "".join(out)


# ---------------------------------------------------------------------------
# 1 · the idea: two related measurements, two directions
# ---------------------------------------------------------------------------


def fig_pca_idea(_):
    W, H = 1200, 470
    rng = np.random.default_rng(5)
    t = rng.normal(0, 1.0, 70)
    P = np.column_stack([t * 1.6 + rng.normal(0, 0.38, 70), t * 1.05 + rng.normal(0, 0.38, 70)])
    pca = PCA(2).fit(P)
    mean = pca.mean_
    d1, d2 = pca.components_
    s1, s2 = np.sqrt(pca.explained_variance_)
    share = pca.explained_variance_ratio_
    body = [text(8, 30, "What PCA finds", 23, L.INK, "bold"),
            text(8, 58, "Synthetic: 70 garments, two measurements that rise together "
                 "(length and width, in standard units).", 18, L.MUTED)]
    top, ph = 120, 280
    lw = 560
    body.append(panel(8, top, lw, ph))
    body.append(text(10, top - 16, "Two columns, and the two directions of the cloud", 19, L.INK, "bold"))
    ax = Axes(40, top + 16, lw - 64, ph - 32, (-4.6, 4.6), (-3.0, 3.0))
    proj = mean + np.outer((P - mean) @ d1, d1)
    for (a, b), (c, d) in zip(P, proj):
        body.append(line(ax.X(a), ax.Y(b), ax.X(c), ax.Y(d), L.LINE_STRONG, 1.2))
    body += [circle(ax.X(a), ax.Y(b), 5.2, L.SLATE, L.SURFACE, 1.4) for a, b in P]
    for d, s, colour, name in ((d1, s1, L.ACCENT, "direction 1"), (d2, s2, L.INK, "direction 2")):
        x0, y0 = ax.X(mean[0] - d[0] * 2.2 * s), ax.Y(mean[1] - d[1] * 2.2 * s)
        x1, y1 = ax.X(mean[0] + d[0] * 2.2 * s), ax.Y(mean[1] + d[1] * 2.2 * s)
        body.append(line(x0, y0, x1, y1, colour, 3.4))
    lx, ly = 26, top + 30
    body.append(line(lx, ly - 5, lx + 26, ly - 5, L.ACCENT, 3.4))
    body.append(text(lx + 34, ly, f"direction 1 · {share[0]:.0%} of the spread", 16, L.ACCENT, "bold"))
    body.append(line(lx, ly + 21, lx + 26, ly + 21, L.INK, 3.4))
    body.append(text(lx + 34, ly + 26, f"direction 2 · {share[1]:.0%}", 16, L.INK, "bold"))

    rx = lw + 40
    rw = W - rx - 8
    body.append(panel(rx, top, rw, ph))
    body.append(text(rx + 2, top - 16, "The same garments, kept as one number each", 19, L.INK, "bold"))
    score = (P - mean) @ d1
    ax2 = Axes(rx + 30, top + 20, rw - 60, ph - 40, (score.min() - 0.4, score.max() + 0.4), (0, 1))
    y = ax2.Y(0.5)
    body.append(line(ax2.x, y, ax2.x + ax2.w, y, L.ACCENT, 3.0))
    for v in score:
        body.append(circle(ax2.X(v), y, 5.2, L.SLATE, L.SURFACE, 1.4))
    body.append(text(ax2.x, y + 44, "small garments", 16, L.MUTED))
    body.append(text(ax2.x + ax2.w, y + 44, "large garments", 16, L.MUTED, anchor="end"))
    body.append(text(rx + 20, top + ph - 26, f"Keeps {share[0]:.0%} of the spread; loses what direction 2 "
                     "held.", 16, L.MUTED))
    body.append(text(8, top + ph + 38, "Each grey stick is what one garment loses when it is kept only by its "
                     "position along direction 1.", 17, L.MUTED))
    body.append(text(8, top + ph + 64, "With 784 columns the idea is the same: a few directions carry most "
                     "of the spread, and the rest is detail.", 17, L.MUTED))
    return document(body, W, H, "Two related measurements, the two directions PCA finds, "
                    "and the points kept as one number")


# ---------------------------------------------------------------------------
# 2 · how much a few components keep
# ---------------------------------------------------------------------------


def fig_variance(d):
    W, H = 1200, 430
    cumulative = np.cumsum(d["full"].explained_variance_ratio_)
    needed = {s: int(np.searchsorted(cumulative, s) + 1) for s in (0.5, 0.8, 0.9, 0.95)}
    body = [text(8, 30, "How much of 784 pixels a few components keep", 23, L.INK, "bold"),
            text(8, 58, "Fashion-MNIST, 10,000 pictures. Each component added keeps a little more "
                 "of the spread.", 18, L.MUTED)]
    top, ph = 90, 270
    body.append(panel(8, top, W - 16, ph))
    ax = Axes(90, top + 22, W - 150, ph - 76, (0, np.log10(784)), (0, 1))
    for v in (0, 0.25, 0.5, 0.75, 1.0):
        body.append(line(ax.x, ax.Y(v), ax.x + ax.w, ax.Y(v), L.LINE, 1.2))
        body.append(text(ax.x - 12, ax.Y(v) + 6, f"{v:.0%}", 14, L.MUTED, anchor="end"))
    for n in (1, 3, 10, 30, 100, 300, 784):
        body.append(text(ax.X(np.log10(n)), ax.y + ax.h + 26, str(n), 14, L.MUTED, anchor="middle"))
    body.append(text(ax.x + ax.w / 2, ax.y + ax.h + 48, "components kept (log scale)", 15, L.MUTED,
                     anchor="middle"))
    pts = [(ax.X(np.log10(i + 1)), ax.Y(c)) for i, c in enumerate(cumulative)]
    body.append(polyline(pts, L.SLATE, 3.4))
    for share, n in needed.items():
        x, y = ax.X(np.log10(n)), ax.Y(cumulative[n - 1])
        body.append(line(x, ax.Y(0), x, y, L.ACCENT, 1.6, dash="5 5"))
        body.append(circle(x, y, 6.5, L.ACCENT, L.SURFACE, 1.6))
        if share == 0.95:
            body.append(text(x + 10, y + 30, f"{share:.0%} with {n}", 16, L.ACCENT, "bold"))
        else:
            body.append(text(x - 10, y - 14, f"{share:.0%} with {n}", 16, L.ACCENT, "bold", anchor="end"))
    body.append(text(8, top + ph + 36, "Three components keep half of what makes the pictures differ. "
                     "Most of the rest is fine detail: edges, patterns, logos.", 17, L.MUTED))
    return document(body, W, H, "Cumulative share of variance kept by the first components of Fashion-MNIST")


# ---------------------------------------------------------------------------
# 3 · components as pictures
# ---------------------------------------------------------------------------


def fig_components(d):
    W, H = 1200, 340
    full = d["full"]
    body = [text(8, 30, "A component is a picture too", 23, L.INK, "bold"),
            text(8, 58, "784 weights, one per pixel: terracotta counts up, slate counts down. "
                 "A picture is the average plus a mix of these.", 18, L.MUTED)]
    n = 7
    size, gap = 132, 32
    x0 = (W - (n * size + (n - 1) * gap)) / 2
    top = 112
    for i in range(n):
        x = x0 + i * (size + gap)
        if i == 0:
            uri = png(d["X"].mean(axis=0), grey_map)
            title, sub = "average", "the starting point"
        else:
            uri = png(full.components_[i - 1], diverging_map)
            title = f"component {i}"
            sub = f"{full.explained_variance_ratio_[i - 1]:.0%} of the spread"
        body.append(picture(x, top, size, uri, frame=L.LINE_STRONG, sw=1.5))
        body.append(text(x + size / 2, top + size + 34, title, 17, L.INK, "bold", anchor="middle"))
        body.append(text(x + size / 2, top + size + 58, sub, 15, L.MUTED, anchor="middle"))
        if i == 0:
            body.append(text(x + size + gap / 2, top + size / 2 + 10, "+", 30, L.MUTED, "bold", anchor="middle"))
    return document(body, W, H, "The average Fashion-MNIST picture and its first six principal components")


# ---------------------------------------------------------------------------
# 4 · rebuilding pictures from a few numbers
# ---------------------------------------------------------------------------


def fig_rebuild(d):
    W, H = 1200, 720
    X, full = d["X"], d["full"]
    picks = [0, 2, 1, 9, 18, 13]          # ankle boot, trouser, pullover, sneaker, bag, dress
    KS = [2, 10, 50, 150]
    rows = [("original", "784 numbers", X[picks], None)]
    for k in KS:
        reducer = PCA(n_components=k, random_state=0).fit(X)
        rebuilt = reducer.inverse_transform(reducer.transform(X))
        error = float(((X - rebuilt) ** 2).mean())
        rows.append((f"{k} numbers", f"error {error:.3f}", rebuilt[picks], error))
    body = [text(8, 30, "Rebuilding a picture from a few numbers", 23, L.INK, "bold"),
            text(8, 58, "Each picture squeezed to k numbers with PCA, then turned back into 784 pixels.",
                 18, L.MUTED)]
    size, gap, left, top = 96, 18, 250, 92
    for r, (name, sub, images, _) in enumerate(rows):
        y = top + r * (size + gap)
        body.append(text(left - 24, y + size / 2 - 4, name, 18, L.INK, "bold", anchor="end"))
        body.append(text(left - 24, y + size / 2 + 20, sub, 15, L.MUTED, anchor="end"))
        for c, image in enumerate(images):
            x = left + c * (size + gap)
            body.append(picture(x, y, size, png(image, grey_map), frame=L.LINE, sw=1.2))
    body.append(text(8, top + 5 * (size + gap) + 20, "Two numbers say roughly what kind of garment it is. "
                     "Ten add its shape.", 17, L.MUTED))
    body.append(text(8, top + 5 * (size + gap) + 46, "Fifty add most of the detail; with 150 it is hard "
                     "to tell the picture from the original.", 17, L.MUTED))
    return document(body, W, H, "Six Fashion-MNIST pictures rebuilt from 2, 10, 50 and 150 numbers")


# ---------------------------------------------------------------------------
# 5 · two maps, with a picture at each centre
# ---------------------------------------------------------------------------


def typical(d, c):
    members = np.flatnonzero(d["cluster"] == c)
    distance = np.linalg.norm(d["Z"][members] - d["centres"][c], axis=1)
    return members[np.argmin(distance)]


def draw_map(d, points, members, x, y, w, h, body):
    xlim = (points[:, 0].min(), points[:, 0].max())
    ylim = (points[:, 1].min(), points[:, 1].max())
    padx, pady = (xlim[1] - xlim[0]) * 0.06, (ylim[1] - ylim[0]) * 0.06
    ax = Axes(x + 12, y + 12, w - 24, h - 24, (xlim[0] - padx, xlim[1] + padx), (ylim[0] - pady, ylim[1] + pady))
    clusters = d["cluster"][members]
    for (a, b), c in zip(points, clusters):
        body.append(circle(ax.X(a), ax.Y(b), 2.6, ten()[c], opacity=0.55))
    size = 52
    for c in range(10):
        where = np.median(points[clusters == c], axis=0)
        cx, cy = ax.X(where[0]), ax.Y(where[1])
        body.append(picture(cx - size / 2, cy - size / 2, size, png(d["X"][typical(d, c)], grey_map),
                            frame=ten()[c], sw=3.0))


def fig_maps(d):
    W, H = 1200, 660
    sample = d["sample"]
    body = [text(8, 30, "Ten clusters, two maps", 23, L.INK, "bold"),
            text(8, 58, "3,000 pictures as dots, coloured by k-means cluster. At each cluster's centre, "
                 "its most typical member.", 18, L.MUTED)]
    top, ph, gap = 142, 440, 28
    pw = (W - 16 - gap) / 2
    for i, (title, sub, points) in enumerate([
            ("The first two components", "a flat view: shoes and bags pile up, tops overlap", d["Z"][sample, :2]),
            ("A t-SNE map", "neighbours kept together: most kinds get an island", d["tsne"])]):
        x = 8 + i * (pw + gap)
        body.append(panel(x, top, pw, ph))
        body.append(text(x + 2, top - 42, title, 20, L.INK, "bold"))
        body.append(text(x + 2, top - 16, sub, 16, L.MUTED))
        draw_map(d, points, sample, x, top, pw, ph, body)
    body.append(text(8, top + ph + 36, "On the t-SNE map, closeness means similar. The size of an island and "
                     "the space between islands do not mean anything.", 17, L.MUTED))
    return document(body, W, H, "Fashion-MNIST clusters on the first two principal components and on a t-SNE map, "
                    "with the most typical picture at each cluster's centre")


FIGURES = {
    "w10-pca-idea": fig_pca_idea,
    "w10-variance": fig_variance,
    "w10-components": fig_components,
    "w10-rebuild": fig_rebuild,
    "w10-maps": fig_maps,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--data", default=str(DATA))
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    data = fashion(Path(args.data))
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
