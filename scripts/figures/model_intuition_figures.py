#!/usr/bin/env python3
"""Intuition figures for the two reference pages on linear and tree models.

    docs/03-models-optimization/linear-models.md
    docs/03-models-optimization/tree-models.md

    python scripts/figures/model_intuition_figures.py

Writes a light and a dark SVG of each into
docs/assets/images/03-models-optimization/:

    ref-linear-fit             two guesses and the fitted line, misses drawn as sticks
    ref-logistic-squash        why a straight line fails for yes/no, and the S-curve that doesn't
    ref-regularisation-paths   ridge shrinks every coefficient, lasso zeroes them one at a time
    ref-tree-cuts              a tree as a diagram and as cuts through the same ten bookings
    ref-tree-overfit           depth 2, depth 5 and no limit on the same points
    ref-forest-average         three jagged trees, and the smooth average of three hundred
    ref-boosting-rounds        each round fixing part of what is left

ref-linear-fit, ref-tree-cuts and ref-boosting-rounds draw the worked examples on
the pages, number for number. The rest use small synthetic data, because the idea
needs either no data or more points than a worked example has; those figures say
so on their face.

Every boundary, path and line is computed here with scikit-learn, not sketched.
Hand-built SVG on the shared lecture_svg.py palette, so labels sit exactly where
they are meant to. Backgrounds are transparent: the page supplies its own.
"""

from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
from sklearn.datasets import make_moons
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import Lasso, Ridge
from sklearn.preprocessing import StandardScaler
from sklearn.tree import DecisionTreeClassifier

import lecture_svg as L
from lecture_svg import esc, font_face, line, rect, text_width
from lecture_svg import fit_size as _fit_size
from lecture_svg import text as _text

# These figures are shown at the page's column width, about 0.6 of their drawn
# size, so small labels are lifted three points to stay comfortable to read.
SMALL_LIFT = 3


def text(x, y, s, size, *args, **kw):
    if size <= 18:
        size += SMALL_LIFT
    return _text(x, y, s, size, *args, **kw)


def fit_size(s, max_w, size, weight="regular", floor=12):
    """fit_size that allows for the lift text() will add, so fitted text still fits."""
    if size > 18:
        return _fit_size(s, max_w, size, weight, floor)
    fitted = _fit_size(s, max_w, size + SMALL_LIFT, weight, floor + SMALL_LIFT)
    return fitted - SMALL_LIFT

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "assets" / "images" / "03-models-optimization"


# ---------------------------------------------------------------------------
# primitives
# ---------------------------------------------------------------------------


def circle(cx, cy, r, fill, stroke=None, sw=2.0, opacity=None):
    a = f'cx="{cx:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}"'
    if stroke:
        a += f' stroke="{stroke}" stroke-width="{sw}"'
    if opacity is not None:
        a += f' opacity="{opacity}"'
    return f"<circle {a} />"


def polyline(pts, stroke, sw=3.0, dash=None, opacity=None):
    p = " ".join(f"{x:.1f},{y:.1f}" for x, y in pts)
    a = (f'points="{p}" fill="none" stroke="{stroke}" stroke-width="{sw}" '
         'stroke-linejoin="round" stroke-linecap="round"')
    if dash:
        a += f' stroke-dasharray="{dash}"'
    if opacity is not None:
        a += f' opacity="{opacity}"'
    return f"<polyline {a} />"


def shade(x, y, w, h, fill, opacity):
    return (f'<rect x="{x:.2f}" y="{y:.2f}" width="{w:.2f}" height="{h:.2f}" '
            f'fill="{fill}" opacity="{opacity}" />')


def document(body, w, h, title):
    inner = "\n  ".join(body)
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
        f'viewBox="0 0 {w} {h}" role="img" aria-label="{esc(title)}">\n'
        f"  <title>{esc(title)}</title>\n"
        f"  <defs><style>{font_face()}</style></defs>\n"
        f"  {inner}\n"
        f"</svg>\n"
    )


class Axes:
    """Maps data coordinates onto a rectangle of the canvas."""

    def __init__(self, x, y, w, h, xlim, ylim):
        self.x, self.y, self.w, self.h = x, y, w, h
        self.xlim, self.ylim = xlim, ylim

    def X(self, v):
        return self.x + (v - self.xlim[0]) / (self.xlim[1] - self.xlim[0]) * self.w

    def Y(self, v):
        return self.y + self.h - (v - self.ylim[0]) / (self.ylim[1] - self.ylim[0]) * self.h

    def frame(self, stroke=None):
        return rect(self.x, self.y, self.w, self.h, "none", stroke or L.LINE, r=0, sw=1.5)


def panel(x, y, w, h):
    return rect(x, y, w, h, "none", L.LINE, r=12, sw=1.5)


def point(cx, cy, cls, r=6.5):
    """A data point: terracotta for the positive class, slate for the other."""
    fill = L.ACCENT if cls else L.SLATE
    return circle(cx, cy, r, fill, L.SURFACE, 1.6)


