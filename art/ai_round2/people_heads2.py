# -*- coding: utf-8 -*-
"""Heads of batch 3 (villagers, sea raiders, Shen Duo), placed pixel by pixel like people_heads.py. One letter = one pixel. Registers them in HEAD."""
from people_heads import HEAD, INK
SKIN = dict(h="E6B286", s="C98A62", S="96603F"); TAN = dict(h="D99C6C", s="B5774C", S="804E32"); DARK = dict(h="C98F66", s="A66E4A", S="744A30"); PALE = dict(h="ECC49C", s="D99577", S="A0684E")
HAIR = dict(b="23160f", H="553724"); RED = dict(l="bf674c", r="a04534", d="7c2e25")
def P(*ds, **k):
    o = dict(k=INK, w="ab9d84")
    for d in ds: o.update(d)
    o.update(k); return o


BLADE = P(TAN, HAIR, RED, m="7c2e25", H="4a3b2a"); FORK = P(DARK, RED, b="23160f", B="4a3b2a", H="4a3b2a", m="744A30")
SHEN = P(PALE, g="1c1d23", G="2b2d35", L="4a4f56", b="15151a", w="868b89", m="A0684E")
ZHOU = P(SKIN, HAIR, m="a04534", W="f2ead2", p="D98F6A", u="566a76", U="748992"); WANG = P(DARK, a="d0cdbf", A="A9A69C", D="8d816c", m="804E32", h="D9A67C", s="B5774C")
HE = P(PALE, b="15151a", H="34373e", m="a04534", y="A66E4A", Y="d4bd92", p="E0A080"); YOU = P(SKIN, HAIR, R="a04534", m="a04534", W="f2ead2", p="D98F6A")
SALT = P(DARK, t="d4bd92", T="bba075", c="a0855e", C="836b4b", x="66523a", b="23160f", m="744A30")

