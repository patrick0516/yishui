# -*- coding: utf-8 -*-
"""Heads of the four, placed pixel by pixel: front, side (facing right) and back. One letter = one pixel."""
from people_px import HEADS as OLD
INK = "15151a"


def P(n, **k): return {**OLD[n][1], "k": INK, **k}


HP = dict(k=INK, g="23242a", G="34373e", L="4a4f56", b="15151a", h="ECC49C", s="D99577", S="A0684E", w="868b89", r="bf674c", H="34373e")
CP = P("old_fisher", D="8d816c")
HEAD = {
 ("hero", "down"): (HP, """
......kkkkk......
.....kLGGggk.....
.....kGGgggk.....
...kkkkgggkkkk...
..kLLLGGGGGgggk..
.kLLLGGGGGGggggk.
.kLGGGGGGGgggggk.
.kGGGGGGGggggggkk
.kkggggggggggkkgk
.kbbkkkkkkkkbbbkg
.kbhhhhhhhhssbbkg
.kbbbbhhhbbbsbbkk
.khhwkhhhwkhsSbk.
.khhwkhhhwkssSbk.
.khhhhhshhhssSk..
..khhhhshhhsSk...
..kkhhhhhhssSk...
...kkhrrhssSk....
....kkssssSk.....
.....kSSSSk......"""),
 ("hero", "side"): (HP, """
.....kkkkk.......
....kLGGggk......
....kGGgggk......
...kkkkgggkkkk...
..kLLLGGGGGGggk..
.kLLLGGGGGGGgggk.
.kLGGGGGGGGggggk.
.kGGGGGGGGgggggk.
kkkggggggggggkkk.
kggkkkkkkkkkkbbk.
kgkbbbbbhbhhhhhk.
kkkbbbbbhhhbbbhk.
..kbbbshhhhhwkhk.
..kbbsShhhhhwkhhk
..kkbssShhhhhhhhk
...kbsShhhhhhhhk.
...kkSsshhhhhhhk.
....kSssshhhrrk..
....kkSssshhhk...
.....kSSsskkk....
.....kSSssk......"""),
 ("hero", "up"): (HP, """
......kkkkk......
.....kLGGggk.....
.....kGGgggk.....
...kkkkgggkkkk...
..kLLLGGGGGgggk..
.kLLLGGGGGGggggk.
.kLGGGGGGGgggggk.
.kGGGGGGGggggggk.
.kGGGGGGgggggggk.
.kgGGGgkkkgggggk.
.kkggkLGkGgkggkk.
.kbbkkLGkGgkkbbk.
.kbbHbkGkGkbHbbk.
.kbbHbkGkgkbHbbk.
.kbbbHkGkgkbbbbk.
..kbbbkgkgkbbbk..
..kkbbbkbkbbbkk..
...kkbbbbbbbkk...
....kkhsssSkk....
.....khssSk......"""),
 ("fisher_wife", "side"): (P("fisher_wife"), """
......kkkkkk.....
....kkllrrrrkk...
...klllrrrrrrdk..
..klllrrrrrrrrdk.
..kllrrrrrrrrrddk
..klrrrrrrrrrrddk
.kkrrrrrrrrddddkk
kbbkddddddddbbbk.
kbHbkbbbbbhhhhbk.
kHbbybbbbhhhhhhk.
kbbbkbbShhhhhhhk.
.kkkkbbsShhhwkhk.
...kkbbshhhhwkhhk
....kkbshhphhhhhk
.....kSshhhhhhhk.
.....kSsshhhhrrk.
......kSsshhhhk..
......kSssskkk...
......kSssSk....."""),
 ("fisher_wife", "up"): (P("fisher_wife"), """
......kkkkkk.....
....kkllrrrrkk...
...klllrrrrrrdk..
..kllllrrrrrrrdk.
..kllrrrrrrrrrddk
.kllrrrrrrrrrrrdk
.klrrrrrrrrrrrddk
.krrrrrdddrrrrddk
.kdrrddkkkddrrddk
.kbddkbbbbbkddbbk
.kbbkbbHHbbbkbbbk
.kbbkbHbbbbyyyybk
.kbbkbbbbbbbkbbbk
.kbbbkbbbbbkbbbbk
..kbbbkkkkkbbbbk.
..kkbbbbbbbbbbkk.
....kkkhhssSkk...
......khhssSk....
......khhssSk...."""),
 # a plain length of grey hemp cloth wound round the topknot and tied over the forehead, ends hanging: folds cross, edges are not even
 ("old_fisher", "down"): (CP, """
.......kkkk
......keefgk
......kefggk
....kkkgfgkkkk
..kkeegkkkgffgkk
.keeefgeffgffgggk
.keefgeffgffgfggk
.kffgeffkkffgffgk
.kfgeffkefkgffggkkk
.kkkkkkeffgkkkkkkfgk
.kGhhkekkfkhhsGkkgfk
.kGhhkkhhkkhhsGGk.kk
.kGGGGhhhGGGosGGk
.khSkkkhhkkkossSk
.khhSwkhhhwkhssSk
.khhhhhshhhhhssSk
.khShhhshhhhSsSk
..khhhhsshhhssSk
..khShGGGGGhSsSk
..kGhGhhhhhGsGSk
...kGSkkkkkSGSk
....kGhGhGsGSk
.....kGsGsGkk
......kkkkk"""),
 ("old_fisher", "side"): (CP, """
......kkkk.......
.....keefgk......
.....kefggk......
...kkkgfgkkkk....
..keeegkkkgffkk..
.keeefffgefffggk.
.keefffgefffgfggk
.kffffgefffgffggk
kkkggefffggfkkkkk
kfgkkkkkkkkkeffk.
kgfkGDGGhhhkfkgfk
.kkkGGDGhhhSkSkfk
..kDGGSshhhhGGhk.
..kGDGsSshhkkkhk.
..kkGGssShhhwkhhk
...kkGSshhhhhhhhhk
....kGshhhhhhhhhk.
....kGSshhhGGGGk..
.....kGSshhhkkkk..
.....kkGGGhGGGk...
......kkGDGGDk....
.......kGGGkk....."""),
 ("old_fisher", "up"): (CP, """
......kkkk......
.....keefgk.....
.....kefggk.....
...kkkgfgkkkkk..
..keeegkkkgffgk.
.keeefffgefffggk
.keefffgefffgfgk
.kffffgefffgffgk
.kffggefffggfggk
.kkgefffggffggkk
.kGkkkkkkkkkkkGk
.kGGGGkGGDGGGGGk
.kGDGGGGGDGGDGGk
.kGDGGDGGGGGDGGk
..kGGGDGGDGGGGk.
..kkGGGGGDGGGkk.
....kkGGGGGkk...
.....khsssSk....
.....khssSk....."""),
 ("lookout", "side"): (P("lookout"), """
....kkk..kkk.....
...kbHbkkbbbk....
...kHbbkkbbbk....
...kkrrkkrrkk....
...kbbbHHbbbbk...
..kbbbHHHbbbbbk..
..kbbHHbbbbbbbbk.
.kbbbHbbbbbbhbbk.
.kbbbbbbbhbhhhbk.
.kbbbbbShhhhhhhk.
.kbbbbssShhhkkhk.
..kbbbsShhhhwkhk.
..kkbbbshhhhwkhhk
...kkbsshhphhhhhk
....kkSshhhhhhhk.
.....kSsshhhwrk..
......kSssshhk...
......kkSsskk...."""),
 ("lookout", "up"): (P("lookout"), """
...kkk.....kkk...
..kbHbk...kbHbk..
..kHbbk...kbbbk..
...krrkkkkkrrk...
...kbHHbkbHbbk...
..kbHHbbkbbHbbk..
.kbHHbbbkbbbbbbk.
.kbHbbbbkbbbbbbk.
.kbbbbbHkbHbbbbk.
.kbbHbbbkbbbHbbk.
.kbbHbbbkbbbHbbk.
.kbbbbbbkbbbbbbk.
.kkbbHbbkbbHbbkk.
..khkbbbbbbbkSk..
..kkkkkbbbkkkkk..
.....kkhssSk.....
.....khhssSk....."""),
}
for n in ("fisher_wife", "lookout"): HEAD[n, "down"] = (P(n), OLD[n][0])
