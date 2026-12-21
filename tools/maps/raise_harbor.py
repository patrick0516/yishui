#!/usr/bin/env python3
"""把白沙澳主地圖往上加 3 列，讓望潮石（美術 tide_rock.png，160×190）整塊放得下（CHANGELOG 0.26.0）。

一次性的工具，跑過一次就不要再跑。做的事：
- harbor.json 最上面加 3 列：西邊是後山（^）、東邊是海（~）。
- 所有 y 座標加 3：出生點、門、籬笆縫、房子、物件、燈籠、人物站位、海岸線。
- 望潮石重排（x 58–62、新的 0–6 列）：頂上平台三格可以走（小六站中間），石階一路沿 x=59 往下，對準美術圖上的石階；
  看海的調查點移到平台右邊那格；小六白天、黃昏站在平台中間。
- 三張室內地圖通回白沙澳的落點、兩場戰鬥的棋盤起點、劇本裡白沙澳的座標一起加 3。
用法：python3 tools/maps/raise_harbor.py
"""
import json
import re
import sys

sys.path.insert(0, "tools/maps")
from widen_harbor import _dump  # noqa: E402

ADD = 3
ROCK_X = 58
ROCK = ["^^^^^", "%.@o%", "%.%%%", "%.%%%", "%.%%%", "%.%%%", "%.%%%"]  # 新的第 0–6 列，x 58–62


def up(c):
    return [c[0], c[1] + ADD]


def raise_map():
    path = "data/maps/harbor.json"
    d = json.load(open(path, encoding="utf-8"))
    rows = d["rows"]
    width = len(rows[0])
    top = rows[0]
    new_rows = [top for _ in range(ADD)] + rows
    for y, piece in enumerate(ROCK):
        r = new_rows[y]
        new_rows[y] = r[:ROCK_X] + piece + r[ROCK_X + len(piece):]
    assert all(len(r) == width for r in new_rows)
    d["rows"] = new_rows
    d["spawn"] = up(d["spawn"])
    for door in d.get("doors", []):
        door["cells"] = [up(c) for c in door["cells"]]
    for crawl in d.get("crawls", []):
        crawl["cell"] = up(crawl["cell"])
    for b in d.get("buildings", []):
        b["rect"] = [b["rect"][0], b["rect"][1] + ADD, b["rect"][2], b["rect"][3]]
    for o in d.get("objects", []):
        o["cells"] = [up(c) for c in o["cells"]]
    lanterns = []
    for c in d.get("lanterns", []):
        if isinstance(c, dict):
            c["cell"] = up(c["cell"])
            lanterns.append(c)
        else:
            lanterns.append(up(c))
    d["lanterns"] = lanterns
    for n in d.get("npcs", []):
        n["cell"] = up(n["cell"])
    if "sea_line" in d:
        d["sea_line"] = d["sea_line"] + ADD
    for c in d.get("high_cells", []):
        c[1] += ADD
    # 望潮石：小六站平台中間，看海的調查點在平台右邊
    for n in d["npcs"]:
        if n["id"] == "lookout" and n["cell"] == [60, 1 + ADD]:
            n["cell"] = [60, 1]
    for o in d["objects"]:
        if o["id"] == "lookout_top":
            o["cells"] = [[61, 1]]
    _dump(path, d)


def raise_links():
    for name in ["house_zheng", "chen_house", "net_yard"]:
        path = "data/maps/%s.json" % name
        d = json.load(open(path, encoding="utf-8"))
        for link in d.get("doors", []) + d.get("crawls", []):
            if link["to"] == "harbor":
                link["at"] = up(link["at"])
        _dump(path, d)
    for name in ["harbor_raid", "xiaoqi_fight"]:
        path = "data/battles/%s.json" % name
        text = open(path, encoding="utf-8").read()
        d = json.loads(text)
        o = d["map"]["origin"]
        text = text.replace('"origin": [%d, %d]' % (o[0], o[1]), '"origin": [%d, %d]' % (o[0], o[1] + ADD), 1)
        open(path, "w", encoding="utf-8").write(text)


# 劇本裡在白沙澳演的座標（其他地圖的座標不動）
STORY_LINES = {
    "story/04_第四幕_引潮燈.txt": ["演出：出現 小六 "],
    "story/05_第五幕_燈下.txt": ["演出：換場 harbor "],
    "story/06_第六幕_火長.txt": ["演出：走到 ", "演出：出現 ", "演出：下馬 "],
}


def raise_story():
    for path, prefixes in STORY_LINES.items():
        out = []
        for line in open(path, encoding="utf-8").read().split("\n"):
            if any(line.startswith(p) for p in prefixes):
                line = re.sub(r"(\d+),(\d+)", lambda m: "%s,%d" % (m.group(1), int(m.group(2)) + ADD), line)
            out.append(line)
        open(path, "w", encoding="utf-8").write("\n".join(out))


if __name__ == "__main__":
    raise_map()
    raise_links()
    raise_story()
