# props of the banyan square: add(name, centre x, base y, options). Positions follow data/maps/harbor.json cells.
add("well", 640, 452)
add("stall", 226, 476)
add("netrack_a", 822, 476); add("netrack_a", 924, 480, flip=True)
add("altar", 392, 408)
add("hero", 548, 446, person=True); add("cat", 510, 442, person=True, flip=True)
add("old", 716, 470, person=True, flip=True)
# growth against walls and roots, so nothing meets the ground in a straight line
for x, y, i in ((318, 392, 0), (344, 380, 3), (796, 300, 1), (1032, 300, 2), (24, 398, 4), (742, 330, 5), (700, 210, 2), (610, 196, 0), (380, 200, 3), (346, 220, 1)): add(f"bushes_{i}", x, y, flip=i % 2 == 0)
for x, y, i in ((334, 404, 2), (586, 396, 0), (604, 402, 1), (770, 318, 4), (880, 372, 5), (676, 464, 2), (72, 500, 3), (420, 500, 5)): add(f"rocks_{i}", x, y)
for x, y, i in ((302, 480, 0), (318, 484, 1), (196, 402, 2), (870, 486, 1), (604, 458, 2), (884, 302, 4)): add(f"jars_{i}", x, y)
add("jars_3", 470, 474)
# the wood behind the village: two staggered rows, the farther one smaller through the fog
for n, x, y in (("tree_c", 30, 138), ("pine", 108, 152), ("tree_b", 204, 140), ("pine", 286, 146), ("tree_c", 372, 134), ("pine", 548, 138), ("tree_b", 616, 150), ("pine", 752, 156), ("tree_c", 822, 136), ("tree_b", 906, 142)): add(n, x, y, flip=x % 4 == 0)
for x, y, i in ((50, 152, 0), (138, 156, 1), (222, 154, 2), (300, 160, 3), (374, 158, 4), (585, 160, 5), (776, 158, 0), (836, 160, 1), (910, 156, 2)): add(f"bushes_{i}", x, y)
# lanterns hang from the boughs (lift = height above the ground point)
for x, y, l in ((392, 402, 118), (522, 404, 104), (572, 398, 128)): add("lantern", x, y, lift=l, sh=.0, glow=(11, 15, 42, .5))
add("lantern", 262, 477, lift=46, sh=0, glow=(9, 12, 44, .55))
for x, y, l in ((340, 398, 122), (366, 400, 104), (426, 402, 112), (446, 402, 128), (546, 402, 106), (600, 398, 112)): add("ribbon", x, y, lift=l, sh=0)