HEAD.update({
 ("pirate_blade", "down"): (BLADE, """
.....kkkkkk......
...kkbbHbbbkk....
..kbbHHbbbbbbkk..
.kbbHHbbbHbbbbbk.
.kbHbbbbHbbbbbbk.
.kllrrrrrrrrrddk.
.klrrrrrrrrrdddkk
.kdkkddddddkkkdkrk
.kbbbkkkkkkbbbbkdk
.kbhbbhhhbhhsbbkk
.kbhhkhhhkhhsSbk.
.khhwkhhhwkhsSbk.
.khhwkhhhwkssSk..
.khhhhhshhhssSk..
..khShhshhSsSk...
..kkhhShShhsSk...
...ksmmmmsssSk...
....kkhhssSSk....
.....kkSSSSk.....
......kkkkk......"""),
 ("pirate_blade", "side"): (BLADE, """
.....kkkkk.......
...kkbHbbbkkk....
..kbHHbbbbbbbk...
.kbHHbbbbHbbbbk..
.kbHbbbbHbbbbbbk.
kklrrrrrrrrrrrdk.
kdklrrrrrrrrrddk.
rkrdrddddddddkkk.
kdkkkkkkkkkkkbbk.
kkkbbbbbbbbhhbhk.
..kbbbbbbShhhkkk.
...kbbbsShhhwkhk.
...kbbbshhhhwkhhk
....kkbshhhhhhhhk
.....kSshhShhhhk.
.....kSssShhhmmk.
......kSsshShSk..
......kSsssskkk..
......kSssSkk...."""),
 ("pirate_blade", "up"): (BLADE, """
.....kkkkkk......
...kkbbHbbbkk....
..kbbHHbbbbbbkk..
.kbbHHbbbHbbbbbk.
.kbHbbbbHbbbbbbk.
.kllrrrrrrrrrddk.
.klrrrrkkrrrrddk.
.kkdddkrdkddddkk.
.kbbkkkkkkkkbbbk.
.kbbbkrdkrkbbbbk.
.kbHbkrkbkrkbHbk.
.kbHbkkbbkdkbHbk.
.kbbHbbbbbkbbbbk.
..kbHbbbHbbbHbk..
..kkbbbbHbbbbkk..
....kbkbbkbbk....
.....khhssSk.....
.....khssSSk....."""),
 ("pirate_fork", "down"): (FORK, """
.....kkkkkk......
...kkllrrrrkk....
..klllrrrrrrdkk..
.klllrrrrrrrrddk.
.kllrrrdrrrrrddk.
.klrrrdrrrrrdddkk
.krrddrrrrddddkdk
.kkkkkkkkkkkkkkrk
.kbhhhhhhhhhssbkk
.kbbbbbhhbbbbsbk.
.kbhhkhhhhkhsSbk.
.khhwkhhhhwksSbk.
.kbhhhhshhhhssbk.
.kbBhhhsshhhsbbk.
.kbbBbbbbbbBbbbk.
.kbBbbmmmmbbbBbk.
..kbbBbbbbbBbbk..
..kkbbBbbBbbbkk..
....kbbBbbbbk....
.....kkbbbkk.....
.......kkk......."""),
 ("pirate_fork", "side"): (FORK, """
.....kkkkkk......
...kkllrrrrkk....
..klllrrrrrrdkk..
.klllrrrrrrrrddk.
.kllrrrrdrrrrddk.
kklrrrrdrrrrdddk.
kdkrrrdrrrdddddk.
krkkkkkkkkkkkkkk.
kdkkbbbbbhhhhhhk.
.kk.kbbbShhbbbbk.
....kbbsShhhkkhk.
....kbbshhhhwkhhk
....kbbbhhhhhhhhk
.....kbBhhhhbbhk.
.....kbbbbBbbbbk.
.....kbBbbbbbmmk.
......kbbBbbBbbk.
......kkbbbbbbk..
.......kkbBbkk...
.........kkk....."""),
 ("pirate_fork", "up"): (FORK, """
.....kkkkkk......
...kkllrrrrkk....
..klllrrrrrrdkk..
.klllrrrrrrrrddk.
.kllrrrrrrrrrddk.
.klrrrrkkrrrdddk.
.krrddkrdkddddkk.
.kkkkkkrdkkkkkbk.
.kbbbkrdkrkbbbbk.
.kbBbkrdkrdkbBbk.
.kbBbbkkbkdkbBbk.
.kbbBbbbbbkbbbbk.
.kbbBbbbBbbbBbbk.
..kbbbbbBbbbbbk..
..kkbbbbbbbbbkk..
....kkkkkkkkk....
.....khhssSk.....
.....khssSSk....."""),
 ("xiaoqi", "down"): (SHEN, """
.....kkkkkk......
....kLGGGggk.....
....kLGGgggk.....
....kGGggggk.....
..kkkkGGggkkkkk..
.kLLGGkkkkGGgggk.
.kLGGGGGGGGggggk.
.kGGGGGGGGgggggk.
.kGGGGGGGggggggk.
.kkkkkkkkkkkkkkk.
.kbhhhhhhhhhssbk.
.kbbbhhhhhbbbsbk.
.kbhhkkhhkkhhSbk.
.khhhwkhhwkhhsSk.
.khhhwkhhwkhssSk.
.khhhhhshhhhssSk.
..khhhhshhhhsSk..
..kshhhhhhhssSk..
...kshhmmmhsSk...
....kshhhssSk....
.....kkSSSkk.....
.......kkk......."""),
 ("xiaoqi", "side"): (SHEN, """
....kkkkkk.......
...kLGGGggk......
...kLGGgggk......
...kGGggggk......
..kkkGGggkkkkk...
.kLLGkkkkGGgggkk.
.kLGGGGGGGGggggk.
.kGGGGGGGGgggggk.
.kGGGGGGGggggggk.
.kkkkkkkkkkkkkkk.
..kbbbbbhhhhhhhk.
..kbbbbhbhhhbbbk.
..kbbbsShhhhhkkk.
...kbbsShhhhwkhk.
...kkbsshhhhwkhhk
....kSsshhhhhhhhk
....kSsshhhhhhhk.
.....kSsshhhhhhk.
.....kSssshhhmmk.
......kSssshhhk..
......kSsssskk...
......kSssSk....."""),
 ("xiaoqi", "up"): (SHEN, """
.....kkkkkk......
....kLGGGggk.....
....kLGGgggk.....
....kGGggggk.....
..kkkkGGggkkkkk..
.kLLGGkkkkGGgggk.
.kLGGGGGGGGggggk.
.kGGGGGGGGgggggk.
.kGGGGGGGggggggk.
.kkGGGgkkkgggggk.
.kbkkkkLGkkkkkbk.
.kbbbbkGgkbbbbbk.
.kbbGbkGgkbbGbbk.
.kbbGbkGgkbbGbbk.
.kbbbbbkkbbbbbbk.
..kbbbbbbbbbbbk..
..kkbbbbbbbbbkk..
....kkkkkkkkk....
.....khhssSk.....
.....khssSSk....."""),
 ("zhou_sao", "down"): (ZHOU, """
.........kkkk....
........kbHbbk...
.....kkkkbbbbkk..
...kkUUuuukkkuuk.
..kUUuuukbbbkkuuk
.kbkkuukbbbbbbkkk
.kbHHbkkbbbbbbbbk
.kbHbbkhkbbHbbbbk
.kbbbkhhhkbbHbbbk
.kbbkhhhhhkkbbbbk
.kbbhbbhhhbbhsbbk
.kbhhhhhhhhhhsSbk
.khhhwkhhhwkhssk.
.khhhwkhhhwkhssk.
.khphhhshhhphsSk.
..khhhhsshhhssSk.
..kkhmmmmmhhsSk..
...khhmWWmhssSk..
....kkhmmhssSk...
.....kksssSSk....
......kSSSSk....."""),
 ("zhou_sao", "side"): (ZHOU, """
...kkkk..........
..kbHbbkkkk......
.kbHbbbkUuukkk...
.kbbbbkUuuuuuuk..
..kkkkUuuukkkkuk.
..kbbkkkkkbbbbkk.
.kbbHHbbbbbbbbbk.
.kbHHbbbbbbbhbbk.
.kbHbbbbbbbhhhbk.
.kbbbbbbbbhhhhhk.
.kbbbbbShhhhbbhk.
..kbbbbsShhhhhhk.
..kkbbbShhhhwkhk.
...kkbbshhhhwkhhk
....kkbshhphhhhhk
.....kSshhhhhhhk.
.....kSsshhhmmmk.
......kSsshhhWk..
......kSssshhk...
......kSssskk....
......kSssSk....."""),
 ("zhou_sao", "up"): (ZHOU, """
......kkkkkk.....
.....kbHHbbbk....
.....kbHbbbbk....
...kkkbbbbbbkkk..
..kUUukkkkkkuuuk.
.kUuuuuuuuuuuuuuk
.kkkkuuuuuuuukkkk
.kbbbkkkkkkkkbbbk
.kbbHHbbkbbHbbbbk
.kbbHbbbkbbbHbbbk
.kbHHbbbkbbbHHbbk
.kbHbbbbkbbbbHbbk
.kbbbbbbkbbbbbbbk
.kbbHbbbkbbbHbbbk
..kbbHbbkbbHbbbk.
..kkbbbbkbbbbbkk.
....kkkkkkkkkk...
......khhssSk....
......khhssSk...."""),
 ("old_wang", "down"): (WANG, """
......kkkkk......
.....kaaAAAk.....
.....kaAAADk.....
...kkkkkkkkkkk...
..kaaaakaAAAAAk..
.kaaaAkAakAAAAAk.
.kaaAAkhhhkAAAADk
.kaAAkhhhhhkAAADk
.kaAkhhShShhkAADk
.kAAhhhhhhhhssADk
.kAhAAhhhhAAhsSDk
.khhhhhhhhhhhssk.
.khhkkkhhkkkhssk.
.khhhSshhhSshssSk
.khShhhshhhhSssSk
..khSshsshhSsssk.
..kkhShhhhhSssSk.
...khhmmmmhssSk..
....kkhSShssSk...
.....kksssSSk....
......kkkkkk....."""),
 ("old_wang", "side"): (WANG, """
..kkkk...........
.kaaAAkkkkkkk....
.kaAAAkaaAAAAkk..
.kAAADkaAAAAAAAk.
..kkkkaaAAAAAAAk.
..kkaaaAAAAAAAADk
.kaaaaAAAAAAhAADk
.kaaAAAAAAAhhhADk
.kaAAAAAAAhhShhk.
.kAAAAAAShhhhhhk.
.kAAADDsShhhhAAk.
..kAADDsShhhhhhk.
..kkADDshhhhkkkk.
...kkDsshhhhsShhk
....kSssShhhhhhhk
.....kSshShhhhhk.
.....kSsshShhmmk.
......kSsshhShhk.
......kSssshhkk..
.......kSssskk..."""),
 ("old_wang", "up"): (WANG, """
......kkkkk......
....kkaaaAAkk....
..kkkaaaAAAAkkk..
.kaakaaAAAADkAAk.
.kaakaAAAAADkAADk
.kaaakAAAADkAAADk
.kaAAakkkkkAAAADk
.kaAAAAAAAAAAAADk
.kAADAAADAAADAADk
.kAADAAADAAADAADk
.kAAADAAADADAADDk
..kAADAAADADAADk.
..kkAAAAAAAAADkk.
....kkkkkkkkkk...
.....khhssSk.....
.....khhssSk....."""),
 ("he_siniang", "down"): (HE, """
......kkkkk......
.....kbHHbbk.....
....kbHHbbbbk....
....kbHbbbbbk....
.kkkkbbbbbbbkkkk.
kYyykkbbbbbkkyyyk
.kkkkkkkkkkkkkkk.
...kbHHbbbbbbk...
..kbHHbbbbbbbbk..
.kbHHbbkkkbbbbbk.
.kbHbbkhhhkbbbbk.
.kbbbkhhhhhkbbbk.
.kbbkhhhhhhhkbbk.
.kbkbbhhhhbbbbbk.
.kbhhkkhhkkhhsbk.
.khhhwkhhwkhhsSk.
.khhhwkhhwkhssSk.
.khhphhshhhphsSk.
..khhhhshhhhsSk..
..kkhhhhhhhssSk..
...kkhhmmhssSk...
....kkhhhssSk....
.....kkSSSkk.....
......kSSSk......"""),
 ("he_siniang", "side"): (HE, """
...kkkkk.........
..kbHHbbk........
.kbHHbbbbk.......
.kbHbbbbbk.......
kkbbbbbbbkkkkk...
yykkbbbbkkyyYk...
kkkkkkkkkkkkk....
...kbHHbbbbbbkk..
..kbHHbbbbbbbbbk.
.kbHHbbbbbbbbbbk.
.kbHbbbbbbbbhbbk.
.kbbbbbbbbbhhhbk.
.kbbbbbbbbhhhhhk.
.kbbbbbbShhhhbbk.
..kbbbbsShhhhhkk.
..kkbbbsShhhwkhk.
...kkbbshhhhwkhhk
....kkbshhhphhhhk
.....kSshhhhhhhk.
.....kSsshhhhmmk.
......kSsshhhhk..
......kSssshkk...
......kSssSk.....
......kSssSk....."""),
 ("he_siniang", "up"): (HE, """
......kkkkk......
.....kbHHbbk.....
....kbHHbbbbk....
....kbHbbbbbk....
.kkkkbbbbbbbkkkk.
kyyykkbbbbbkkyyYk
.kkkkkkkkkkkkkkk.
...kbHHbbbbbbk...
..kbHHbbbbbbbbk..
.kbHHbbbbbbbbbbk.
.kbHbbHbbbHbbbbk.
.kbHbbHbbbHbbHbk.
.kbbbHbbbbbHbHbk.
.kbbbHbbbbbHbbbk.
.kbbHbbbbbbbHbbk.
.kbbHbbbbbbbHbbk.
..kbbbbbbbbbbbk..
..kkbbbbbbbbbkk..
...kkkbbbbbkkk...
.....kkkkkkk.....
.....khhssSk.....
.....khhssSk....."""),
 ("a_you", "down"): (YOU, """
..kkk.....kkk....
.kbHbk...kbHbk...
kbHbbbk.kbHbbbk..
kbbbbbkkkbbbbbk..
.kRRRkbbbkRRRk...
.kkbbbHHbbbbkk...
.kbbHHHbbbbbbbk..
.kbbHHbbbbbbbbk..
.kbbbbbbbbbbbbbk.
.kbbkbbkbbkbbbbk.
.kbkhkkhkkhkhsbk.
.khhhhhhhhhhhssk.
.khhkkhhhkkhhssk.
.khhwkhhhwkhhssk.
.khhwkhhhwkhhssk.
.kphhhhshhhphsSk.
..khhhhhhhhhsSk..
..kkhhmWmhhsSk...
....kkhmhssSk....
.....kksssSk.....
......kkkkk......"""),
 ("a_you", "side"): (YOU, """
...kkk...kkk.....
..kbHbk.kbHbk....
.kbHbbbkbHbbbk...
.kbbbbbkbbbbbk...
..kRRRkbkRRRk....
..kkbbHHbbbbkk...
.kbbHHHbbbbbbbk..
.kbbHHbbbbbbbbk..
.kbHbbbbbbbbbbbk.
.kbbbbbbbbbkbkbk.
.kbbbbbbbkhhkhkk.
.kbbbbbShhhhhhhk.
..kbbbbsShhhkkhk.
..kkbbbShhhhwkhk.
...kkbbshhhhwkhhk
....kSsshhphhhhk.
.....kSshhhhhhhk.
.....kSsshhhmmk..
......kSssshhk...
......kkSssskk..."""),
 ("a_you", "up"): (YOU, """
..kkk.....kkk....
.kbHbk...kbHbk...
kbHbbbk.kbHbbbk..
kbbbbbkkkbbbbbk..
.kRRRkbkbkRRRk...
.kkbHHbkbbHbkk...
.kbHHbbkbbbHbbk..
.kbHbbbkbbbbHbk..
.kbHbbbkbbbbHbbk.
.kbbbbHkbHbbbbbk.
.kbbbHbkbbHbbbbk.
.kbbbHbkbbHbbbbk.
.kbbHbbkbbbHbbbk.
.kbbHbbkbbbHbbbk.
.kbbbbbkbbbbbbbk.
..kkbbbkbbbbkkk..
....kkkkkkkkk....
.....khhssSk.....
.....khhssSk....."""),
 # a wide bamboo hat pressed down to the nose, thin moustache: 27 columns, drawn five columns further left
 ("peddler", "down"): (SALT, """
............kkk............
..........kktTckk..........
........kkttTTcCckk........
......kkttTtTTcTcCckk......
....kkttTttTtTTcTccCcCkk...
...kttTttTttTTTcTTccCcCck..
..kttTttTttTtTTTcTTccCcCCk.
.kxxxxxxxxxxxxxxxxxxxxxxxxk
..kkkkkkkkkkkkkkkkkkkkkkkk.
......kbbSSSSSSSSSSbk......
......kbSSkSSSSkSSSbk......
......khhhhhShhhhssSk......
......khhhhhShhhhssSk......
.......khhhhsshhhsSk.......
.......khbbbbbbbbsSk.......
.......kbhhmmmmhsbSk.......
........khhhbhhssSk........
.........kksbssSk..........
..........kSSSSk..........."""),
 ("peddler", "side"): (SALT, """
............kkk............
..........kktTckk..........
........kkttTTcCckk........
......kkttTtTTcTcCckk......
....kkttTttTtTTcTccCcCkk...
...kttTttTttTTTcTTccCcCck..
..kttTttTttTtTTTcTTccCcCCk.
.kxxxxxxxxxxxxxxxxxxxxxxxxk
..kkkkkkkkkkkkkkkkkkkkkkkk.
.......kbbbbSSSSSSSSk......
.......kbbbSsSSSSkkSk......
........kbbsShhhhhhhk......
........kbbshhhhhhhhhk.....
.........kSshhhhhhhhk......
.........kSsshhhhbbbk......
..........kSsshhhmmk.......
..........kSssshhbk........
..........kSsssskk.........
..........kSssSk..........."""),
 ("peddler", "up"): (SALT, """
............kkk............
..........kktTckk..........
........kkttTTcCckk........
......kkttTtTTcTcCckk......
....kkttTttTtTTcTccCcCkk...
...kttTttTttTTTcTTccCcCck..
..kttTttTttTtTTTcTTccCcCCk.
.kxxxxxxxxxxxxxxxxxxxxxxxxk
..kkkkkkkkkkkkkkkkkkkkkkkk.
......kbbbbbbbbbbbbbk......
......kbbbbbbbbbbbbbk......
......kbbbbbbbbbbbbbk......
.......kbbbbbbbbbbbk.......
.......kkbbbbbbbbbkk.......
.........kkkkkkkkk.........
..........khhssSk..........
..........khhssSk.........."""),
})

