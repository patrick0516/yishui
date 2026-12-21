# -*- coding: utf-8 -*-
"""Brushes for the people: cloth with hand-set edges and folds, limbs along joints, feet, hands. Light from the upper left, 1 px ink edge."""
import numpy as np
from scipy import ndimage as nd
from people_px import H2
from people_heads import HEAD, INK
W, H = 48, 80
OX, SX, FLIP = 0, 1., False      # wide cells: columns added on the left; lying figures: narrower across, light from the right (they are turned afterwards)


def frame(w=48, h=80, ox=0, sx=1., flip=False):
    global W, H, OX, SX, FLIP; W, H, OX, SX, FLIP = w, h, ox, sx, flip


def sq(x): return x if SX == 1 else 24 + (x - 24) * SX


def new(): return np.zeros((H, W, 4), np.uint8)


def dot(c, col, *pts):
    for x, y in pts:
        x = x + OX
        if 0 <= x < W and 0 <= y < H: c[int(y), int(x)] = (*H2(col), 255)


def art(c, x0, y0, txt, pal):
    for j, row in enumerate(txt.strip("\n").split("\n")):
        for i, ch in enumerate(row):
            if ch != ".": dot(c, pal[ch], (x0 + i, y0 + j))


def seg(c, x0, y0, x1, y1, col):
    n = int(max(abs(x1 - x0), abs(y1 - y0), 1)); dot(c, col, *[(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n)) for i in range(n + 1)])


def put(c, idx, m, ramp):
    o = nd.binary_dilation(m) & ~m; c[o] = (*H2(INK), 255)
    r = np.array([H2(x) for x in ramp], np.uint8); c[m, :3] = r[np.clip(idx, 0, 3)[m]]; c[m, 3] = 255


def form(c, keys, ramp, folds=(), dy=0, hem=0, lit=.24, dim=.62, deep=.86):
    """cloth between a left and a right edge; keys (y, xl, xr); folds (y0, t0, y1, t1, step), t across the width; hem = dark rows at the bottom"""
    m = np.zeros((H, W), bool); ix = np.zeros((H, W), int); ys = [k[0] for k in keys]; e = {}
    for y in range(ys[0], ys[-1] + 1):
        a, b = (round(float(np.interp(y, ys, [sq(k[i]) for k in keys])) + 1e-6) + OX for i in (1, 2)); e[y] = (a, b)
        if not 0 <= y + dy < H: continue
        for x in range(max(0, a), min(W, b + 1)):
            t = (x - a + .5) / (b - a + 1); t = 1 - t if FLIP else t; ix[y + dy, x] = 3 if t < lit else 2 if t < dim else 1 if t < deep else 0; m[y + dy, x] = True
    for y0, t0, y1, t1, s in folds:
        for y in range(y0, y1 + 1):
            if y in e and y + dy < H:
                a, b = e[y]; x = round(a + (t0 + (t1 - t0) * (y - y0) / max(1, y1 - y0)) * (b - a))
                if 0 <= x < W and m[y + dy, x]: ix[y + dy, x] += s
    for y in range(ys[-1] - hem + 1, ys[-1] + 1):
        if y + dy < H: ix[y + dy] -= 1
    put(c, ix, m, ramp)


def limb(c, pts, ws, ramp):
    """arm or leg along joints; ws = width at each joint; lit from the left"""
    m = np.zeros((H, W), bool)
    pts = [(sq(x) + OX, y) for x, y in pts]
    for (x0, y0), (x1, y1), w0, w1 in zip(pts, pts[1:], ws, ws[1:]):
        flat = abs(x1 - x0) > abs(y1 - y0)
        for t in np.linspace(0, 1, 40):
            x, y, w = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, w0 + (w1 - w0) * t; a = round(x - w / 2 + .01); q = int(round((w - 1) / 2)) if flat else 0
            m[max(0, round(y) - q):round(y) + q + 1, max(0, a):max(0, a + int(round(w)))] = True
    ix = np.zeros((H, W), int)
    for y in np.where(m.any(1))[0]:
        xs = np.where(m[y])[0]; t = (xs - xs[0] + .5) / len(xs); t = 1 - t if FLIP else t; ix[y, xs] = np.where(t < .34, 3, np.where(t < .7, 2, 1))
    put(c, ix, m, ramp)


FOOT = {"flat": ".kkkk..\nkABBkk.\nkBCCBBk\nkkkkkkk", "toe": "kkkk..\nkABBk.\nkkBCBk\n..kkkk", "down": "......\nkABBCk\nkABBCk\nkkkkkk"}


def foot(c, x, y, ramp, kind="flat"):
    """x = left column, y = sole row"""
    art(c, x, y - 3, FOOT[kind], dict(k=INK, A=ramp[3], B=ramp[2], C=ramp[1]))


def hand(c, x, y, sk):
    art(c, x - 2, y - 2, ".kkk.\nkABBk\nkABCk\n.kkk.", dict(k=INK, A=sk[3], B=sk[2], C=sk[1]))


def head(c, n, d, x, y):
    """x = column of the head's centre, y = top row"""
    pal, txt = HEAD[n, d]; art(c, x - (13 if n in ("peddler", "stranger", "xiaoqi") else 8), y, txt, {**pal, **{a: pal[b] for a, b in ("Lg", "gL", "lr") if a in pal}} if FLIP and "L" in pal else pal)


def dark(r): return (r[0], r[0], r[1], r[2])
