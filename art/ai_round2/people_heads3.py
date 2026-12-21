# -*- coding: utf-8 -*-
"""Heads of batch 4: archer, Wu San, Chu Liu, Ma Ping, and Shen Duo's official hat. One letter = one pixel."""
from people_heads import HEAD, INK
from people_heads2 import P, TAN, DARK, PALE, SKIN, HAIR, RED, SHEN, shut
BOW = P(TAN, RED, b="15151a", H="34373e", g="4a3b2a", m="804E32", h="D9A67C")
WU = P(DARK, RED, b="15151a", H="34373e", W="f2ead2", m="5c211b", e="f2ead2", E="c7ba9d", x="8a5236")
CAP = {**SHEN, "h": "E6B286", "s": "C98A62", "S": "96603F", "R": "7c2e25", "c": "c77f2c", "C": "e0a348"}
CHU = {**CAP, "b": "23160f", "H": "4a3b2a"}; MA = {**CAP, "h": "C98F66", "s": "A66E4A", "S": "744A30", "b": "23160f", "B": "4a3b2a", "q": "b5604a"}

HEAD.update({
 ("pirate_bow", "down"): (BOW, """
.......kkkk......
......kbHbbk.....
......kbbbbk.....
....kkkrrrkkk....
...kbHHbbbbbbk...
..kbHHbbbbbbbbk..
..kbHbbbbbbbbbk..
..krrrrrrrrrddk..
..kkkkkkkkkkkkk..
..kbbhhhhhhsbbk..
..kbhhhhhhhhsbk..
..kbbbbhhbbbbSk..
..khhwkhhwkhsSk..
..khhhhshhhhsSk..
..khhhhshhhssSk..
...kShhsshhSSk...
...kkShhhhSSkk...
....kkhmmmSSk....
.....khgggSk.....
......kggSk......
.......kkk......."""),
 ("pirate_bow", "side"): (BOW, """
..kkkk...........
.kbHbbk..........
kbHbbbkkkkkk.....
kbbkkrkbHbbbkk...
kbbk.kbHHbbbbbk..
kbk..kbHbbbbbbbk.
kbk.kkrrrrrrrrdk.
kk.krrrrrrrrrddk.
...kkkkkkkkkkkkk.
...kbbbbbhhhhhhk.
...kbbbhShhhhhhk.
...kbbbsShhhbbbk.
....kbbshhhhhwkhk
....kkbshhhhhhhhk
.....kSshhhShhhk.
.....kSsshhhShhk.
......kSsshhhmmk.
......kSsshhhgk..
......kSsssgggk..
......kSssSkkk..."""),
 ("pirate_bow", "up"): (BOW, """
.......kkkk......
......kbHbbk.....
......kbbbbk.....
....kkkrrrkkk....
...kbHHbbbbbbk...
..kbHHbkbbbbbbk..
..kbHbbkbHbbbbk..
..krrrrrrrrrddk..
..kkkkkkrdkkkkk..
..kbbbkbHbkbbbk..
..kbHbkbbbkbHbk..
..kbHbkbHbkbHbk..
..kbbbbkbbkbbbk..
..kbbHbkbkbbHbk..
...kbbbbkbbbbk...
...kkbbbbbbbkk...
.....kkkkkkk.....
.....khhssSk.....
.....khssSSk....."""),
 ("wu_san", "down"): (WU, """
......kkkkkk.....
.....kbHHbbbk....
..kk.kbHbbbbk.kk.
.kbbkkkrrrrkkkbbk
.kbHbbbHHbbbbbbbk
kbbHHbbbHbbbHbbbk
kbHHbbbHbbbbbHbbk
kbHbbbbbbbbbbbbbk
kllrrrrrrrrrrrddk
klrrrrrrrrrrrdddk
kbkkkkkkkkkkkkkbk
kbbhhhhhhhhhssbbk
.kbbbbhhhhbbbbbk.
.kbhhkbhhbkhhsbk.
.khhxwkhhwkhhsSk.
.khhxhhsshhhssSk.
ekhhhhhsshhhssSk.
EkbbhbbbbbbhsbSk.
e.kbbbWWWWbbbbk..
..kbbbmWWmbbbbk..
...kbbbbbbbbbk...
....kbHbbbHbk....
.....kkbbbkk.....
.......kkk......."""),
 ("wu_san", "side"): (WU, """
......kkkkk......
.....kbHHbbk.....
.kk..kbHbbbk.....
kbbkkkkrrrkkkk...
kbHbbbHHbbbbbbk..
.kbHHbbHbbbbbbbk.
kbbHbbbbbbbbbbbk.
kbHbbbbbbbbbbbbk.
kklrrrrrrrrrrrdk.
rdklrrrrrrrrrddk.
drkkkkkkkkkkkkkk.
kkkbbbbbbhhhhhhk.
.kbbbbbShhhhbbbk.
..kbbbsShhhhhkhk.
..kbbbshhhhhhwkhk
...kbbshhhhhhhhhk
...kekhhhhhxhhhhk
...kEkbhhhbbbbbk.
....ekbbbbbWWWk..
....kbbbbbbmWWk..
.....kbbHbbbbbk..
.....kbbbbHbbk...
......kkbbbkk....
........kkk......"""),
 ("wu_san", "up"): (WU, """
......kkkkkk.....
.....kbHHbbbk....
..kk.kbHbbbbk.kk.
.kbbkkkrrrrkkkbbk
.kbHbbbHHbbbbbbbk
kbbHHbbbHbbbHbbbk
kbHHbbbHbbbbbHbbk
kbHbbbbbbbbbbbbbk
kllrrrrkkrrrrrddk
klrrrrkrrkrrrdddk
kkkkkkkrdkkkkkkkk
kbbHbkrdkrkbbHbbk
kbHbbkrkbkrkbbHbk
kbHbbbkbbbkbbbHbk
kbbHbbbbHbbbbHbbk
.kbHbbbHbbbbbHbk.
.kbbbHbbbbHbbbbk.
.kbkbHbbHbbbHbk..
..k.kbkbbHkbk....
.....khkbkSk.....
.....khhssSk....."""),
 # hat knocked to one side
 ("zhu_liu", "down"): (CHU, """
........kkkkk....
.......kLGGggk...
......kkGGgggk...
....kkkGGggggkk..
..kkLLGkkkkGggkk.
.kLLGGGGGGGGgggk.
.kLGGGGGGGGgggkk.
.kGGGGGGGggkkkbk.
.kGGGGkkkkkhhsbk.
.kkkkkbhhhhhhsbk.
.kbbbhhhhhbbbbbk.
.kbhhbbhhhhhhsbk.
.khhhwkhhhwkhsSk.
.khhhwkhhhwkssSk.
.khhhhhshhhhssSk.
..khhhhshhhssSk..
..kkhhhhhhhssSk..
...khhmmmhssSk...
....kkhhhssSk....
.....kksSSkk.....
.......kkk......."""),
 ("zhu_liu", "side"): (CHU, """
..kkkkk..........
.kLGGggk.........
.kGGgggkkk.......
.kGggggGGgkkk....
.kkGGkkkGGgggk...
.kLGGGGkkkkkggkk.
.kLGGGGGGGGGgggk.
.kGGGGGGGGGggggk.
.kkGGGGGGGgkkkkk.
..kkkkkkkkkhhhhk.
..kbbbbbhhhhbbbk.
..kbbbbhhhhbhhhk.
..kkbbsShhhhwkhk.
...kbbshhhhhwkhhk
...kkbshhhhhhhhhk
....kSshhhhhhhhk.
.....kSsshhhhmmk.
.....kSssshhhhk..
......kSssskkk...
......kSssSk....."""),
 ("zhu_liu", "up"): (CHU, """
....kkkkk........
...kLGGggk.......
...kGGgggkk......
..kkGGggggkkk....
.kkLGkkkkGggGkk..
.kLGGGGGGGGGgggk.
.kkGGGGGGGGggggk.
.kbkkGGkkGgggggk.
.kbbbkkLGkkggggk.
.kbbbbkGgkbkkkkk.
.kbHbbkGgkbbbbbk.
.kbbbbkGgkbbbbbk.
.kbbbbbkkbbbbbbk.
..kbbbbbbbbbbbk..
..kkbbbbbbbbbkk..
....kkkkkkkkk....
.....khhssSk.....
.....khssSSk....."""),
 ("ma_ping", "down"): (MA, """
.....kkkkkk......
....kLGGGggk.....
...kkGGgggkkkk...
..kLLGkkkkGgggk..
.kLGGGGGGGGggggk.
.kGGGGGGGGgggggk.
.kGGGGGGGggggggk.
.kRRRRRRRRRRRRRk.
.kbhhhhhhhhhssbk.
.kbhhShhhhShhsbk.
.kbbbbbhhbbbbbbk.
.kbhhwkhhhwkssbk.
.khhhhhshhhhqqSk.
.kbhhhhshhhqqsbk.
.kbbhhsssshhsbbk.
.kbBbbbbbbbbBbbk.
.kbbBbmmmmbbbbbk.
..kbbbBbbbBbbbk..
..kbBbbbBbbbBbk..
...kkbBbbbbBkk...
.....kkbBbkk.....
.......kkk......."""),
 ("ma_ping", "side"): (MA, """
...kkkkkk........
..kLGGGggk.......
..kGGGgggkkkk....
.kkLGkkkkGggggk..
.kLGGGGGGGGGgggk.
.kGGGGGGGGGggggk.
.kGGGGGGGGgggggk.
.kRRRRRRRRRRRRRk.
..kbbbbbhhhhhhhk.
..kbbbbhShhhhShk.
..kbbbsShhhhbbbk.
...kbbsShhhhwkhk.
...kbbshhhhhhhhhk
...kbbbhhhhhhhhhk
....kbBbhhhhbbbk.
....kbbbbBbbbbbk.
....kbBbbbbbbmmk.
.....kbbBbbBbbbk.
.....kbbbbbbbBk..
......kkbBbbkk...
.......kkkkk....."""),
 ("ma_ping", "up"): (MA, """
.....kkkkkk......
....kLGGGggk.....
...kkGGgggkkkk...
..kLLGkkkkGgggk..
.kLGGGGGGGGggggk.
.kGGGGGGGGgggggk.
.kGGGGGGGggggggk.
.kRRRRRRRRRRRRRk.
.kkkkkkRRkkkkkkk.
.kbbBbkGgkbbBbbk.
.kbBbbkGgkbbbBbk.
.kbBbbkGgkbbbBbk.
.kbbbbbkkbbbbbbk.
..kbbBbbbbbBbbk..
..kkbbbbbbbbbkk..
....kkkkkkkkk....
.....khhssSk.....
.....khssSSk....."""),
})


