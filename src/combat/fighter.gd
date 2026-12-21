class_name Fighter
extends RefCounted
## 戰鬥中的一個人：屬性、算出來的數值和戰鬥中的狀態（ADR 0017）。
## 公式常數全部讀 data/balance.json。

const ATTRS := ["bili", "gengu", "shenfa", "neixi", "wuxing", "fuyuan"]

var id: String = ""
var actor_id: String = ""
var name: String = ""
var team: String = "enemy"          # "player" 或 "enemy"
var klass: String = "minion"         # player / minion / normal / elite / boss
var level: int = 1
var attrs: Dictionary = {}
var arts: Dictionary = {}            # 武學 id → 成數
var skills: Array = []               # 會用的招式 id
var traits: Array = []
var ai: String = ""
var ai_focus: String = ""
var equip: Dictionary = {}
var weapon_type: String = "unarmed"
var weapon_attack: float = 0.0
var armor: float = 0.0
var hp_mult: float = 1.0
var actor: Dictionary = {}

var stats: Dictionary = {}

var hp: int = 0
var mp: int = 0
var qi: int = 0
var ct: float = 0.0
var cell: Vector2i = Vector2i.ZERO
var facing: Vector2i = Vector2i.RIGHT
var statuses: Dictionary = {}        # 狀態 id → 剩幾次；-1 整場；0 到下次輪到
var cooldowns: Dictionary = {}
var items: Dictionary = {}
var actions: int = 0
var retreated: bool = false
var locked_skills: Dictionary = {}
var forced_skill: String = ""
var seal_level: int = 0               # 封燈封掉了幾步（序章青雀號），每一步攻擊打折
var mp_cap_cut: float = 0.0           # 封燈砍掉的內力上限比例
var flags: Dictionary = {}


static func from_actor(actor_id_: String, overrides: Dictionary = {}) -> Fighter:
	var data: Dictionary = DataLibrary.actor(actor_id_).duplicate(true)
	for key: String in overrides:
		data[key] = overrides[key]
	var f := Fighter.new()
	f.actor = data
	f.actor_id = actor_id_
	f.id = data.get("id", actor_id_)
	f.name = data.get("name", actor_id_)
	f.klass = data.get("class", "minion")
	f.team = "player" if f.klass == "player" else "enemy"
	f.level = int(data.get("level", 1))
	f.attrs = data.get("attrs", {}).duplicate()
	for a: String in ATTRS:
		f.attrs[a] = int(f.attrs.get(a, 0))
	f.arts = data.get("arts", {}).duplicate()
	for k: String in f.arts:
		f.arts[k] = int(f.arts[k])
	f.skills = data.get("skills", []).duplicate()
	# 練到幾成自動學會的招式（learn_at_cheng，例如橫刀・斷浪是燭門刀法 2 成）
	for art_id: String in data.get("arts", {}):
		for raw: Dictionary in DataLibrary.art(art_id).get("skills", []):
			if raw.has("learn_at_cheng") and int(data["arts"][art_id]) >= int(raw["learn_at_cheng"]) and not f.skills.has(raw["id"]):
				f.skills.append(raw["id"])
	f.traits = data.get("traits", []).duplicate()
	f.ai = data.get("ai", "")
	f.ai_focus = data.get("ai_focus", "")
	f.equip = data.get("equip", {}).duplicate()
	f.hp_mult = float(data.get("hp_mult", 1.0))
	f._apply_level_growth()
	f.recompute()
	f.hp = int(f.stats["hp"])
	f.mp = int(f.stats["mp"])
	return f


## 角色資料寫的是開場屬性；等級比資料高時照成長表補上每級的屬性。
func _apply_level_growth() -> void:
	var base_level: int = int(DataLibrary.actor(actor_id).get("level", level))
	if level <= base_level:
		return
	var table: Array = DataLibrary.progression().get("growth", {}).get(actor_id, [])
	if table.is_empty():
		return
	for lv in range(base_level + 1, level + 1):
		var step: Dictionary = table[(lv - base_level - 1) % table.size()]
		for a: String in step:
			attrs[a] += int(step[a])