# ---------------------------------------------------------------------------
# 1 · linear regression: two guesses and the fitted line
# ---------------------------------------------------------------------------

GUESTS = np.array([2, 2, 4, 3, 2])
RATES = np.array([95.38, 107.00, 210.00, 169.00, 100.00])
# three bookings share two guests; spread them a little so every stick shows
JITTER = np.array([-0.10, 0.0, 0.0, 0.0, 0.10])


def fig_linear_fit():
    W, H = 1200, 470
    slope, intercept = np.polyfit(GUESTS, RATES, 1)
    panels = [
        ("Guess 1", "€50 + €25 a guest", 50.0, 25.0),
        ("Guess 2", "€40 + €30 a guest", 40.0, 30.0),
        ("Fitted", "the best line for these five", intercept, slope),
    ]
    body = []
    gap, m = 28, 8
    pw = (W - 2 * m - 2 * gap) / 3
    for i, (head, sub, w0, w1) in enumerate(panels):
        px = m + i * (pw + gap)
        body.append(panel(px, 4, pw, H - 8))
        body.append(text(px + 22, 40, head, 23, L.INK, "bold"))
        body.append(text(px + 22, 68, sub, fit_size(sub, pw - 44, 18), L.MUTED))

        ax = Axes(px + 70, 92, pw - 96, 262, (1.5, 4.5), (60, 240))
        for v in (100, 150, 200):
            body.append(line(ax.x, ax.Y(v), ax.x + ax.w, ax.Y(v), L.LINE, 1.2))
            body.append(text(ax.x - 10, ax.Y(v) + 6, f"€{v}", 16, L.FAINT, anchor="end"))
        for g in (2, 3, 4):
            body.append(text(ax.X(g), ax.y + ax.h + 26, str(g), 17, L.FAINT, anchor="middle"))
        body.append(text(ax.x + ax.w / 2, ax.y + ax.h + 50, "guests", 16, L.FAINT,
                         anchor="middle"))

        pred = w0 + w1 * GUESTS
        for g, j, r, p in zip(GUESTS, JITTER, RATES, pred):
            x = ax.X(g + j)
            body.append(line(x, ax.Y(r), x, ax.Y(p), L.ACCENT, 3.5, cap="butt"))
        body.append(line(ax.X(1.6), ax.Y(w0 + w1 * 1.6), ax.X(4.4), ax.Y(w0 + w1 * 4.4),
                         L.SLATE, 4))
        for g, j, r in zip(GUESTS, JITTER, RATES):
            body.append(circle(ax.X(g + j), ax.Y(r), 6.5, L.INK, L.SURFACE, 1.6))

        miss = np.mean(np.abs(RATES - pred))
        body.append(text(px + 22, H - 32, "average miss", 18, L.MUTED))
        body.append(text(px + pw - 22, H - 32, f"€{miss:.2f}", 26, L.ACCENT, "bold",
                         anchor="end"))
    return document(body, W, H, "Two guesses and the fitted line, with every miss drawn")


# ---------------------------------------------------------------------------
# 2 · logistic regression: squash the same weighted sum
# ---------------------------------------------------------------------------


def sigmoid(z):
    return 1 / (1 + np.exp(-z))