def official(d):
    """Shen Duo: stiff black wings, a copper flame plate on the front, a dark-red band"""
    pal, t = HEAD["xiaoqi", d]; L = [list("....." + r.ljust(17, ".") + ".....") for r in t.strip("\n").split("\n")]

    def cell(x, y, ch): L[y][x] = ch
    for x in range(27):
        if L[8][x] in "Gg": L[8][x] = "R"
        if d != "side" and L[8][x] == "R" and x % 4 == 2: L[8][x] = "c"
    wing = ((-1, "down"), (1, "down")) if d != "side" else ((-1, "side"),)
    for o, _ in wing:
        x0 = 13 + 8 * o - (o < 0) * 0
        for i in range(0, 6):
            x = x0 + o * i; dy = (i + 1) // 3 if d == "side" else 0
            if not 0 <= x < 27: continue
            for j, ch in ((5, "k"), (6, "L" if i % 3 == 0 else "G"), (7, "k")):
                if i == 5: ch = "k"
                if L[j + dy][x] in ".k" or i > 0: cell(x, j + dy, ch)
    if d == "down":
        for y, r in ((3, ".k."), (4, "kCk"), (5, "kcCk"), (6, "kccRk"), (7, "kkkk")):
            for i, ch in enumerate(r):
                if ch != ".": cell(12 + i - (len(r) > 3), y, ch)
    if d == "side":
        for y, r in ((4, "kk"), (5, "Ck"), (6, "cC"), (7, "kc")):
            for i, ch in enumerate(r): cell(18 + i, y, ch)
    if d == "up":
        for y, r in ((10, "R"), (11, "R"), (12, "R")): cell(13, y, r)
    return {**pal, "R": "7c2e25", "c": "c77f2c", "C": "e0a348"}, "\n".join("".join(r) for r in L)


for d_ in ("down", "side", "up"): HEAD["xiaoqi", d_] = official(d_)
for (n, d) in [k for k in HEAD if k[0] in ("pirate_bow", "pirate_fork", "wu_san", "zhu_liu", "ma_ping", "xiaoqi") and not k[1].endswith("_shut")]: HEAD[n, d + "_shut"] = (HEAD[n, d][0], shut(HEAD[n, d][1]).replace("WWWW", "bWWb").replace("mWWm", "bmmb") if n == "wu_san" else shut(HEAD[n, d][1]))
