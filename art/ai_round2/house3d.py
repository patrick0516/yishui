# -*- coding: utf-8 -*-
"""Houses with volume: oblique view from above. The front stays parallel to the screen, depth recedes up and to the right by D,
so roof, front and right gable wall are all seen. The approved front elevation (raw FLUX source) is unprojected onto that box,
the gable is drawn here, a light img2img pass melts the seams, then the usual pixel pipeline.  python house3d.py guide|gen|cut [dn]"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
from style_assets import key, src, shrink, quant, plaque
K = 5; W, H = 288, 208                                                  # canvas; one unit = one game pixel
X0, X1, BASE, WH = 9, 227, 202, 92                                      # front wall left / right / foot, wall height
DX, DY, RISE = 46, -54, 40                                              # depth vector, ridge above the eaves
OV, DROP = 8, 7                                                         # overhang at the gables, eave hangs below the wall top
TOP = BASE - WH; EY = TOP + DROP; RY = TOP + DY / 2 - RISE; RX = DX / 2


def roof_edge(y, side):
    """left (0) / right (1) verge of the front slope at row y: slightly hollow curve"""
    v = np.clip((y - RY) / (EY - RY), 0, 1); return (X0 - OV if side == 0 else X1 + OV) + (RX - 1) * (1 - v) ** 1.12 - (2 if side == 0 else -1) * v ** 6




def masks():
    yy, xx = (np.mgrid[0:H * K, 0:W * K] + .5) / K
    roof = (yy >= RY) & (yy <= EY) & (xx >= roof_edge(yy, 0)) & (xx <= roof_edge(yy, 1))
    t = (xx - X1) / DX; side = (t >= 0) & (t <= 1) & (yy <= BASE + DY * t) & (yy >= TOP + DY * t - RISE * (1 - np.abs(2 * t - 1)))
    front = (xx >= X0) & (xx <= X1) & (yy >= TOP - 2) & (yy <= BASE)
    # far slope: only its edge shows beyond the gable
    b0 = np.array([X1 + OV + RX, RY]); s = (xx - b0[0]) / (DX / 2 + 2); far = (s >= -.05) & (s <= 1) & (yy >= RY + s * (RISE + DY / 2 + 6)) & (yy <= RY + s * (RISE + DY / 2 + 6) + 6)
    return yy, xx, roof, side, front, far, t


def guide(n="shop"):
    im = plaque(src("h_shop_d86", 8101)); a = key(im, shadow=False, white=True); ys, xs = np.where(a[..., 3] > 100); a = np.asarray(im).astype(float)[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; k = a.shape[1] / 288
    pick = lambda sx, sy: np.dstack([nd.map_coordinates(a[..., c], [sy * k, sx * k], order=1, mode="nearest") for c in range(3)])
    yy, xx, roof, side, front, far, t = masks(); out = np.full((H * K, W * K, 3), 255.); rng = np.random.default_rng(4)
    # gable wall: lime plaster in shade, timber frame following the depth direction
    n0 = nd.gaussian_filter(rng.normal(0, 1, t.shape), 2.2); n0 /= n0.std(); pl = np.array([168, 164, 152.]) * (1 + .025 * n0)[..., None]
    n1 = nd.gaussian_filter(rng.normal(0, 1, t.shape), 14); n1 /= n1.std(); pl *= (1 + .05 * n1)[..., None]
    v = BASE + DY * t - yy                                                                          # height above the ground on the gable
    pl *= np.clip(.72 + v / 60, .72, 1)[..., None]                                                    # damp foot
    wood = np.array([92, 62, 44.]); gr = 1 + .1 * np.sin(xx * 5 + np.sin(yy * .3)); vert = lambda c, w: np.abs(t - c) * DX < w / 2; hor = lambda h, w: np.abs(v - h) < w / 2
    tim = vert(.035, 5) | vert(.5, 4) | vert(.965, 5) | hor(WH - 2, 5) | hor(44, 3.4) | (hor(WH + 19, 4) & (np.abs(t - .5) < .3))
    pl = np.where(tim[..., None], wood * gr[..., None], pl)
    win = (np.abs(t - .27) * DX < 5.5) & (np.abs(v - 66) < 12); bar = win & ((((t * DX) % 3.4) < 1.1) | (np.abs(np.abs(v - 66) - 12) < 1.8) | (np.abs(np.abs(t - .27) * DX - 5.5) < 1.5))
    pl[win] = (30, 25, 24); pl[bar] = (108, 72, 46); foot = v < 7; pl[foot & side] = np.array([116, 114, 104.]) * (1 + .12 * np.sign(np.sin(t[foot & side] * 24)))[..., None]
    edge = np.clip((TOP + DY * t - RISE * (1 - np.abs(2 * t - 1)) + 17 - yy) / 15, 0, 1); pl *= (1 - .5 * edge)[..., None]          # shadow under the verge
    out[side] = pl[side]
    # front wall from the elevation
    sx = 13 + (xx - X0) / (X1 - X0) * 262; sy = 69 + (yy - TOP) / WH * 115; f = pick(sx, sy); sh = np.clip((TOP + DROP + 15 - yy) / 13, 0, 1); f *= (1 - .32 * sh)[..., None]; out[front] = f[front]
    # far slope edge, then the front slope: tile columns now run parallel to the verge
    out[far] = (74, 84, 94)
    vv = (yy - RY) / (EY - RY); xl, xr = roof_edge(yy, 0), roof_edge(yy, 1); u = (xx - xl) / (xr - xl); s0, s1 = 40 - 22 * vv, 249 + 21 * vv
    r = pick(s0 + (s1 - s0) * u, 16 + 48.5 * vv); r *= (1.06 - .1 * u)[..., None]; out[roof] = r[roof]
    im = Image.fromarray(np.clip(out, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im); q = lambda p: [(x * K, y * K) for x, y in p]
    # verge: barge board under a rounded tile edge, on both slopes of the gable
    R = [(float(roof_edge(y, 1)), y) for y in np.linspace(EY, RY, 14)]; B = [(X1 + OV + RX, RY), (X1 + OV + DX + 1, RY + RISE + DY / 2 + 7)]
    d.line(q([(x + .5, y + 4) for x, y in R + B[1:]]), fill=(70, 46, 34), width=int(4.4 * K), joint="curve"); d.line(q(R + B[1:]), fill=(60, 68, 78), width=4 * K, joint="curve"); d.line(q([(x - .8, y - 1) for x, y in R + B[1:]]), fill=(128, 142, 150), width=int(1.4 * K), joint="curve")
    L = [(float(roof_edge(y, 0)), y) for y in np.linspace(EY, RY, 14)]; d.line(q([(x + 1.5, y) for x, y in L]), fill=(104, 118, 128), width=3 * K, joint="curve")
    # ridge with thickness, pendant fish board at the gable top
    d.rectangle([RX * K + 2 * K, (RY - 7) * K, (X1 + OV + RX + 1) * K, (RY + 1) * K], fill=(70, 80, 90)); d.rectangle([RX * K + 2 * K, (RY - 7) * K, (X1 + OV + RX + 1) * K, (RY - 5) * K], fill=(134, 148, 156)); d.line(q([(RX + 2, RY - 2), (X1 + OV + RX, RY - 2)]), fill=(40, 48, 58), width=K)
    gx, gy = X1 + OV + RX - 1, RY + 8; d.polygon(q([(gx - 3, gy), (gx + 3, gy), (gx + 2.4, gy + 7), (gx, gy + 11), (gx - 2.4, gy + 7)]), fill=(84, 54, 38))
    im.save(f"sketches/h3_{n}.png"); return im


ART3 = ("detailed painterly game illustration, crisp edges, one small Tang dynasty village shop seen from a high three quarter bird's eye angle, the front facade faces the viewer and the right gable side wall recedes in shadow, "
        "big dark blue grey clay tile roof seen from above with parallel rounded tile columns running straight down the slope, thick straight ridge, timber barge board along the gable edge, lime plaster side wall with exposed dark timber posts and beams and one small lattice window, "
        "white lime plaster front with timber columns, lattice windows, open doorway with cloth curtain and shelves of jars, clay jars and potted plants at the wall, warm sunlight from the upper left, plain flat pure white background")




def cut(n="shop", dn=45):
    """-> <id>.png, <id>_roof, <id>_wall (same canvas, the game overlays them) and <id>_shadow (ground shadow, own layer)"""
    from style_assets import CHI, finish
    yy, xx, roof, side, front, far, t = masks(); a = np.asarray(Image.open(f"raw/h3_{n}_d{dn}_s9101.png").convert("RGB")).astype(float)
    bg = (a.min(2) > 246) & (np.ptp(a, axis=2) < 8); lab, m = nd.label(bg); al = ~np.isin(lab, np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])[1:]); al |= front | side; al[int((BASE + .6) * K):] = False
    low = (yy > BASE + DY * np.clip(t, 0, 1) + 1) & (xx > X1 + 1); al[low] = False
    sd = side & ~(xx < X1 + .6); a[sd] *= np.array([.76, .75, .72]) * (1 - .16 * t[sd])[..., None]                               # gable turned away from the sun: darker, cooler
    rf = roof | far | (yy < RY + 1); hollow = nd.binary_dilation(roof | far, iterations=int(5.5 * K)) & ~side & ~front & al; rf |= hollow; v = np.zeros_like(rf)
    box = lambda q: np.asarray(Image.fromarray(q.astype(np.float32)).resize((W, H), Image.BOX))
    p = np.dstack([box(a[..., c] * al) for c in range(3)] + [box(al * 255.)]); p[..., :3] /= np.clip(p[..., 3:] / 255, 1e-3, 1); on = p[..., 3] > 120
    rgb = p[..., :3]; rgb = rgb + .75 * (rgb - nd.gaussian_filter(rgb, (1, 1, 0))); g = rgb @ [.299, .587, .114]; rgb = (g[..., None] + (rgb - g[..., None]) * 1.12 - 110) * 1.12 + 108; rgb = np.where(((rgb[..., 0] > rgb[..., 2] * 1.5) & (np.mgrid[0:H, 0:W][1] > X1 + 1))[..., None], rgb * [.86, .98, .95], rgb); rgb = quant(rgb)
    out = np.dstack([rgb * on[..., None], on * 255]).astype(np.uint8); e = on & ~nd.binary_erosion(on); out[e, :3] = (out[e, :3] * .5).astype(np.uint8); out[e, :3] = quant(out[e, :3].astype(float))
    R = (box(rf * 1.) > .5) & on
    # owl tails: the hand-placed pair from the sample, one at each end of the ridge
    pal = {"k": "15151a", "m": "4a4f56", "l": "868b89", "d": "34373e", "g": "666c70"}
    rows = CHI.strip("\n").split("\n"); w = max(map(len, rows)); y0 = int(RY) - 5 - len(rows) + 3
    for x0, flip in ((int(RX) + 2, 0), (int(X1 + OV + RX) + 2 - w, 1)):
        for j, r in enumerate(rows):
            for i, ch in enumerate(r.ljust(w, ".")):
                if ch in ". ": continue
                x = x0 + (i if flip else w - 1 - i); c = pal.get(ch, "4a4f56"); out[y0 + j, x] = (*(int(c[q:q + 2], 16) for q in (0, 2, 4)), 255); R[y0 + j, x] = True
    out = out[8:BASE + 1]; R = R[8:BASE + 1]                                                     # foot of the wall on the last row
    os.makedirs("out/houses", exist_ok=True); D = "out/houses/"; Image.fromarray(out).save(D + n + ".png")
    r = out.copy(); r[~R] = 0; Image.fromarray(r).save(D + n + "_roof.png"); w_ = out.copy(); w_[R] = 0; Image.fromarray(w_).save(D + n + "_wall.png")
    # ground shadow: light from the upper left, so it falls to the right of the gable
    s = Image.new("L", (W + 60, H)); ImageDraw.Draw(s).polygon([(X1, BASE), (X1 + DX, BASE + DY), (X1 + DX + 44, BASE + DY + 10), (X1 + 48, BASE + 3), (X0 + 14, BASE + 3), (X0, BASE)], fill=96)
    b = np.zeros((H, W + 60, 4), np.uint8); b[..., :3] = (21, 21, 26); b[..., 3] = np.asarray(s); b = b[8:]; Image.fromarray(b).save(D + n + "_shadow.png")
    c = Image.new("RGBA", (W + 60, H), (92, 104, 62, 255)); c.alpha_composite(Image.fromarray(b)); c.alpha_composite(Image.fromarray(out)); c.resize((c.width * 4, c.height * 4), 0).save("out/preview/t.png"); print(out.shape, on.any(1).argmax())


if __name__ == "__main__":
    os.makedirs("out/houses", exist_ok=True); m = sys.argv[1]
    if m == "guide": guide().resize((W * 4, H * 4), Image.LANCZOS).save("out/preview/t.png")
    if m == "gen":
        import gen
        g = guide(); w, h = 1440, 1040
        for dn in sys.argv[2:]: gen.run(f"h3_shop_d{dn}", dict(w=w, h=h, seeds=[9101], init="sketches/h3_shop.png", denoise=int(dn) / 100, prompt=ART3))
    if m == "cut": cut()
