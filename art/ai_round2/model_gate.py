# -*- coding: utf-8 -*-
"""Village gate: two weathered posts, tie beams with an inverted-V strut between them, two bracket sets and a narrow tiled roof.
Posts stand 4 cells apart (3 free cells between them). Front +z."""
from house_kit import *
from model_rocks import star
AGED = ("23160f", "3a2418", "553724", "836b4b"); RED = ("35120f", "561e19", "7c2e25", "a04534")


def post(W, u, v, rng, along=0, foot=.9):
    """salt-bleached post: split along the grain, ochre paint left only under the eaves, damp foot"""
    y = W[..., 1]; o = wood(W, u, v, rng, along=along, c=("3a2418", "553724", "836b4b", "8d816c")); p = nz(W * [2, .8, 2], 1.6, 3, 3) + (y - 2.2) * .75 > .1; q = wood(W, u, v, rng, along=along, tone=.08, c=("3a2418", "561e19", "744d32", "a5643c")); o[p] = q[p]; k = np.clip(1 - y / foot, 0, 1); o = o * (1 - .35 * k)[..., None]; s = np.abs(nz(np.dstack([(v if along else u) * 11, (u if along else v) * .7, u * 0]), 1, 7)) < .035; o[s] = C3("23160f"); m = nz(W, 2.4, 9, 3) + .75 * k > .62; o[m] = ramp(.5 + .5 * nz(W, 9, 4), "2f3516", "48501f", "65692b")[m]; return o


def rag(W, u, v, rng, k=0):
    h, w = u.shape; y, x = np.mgrid[0:h, 0:w]; f = y / h; a = (np.abs(x - w / 2 - 1.5 * np.sin(y * .25 + k)) < w * (.42 - .10 * f)) & (y < h * (.80 + .2 * rnd(np.floor(x / 2) * 7.7 + k))); return np.dstack([ramp(.55 + .3 * np.sin(x * 1.3 + y * .12) + .15 * nz(W, 7, 1) - .15 * f, *RED), a * 255.])


def gate():
    n = "village_gate"; m = Model(n, 4); r = np.random.default_rng(6); X = 1.7; T = Roof(2.42, .86, 3.74, 4.22, sag=.05, up=.12, old=.9); T.build(m, 2); T.ridge(m, 2.30, tails=True, tail=.42, h=.8); T.barge(m, .17, OLD)
    for s in (-1, 1):
        m.lathe((s * X, -.03, 0), [(.33, 0), (.35, .12), (.30, .24), (.20, .28)], rubble, n=8, sz=.3); m.tube([(s * (X + .015), .2, 0), (s * X, 1.7, .01 * s), (s * X, 3.42, 0)], [.165, .155, .14], post, n=8, cap=False)
        for z in (-1, 1): m.beam((s * X, 1.72, z * .10), (s * X, -.02, z * .86), .10, .10, post, foot=.5); m.box(s * X - .15, -.03, z * .86 - .15, s * X + .15, .10, z * .86 + .15, stone, "FBLRT", w=2, h=2)                # raking props, front and back
        m.lathe((s * X, 1.60, 0), [(.175, 0), (.185, .03), (.175, .10)], rope, n=8, c="a0855e"); m.lathe((s * X, 1.70, 0), [(.175, 0), (.18, .03), (.17, .07)], rope, n=8, c="8d816c")
        for d in ((0, 1), (0, -1)): bracket(m, s * X, 0, 3.40, d, AGED, .82, .46)
    m.beam((-X - .02, 2.80, 0), (X + .02, 2.80, 0), .15, .26, wood, c=AGED, tone=.02); m.beam((-X - .30, 3.32, 0), (X + .30, 3.32, 0), .22, .13, wood, c=AGED, tone=.10)
    for s in (-1, 1): m.beam((s * .04, 3.22, 0), (s * .40, 2.95, 0), .10, .11, wood, c=OCHRE, tone=.05); m.box(s * 1.02 - .055, 2.92, -.055, s * 1.02 + .055, 3.26, .055, wood, "FBLR", along=0, c=OCHRE); m.beam((s * (X - .10), 2.44, 0), (s * (X - .46), 2.70, 0), .08, .11, wood, c=AGED)
    m.box(-.085, 3.17, -.085, .085, 3.27, .085, wood, "FBLRD", c=OCHRE, tone=.12); m.beam((-2.05, 3.72, .44), (2.05, 3.72, .44), .09, .11, wood, c=AGED); m.beam((-2.05, 3.72, -.44), (2.05, 3.72, -.44), .09, .11, wood, c=AGED); [m.beam((x, 3.76, -.80), (x, 3.76, .80), .06, .06, wood, c=OLD) for x in np.linspace(-2.0, 2.0, 9)]
    bd = ("2b1f18", "3a2418", "553724")
    for s in (1, -1): i0 = len(m.S); m.box(-.74, 0, 0, .74, .52, .05, sign(["白沙澳"], 16, fg="ded3b7", bg=bd, step=17, rim="744d32"), "F"); m.box(-.74, 0, 0, .74, .52, .05, wood, "BLRTD", c=OLD); move(m, i0, rot("y", 0 if s > 0 else 180) @ rot("x", -7), (0, 2.40, .12 * s)); [m.tube([(x, 2.98, .09 * s), (x, 2.90, .07 * s)], .014, rope, n=4, cap=False) for x in (-.55, .55)]
    i0 = len(m.S); m.box(-.26, 0, 0, .26, 1.42, .045, sign(["白", "沙", "澳"], 16, fg="ded3b7", bg=bd, step=17, rim="744d32", ), "F"); m.box(-.26, 0, 0, .26, 1.42, .045, wood, "BLRTD", c=OLD); move(m, i0, rot("y", -90), (-X - .165, 1.76, 0))                                                    # upright board on the side the fixed camera sees when the gate spans the west road
    for s, a in ((1, .25), (-1, -.25)): i0 = len(m.S); m.quad((-.10, -.62, 0), (.10, -.62, 0), (.10, 0, 0), (-.10, 0, 0), rag, k=s, group="leafcloth", N=A(0, .4, .9)); m.quad((-.05, -.44, .02), (.15, -.44, .03), (.11, 0, .01), (-.07, 0, .01), rag, k=s + 3, group="leafcloth", N=A(0, .4, .9)); move(m, i0, rot("y", 38), (X + .06, 1.72, .19)) if s > 0 else move(m, i0, rot("y", -65), (-X - .12, 1.72, .16))
    for x, y, z, a, q in ((X + .02, 1.30, .175, 10, .13), (X - .05, 1.08, .185, 40, .10)): i0 = len(m.S); m.quad((-q, -q, 0), (q, -q, 0), (q, q, 0), (-q, q, 0), star, group="leaf", N=A(0, .3, .95)); move(m, i0, rot("z", a), (x, y, z)); m.tube([(x, y + q * .8, z), (x, 1.62, .17)], .008, rope, n=3, cap=False)            # two dried starfish: safe return
    for x, y, z in ((-1.25, 4.02, .36), (.45, 3.99, .42), (1.55, 4.0, .40), (-.3, 4.0, -.40)): pebble(m, (x, y - .04, z), .09, .7, r)
    for x, z, s in ((-1.98, .30, .40), (-1.45, -.34, .30), (2.02, .26, .36), (1.42, .42, .26), (1.75, -1.02, .34), (-1.9, 1.02, .3)): tuft(m, x, z, s)
    pebble(m, (-2.1, .02, -.3), .13, .8, r); pebble(m, (1.36, .02, -.36), .10, .8, r); return save(m, n)


if __name__ == "__main__": gate()
