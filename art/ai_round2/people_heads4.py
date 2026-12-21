# -*- coding: utf-8 -*-
"""Heads, batch 6: Pei Zhao at the height of his power. hero_prime: the same face under a black gauze futou, two soft tails hanging behind.
hero_night: Yishui Tower night gear, a slate hood and a cloth over nose and mouth, only the eyes and brows show."""
from people_heads import HEAD, HP
from people_heads2 import shut

CAP = dict(G="1f2129", g="121318", L="454b5b", T="2b2f3a")
HOOD = dict(G="3b4357", g="2b3140", L="56607a", T="2b3140", m="3b4357", n="2b3140", o="56607a")


def pad(d): return [list("....." + r.ljust(17, ".") + ".....") for r in HEAD["hero", d][1].strip("\n").split("\n")]


def futou(d):
    L = pad(d)
    for y in range(0, 9):
        for x in range(27):
            if L[y][x] in "GgL": L[y][x] = {"G": "G", "g": "g", "L": "L"}[L[y][x]]
    for x in range(27):                                                                              # the band where the cap meets the brow
        if L[8][x] in "Ggk" and 6 < x < 21 and d != "side" or d == "side" and L[8][x] in "Gg": L[8][x] = "T"
    if d == "side":                                                                                  # tails from the back of the cap, down behind the neck
        for y, xs in ((8, (5,)), (9, (4, 5)), (10, (4,)), (11, (4,)), (12, (3, 4)), (13, (3,)), (14, (3,)), (15, (3, 4)), (16, (4,))):
            for x in xs: L[y][x] = "g" if x == xs[-1] else "k"
            L[y][xs[0] - 1] = "k" if L[y][xs[0] - 1] == "." else L[y][xs[0] - 1]
        L[17][4] = "k"
    if d == "up":
        for y in range(9, 22):
            if y >= len(L): L.append(list("." * 27))
            for x, ch in ((11, "k"), (12, "g"), (13, "k"), (14, "g"), (15, "k")):
                if y < 19 or ch == "k" or L[y][x] == ".": L[y][x] = ch if not (y > 18 and ch == "g") else "k"
    if d == "down":
        for y in (9, 10, 11):
            for x in (5, 21):
                if L[y][x + (1 if x < 10 else -1)] != ".": pass
    return {**HP, **CAP}, "\n".join("".join(r) for r in L).rstrip()


def hood(d):
    L = pad(d); face = [y for y, r in enumerate(L) if "w" in r]; e0, e1 = (face[0], face[-1]) if face else (99, 99)
    for y, r in enumerate(L):
        for x, ch in enumerate(r):
            if y < e0 - 1 and ch in "GgLbH": r[x] = {"G": "G", "g": "g", "L": "L", "b": "g", "H": "G"}[ch]
            elif y == e0 - 1 and ch in "GgLH": r[x] = "g"
            elif y > e1 and ch in "hsSrwb": r[x] = {"h": "m", "s": "n", "S": "n", "r": "n", "w": "m", "b": "n"}[ch]
            elif e0 <= y <= e1 and ch == "b" and d != "up" and (x < 7 or x > 19): r[x] = "n"             # the hood comes forward over the temples
    if d == "up":
        for y, r in enumerate(L):
            for x, ch in enumerate(r):
                if ch in "bHhsS" and y > 2: r[x] = {"b": "g", "H": "G", "h": "n", "s": "n", "S": "n"}[ch]
    if d != "down":                                                                                  # the knot at the back of the hood, two short ends
        x0 = 4 if d == "side" else 12
        for y, xs in ((9, (x0, x0 + 1)), (10, (x0 - 1, x0)), (11, (x0 - 1,)), (12, (x0 - 1,)), (13, (x0 - 2,))):
            for x in xs:
                if 0 <= x < 27 and L[y][x] in ".k": L[y][x] = "o"
            for x in (xs[0] - 1, xs[-1] + 1):
                if 0 <= x < 27 and L[y][x] == ".": L[y][x] = "k"
    return {**HP, **HOOD}, "\n".join("".join(r) for r in L).rstrip()


for d_ in ("down", "side", "up"):
    for n, f in (("hero_prime", futou), ("hero_night", hood)): HEAD[n, d_] = f(d_); HEAD[n, d_ + "_shut"] = (HEAD[n, d_][0], shut(HEAD[n, d_][1]))
