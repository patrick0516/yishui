# -*- coding: utf-8 -*-
"""Low-poly kit: every surface is a small grid of points with its own patch in one atlas, painted at the density of the pixel people
(64 px = 1.7 m -> 37.65 texels per metre) and snapped to the 60 colours. Metres, y up, +z towards the camera."""
import numpy as np
from PIL import Image
from scipy import ndimage as nd
from style_assets import quant
import glbio
PPM = 64 / 1.7; CELL = 32 / PPM                                          # texels per metre, one map cell in metres (0.85)
C3 = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)


class Model:
    def __init__(s, name, seed=1): s.name = name; s.S = []; s.rng = np.random.default_rng(seed)

    def sheet(s, P, mat, smooth=False, N=None, group="body", dens=1.0, flip=False, share=None, **kw):
        """P: (rows, cols, 3) points, row 0 = top, col 0 = left as seen from outside"""
        P = np.asarray(P, float)
        if flip: P = P[:, ::-1]
        s.S.append(dict(P=P, mat=mat, smooth=smooth, N=N, group=group, dens=dens, kw=kw, share=share)); return s

    def quad(s, bl, br, tr, tl, mat, **kw): return s.sheet([[tl, tr], [bl, br]], mat, **kw)

    def box(s, x0, y0, z0, x1, y1, z1, mat, faces="FBLRTD", **kw):
        q = {"F": ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)), "B": ((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0)), "R": ((x1, y0, z1), (x1, y0, z0), (x1, y1, z0), (x1, y1, z1)),
             "L": ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0)), "T": ((x0, y1, z1), (x1, y1, z1), (x1, y1, z0), (x0, y1, z0)), "D": ((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1))}
        for f in faces: s.quad(*q[f], mat, **kw)
        return s

    def beam(s, a, b, w, h, mat, up=(0, 1, 0), **kw):
        """rectangular timber from a to b (grain runs along it)"""
        a, b = np.array(a, float), np.array(b, float); d = b - a; d /= np.linalg.norm(d); r = np.cross(d, up); r /= np.linalg.norm(r); u = np.cross(r, d); r *= w / 2; u *= h / 2; kw = {"along": 1, **kw}
        c = [(r, u), (-r, u), (-r, -u), (r, -u)]
        for i in range(4):
            (r0, u0), (r1, u1) = c[i], c[(i + 1) % 4]; s.quad(a + r0 + u0, b + r0 + u0, b + r1 + u1, a + r1 + u1, mat, **kw)
        s.quad(a - r - u, a + r - u, a + r + u, a - r + u, mat, **kw); s.quad(b + r - u, b - r - u, b - r + u, b + r + u, mat, **kw); return s

    def tube(s, pts, rad, mat, n=6, cap=True, end=None, squash=1.0, **kw):
        """round thing along a path; rad per point; texture column runs round, row runs along"""
        pts = np.asarray(pts, float); rad = np.broadcast_to(rad, len(pts)); T = np.gradient(pts, axis=0); T /= np.linalg.norm(T, axis=1, keepdims=True); ref = np.array([0, 0, 1.]) if abs(T[0][2]) < .8 else np.array([1., 0, 0]); R = []
        for t in T:
            r = np.cross(t, ref); r /= np.linalg.norm(r); ref = np.cross(r, t); R.append((r, ref))
        an = np.linspace(0, 2 * np.pi, n + 1); P = np.array([[p + q * (r * np.cos(a) + f * np.sin(a) * squash) for a in an] for p, q, (r, f) in zip(pts, rad, R)]); s.sheet(P, mat, smooth=True, **kw)
        if cap:
            for e, k in ((0, 0), (-1, 1)):
                if rad[e] > .012: s.disc(pts[e], P[e][:-1][::-1] if k else P[e][:-1], end or mat, **({} if end else kw))
        return s

    def disc(s, ctr, ring, mat, **kw):
        ring = np.asarray(ring); s.S.append(dict(P=None, fan=(np.asarray(ctr, float), ring), mat=mat, smooth=False, N=None, group=kw.pop("group", "body"), dens=kw.pop("dens", 1.0), kw=kw)); return s

    def lathe(s, at, prof, mat, n=10, **kw):
        """turned body: prof [(radius, height)] from the foot up"""
        an = np.linspace(0, 2 * np.pi, n + 1); o = np.array(at, float); s.sheet([[o + (r * np.sin(a), h, r * np.cos(a)) for a in an] for r, h in prof[::-1]], mat, smooth=True, **kw); return s

    # ------------------------------------------------------------------ bake
    def bake(s, f, extras=None, width=512, shade=None):
        items = []
        for q in s.S:
            if q["P"] is None:
                c, ring = q["fan"]; n = q['kw'].pop('nrm', None); tight = n is not None; n = np.cross(ring[1] - ring[0], ring[2] - ring[0]) if n is None else np.array(n, float); n /= np.linalg.norm(n); u = ring[0] - c if abs(n[1]) > .5 or q['kw'].pop('radial', 0) else np.array([n[2], 0, -n[0]]); u = np.array([1., 0, 0]) if q['kw'].pop('flat', 0) else u; u = u - n * (u @ n); L = np.linalg.norm(u); u /= max(L, 1e-6); v = np.cross(n, u); xy = np.array([((p - c) @ u, (p - c) @ v) for p in ring]); R = np.abs(xy).max() + 1e-6
                q["uv"] = np.vstack([[.5, .5], xy * [1, -1] / R / 2 + .5]); q["V"] = np.vstack([c, ring]); q["F"] = [(0, i + 1, (i + 1) % len(ring) + 1) for i in range(len(ring))]; q["Nv"] = np.tile(n, (len(ring) + 1, 1)); w = h = 2 * R; g = np.mgrid[0:1:2j, 0:1:2j]
                q["P"] = np.array([[c + u * (x - .5) * 2 * R - v * (y - .5) * 2 * R for x in (0, 1)] for y in (0, 1)])
                if tight:                                                                                  # patch cut to the outline of the face
                    lo, hi = np.minimum(xy.min(0), 0), np.maximum(xy.max(0), 0) + 1e-6; w, h = hi - lo; q["uv"] = np.vstack([[0., 0.], xy]); q["uv"] = np.stack([(q["uv"][:, 0] - lo[0]) / w, (hi[1] - q["uv"][:, 1]) / h], 1); q["P"] = np.array([[c + u * x + v * y for x in (lo[0], hi[0])] for y in (hi[1], lo[1])])
            else:
                P = q["P"]; m, n = P.shape[:2]; w = np.linalg.norm(np.diff(P, axis=1), axis=2).sum(1).max(); h = np.linalg.norm(np.diff(P, axis=0), axis=2).sum(0).max(); q["V"] = P.reshape(-1, 3)
                du = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=1), axis=2).max(0))]; dv = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=2).max(1))]; q["uv"] = np.array([[a, b] for b in dv / max(dv[-1], 1e-9) for a in du / max(du[-1], 1e-9)])
                I = lambda i, j: i * n + j; q["F"] = [t for i in range(m - 1) for j in range(n - 1) for t in ((I(i, j), I(i + 1, j), I(i + 1, j + 1)), (I(i, j), I(i + 1, j + 1), I(i, j + 1)))]
                if q["N"] is not None: q["Nv"] = np.broadcast_to(q["N"], P.shape).reshape(-1, 3)
                else:
                    gu = np.gradient(P, axis=1) if n > 1 else 0; gv = np.gradient(P, axis=0); N = np.cross(gu, -gv); L = np.linalg.norm(N, axis=2, keepdims=True); N = np.where(L > 1e-9, N / np.maximum(L, 1e-9), [0, 1, 0]);
                    if q["smooth"] and n > 2 and np.allclose(P[:, 0], P[:, -1], atol=1e-6): e = N[:, 0] + N[:, -1]; e /= np.maximum(np.linalg.norm(e, axis=1, keepdims=True), 1e-9); N[:, 0] = N[:, -1] = e
                    q["Nv"] = N.reshape(-1, 3)
                if not q["smooth"] and (m > 2 or n > 2) and q["N"] is None: s.facet(q)
            q["w"], q["h"] = max(2, int(np.ceil(w * PPM * q["dens"]))), max(2, int(np.ceil(h * PPM * q["dens"]))); items.append(q)
        first = {}
        for q in items:
            if q.get('share') is not None: q['ref'] = first.setdefault(q['share'], q)
        order = sorted([q for q in items if q.get('ref', q) is q], key=lambda q: -q["h"]); x = y = row = 0
        for q in order:
            w, h = q["w"] + 2, q["h"] + 2
            if w > width: raise ValueError(f"patch {w} wider than atlas")
            if x + w > width: x, y, row = 0, y + row, 0
            q["at"] = (x + 1, y + 1); x += w; row = max(row, h)
        Ht = int(np.ceil((y + row) / 16) * 16); A = np.zeros((Ht, width, 4)); G = {}
        for q in items:
            z = q.get('ref', q); fresh = z is q; q['w'], q['h'], q['at'] = z['w'], z['h'], z['at']; w, h = q["w"], q["h"]; vv, uu = (np.mgrid[0:h, 0:w] + .5) / [[[h]], [[w]]]; P = q["P"]; m, n = P.shape[:2]
            if fresh: W3 = np.dstack([nd.map_coordinates(P[..., c], [vv * (m - 1), uu * (n - 1)], order=1, mode="nearest") for c in range(3)])
            if fresh: col = q["mat"](W3, uu * w / PPM / q["dens"], vv * h / PPM / q["dens"], s.rng, **q["kw"])
            if fresh and shade is not None: col[..., :3] *= shade(W3)[..., None]
            if fresh: al = col[..., 3:] if col.shape[2] == 4 else np.full((h, w, 1), 255.); T = np.dstack([quant(col[..., :3]), al])
            X, Y = q["at"]
            if fresh: A[Y - 1:Y + h + 1, X - 1:X + w + 1] = np.pad(T, ((1, 1), (1, 1), (0, 0)), mode="edge")
            uv = (q["uv"] * [w, h] + [X, Y]) / [width, Ht]; g = G.setdefault(q["group"], [[], [], [], [], 0]); g[0].append(q["V"]); g[1].append(q["Nv"]); g[2].append(uv); g[3].append(np.array(q["F"]) + g[4]); g[4] += len(q["V"])
        im = Image.fromarray(np.clip(A, 0, 255).astype(np.uint8), "RGBA"); im = im if (A[..., 3] > 0).any() and any(g.startswith("leaf") for g in G) else im.convert("RGB"); parts = [(k, *(np.vstack(z) for z in g[:4]), im, dict(alpha=k.startswith("leaf"), double=k.startswith(("leaf", "cloth")), glow=k.startswith("glow"))) for k, g in G.items()]
        glbio.write(f, parts, extras); tri = sum(len(p[4]) for p in parts); V = np.vstack([p[1] for p in parts]); print(s.name, "triangles", tri, "atlas", im.size, "size m", np.round(np.ptp(V, 0), 2)); return im, tri

    @staticmethod
    def facet(q):
        """unshared vertices, flat normals"""
        F = np.array(q["F"]); V = q["V"][F].reshape(-1, 3); n = np.cross(V[1::3] - V[::3], V[2::3] - V[::3]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9); q["uv"] = q["uv"][F].reshape(-1, 2); q["V"] = V; q["Nv"] = np.repeat(n, 3, 0); q["F"] = np.arange(len(V)).reshape(-1, 3)