func recompute() -> void:
	var bal: Dictionary = DataLibrary.balance()["derived"]
	var a := attrs.duplicate()
	# 武學成數給的屬性（燭門刀法 2 成臂力 +1 這類）
	for art_id: String in arts:
		var bonus: Dictionary = DataLibrary.art(art_id).get("cheng_attr_bonus", {})
		for need: String in bonus:
			if arts[art_id] >= int(need):
				for attr: String in bonus[need]:
					a[attr] += int(bonus[need][attr])
	var weapon: Dictionary = DataLibrary.item(equip.get("weapon", ""))
	weapon_type = weapon.get("type", "unarmed")
	weapon_attack = float(weapon.get("attack", 0))
	armor = 0.0
	for slot: String in equip:
		armor += float(DataLibrary.item(equip[slot]).get("armor", 0))

	var s := {}
	var hpb: Dictionary = bal["hp"]
	s["hp"] = roundi((hpb["base"] + a["gengu"] * hpb["gengu"] + (level - 1) * hpb["per_level"]) * hp_mult)
	var mpb: Dictionary = bal["mp"]
	s["mp"] = mpb["base"] + a["neixi"] * mpb["neixi"] + _passive_sum("mp_per_cheng_total")
	s["inner_attack"] = a["neixi"] * bal["inner_attack"]["neixi"] + a["wuxing"] * bal["inner_attack"]["wuxing"] + _passive_sum("inner_attack")
	s["outer_defense"] = a["gengu"] * bal["outer_defense"]["gengu"] + armor
	s["inner_defense"] = a["neixi"] * bal["inner_defense"]["neixi"] + a["gengu"] * bal["inner_defense"]["gengu"]
	s["speed"] = bal["speed"]["base"] + a["shenfa"] * bal["speed"]["shenfa"]
	s["move"] = mini(int(bal["move"]["base"]) + a["shenfa"] / int(bal["move"]["shenfa_per"]), int(bal["move"]["max"]))
	s["accuracy"] = a["shenfa"] * bal["accuracy"]["shenfa"] + a["wuxing"] * bal["accuracy"]["wuxing"]
	s["evasion"] = a["shenfa"] * bal["evasion"]["shenfa"]
	s["crit"] = bal["crit"]["base"] + a["fuyuan"] * bal["crit"]["fuyuan"] + a["wuxing"] * bal["crit"]["wuxing"]
	s["block"] = bal["block"]["base"] + a["gengu"] * bal["block"]["gengu"]
	s["resist"] = minf(a["gengu"] * bal["resist"]["gengu"] + a["neixi"] * bal["resist"]["neixi"], bal["resist"]["max"])
	s["mp_regen"] = roundi(a["neixi"] * bal["mp_regen"]["neixi"]) + _passive_sum("mp_regen")
	s["kill_heal_ratio"] = _passive_sum("kill_heal_ratio")
	s["kill_mp"] = _passive_sum("kill_mp")
	s["fear_aura"] = _passive_sum("fear_aura")
	for t: String in traits:
		var td: Dictionary = DataLibrary.trait_data(t)
		s["crit"] += float(td.get("crit_add", 0))
		s["resist"] += float(td.get("resist_add", 0))
	s["attrs"] = a
	stats = s


## 內功被動加成：by_cheng 裡成數門檻已達的全部加總。mp_per_cheng 另外乘成數。
func _passive_sum(key: String) -> float:
	var total := 0.0
	for art_id: String in arts:
		var passive: Dictionary = DataLibrary.art(art_id).get("passive", {})
		if passive.is_empty():
			continue
		var cheng: int = arts[art_id]
		if key == "mp_per_cheng_total":
			total += float(passive.get("mp_per_cheng", 0)) * cheng
			continue
		var by: Dictionary = passive.get("by_cheng", {})
		for need: String in by:
			if cheng >= int(need):
				total += float(by[need].get(key, 0))
	return total


func alive() -> bool:
	return hp > 0 and not retreated


func max_hp() -> int:
	return int(stats["hp"])


func max_mp() -> int:
	return roundi(float(stats["mp"]) * maxf(0.0, 1.0 - mp_cap_cut))


## 攻擊打折：封燈每封一步扣一次（data/balance.json 的 fengdeng.attack_cut_per_seal），再乘狀態的 attack_mult。
func attack_mult() -> float:
	var cut := float(DataLibrary.balance().get("fengdeng", {}).get("attack_cut_per_seal", 0.0))
	return maxf(0.2, 1.0 - cut * seal_level) * float(_status_mod("attack_mult", 1.0))


## 狀態給的命中加減（畏懼 -15）。
func accuracy_bonus() -> float:
	return float(_status_mod("accuracy_add", 0.0))


## 敵人選不到他（無燈）。
func untargetable() -> bool:
	return bool(_status_mod("untargetable", false))