def fig_logistic():
    W, H = 1200, 560
    ax = Axes(110, 40, 1040, 420, (-7, 7), (-0.42, 1.42))
    body = []

    # the regions no probability can reach
    for lo, hi in ((1.0, 1.42), (-0.42, 0.0)):
        body.append(shade(ax.x, ax.Y(hi), ax.w, ax.Y(lo) - ax.Y(hi), L.ACCENT_TINT, 1))
    body.append(text(ax.x + ax.w - 14, ax.Y(1.42) + 28, "not a probability", 17,
                     L.ACCENT, "bold", anchor="end"))
    body.append(text(ax.x + 14, ax.Y(-0.42) - 14, "not a probability", 17,
                     L.ACCENT, "bold"))

    for v, label in ((0.0, "0"), (1.0, "1")):
        body.append(line(ax.x, ax.Y(v), ax.x + ax.w, ax.Y(v), L.LINE_STRONG, 1.6))
        body.append(text(ax.x - 14, ax.Y(v) + 6, label, 19, L.MUTED, anchor="end"))
    body.append(line(ax.x, ax.Y(0.5), ax.x + ax.w, ax.Y(0.5), L.LINE_STRONG, 1.4, dash="6 6"))
    body.append(text(ax.x - 14, ax.Y(0.5) + 6, "0.5", 17, L.FAINT, anchor="end"))
    for t in (-6, -4, -2, 0, 2, 4, 6):
        body.append(text(ax.X(t), ax.y + ax.h + 28, f"{t:+d}" if t else "0", 17,
                         L.FAINT, anchor="middle"))
    body.append(text(ax.x + ax.w / 2, ax.y + ax.h + 58, "the weighted sum of the columns",
                     18, L.MUTED, anchor="middle"))

    # yes/no outcomes, and the straight line fitted through them
    no = np.array([-6.2, -5.1, -4.3, -3.4, -2.6, -1.7, -0.9, 0.4, 1.9])
    yes = np.array([-1.3, -0.2, 0.9, 1.6, 2.5, 3.3, 4.2, 5.2, 6.1])
    xs = np.r_[no, yes]
    ys = np.r_[np.zeros_like(no), np.ones_like(yes)]
    b1, b0 = np.polyfit(xs, ys, 1)
    body.append(line(ax.X(-7), ax.Y(b0 + b1 * -7), ax.X(7), ax.Y(b0 + b1 * 7),
                     L.MUTED, 3, dash="10 8"))
    xl = 5.8
    body.append(text(ax.X(xl) - 8, ax.Y(b0 + b1 * xl) - 16, "a straight line runs out of range",
                     17, L.MUTED, anchor="end"))

    zz = np.linspace(-7, 7, 160)
    body.append(polyline([(ax.X(z), ax.Y(sigmoid(z))) for z in zz], L.SLATE, 5))
    body.append(text(ax.X(-6.6), ax.Y(0.80), "the S-curve never leaves 0 to 1",
                     18, L.SLATE, "bold"))

    for x in no:
        body.append(point(ax.X(x), ax.Y(0), 0, 7))
    for x in yes:
        body.append(point(ax.X(x), ax.Y(1), 1, 7))

    # the seven values from the page's table, marked on the curve
    for z in (-4, -2, -1, 0, 1, 2, 4):
        p = sigmoid(z)
        cx, cy = ax.X(z), ax.Y(p)
        body.append(circle(cx, cy, 6, L.SURFACE, L.SLATE, 3))
        label = f"{p:.2f}"
        # placed one by one, each into the gap the curve and the data leave free
        where = {-4: "above", -2: "upper-left", -1: "lower-right", 0: "lower-right",
                 1: "upper-left", 2: "lower-right", 4: "lower-right"}[z]
        if where == "above":
            body.append(text(cx, cy - 16, label, 17, L.INK, "bold", anchor="middle"))
        elif where == "upper-left":
            body.append(text(cx - 12, cy - 12, label, 17, L.INK, "bold", anchor="end"))
        else:
            body.append(text(cx + 12, cy + 26, label, 17, L.INK, "bold"))

    # legend
    ly = H - 22
    body.append(point(ax.x + 8, ly - 6, 1, 7))
    body.append(text(ax.x + 24, ly, "happened (1)", 17, L.MUTED))
    body.append(point(ax.x + 170, ly - 6, 0, 7))
    body.append(text(ax.x + 186, ly, "did not (0)", 17, L.MUTED))
    return document(body, W, H, "A straight line runs past 0 and 1; the S-curve squashes the same sum into range")


# ---------------------------------------------------------------------------
# 3 · ridge and lasso coefficient paths
# ---------------------------------------------------------------------------


def regularisation_data():
    rng = np.random.default_rng(7)
    n = 240
    base = rng.normal(size=(n, 6))
    base[:, 1] = 0.6 * base[:, 0] + 0.8 * base[:, 1]      # two correlated columns
    X = StandardScaler().fit_transform(base)
    true = np.array([3.0, -2.2, 1.6, 1.0, -0.6, 0.3])
    y = X @ true + rng.normal(scale=1.0, size=n)
    return X, y - y.mean()


