# Zone B (village centre) with the edges of C (store) and D (Chen), docs/design/11. Every object belongs to somebody and appears once.
# add(name, centre x, base y, options); y also sorts.
add("wood", 480, 150, sh=.3)
# --- the general store (He Siniang)
add("shop", 138, 376)
add("scale", 170, 402)                     # clams being weighed by the door
add("dog", 86, 398)                        # sleeps on the warm step
add("jars_0", 26, 392); add("jars_2", 48, 395)   # salt jars of different sizes
add("plant_2", 300, 368)
add("stall", 236, 464); add("stool", 312, 470)   # her stall under the faded blue awning, tea for whoever sits down
# --- under the banyan: where the village sits in the evening
add("banyan", 470, 384, base=378)
add("banyan_roots", 470, 390, base=386, sh=.8)
add("altar", 396, 404); add("cat", 440, 412, person=True)
add("go", 604, 412)                        # the old men's stone board
add("bench_3", 548, 410)                    # bench with the children's scratches
# --- the well: washing day
add("well", 676, 464); add("wash", 736, 468); add("jars_1", 640, 470)
# --- the Chen house
add("chen", 852, 306)
add("mend", 764, 330)                      # the untidiest heap of torn net in the village
add("hen", 812, 402)
add("jars_5", 930, 318)
add("plant_1", 962, 344); add("plant_5", 716, 262); add("plant_0", 30, 478); add("plant_3", 886, 500)
add("rocks_0", 344, 392); add("rocks_4", 566, 492); add("rocks_2", 712, 206); add("rocks_1", 338, 514); add("rocks_3", 812, 496)
# --- two small lanterns on the tree, only here
add("lantern", 398, 406, lift=118, sh=0, glow=(10, 13, 48, .6))
add("lantern", 566, 404, lift=104, sh=0, glow=(10, 13, 48, .6))
for x, y, l in ((352, 398, 122), (366, 400, 104), (430, 404, 112), (540, 402, 118), (590, 400, 126)): add("ribbon", x, y, lift=l, sh=0)
# --- Pei Zhao, 64 px
add("hero", 500, 452, person=True)
