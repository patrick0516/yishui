class_name CombatLoot
extends RefCounted
## 戰後掉落（docs/design/09 第 5.5 節）：倒下的海寇嘍囉照 data/loot_tables.json 掉錢和東西，
## 機率乘上 (1 + 主角福緣 ÷ 100)。亂數用戰鬥種子另開一條，同一場打幾次掉的都一樣。
## 撤退的（吳三）和沒有 loot 的（燭司的人）不掉。

const State := preload("res://src/core/game_state.gd")


## 回傳 {coins: int, items: {物品id: 數量}, lines: [結算畫面的字]}。
static func roll(combat: Combat, seed_value: int) -> Dictionary:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_value * 31 + 7
	var fortune := 0.0
	var hero := combat.find("hero")
	if hero != null:
		fortune = float(hero.attrs.get("fuyuan", 0))
	var coins := 0
	var items := {}
	for f: Fighter in combat.fighters:
		if f.team != "enemy" or f.alive() or f.retreated:
			continue
		var table := DataLibrary.loot_table(String(f.actor.get("loot", "")))
		if table.is_empty():
			continue
		var range_: Array = table.get("coins", [0, 0])
		coins += rng.randi_range(int(range_[0]), int(range_[1]))
		for r: Dictionary in table.get("rolls", []):
			if rng.randf() * 100.0 < float(r["chance"]) * (1.0 + fortune / 100.0):
				items[r["item"]] = int(items.get(r["item"], 0)) + 1
	var lines: Array = []
	if coins > 0:
		lines.append("拿到 %d 文" % coins)
	for id: String in items:
		lines.append("拿到 %s ×%d" % [DataLibrary.item(id).get("name", id), items[id]])
	return {"coins": coins, "items": items, "lines": lines}


## 把掉落寫進旗標（錢 money、物品 item_<id>）。
static func give(loot: Dictionary, state: State) -> void:
	state.set_flag("money", int(state.get_flag("money", 0)) + int(loot["coins"]))
	for id: String in loot["items"]:
		StateChanges.add_item(state, id, int(loot["items"][id]))