def fig_regularisation():
    W, H = 1200, 500
    X, y = regularisation_data()
    ridge_a = np.logspace(-1, 4.2, 90)
    lasso_a = np.logspace(-2.5, 0.6, 90)
    ridge = np.array([Ridge(alpha=a).fit(X, y).coef_ for a in ridge_a])
    lasso = np.array([Lasso(alpha=a, max_iter=50_000).fit(X, y).coef_ for a in lasso_a])

    body = []
    gap, m = 32, 8
    pw = (W - 2 * m - gap) / 2
    specs = [
        ("Ridge", "every coefficient shrinks; none reaches zero", ridge_a, ridge, False),
        ("Lasso", "coefficients hit zero one at a time, and stay there", lasso_a, lasso, True),
    ]
    for i, (head, sub, alphas, paths, zero_dots) in enumerate(specs):
        px = m + i * (pw + gap)
        body.append(panel(px, 4, pw, H - 8))
        body.append(text(px + 22, 40, head, 23, L.INK, "bold"))
        body.append(text(px + 22, 68, sub, fit_size(sub, pw - 44, 18), L.MUTED))
        la = np.log10(alphas)
        ax = Axes(px + 64, 96, pw - 92, 300, (la[0], la[-1]), (-2.6, 3.4))
        for v in (-2, -1, 1, 2, 3):
            body.append(line(ax.x, ax.Y(v), ax.x + ax.w, ax.Y(v), L.LINE, 1))
        body.append(line(ax.x, ax.Y(0), ax.x + ax.w, ax.Y(0), L.MUTED, 2))
        body.append(text(ax.x - 10, ax.Y(0) + 6, "0", 17, L.MUTED, anchor="end"))
        for k in range(paths.shape[1]):
            body.append(polyline([(ax.X(a), ax.Y(c)) for a, c in zip(la, paths[:, k])],
                                 L.SLATE, 3))
            if zero_dots:
                nz = np.nonzero(np.abs(paths[:, k]) < 1e-9)[0]
                if len(nz):
                    j = nz[0]
                    body.append(circle(ax.X(la[j]), ax.Y(0), 7, L.ACCENT, L.SURFACE, 2))
        body.append(text(ax.x, ax.y + ax.h + 30, "weak penalty", 17, L.FAINT))
        body.append(text(ax.x + ax.w, ax.y + ax.h + 30, "strong penalty", 17, L.FAINT,
                         anchor="end"))
        body.append(L.arrow_right(ax.x + ax.w / 2 - 20, ax.y + ax.h + 24, 40, L.LINE_STRONG))
        body.append(text(px + 22, H - 30, "each line is one coefficient", 16, L.FAINT))
        if zero_dots:
            body.append(circle(px + 300, H - 36, 7, L.ACCENT, L.SURFACE, 2))
            body.append(text(px + 314, H - 30, "the moment it hits zero", 16, L.MUTED))
    body.append(text(W - m - 18, 40, "illustrative data · six columns", 15, L.FAINT,
                     anchor="end"))
    return document(body, W, H, "Ridge shrinks every coefficient; lasso sets them to zero one at a time")


# ---------------------------------------------------------------------------
# 4 · a decision tree, as a diagram and as cuts through the same ten bookings
# ---------------------------------------------------------------------------

BOOKINGS = [  # lead time, nights, cancelled — the ten on the tree page
    (4, 1, 0), (7, 3, 0), (44, 3, 1), (86, 7, 0), (93, 3, 0),
    (94, 6, 0), (130, 4, 0), (257, 2, 1), (305, 2, 1), (323, 4, 1),
]
ROOT_CUT = 100  # the question the page asks first


def gini(ys):
    if not ys:
        return 0.0
    p = sum(ys) / len(ys)
    return 2 * p * (1 - p)


def best_split(rows):
    """Exhaustive best gini split over lead time (0) and nights (1).

    Returns (feature, threshold) with a round threshold inside the winning gap,
    and the question is always 'value >= threshold'.
    """
    best = None
    for f in (0, 1):
        vals = sorted({r[f] for r in rows})
        for a, b in zip(vals, vals[1:]):
            left = [r[2] for r in rows if r[f] <= a]
            right = [r[2] for r in rows if r[f] >= b]
            score = (len(left) * gini(left) + len(right) * gini(right)) / len(rows)
            if best is None or score < best[0] - 1e-12:
                best = (score, f, a, b)
    _, f, a, b = best
    if f == 0:
        t = int(round((a + b) / 2 / 10.0) * 10)
        t = min(max(t, a + 1), b)
    else:
        t = b
    return f, t


def question(f, t):
    return f"Booked ≥ {t} days ahead?" if f == 0 else f"Stays ≥ {t} nights?"