def shut(txt):
    """the same face with the eyes pressed shut: the open eye becomes one dark line on its lower row"""
    L = txt.strip("\n").split("\n"); E = [i for i, r in enumerate(L) if "wk" in r]
    if len(E) == 1:                                                                                  # one-row eyes: take the upper lid away as well
        r = L[E[0]]; q = [x for x in range(len(r)) if r[x:x + 2] == "wk"]; u = list(L[E[0] - 1])
        for x in q:
            for v in (x, x + 1):
                if u[v] == "k": u[v] = "h"
        L[E[0] - 1] = "".join(u)
        if any(u[x] in "bB" or u[x + 1] in "bB" for x in q) and len(L) > E[0] + 1:                        # brow right above the eye: the closed line goes one row lower
            v = list(L[E[0] + 1])
            for x in q:
                for i in (x, x + 1):
                    if v[i] in "hsSxq": v[i] = "k"
            L[E[0]] = L[E[0]].replace("wk", "hh"); L[E[0] + 1] = "".join(v)
    for i in E: L[i] = L[i].replace("wk", "kk" if i == E[-1] else "hh")
    return "\n".join(L)


for (n, d) in list(HEAD): HEAD[n, d + "_shut"] = (HEAD[n, d][0], shut(HEAD[n, d][1]))