# ---------------------------------------------------------------------- materials: (world xyz, u metres, v metres) -> rgb
def noise(W, f, seed=0, oct=2):
    """value noise in world space, so neighbouring faces agree"""
    r = 0; a = 1; tot = 0
    for o in range(oct):
        p = np.asarray(W) * f * 2 ** o + seed * 17.3 + 1000; i = np.floor(p).astype(int); t = p - i; t = t * t * (3 - 2 * t); v = 0
        for dx in (0, 1):
            for dy in (0, 1):
                for dz in (0, 1):
                    k = (i[..., 0] + dx) * 374761393 + (i[..., 1] + dy) * 668265263 + (i[..., 2] + dz) * 2147483647 + o * 1274126177; k = (k ^ (k >> 13)) * 1274126177 & 0xffffffff; k = ((k ^ (k >> 16)) & 0xffff) / 65535
                    v = v + k * (t[..., 0] if dx else 1 - t[..., 0]) * (t[..., 1] if dy else 1 - t[..., 1]) * (t[..., 2] if dz else 1 - t[..., 2])
        r = r + a * v; tot += a; a *= .5
    return r / tot * 2 - 1


def ramp(t, *cs): c = np.array([C3(x) for x in cs]); t = np.clip(t, 0, .999) * (len(cs) - 1); i = t.astype(int); return c[i] + (c[np.minimum(i + 1, len(cs) - 1)] - c[i]) * (t - i)[..., None]


def plain(W, u, v, rng, c="8d816c", k=.08, f=4, **_): return C3(c) * (1 + k * noise(W, f))[..., None]


def wood(W, u, v, rng, along=1, tone=0., c=("3a2418", "553724", "744d32", "946a46")):
    a, b = (u, v) if along else (v, u); q = noise(np.dstack([a * 1.1, b * 13, W.sum(2) * .3]), 1, 3) * .6 + noise(np.dstack([a * 3, b * 26, a * 0]), 1, 5) * .3; return ramp(.52 + tone + .42 * q, *c)