def fig_tree_cuts():
    W, H = 1200, 580
    rows = BOOKINGS
    left = [r for r in rows if r[0] < ROOT_CUT]
    right = [r for r in rows if r[0] >= ROOT_CUT]
    lf, lt = best_split(left)
    rf, rt = best_split(right)

    def split(rs, f, t):
        return [r for r in rs if r[f] < t], [r for r in rs if r[f] >= t]

    ll, lr = split(left, lf, lt)
    rl, rr = split(right, rf, rt)
    leaves = [ll, lr, rl, rr]

    def count(rs):
        return f"{sum(r[2] for r in rs)} of {len(rs)}"

    body = []
    # -- the diagram ------------------------------------------------------
    body.append(panel(8, 4, 470, H - 8))
    body.append(text(30, 40, "As questions", 23, L.INK, "bold"))
    body.append(text(30, 68, "read from the top down", 18, L.MUTED))

    def node(cx, cy, w, q, c, strong=False):
        out = [rect(cx - w / 2, cy - 34, w, 68, L.SURFACE,
                    L.INK if strong else L.LINE_STRONG, r=10, sw=2.4 if strong else 1.6)]
        out.append(text(cx, cy - 6, q, fit_size(q, w - 20, 18, "bold"), L.INK, "bold",
                        anchor="middle"))
        out.append(text(cx, cy + 20, f"{c} cancelled", 16, L.MUTED, anchor="middle"))
        return out

    def edge(x1, y1, x2, y2, label, side):
        out = [line(x1, y1, x2, y2, L.LINE_STRONG, 2)]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        out.append(text(mx + (-12 if side == "l" else 12), my, label, 16,
                        L.FAINT, "bold", anchor="end" if side == "l" else "start"))
        return out

    root = (243, 140)
    mids = [(128, 268), (358, 268)]
    leaf_x = [70, 186, 300, 416]
    leaf_y = 420

    for (mx, my), side in zip(mids, "lr"):
        body += edge(root[0], root[1] + 34, mx, my - 34, "no" if side == "l" else "yes", side)
    for k, lx in enumerate(leaf_x):
        mx, my = mids[k // 2]
        body += edge(mx, my + 34, lx, leaf_y - 40, "no" if k % 2 == 0 else "yes",
                     "l" if k % 2 == 0 else "r")
    body += node(*root, 300, question(0, ROOT_CUT), count(rows), strong=True)
    body += node(*mids[0], 214, question(lf, lt), count(left))
    body += node(*mids[1], 214, question(rf, rt), count(right))

    for lx, rs in zip(leaf_x, leaves):
        share = sum(r[2] for r in rs) / len(rs)
        body.append(rect(lx - 50, leaf_y - 40, 100, 80, L.SURFACE, L.LINE_STRONG, r=10))
        body.append(text(lx, leaf_y - 6, count(rs), 19, L.INK, "bold", anchor="middle"))
        body.append(rect(lx - 36, leaf_y + 12, 72, 12, L.PLATE, None, r=3))
        if share:
            body.append(rect(lx - 36, leaf_y + 12, 72 * share, 12, L.ACCENT, None, r=3))
    body.append(text(30, H - 30, "bar = share cancelled in that group", 16, L.FAINT))

    # -- the same tree, as cuts ------------------------------------------
    px = 500
    body.append(panel(px, 4, W - px - 8, H - 8))
    body.append(text(px + 22, 40, "As cuts", 23, L.INK, "bold"))
    body.append(text(px + 22, 68, "the same tree, drawn over the ten bookings", 18, L.MUTED))
    ax = Axes(px + 72, 104, W - px - 8 - 104, 350, (0, 340), (0, 8))

    def region_boxes():
        out = []
        b = {0: [0, 340], 1: [0, 8]}
        for side_rows, side, (f, t) in ((left, "l", (lf, lt)), (right, "r", (rf, rt))):
            lo, hi = ((0, ROOT_CUT) if side == "l" else (ROOT_CUT, 340))
            for part, rs in zip(("lo", "hi"), split(side_rows, f, t)):
                box = {0: [lo, hi], 1: [0, 8]}
                if part == "lo":
                    box[f][1] = min(box[f][1], t)
                else:
                    box[f][0] = max(box[f][0], t)
                out.append((box, rs))
        return out

    for box, rs in region_boxes():
        share = sum(r[2] for r in rs) / len(rs)
        x0, x1 = ax.X(box[0][0]), ax.X(box[0][1])
        y0, y1 = ax.Y(box[1][1]), ax.Y(box[1][0])
        if share > 0.5:
            body.append(shade(x0, y0, x1 - x0, y1 - y0, L.ACCENT, 0.16))
        else:
            body.append(shade(x0, y0, x1 - x0, y1 - y0, L.SLATE, 0.08))
        body.append(text((x0 + x1) / 2, y0 + 26, count(rs), 16, L.MUTED, "bold",
                         anchor="middle"))
    body.append(ax.frame(L.LINE_STRONG))

    for f, t in ((lf, lt), (rf, rt)):
        if f == 0:
            lo, hi = (0, ROOT_CUT) if t < ROOT_CUT else (ROOT_CUT, 340)
            body.append(line(ax.X(t), ax.y, ax.X(t), ax.y + ax.h, L.MUTED, 2.2, dash="7 6"))
            body.append(text(ax.X(t), ax.y + ax.h + 24, str(t), 16, L.MUTED, anchor="middle"))
        else:
            lo, hi = (0, ROOT_CUT) if (f, t) == (lf, lt) else (ROOT_CUT, 340)
            body.append(line(ax.X(lo), ax.Y(t), ax.X(hi), ax.Y(t), L.MUTED, 2.2, dash="7 6"))
    body.append(line(ax.X(ROOT_CUT), ax.y, ax.X(ROOT_CUT), ax.y + ax.h, L.INK, 3.4))
    body.append(text(ax.X(ROOT_CUT), ax.y + ax.h + 24, f"{ROOT_CUT}", 17, L.INK, "bold",
                     anchor="middle"))
    for v in (0, 2, 4, 6, 8):
        body.append(text(ax.x - 12, ax.Y(v) + 6, str(v), 16, L.FAINT, anchor="end"))
    body.append(text(ax.x - 12, ax.y - 14, "nights", 16, L.FAINT, anchor="end"))
    body.append(text(ax.x + ax.w / 2, ax.y + ax.h + 54, "days booked ahead", 17, L.MUTED,
                     anchor="middle"))
    for lead, nights, c in rows:
        body.append(point(ax.X(lead), ax.Y(nights), c, 8))

    lx = px + 22
    body.append(point(lx + 8, H - 36, 1, 7))
    body.append(text(lx + 22, H - 30, "cancelled", 16, L.MUTED))
    body.append(point(lx + 130, H - 36, 0, 7))
    body.append(text(lx + 144, H - 30, "not cancelled", 16, L.MUTED))
    body.append(line(lx + 300, H - 36, lx + 330, H - 36, L.INK, 3.4))
    body.append(text(lx + 338, H - 30, "first cut", 16, L.MUTED))
    body.append(line(lx + 430, H - 36, lx + 460, H - 36, L.MUTED, 2.2, dash="7 6"))
    body.append(text(lx + 468, H - 30, "then repeat", 16, L.MUTED))

    meta = dict(left=(lf, lt, count(ll), count(lr)), right=(rf, rt, count(rl), count(rr)))
    return document(body, W, H, "A decision tree as questions, and as cuts through the same ten bookings"), meta


# ---------------------------------------------------------------------------
# synthetic two-class data shared by the forest and overfitting figures
# ---------------------------------------------------------------------------

XLIM, YLIM = (-1.7, 2.7), (-1.25, 1.75)


def moons():
    # one draw among many; chosen because it shows the usual pattern cleanly
    # (depth 2 too blunt, no limit too fussy). On other draws the gaps are
    # smaller and noisier, which is itself worth saying out loud in class.
    X, y = make_moons(n_samples=250, noise=0.28, random_state=3)
    Xt, yt = make_moons(n_samples=4000, noise=0.28, random_state=99)
    keep = ((X[:, 0] > XLIM[0]) & (X[:, 0] < XLIM[1])
            & (X[:, 1] > YLIM[0]) & (X[:, 1] < YLIM[1]))
    return X[keep], y[keep], Xt, yt


def leaf_boxes(model):
    """Every leaf of a fitted tree as an axis-aligned box, with its share of class 1."""
    t = model.tree_
    out = []

    def rec(node, b):
        if t.children_left[node] == -1:
            v = t.value[node][0]
            out.append((b, v[1] / v.sum()))
            return
        f, thr = t.feature[node], t.threshold[node]
        lb = [list(b[0]), list(b[1])]
        rb = [list(b[0]), list(b[1])]
        lb[f][1] = min(lb[f][1], thr)
        rb[f][0] = max(rb[f][0], thr)
        rec(t.children_left[node], lb)
        rec(t.children_right[node], rb)

    rec(0, [list(XLIM), list(YLIM)])
    return out


def rects_path(boxes, fill, opacity):
    """Many rectangles as one filled path, so touching cells never show a seam."""
    if not boxes:
        return ""
    d = " ".join(f"M{x:.2f} {y:.2f}h{w:.2f}v{h:.2f}h{-w:.2f}Z" for x, y, w, h in boxes)
    return f'<path d="{d}" fill="{fill}" opacity="{opacity}" />'


def draw_tree_regions(ax, model, outline=True):
    """Leaves shaded by majority class, each outlined so the number of boxes shows."""
    pos, neg, edges = [], [], []
    for (bx, by), p in leaf_boxes(model):
        x0, x1 = ax.X(bx[0]), ax.X(bx[1])
        y0, y1 = ax.Y(by[1]), ax.Y(by[0])
        if x1 - x0 <= 0 or y1 - y0 <= 0:
            continue
        (pos if p > 0.5 else neg).append((x0, y0, x1 - x0, y1 - y0))
        edges.append((x0, y0, x1 - x0, y1 - y0))
    out = [rects_path(neg, L.SLATE, 0.16), rects_path(pos, L.ACCENT, 0.28)]
    if outline:
        d = " ".join(f"M{x:.2f} {y:.2f}h{w:.2f}v{h:.2f}h{-w:.2f}Z" for x, y, w, h in edges)
        out.append(f'<path d="{d}" fill="none" stroke="{L.SURFACE}" stroke-width="1.3" />')
    return out


def draw_points(ax, X, y, r=4.2):
    return [point(ax.X(a), ax.Y(b), c, r) for (a, b), c in zip(X, y)]


# ---------------------------------------------------------------------------
# 5 · random forest: three jagged trees, and the average of many
# ---------------------------------------------------------------------------


def fig_forest():
    W, H = 1200, 440
    X, y, _, _ = moons()
    rng = np.random.default_rng(11)
    body = []

    m, arrow = 8, 96
    pw = (W - 2 * m - 16 - arrow) / 3
    ph = pw * (YLIM[1] - YLIM[0]) / (XLIM[1] - XLIM[0])
    top = 108
    body.append(text(m + 4, 34, "Two single trees", 23, L.INK, "bold"))
    body.append(text(m + 4, 62, "each fitted on its own random sample of the rows, "
                     "and each wrong in its own place", 18, L.MUTED))
    for k in range(2):
        idx = rng.integers(0, len(X), len(X))
        tree = DecisionTreeClassifier(max_features=1, random_state=k).fit(X[idx], y[idx])
        px = m + k * (pw + 16)
        ax = Axes(px, top, pw, ph, XLIM, YLIM)
        body += draw_tree_regions(ax, tree)
        body += draw_points(ax, X, y, 3.6)
        body.append(rect(px, top, pw, ph, "none", L.LINE_STRONG, r=0, sw=1.5))
        body.append(text(px + pw / 2, top + ph + 30, f"tree {k + 1}", 17, L.MUTED,
                         anchor="middle"))

    ax_x = m + 2 * pw + 16
    body.append(text(ax_x + arrow / 2, top + ph / 2 - 22, "average", 16, L.FAINT,
                     anchor="middle"))
    body.append(L.arrow_right(ax_x + 22, top + ph / 2, arrow - 44, L.LINE_STRONG))

    fx = ax_x + arrow
    forest = RandomForestClassifier(n_estimators=300, random_state=0).fit(X, y)
    ax = Axes(fx, top, pw, ph, XLIM, YLIM)
    nx, ny = 120, 82
    gx = np.linspace(*XLIM, nx + 1)
    gy = np.linspace(*YLIM, ny + 1)
    cx, cy = (gx[:-1] + gx[1:]) / 2, (gy[:-1] + gy[1:]) / 2
    G = np.array([[a, b] for b in cy for a in cx])
    P = forest.predict_proba(G)[:, 1].reshape(ny, nx)
    levels = np.digitize(P, [0.2, 0.35, 0.5, 0.65, 0.8])  # 0..5
    style = {0: (L.SLATE, 0.26), 1: (L.SLATE, 0.16), 2: (L.SLATE, 0.07),
             3: (L.ACCENT, 0.12), 4: (L.ACCENT, 0.22), 5: (L.ACCENT, 0.34)}
    cw, chh = pw / nx, ph / ny
    cells = {k: [] for k in style}
    for j in range(ny):
        row = levels[j]
        y0 = top + ph - (j + 1) * chh
        i = 0
        while i < nx:
            k = i
            while k + 1 < nx and row[k + 1] == row[i]:
                k += 1
            cells[int(row[i])].append((fx + i * cw, y0 - 0.15, (k - i + 1) * cw + 0.15, chh + 0.3))
            i = k + 1
    for lvl, (fill, op) in style.items():
        body.append(rects_path(cells[lvl], fill, op))
    body += draw_points(ax, X, y, 3.6)
    body.append(rect(fx, top, pw, ph, "none", L.LINE_STRONG, r=0, sw=1.5))
    body.append(text(fx + pw / 2, top + ph + 30, "the forest · 300 trees, averaged", 17,
                     L.INK, "bold", anchor="middle"))
    body.append(text(fx + pw / 2, top + ph + 56, "darker where more of them agree", 16,
                     L.FAINT, anchor="middle"))

    body.append(text(W - m - 4, 34, "illustrative data", 15, L.FAINT, anchor="end"))
    return document(body, W, H, "Two jagged single trees, and the smooth average of three hundred")


# ---------------------------------------------------------------------------
# 6 · gradient boosting: each round fixes part of what is left
# ---------------------------------------------------------------------------

# the five bookings from the page, ordered by guests so the two groups sit together
BOOST_GUESTS = np.array([2, 2, 2, 3, 4])
BOOST_RATES = np.array([95.38, 107.00, 100.00, 169.00, 210.00])


def boosting_rounds(n_rounds=3, lr=0.5):
    pred = np.full(5, BOOST_RATES.mean())
    out = [pred.copy()]
    right = BOOST_GUESTS >= 3
    for _ in range(n_rounds):
        res = BOOST_RATES - pred
        step = np.where(right, res[right].mean(), res[~right].mean())
        pred = pred + lr * step
        out.append(pred.copy())
    return out


def fig_boosting():
    W, H = 1200, 480
    rounds = boosting_rounds()
    heads = ["Round 0", "Round 1", "Round 2", "Round 3"]
    subs = ["predict the average", "add half a small tree",
            "and again", "and again"]
    body = []
    m, gap = 8, 18
    pw = (W - 2 * m - 3 * gap) / 4
    for i, pred in enumerate(rounds):
        px = m + i * (pw + gap)
        body.append(panel(px, 4, pw, H - 8))
        body.append(text(px + 20, 40, heads[i], 23, L.INK, "bold"))
        body.append(text(px + 20, 68, subs[i], 18, L.MUTED))
        ax = Axes(px + 58, 92, pw - 80, 270, (0.4, 5.6), (60, 240))
        if i == 0:
            for v in (100, 150, 200):
                body.append(text(ax.x - 8, ax.Y(v) + 6, f"€{v}", 15, L.FAINT, anchor="end"))
        for v in (100, 150, 200):
            body.append(line(ax.x, ax.Y(v), ax.x + ax.w, ax.Y(v), L.LINE, 1.1))
        for k, g in enumerate(BOOST_GUESTS):
            body.append(text(ax.X(k + 1), ax.y + ax.h + 26, str(g), 16, L.FAINT,
                             anchor="middle"))
        body.append(text(ax.x + ax.w / 2, ax.y + ax.h + 48, "guests", 15, L.FAINT,
                         anchor="middle"))

        for k, (r, p) in enumerate(zip(BOOST_RATES, pred)):
            body.append(line(ax.X(k + 1), ax.Y(r), ax.X(k + 1), ax.Y(p), L.ACCENT, 3.5,
                             cap="butt"))
        if i == 0:
            body.append(line(ax.X(0.6), ax.Y(pred[0]), ax.X(5.4), ax.Y(pred[0]), L.SLATE, 4.5))
        else:
            body.append(line(ax.X(0.6), ax.Y(pred[0]), ax.X(3.4), ax.Y(pred[0]), L.SLATE, 4.5))
            body.append(line(ax.X(3.6), ax.Y(pred[3]), ax.X(5.4), ax.Y(pred[3]), L.SLATE, 4.5))
        for k, r in enumerate(BOOST_RATES):
            body.append(circle(ax.X(k + 1), ax.Y(r), 6.5, L.INK, L.SURFACE, 1.6))

        miss = np.mean(np.abs(BOOST_RATES - pred))
        body.append(text(px + 20, H - 30, "average miss", 17, L.MUTED))
        body.append(text(px + pw - 20, H - 30, f"€{miss:.2f}", 25, L.ACCENT, "bold",
                         anchor="end"))
    return document(body, W, H, "Gradient boosting, round by round: each small tree fixes half of what is left")


# ---------------------------------------------------------------------------
# 7 · overfitting: depth 2, depth 5, no limit
# ---------------------------------------------------------------------------


def fig_tree_overfit():
    W, H = 1200, 430
    X, y, Xt, yt = moons()
    body = []
    m, gap = 8, 22
    pw = (W - 2 * m - 2 * gap) / 3
    specs = [(2, "Depth 2", "too blunt to follow the shape"),
             (5, "Depth 5", "follows the shape, ignores the strays"),
             (None, "No limit", "a box round every stray point")]
    scores = []
    for i, (depth, head, sub) in enumerate(specs):
        tree = DecisionTreeClassifier(max_depth=depth, random_state=0).fit(X, y)
        tr, te = tree.score(X, y), tree.score(Xt, yt)
        scores.append((head, tr, te))
        px = m + i * (pw + gap)
        body.append(panel(px, 4, pw, H - 8))
        body.append(text(px + 20, 40, head, 23, L.INK, "bold"))
        body.append(text(px + 20, 68, sub, fit_size(sub, pw - 40, 18), L.MUTED))
        aw = pw - 40
        ah = aw * (YLIM[1] - YLIM[0]) / (XLIM[1] - XLIM[0])
        ax = Axes(px + 20, 88, aw, ah, XLIM, YLIM)
        body += draw_tree_regions(ax, tree)
        body += draw_points(ax, X, y, 3.6)
        body.append(rect(ax.x, ax.y, aw, ah, "none", L.LINE_STRONG, r=0, sw=1.5))

        yb = ax.y + ah + 34
        body.append(text(px + 20, yb, "right on its own rows", 16, L.MUTED))
        body.append(text(px + pw - 20, yb, f"{tr:.0%}", 19, L.INK, "bold", anchor="end"))
        body.append(text(px + 20, yb + 30, "right on new rows", 16, L.MUTED))
        body.append(text(px + pw - 20, yb + 30, f"{te:.0%}", 19, L.ACCENT, "bold",
                         anchor="end"))
    body.append(text(W - m - 18, 40, "illustrative data", 15, L.FAINT, anchor="end"))
    return document(body, W, H, "The same points fitted at depth 2, depth 5 and with no limit"), scores


# ---------------------------------------------------------------------------
# driver
# ---------------------------------------------------------------------------

FIGURES = {
    "ref-linear-fit": fig_linear_fit,
    "ref-logistic-squash": fig_logistic,
    "ref-regularisation-paths": fig_regularisation,
    "ref-tree-cuts": fig_tree_cuts,
    "ref-tree-overfit": fig_tree_overfit,
    "ref-forest-average": fig_forest,
    "ref-boosting-rounds": fig_boosting,
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(OUT))
    ap.add_argument("--only", nargs="*", help="build only these figures")
    args = ap.parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)

    for name, build in FIGURES.items():
        if args.only and name not in args.only:
            continue
        for theme in ("light", "dark"):
            L.set_theme(theme)
            res = build()
            svg, meta = (res if isinstance(res, tuple) else (res, None))
            path = out / f"{name}-{theme}.svg"
            path.write_text(svg, encoding="utf-8")
            print(f"wrote {path.name}  ({len(svg.encode()) / 1024:.0f} KB)")
            if meta and theme == "light":
                print(f"      {meta}")
    L.set_theme("light")


if __name__ == "__main__":
    main()
