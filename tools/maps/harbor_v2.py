#!/usr/bin/env python3
"""白沙澳第二版（docs/design/11 白沙澳場景重新設計.md 第三版定案，CHANGELOG 0.29.0）：整張地圖重排成 64×34。

地面照設計稿的產生器（docs/design/assets/11_白沙澳配置_產生器.py）重畫，再照下面的表放物件、門、人物、燈籠和錨點；
兩場戰鬥的棋盤（12×8）放好以後，把棋盤底下那一塊地圖改成跟棋盤地形一樣（設計稿第 9 節授權程式調）。
舊座標不換算：每一筆都照設計稿第 4 節重新擺，表裡寫了根據。

用法：python3 tools/maps/harbor_v2.py      （重跑也一樣，改寫 data/maps/harbor.json、三張室內通回白沙澳的落點、兩場戰鬥的棋盤起點）
      python3 tools/maps/harbor_v2.py --print （只印出新地圖）
"""
import json
import sys

sys.path.insert(0, "tools/maps")
from widen_harbor import _dump  # noqa: E402

W, H = 64, 34
g = [['"'] * W for _ in range(H)]


def put(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        g[y][x] = c


def rect(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            put(x, y, c)


def get(x, y):
    return g[y][x]


# ---- 地面：照設計稿產生器（第二版），石板地分成村中心 ':' 和碼頭 '='，菜畦 'v' ----
edge = [4, 4, 5, 5, 5, 4, 4, 3, 3, 4, 5, 6, 6, 5, 4, 4, 3, 3, 3, 3, 4, 4, 5, 5, 6, 6, 5, 4, 3, 3, 3, 4, 5, 6, 6, 6, 7, 7, 6, 6, 5, 5, 5, 6, 7, 8, 8, 8]
for x in range(W):
    e = edge[x] if x < len(edge) else 9
    for y in range(0, e):
        put(x, y, '^')


def shore_x(y):
    if y < 9:
        return 51
    if y < 17:
        return 52
    if y < 23:
        return 49
    return min(56, 49 + (y - 22))


for y in range(H):
    s = shore_x(y)
    for x in range(s, W):
        put(x, y, '~')
    band = 4 if y < 17 else (6 if y < 23 else 6 + (y - 22))
    for x in range(s - band, s):
        if get(x, y) != '^':
            put(x, y, ',')
rect(52, 1, 59, 8, '%')
rect(55, 2, 57, 3, '.')
for y in range(4, 10):
    put(54, y, '.')
rect(48, 6, 54, 9, ',')
put(54, 3, '.')
put(54, 4, '.')
for x in range(0, 16):
    y0 = 20 if x < 8 else (19 if x < 12 else 18)
    rect(x, y0, x, y0 + 2, '.')
for y in range(15, 22):
    for x in range(16, 37):
        if (x - 27) ** 2 / 64 + (y - 18) ** 2 / 8 <= 1:
            put(x, y, ':')
rect(28, 10, 29, 14, '.')
rect(29, 8, 30, 10, '.')
rect(29, 4, 30, 8, '.')
rect(28, 2, 29, 4, '.')
for x in range(36, 50):
    yy = 18 if x < 44 else 17
    rect(x, yy, x, yy + 2, '.')
rect(29, 21, 30, 27, '.')
for x in range(10, 46):
    yy = 28 if x < 40 else 27
    rect(x, yy, x, yy + 1, '.')

BUILDINGS = [  # id, 左上, 寬, 深, kind, 門的欄（底排）
    ("zheng", 20, 23, 7, 4, "house", [23]),
    ("shop", 12, 11, 9, 4, "shop", [15, 16]),
    ("shrine", 9, 22, 7, 5, "shrine", [12]),
    ("chen", 34, 11, 7, 4, "house", [37]),
    ("net_shed", 42, 10, 8, 4, "shed", [45, 46]),
    ("zhou", 32, 23, 5, 3, "house", [34]),
    ("wang", 3, 14, 5, 4, "hut", [5]),
]
for bid, x, y, w, h, kind, doors in BUILDINGS:
    rect(x, y, x + w - 1, y + h - 1, '#')
    for d in doors:
        put(d, y + h - 1, '+')
rect(13, 15, 21, 16, '.')          # 雜貨鋪門前泥地院子
rect(37, 15, 37, 17, '.')          # 陳家三級石階
for x in range(41, 50):
    put(x, 9, '#')                 # 網寮後院籬笆（畫面是籬笆物件）
rect(20, 27, 26, 27, '.')          # 鄭家門前
rect(11, 27, 13, 27, '.')          # 祠堂台階
rect(5, 18, 5, 19, '.')            # 王婆門前小徑
rect(49, 18, 60, 19, '=')          # 石碼頭
rect(55, 27, 60, 28, '=')          # 小棧橋
rect(16, 31, 22, 32, 'v')
rect(26, 31, 32, 32, 'v')
rect(8, 30, 13, 31, 'v')
for (x, y) in [(10, 8), (13, 6), (2, 11), (1, 26), (6, 31), (14, 32), (24, 31), (36, 32), (2, 30), (41, 7), (33, 6), (19, 7)]:
    put(x, y, 'T')                 # 一般樹的樹幹（大榕樹是物件）
for (x, y) in [(46, 32), (47, 31), (47, 32), (48, 32), (48, 33), (57, 30), (57, 31), (58, 31), (58, 32), (59, 32), (58, 33)]:
    put(x, y, '%')                 # 南灘兩群礁石，形狀不規則（不是方塊）

# ---- 兩場戰鬥的棋盤（12×8）：起點，以及棋盤地形對到地圖字元 ----
RAID_ORIGIN = (39, 17)      # 夜襲：碼頭根加南灘北段，右邊兩欄是海，第 1–2、5–6 列是船板（第 1–2 列就是石碼頭）
DUEL_ORIGIN = (37, 17)      # 對決：碼頭根往村裡的路口，左邊兩欄沙土
def stamp_board(path, origin):
    """棋盤底下的地圖只改會打架的格子：棋盤是海、地圖要是海；棋盤是船板、地圖畫碼頭石；
    棋盤是陸地、地圖卻是海或擋路的，改成沙。其他照設計稿的地面（路、沙、草都可以站）。"""
    b = json.load(open(path, encoding="utf-8"))
    legend = b["legend"]
    for by, row in enumerate(b["terrain"]):
        for bx, ch in enumerate(row):
            entry = legend.get(ch, "stone")
            tile = entry if isinstance(entry, str) else entry.get("tile", "stone")
            x, y = origin[0] + bx, origin[1] + by
            if tile == "shallow":
                put(x, y, '~')
            elif tile == "deck":
                put(x, y, '=')
            elif get(x, y) in '~#%^T':
                put(x, y, ',')


# 標記（擋路的物件 o、隱藏要素 !、出口 E、花奴的縫 C）在擺物件時一起寫進地圖

OBJECTS = [
    # 第 4 節 A 村口
    {"id": "village_gate", "cells": [[0, 20], [0, 21], [0, 22]], "mark": "E"},
    {"id": "gate_arch", "cells": [[2, 20], [3, 20], [2, 21], [3, 21]], "art": "village_gate", "scenery": True,
     "_說明": "村口牌坊，只是畫面（牌樓兩柱在 (3,19)(3,23)，中間 3 格人馬都過得去）；出村的觸發格是 village_gate"},
    {"id": "clam_basket", "cells": [[7, 20]], "mark": "o"},
    # B 村中心
    {"id": "banyan", "cells": [[28, 14]], "art": "banyan", "solid": True, "sway": {"amp": 2, "period": 3.5, "pivot": 0.55, "mode": "crown"},
     "_說明": "村中心的大榕樹（設計稿第 4 節 B），樹幹佔 (28,14)，氣根後 (27,15) 是支線 S1 的香囊"},
    {"id": "banyan_roots", "cells": [[27, 15]], "hidden": True, "mark": "!"},
    {"id": "well", "cells": [[31, 18]], "mark": "o"},
    # C 雜貨鋪
    {"id": "shop_stall", "cells": [[18, 16]], "mark": "o"},
    {"id": "door_shop", "cells": [[15, 14], [16, 14]]},
    # D 陳家
    {"id": "door_chen", "cells": [[37, 14]]},
    {"id": "knot_post", "cells": [[40, 5]], "hidden": True, "mark": "!"},
    # E 網寮前院
    {"id": "net_rack_1", "cells": [[43, 15]], "art": "net_rack_a", "mark": "o"},
    {"id": "net_rack_2", "cells": [[45, 15]], "art": "net_rack_b", "mark": "o"},
    {"id": "net_rack_3", "cells": [[47, 15]], "art": "net_rack_a", "mark": "o"},
    {"id": "door_net_shed", "cells": [[45, 13], [46, 13]]},
    {"id": "netshed_roof", "cells": [[48, 13], [49, 13]],
     "_說明": "網寮屋簷：花奴從東邊的浮標堆跳上去看外島"},
    {"id": "buoys", "cells": [[50, 13]], "mark": "o"},
    {"id": "peddler_load", "cells": [[43, 16]], "solid": True},
    {"id": "mending_rack", "cells": [[50, 16]], "mark": "o",
     "_說明": "陳老漢補網的架子；設計稿寫 (47,19)，那格在兩場戰鬥的棋盤裡，挪到網寮東邊的沙灘"},
    # F 碼頭
    {"id": "mooring_stone", "cells": [[53, 17]], "mark": "o", "_說明": "繫船樁，在碼頭北側，站在碼頭上調查"},
    {"id": "lamp_post", "cells": [[61, 18]], "art": "lamp_pole_empty", "mark": "o"},
    {"id": "rusty_trident", "cells": [[60, 20]], "hidden": True, "solid": True, "mark": "!"},
    # G 南灘
    {"id": "leaky_sampan", "cells": [[58, 29]], "mark": "o"},
    {"id": "drift_bottle", "cells": [[53, 30]], "hidden": True, "mark": "!"},
    # H 望潮石
    {"id": "tide_rock", "cells": [[x, y] for y in range(1, 9) for x in range(52, 60)], "art": "tide_rock", "art_scale": 1.6,
     "behind": True, "scenery": True, "covers_ground": ",",
     "_說明": "望潮石（設計稿第 4 節 H）：頂面 (55–57,2–3)，石階沿 x=54 往下。現有的圖 160×190 先放大 1.6 倍頂著，等照 256×288 重畫"},
    {"id": "lookout_top", "cells": [[57, 3]], "mark": "o"},
    # I 鄭家
    {"id": "fish_rack_zheng", "cells": [[22, 28]], "mark": "o"},
    {"id": "oar_zheng", "cells": [[20, 27]], "mark": "o", "_說明": "窗下靠著的舊船槳，放在門前小院最西邊，不擋出門的三條視線"},
    # J 周嫂家
    {"id": "laundry_zhou", "cells": [[37, 26], [38, 26]], "mark": "o"},
    {"id": "door_zhou", "cells": [[34, 25]]},
    {"id": "shuttlecock", "cells": [[36, 24]], "hidden": True, "on_roof": True,
     "_說明": "支線 S3：毽子卡在周嫂家屋頂東角，花奴從晾衣竿旁上去"},
    # K 祠堂
    {"id": "door_shrine", "cells": [[12, 26]]},
    {"id": "shrine_lamp", "cells": [[14, 28]], "solid": True, "_說明": "支線 S2：祠堂石燈（台階前東邊那座）"},
    # L 王婆家
    {"id": "door_wang", "cells": [[5, 17]]},
    {"id": "kitten_nest", "cells": [[1, 22]], "hidden": True, "mark": "!"},
    # N 後山
    {"id": "back_path", "cells": [[28, 1], [29, 1]], "art": "fallen_tree", "mark": "E"},
    # 海上
    {"id": "islet", "cells": [[61, 12], [62, 12]], "art": "islet", "behind": True, "scenery": True,
     "_說明": "外海的小礁（從望潮石看得到）"},
    {"id": "pirate_boats_hidden_a", "cells": [[62, 11], [63, 11]], "art": "pirate_boat_a", "behind": True, "bob": True, "scenery": True,
     "when": [{"flag": "overheard_stranger", "equals": True}, {"flag": "raid_started", "equals": False}],
     "_說明": "第三幕起藏在外島礁石後面的兩條海寇船（不點燈），夜襲開始就開過來"},
    {"id": "pirate_boats_hidden_b", "cells": [[60, 11], [61, 11]], "art": "pirate_boat_b", "behind": True, "bob": True, "scenery": True,
     "when": [{"flag": "overheard_stranger", "equals": True}, {"flag": "raid_started", "equals": False}]},
    {"id": "pirate_boat_landed", "cells": [[52, 25], [55, 25]], "art": "pirate_boat_b", "bob": True, "scenery": True,
     "when": [{"flag": "raid_started", "equals": True}, {"flag": "harbor_raid_won", "equals": False}],
     "_說明": "夜襲時在南灘靠岸的海寇船，戰鬥一的棋盤右下看得到"},
    {"id": "fishing_boat_a", "cells": [[54, 23], [58, 23]], "art": "fishing_boat_a", "bob": True, "scenery": True,
     "_說明": "秋汛時留在港裡的兩條漁船"},
    {"id": "fishing_boat_b", "cells": [[55, 16], [59, 16]], "art": "fishing_boat_b", "bob": True, "scenery": True},
    {"id": "sea_lantern", "cells": [[62, 17]], "art": "tide_lantern_flame", "bob": True, "scenery": True,
     "when": [{"flag": "harbor_raid_won", "equals": True}, {"flag": "time_of_day", "equals": "night"}],
     "_說明": "吳三的船撞倒燈柱時掉進海裡的引潮燈，在水面上燒了一整夜"},
    {"id": "smuggler_junk", "cells": [[59, 24], [63, 24]], "art": "smuggler_junk", "bob": True, "scenery": True,
     "when": [{"flag": "dream_two_seen", "equals": True}],
     "_說明": "第二天清晨泊在小棧橋外的走私船（船尾一盞綠燈），「動手」結尾小六帶主角搭它去翁山"},
]
# 村中心樣板（art/round2 23754db，docs/art/風格樣板.md）的擺件：位置照樣板 layout.json 量到的「相對位置」，
# 對到這張地圖上的大榕樹、雜貨鋪、陳家、井（offset 是像素；只是畫面，不擋路、不能調查）。
BANYAN, SHOP, CHEN, WELL, STALL = [28, 14], [16, 14], [37, 14], [31, 18], [18, 16]
DRESSING = [
    ("banyan_roots_layer", BANYAN, "banyan_roots", 0, 6, {"sway": {"amp": 2, "period": 3.0, "pivot": 0.3, "mode": "hang"}}),
    ("tree_ribbon_1", BANYAN, "v_ribbon", -118, 14, {"lift": 122}),
    ("tree_ribbon_2", BANYAN, "v_ribbon", -104, 16, {"lift": 104}),
    ("tree_ribbon_3", BANYAN, "v_ribbon", -40, 20, {"lift": 112}),
    ("tree_ribbon_4", BANYAN, "v_ribbon", 70, 18, {"lift": 118}),
    ("tree_ribbon_5", BANYAN, "v_ribbon", 120, 16, {"lift": 126}),
    ("tree_lantern_w", BANYAN, "v_lantern", -72, 22, {"lift": 118}),
    ("tree_lantern_e", BANYAN, "v_lantern", 96, 20, {"lift": 104}),
    ("earth_shrine", BANYAN, "v_altar", -74, 20, {}),
    ("banyan_bench", BANYAN, "v_bench_3", 78, 26, {}),
    ("go_table", BANYAN, "v_go", 134, 28, {}),
    ("root_stones", BANYAN, "v_rocks_0", -126, 8, {}),
    ("shop_jars_big", SHOP, "v_jars_0", -112, 16, {}),
    ("shop_jars_small", SHOP, "v_jars_2", -90, 19, {}),
    ("shop_scale", SHOP, "v_scale", 32, 26, {}),
    ("shop_plant", SHOP, "v_plant_2", 162, -8, {}),
    ("shop_plant_front", SHOP, "v_plant_0", -108, 102, {}),
    ("stall_stool", STALL, "v_stool", 76, 6, {}),
    ("chen_net_pile", CHEN, "v_mend", -88, 24, {}),
    ("chen_jars", CHEN, "v_jars_5", 78, 12, {}),
    ("chen_plant", CHEN, "v_plant_1", 110, 38, {}),
    ("chen_plant_back", CHEN, "v_plant_5", -136, -44, {}),
    ("chen_hen", CHEN, "v_hen", -40, 96, {}),
    ("well_wash_stone", WELL, "v_wash", 60, 4, {}),
    ("well_jar", WELL, "v_jars_1", -36, 6, {}),
    ("well_stones", WELL, "v_rocks_4", -110, 28, {}),
    ("well_stones_2", WELL, "v_rocks_3", 136, 32, {}),
]
for oid, cell_at, art, dx, dy, extra in DRESSING:
    OBJECTS.append(dict({"id": oid, "cells": [cell_at], "art": art, "scenery": True, "offset": [dx, dy]}, **extra))

# 網寮後院的籬笆：y=9、x 41–48，縫在 (49,9)
for x in range(41, 49):
    OBJECTS.append({"id": "fence_%d" % x, "cells": [[x, 9]], "art": "fence_2", "scenery": True, "covers_ground": True})
OBJECTS.append({"id": "fence_gap", "cells": [[49, 9]], "art": "fence_4", "scenery": True,
                "_說明": "網寮後院的籬笆縫：倒下的一根橫木，只有花奴鑽得過"})

NPCS = [  # id, 格子, 時段, 其他
    ("fisher_wife", [27, 28], ["day", "dawn2"]),
    ("fisher_wife", [60, 19], ["dusk"]),
    ("old_fisher", [49, 16], ["dawn", "day"]),
    ("old_fisher", [60, 19], ["night"]),
    ("old_fisher", [24, 29], ["dawn2"]),
    ("lookout", [56, 2], ["dawn", "day", "dusk"]),
    ("lookout", [58, 19], ["night"]),
    ("cat", [50, 12], ["dawn", "day"]),
    ("cat", [26, 16], ["dusk"]),
    ("he_siniang", [19, 16], ["dawn", "day", "dawn2"]),
    ("a_you", [24, 19], ["dawn", "day", "dawn2"]),
    ("old_wang", [6, 19], ["dawn", "day", "dawn2"]),
    ("old_wang", [5, 18], ["dusk"]),
    ("zhou_sao", [35, 27], ["dawn", "day", "dawn2"]),
    ("zhou_sao", [59, 19], ["dusk"]),
    ("peddler", [44, 16], ["dawn", "day"], {"conditions": [{"flag": "possession_awakened", "equals": False}]}),
    ("xiaoqi", [47, 18], ["dawn2"]),
    ("zhu_liu", [48, 19], ["dawn2"]),
    ("ma_ping", [47, 19], ["dawn2"]),
]

LANTERNS = [[59, 18], [60, 18], [61, 17], [56, 27], [24, 25], [13, 25],
            {"cell": [26, 11], "when": [{"flag": "time_of_day", "equals": "dusk"}], "_說明": "黃昏大榕樹上的兩盞小燈籠（設計稿第 4 節 B；燈籠圖是 tree_lantern_w／e）"},
            {"cell": [31, 11], "when": [{"flag": "time_of_day", "equals": "dusk"}]},
            {"cell": [62, 17], "glow_only": True, "when": [{"flag": "harbor_raid_won", "equals": True}, {"flag": "time_of_day", "equals": "night"}]}]

# 錨點：設計稿第 9 節第三版的 16 個；網寮前院原本寫 (45,15) 是中間那個曬網架，挪到架子前面 (46,16)
ANCHORS = {
    "碼頭根": [48, 18], "燈柱前": [60, 18], "村口": [1, 21], "榕樹下": [28, 15], "祠堂台階": [12, 27],
    "鄭家門口": [23, 27], "網寮前院": [46, 16], "望潮石頂": [56, 3], "小棧橋": [55, 27],
    "雜貨鋪攤前": [18, 17], "陳家門口": [37, 15], "狗洞外": [41, 14], "籬笆縫外": [50, 9],
    "周嫂家門口": [34, 26], "王婆門口": [5, 18], "後山倒樹": [28, 2],
}


OLD_MAP = "data/maps/harbor.json"   # 物件的劇情條件、換圖、說明從現在的地圖接過來（重跑也一樣）


def build():
    stamp_board("data/battles/harbor_raid.json", RAID_ORIGIN)
    stamp_board("data/battles/xiaoqi_fight.json", DUEL_ORIGIN)
    put(28, 14, '.')               # 榕樹幹底下
    put(40, 14, 'C')               # 陳家狗洞
    put(49, 9, 'C')                # 籬笆縫
    # 舊地圖同一個物件的其他設定（劇情條件 when、換圖 art_variants、說明）照搬，只換位置和這張表寫的欄位
    previous = {o["id"]: o for o in json.load(open(OLD_MAP, encoding="utf-8")).get("objects", [])}
    objects = []
    for o in OBJECTS:
        base = {k: v for k, v in previous.get(o["id"], {}).items() if k != "cells"}
        base.update(o)
        o = {"id": base.pop("id"), "cells": base.pop("cells"), **base}
        mark = o.pop("mark", None)
        if mark:
            for x, y in o["cells"]:
                put(x, y, mark)
        objects.append(o)
    rows = ["".join(r) for r in g]
    return rows, objects


def main():
    rows, objects = build()
    if "--print" in sys.argv:
        print("    " + "".join(str(x // 10) for x in range(W)))
        print("    " + "".join(str(x % 10) for x in range(W)))
        for y, r in enumerate(rows):
            print("%2d  %s" % (y, r))
        return
    path = "data/maps/harbor.json"
    old = json.load(open(path, encoding="utf-8"))
    d = {
        "_說明": "白沙澳主地圖（docs/design/11 白沙澳場景重新設計.md 第三版）。由 tools/maps/harbor_v2.py 產生。rows 一個字元一格，圖例見 src/town/area_data.gd；"
                 "anchors 是劇本走位用的命名錨點（劇本寫「走到 沈鐸 碼頭根」或「碼頭根-1,0」，轉換時換成格子）。座標 [x, y]。",
        "id": old["id"], "name": old["name"], "rows": rows,
        "spawn": ANCHORS["鄭家門口"],
        "bird_line": 14,
        "anchors": ANCHORS,
        "doors": [{"cells": [[23, 26]], "to": "house_zheng", "at": [6, 7], "facing": "up"}],
        "crawls": [{"cell": [40, 14], "to": "chen_house", "at": [8, 5], "facing": "up"},
                   {"cell": [49, 9], "to": "net_yard", "at": [14, 5], "facing": "left"}],
        "buildings": [{"id": b[0], "rect": [b[1], b[2], b[3], b[4]], "kind": b[5]} for b in BUILDINGS],
        "objects": objects,
        "lanterns": LANTERNS,
        "npcs": [dict({"id": n[0], "cell": n[1], "times": n[2]}, **(n[3] if len(n) > 3 else {})) for n in NPCS],
    }
    _dump(path, d)
    for name, at in [("house_zheng", ANCHORS["鄭家門口"]), ("chen_house", ANCHORS["狗洞外"]), ("net_yard", ANCHORS["籬笆縫外"])]:
        p = "data/maps/%s.json" % name
        m = json.load(open(p, encoding="utf-8"))
        for door in m.get("doors", []) + m.get("crawls", []):
            if door.get("to") == "harbor":
                door["at"] = at
        _dump(p, m)
    for p, origin in [("data/battles/harbor_raid.json", RAID_ORIGIN), ("data/battles/xiaoqi_fight.json", DUEL_ORIGIN)]:
        b = json.load(open(p, encoding="utf-8"))
        b["map"]["origin"] = list(origin)
        _dump(p, b)


if __name__ == "__main__":
    main()
