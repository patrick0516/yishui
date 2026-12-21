#!/usr/bin/env python3
"""白沙澳加寬（2026-12-21，配合房子放大 1.4 倍）：在每棟房子的範圍裡複製幾欄，讓房子變寬，
其他東西跟著往右移。只加欄、不加列，所以碼頭和兩場戰鬥的棋盤（都在第 34 欄以右）只是整塊平移。

用法：python3 tools/maps/widen_harbor.py          （改 data/ 與 story/ 底下的座標）
      python3 tools/maps/widen_harbor.py --map X  （只印出舊座標 X 換到哪一欄）
複製的那一欄裡，人物、物件、樹、門這些記號換成底下的地面（門換成牆），不會多出東西。
"""
import json
import re
import sys

# 在「舊的第 X 欄」後面插一欄（複製第 X 欄）。同一欄可以插好幾次。
INSERT_AFTER = [3, 5, 10, 11, 14, 19, 21, 24, 27, 30, 31, 33, 33, 33, 33]
SPECIAL = {"o": None, "@": None, "!": None, "T": '"', "E": '"', "B": ",", "C": None, "+": "#"}


def new_x(x):
    """舊欄 x 在加寬後的位置。"""
    return x + sum(1 for a in INSERT_AFTER if a < x)


def widen_rows(rows):
    out = []
    for row in rows:
        chars = list(row)
        result = []
        for x, ch in enumerate(chars):
            result.append(ch)
            for _ in range(INSERT_AFTER.count(x)):
                result.append(_plain(chars, x))
        out.append("".join(result))
    return out


def _plain(chars, x):
    ch = chars[x]
    if ch not in SPECIAL:
        return ch
    if SPECIAL[ch] is not None:
        return SPECIAL[ch]
    # 人物、物件記號：換成左右兩邊的地面
    for k in (x - 1, x + 1, x - 2, x + 2):
        if 0 <= k < len(chars) and chars[k] not in SPECIAL:
            return chars[k]
    return '"'


def map_cell(c):
    return [new_x(c[0]), c[1]]


def widen_harbor(path="data/maps/harbor.json"):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    d = json.loads(text)
    d["rows"] = widen_rows(d["rows"])
    d["spawn"] = map_cell(d["spawn"])
    for b in d["buildings"]:
        x, y, w, h = b["rect"]
        b["rect"] = [new_x(x), y, new_x(x + w) - new_x(x), h]
    for link in d["doors"]:
        link["cells"] = [map_cell(c) for c in link["cells"]]
    for link in d["crawls"]:
        link["cell"] = map_cell(link["cell"])
    for obj in d["objects"]:
        cells = [map_cell(c) for c in obj["cells"]]
        # 物件跨過插進來的欄：把中間空出來的格子補上
        xs = sorted({c[0] for c in cells})
        ys = sorted({c[1] for c in cells})
        if len(xs) > 1 and xs[-1] - xs[0] + 1 > len(xs):
            cells = [[x, y] for y in ys for x in range(xs[0], xs[-1] + 1)]
        obj["cells"] = cells
    d["lanterns"] = [map_cell(c) for c in d["lanterns"]]
    for npc in d["npcs"]:
        npc["cell"] = map_cell(npc["cell"])
    # 說明文字裡寫的白沙澳座標「(x,y)」也跟著換
    for item in d["objects"] + d["npcs"] + d["doors"] + d["crawls"]:
        if "_說明" in item:
            item["_說明"] = re.sub(r"\((\d+),\s*(\d+)\)", lambda m: "(%d,%s)" % (new_x(int(m.group(1))), m.group(2)), item["_說明"])
    _dump(path, d)


def _dump(path, d):
    """寫回 JSON：短的座標陣列（[x, y]、[[x, y], ...]、[x, y, w, h]）寫在同一行，其他照 tab 縮排。"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(_fmt(d, 0) + "\n")


def _flat(v):
    return isinstance(v, list) and all(not isinstance(x, (list, dict)) for x in v)


def _fmt(v, depth):
    pad = "\t" * depth
    if isinstance(v, dict):
        if not v:
            return "{}"
        items = ["%s\t%s: %s" % (pad, json.dumps(k, ensure_ascii=False), _fmt(x, depth + 1)) for k, x in v.items()]
        return "{\n" + ",\n".join(items) + "\n" + pad + "}"
    if isinstance(v, list):
        if _flat(v) and len(json.dumps(v, ensure_ascii=False)) <= 100:
            return json.dumps(v, ensure_ascii=False)
        if v and all(_flat(x) and not any(isinstance(y, str) for y in x) for x in v):
            return "[" + ", ".join(json.dumps(x) for x in v) + "]"
        if not v:
            return "[]"
        return "[\n" + ",\n".join(pad + "\t" + _fmt(x, depth + 1) for x in v) + "\n" + pad + "]"
    return json.dumps(v, ensure_ascii=False)


def widen_links():
    for name in ["house_zheng", "chen_house", "net_yard"]:
        path = "data/maps/%s.json" % name
        d = json.load(open(path, encoding="utf-8"))
        for link in d.get("doors", []) + d.get("crawls", []):
            if link["to"] == "harbor":
                link["at"] = map_cell(link["at"])
        _dump(path, d)
    for name in ["harbor_raid", "xiaoqi_fight"]:
        path = "data/battles/%s.json" % name
        d = json.load(open(path, encoding="utf-8"))
        if d.get("map", {}).get("area") == "harbor":
            d["map"]["origin"] = map_cell(d["map"]["origin"])
        _dump(path, d)


def widen_story():
    # 劇本裡寫到白沙澳座標的演出：「換場 harbor x,y」「出現 小六 x,y」（後者在第四幕，地點是白沙澳）
    fixes = {"story/05_第五幕_燈下.txt": r"(換場 harbor )(\d+),(\d+)", "story/04_第四幕_引潮燈.txt": r"(出現 小六 )(\d+),(\d+)"}
    for path, pattern in fixes.items():
        text = open(path, encoding="utf-8").read()
        text = re.sub(pattern, lambda m: "%s%d,%s" % (m.group(1), new_x(int(m.group(2))), m.group(3)), text)
        open(path, "w", encoding="utf-8").write(text)


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--map":
        print(new_x(int(sys.argv[2])))
    else:
        widen_harbor()
        widen_links()
        widen_story()
        print("done")