func hp_ratio() -> float:
	return float(hp) / float(max_hp())


func has_status(st: String) -> bool:
	return statuses.has(st)


func _status_mod(key: String, default_value: Variant) -> Variant:
	var value: Variant = default_value
	for st: String in statuses:
		var mods: Dictionary = DataLibrary.status(st).get("mods", {})
		if not mods.has(key):
			continue
		if typeof(default_value) == TYPE_BOOL:
			value = value or mods[key]
		elif key.ends_with("_mult"):
			value *= float(mods[key])
		else:
			value += float(mods[key])
	return value


func speed() -> float:
	return float(stats["speed"]) * _status_mod("speed_mult", 1.0)


func move_points() -> int:
	return maxi(0, int(stats["move"]) + int(_status_mod("move_add", 0.0)))


func outer_defense() -> float:
	return float(stats["outer_defense"]) * _status_mod("outer_defense_mult", 1.0)


func status_evasion_bonus() -> float:
	return _status_mod("evasion_add", 0.0)


func status_block_bonus() -> float:
	return _status_mod("block_add", 0.0)


func weapon_broken() -> bool:
	return _status_mod("weapon_disabled", false)


func immune_back() -> bool:
	return _status_mod("immune_back", false)


func trait_value(key: String, context: Dictionary = {}) -> float:
	var total := 0.0
	for t: String in traits:
		if flags.has("ignore_trait_" + t) or context.get("ignore_traits", []).has(t):
			continue
		var td: Dictionary = DataLibrary.trait_data(t)
		if not td.has(key):
			continue
		if td.has("vs_art") and context.get("art", "") != td["vs_art"]:
			continue
		if td.has("weapon") and weapon_type != td["weapon"]:
			continue
		total += float(td[key])
	return total


## 外功攻擊值，依兵器類型。斷兵時只剩空手。
func outer_attack(skill_weapon: String) -> float:
	var bal: Dictionary = DataLibrary.balance()["derived"]["outer_attack"]
	var a: Dictionary = stats["attrs"]
	var kind := skill_weapon
	var weapon_bonus := weapon_attack
	if kind == "unarmed" or weapon_broken():
		kind = "unarmed"
		weapon_bonus = 0.0
	var coef: Dictionary = bal.get(kind, bal["unarmed"])
	var total := weapon_bonus
	for attr: String in coef:
		total += a[attr] * float(coef[attr])
	return total


func skill_cheng(skill_id: String) -> int:
	var sk: Dictionary = DataLibrary.skill(skill_id)
	var art_id: String = sk.get("art", "")
	if arts.has(art_id):
		return int(arts[art_id])
	for owned: String in arts:
		if DataLibrary.art(owned).get("shared_skills", []).has(skill_id):
			return int(arts[owned])
	return 1


## 這招現在能不能用（內力、冷卻、氣、條件、斷兵、劇情鎖）。
func can_use(skill_id: String, context: Dictionary = {}) -> bool:
	var sk: Dictionary = DataLibrary.skill(skill_id) if skill_id != "unarmed" else UNARMED
	if sk.is_empty():
		return false
	if forced_skill != "":
		return skill_id == forced_skill
	if locked_skills.has(skill_id):
		return false
	if int(cooldowns.get(skill_id, 0)) > 0:
		return false
	if mp < int(sk.get("mp", 0)):
		return false
	if qi < int(sk.get("qi", 0)):
		return false
	if weapon_broken() and skill_id != "unarmed":
		return false
	var req: Dictionary = sk.get("require", {})
	if req.has("hp_ratio_max") and hp_ratio() > float(req["hp_ratio_max"]):
		return false
	if req.get("no_adjacent_enemy", false) and context.get("adjacent_enemy", false):
		return false
	return true


func usable_skills(context: Dictionary = {}) -> Array:
	var out: Array = []
	if weapon_broken() and forced_skill == "":
		return ["unarmed"]
	for s: String in skills:
		if can_use(s, context):
			out.append(s)
	return out


const UNARMED := {"id": "unarmed", "name": "空手", "shape": "single", "power": 0.8, "inner": 0.0,
	"hit": 85, "crit_bonus": 0, "mp": 0, "cooldown": 0, "speed": "mid", "weapon": "unarmed", "art": ""}


static func skill_data(skill_id: String) -> Dictionary:
	if skill_id == "unarmed":
		return UNARMED
	return DataLibrary.skill(skill_id)
