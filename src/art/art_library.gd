extends RefCounted
## 正式美術的入口（ADR 0010）：場景只跟這裡要「某角色某面向某一幀」「某區域背景」「某人頭像」。
## 找得到正式圖（assets/sprites、assets/backgrounds、assets/portraits）就用正式圖；找不到就用程式畫的佔位圖，
## 並告訴場景這張圖要畫多大，所以正式圖還沒來之前，畫面尺寸已經照正式規格排好。
## 尺寸設定在 data/art/sprites.json，角色尺寸改成 64×96 時只改那個檔。

const Sprites := preload("res://src/art/sprite_painter.gd")
const CONFIG_PATH := "res://data/art/sprites.json"
const ACTOR_DIR := "res://assets/sprites/actors"
const BACKGROUND_DIR := "res://assets/backgrounds"
const PORTRAIT_DIR := "res://assets/portraits"
const BUST_DIR := "res://assets/busts"
const CG_DIR := "res://assets/cg"
const EXPRESSIONS_PATH := "res://data/art/expressions.json"
const ICON_DIR := "res://assets/icons/items"
const UI_DIR := "res://assets/ui"
const PROP_DIR := "res://assets/sprites/props"
const BUILDING_DIR := "res://assets/sprites/buildings"
const RenderSettings := preload("res://src/art/render_settings.gd")
const VFX_DIR := "res://assets/vfx"
const STATUS_ICON_DIR := "res://assets/icons/status"
const VFX_PATH := "res://data/art/vfx.json"
## 選單框九宮格四邊留的像素（assets/ui/panel_menu.png 照這個畫）。
const PANEL_MARGIN := 24
const ANIMALS := ["cat"]
## 走路圖每一列的面向順序：下、左、右、上。
const ROW_OF_FACING := {Vector2i.DOWN: 0, Vector2i.LEFT: 1, Vector2i.RIGHT: 2, Vector2i.UP: 3}
const DEFAULT_CONFIG := {
	"tile_size": 32, "actor_frame_size": [64, 96], "animal_frame_size": [32, 32], "sheet_columns": 4, "actors": {},
}

static var _config: Dictionary = {}
static var _sheets: Dictionary = {}  # 角色 id -> Texture2D 或 null（找過沒有）
static var _expressions: Dictionary = {}  # 中文表情名 -> 檔名後綴（第一次用到才讀）
static var _anims: Dictionary = {}  # 角色 id -> 動畫說明（hero.json 的內容）或空字典
static var _extras: Dictionary = {}  # 路徑 -> Texture2D 或 null（找過沒有）
static var _nine: Dictionary = {}  # 九宮格圖名 -> StyleBoxTexture 或 null


static func config() -> Dictionary:
	if _config.is_empty():
		_config = DEFAULT_CONFIG.duplicate(true)
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(CONFIG_PATH))
		if parsed is Dictionary:
			_config.merge(parsed, true)
		else:
			push_error("讀不到美術尺寸設定：%s" % CONFIG_PATH)
	return _config


static func tile_size() -> int:
	return int(config()["tile_size"])


## 這個角色畫在畫面上的大小（像素）。
## 城鎮裡人物縮放（sprites.json 的 town_actor_scale，沒寫是 1）。
static func town_actor_scale() -> float:
	return float(config().get("town_actor_scale", 1.0))


static func actor_size(actor_id: String) -> Vector2i:
	return frame_size_for(actor_id, config())


static func frame_size_for(actor_id: String, cfg: Dictionary) -> Vector2i:
	var own: Dictionary = cfg.get("actors", {}).get(actor_id, {})
	var size: Variant = own.get("frame_size", cfg["animal_frame_size"] if ANIMALS.has(actor_id) else cfg["actor_frame_size"])
	return Vector2i(int(size[0]), int(size[1]))


## 角色某面向、某一幀的圖。frame 0 是站立，1 以後是走路。
static func actor_frame(actor_id: String, facing: Vector2i, frame: int) -> Texture2D:
	var sheet := _sheet(actor_id)
	if sheet != null:
		return atlas_frame(sheet, facing, frame, actor_size(actor_id), int(config()["sheet_columns"]))
	if ANIMALS.has(actor_id):
		return Sprites.cat(facing, frame)
	return Sprites.person(actor_id, facing, frame)


## 從一張走路圖切出一格。走路幀超過欄數就繞回第 1 欄。
static func atlas_frame(sheet: Texture2D, facing: Vector2i, frame: int, size: Vector2i, columns: int) -> AtlasTexture:
	var atlas := AtlasTexture.new()
	atlas.atlas = sheet
	atlas.region = Rect2(frame_rect(facing, frame, size, columns))
	return atlas


static func frame_rect(facing: Vector2i, frame: int, size: Vector2i, columns: int) -> Rect2i:
	var column := frame
	if columns > 1 and frame >= columns:
		column = 1 + (frame - 1) % (columns - 1)
	var row: int = ROW_OF_FACING.get(facing, 0)
	return Rect2i(Vector2i(column, row) * size, size)


## 角色在格子裡的畫法：腳踩在格子底邊、左右置中。回傳相對格子左上角的矩形。
static func actor_rect(actor_id: String, cell_size: int) -> Rect2:
	var size := Vector2(actor_size(actor_id))
	return Rect2(Vector2((cell_size - size.x) / 2.0, cell_size - size.y), size)


## 區域背景，沒有正式圖回傳 null（場景自己畫佔位）。
static func background(area_id: String) -> Texture2D:
	return _load_if_exists(BACKGROUND_DIR.path_join(area_id + ".png"))


## 頭像，沒有正式圖就用佔位頭像；旁白回傳 null。
static func portrait(speaker_id: String) -> Texture2D:
	var art := _load_if_exists(PORTRAIT_DIR.path_join(speaker_id + ".png"))
	return art if art != null else Sprites.face(speaker_id)


## 對話時顯示的半身立繪（大張），沒有回傳 null，對話框就改用小頭像。
static func bust(speaker_id: String, face := "") -> Texture2D:
	if not face.is_empty():
		var suffix := expression_suffix(face)
		for name in [speaker_id + "_" + suffix, speaker_id + "_" + face]:
			var art := _load_if_exists(BUST_DIR.path_join(name + ".png"))
			if art != null:
				return art
	return _load_if_exists(BUST_DIR.path_join(speaker_id + ".png"))


## 中文表情名（劇本寫的）-> 立繪檔名後綴；表上沒有的照原樣回傳。
static func expression_suffix(face: String) -> String:
	if _expressions.is_empty():
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(EXPRESSIONS_PATH)) if FileAccess.file_exists(EXPRESSIONS_PATH) else null
		_expressions = parsed if parsed is Dictionary else {"_": ""}
	return str(_expressions.get(face, face))


## 劇情插圖（CG），例如開場的漁港全景。
static func cg(cg_id: String) -> Texture2D:
	return _load_if_exists(CG_DIR.path_join(cg_id + ".png"))


## 這個角色有沒有「側面動畫圖」：走路圖旁邊放一個同名 .json（桌機 sprite_build.py 產生的格式），
## 裡面寫每格大小、待機與走路各用哪幾格、每秒幾格。這種圖只畫朝右，朝左時左右翻轉（ADR 0014）。
static func has_anim(actor_id: String) -> bool:
	return not anim_info(actor_id).is_empty()


static func anim_info(actor_id: String) -> Dictionary:
	if not _anims.has(actor_id):
		var info: Dictionary = {}
		var path := ACTOR_DIR.path_join(actor_id + ".json")
		if FileAccess.file_exists(path) and _sheet(actor_id) != null:
			var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
			if parsed is Dictionary and parsed.has("animations"):
				info = parsed
			else:
				push_error("動畫說明格式不對：%s" % path)
		_anims[actor_id] = info
	return _anims[actor_id]


## 動畫的某一格：moving 為真用 walk，否則用 idle；time 是秒數，依 fps 換算是第幾格。
## pose：想播的特殊動作（例如 carry 扛筐、attack 出招、hit 受擊）。json 裡有 pose 這個名字就播它；
## 有 pose_walk／pose_idle 就照走路或站著挑；都沒有就照舊播 walk／idle。
## facing：朝上、朝下時，json 有 walk_down／idle_up 這類三方向動畫就用它（側面一律畫朝右，朝左由呼叫的人翻轉）。
## pose_time：這個動作開始後過了幾秒。json 標 "loop": false 的動作（倒地、一次性的招式）照它算格數，
## 播到最後一格就停住，不會重播；沒給（-1）時照舊用 time 循環。
static func anim_frame(actor_id: String, moving: bool, time: float, pose := "", facing := Vector2i.RIGHT, pose_time := -1.0) -> AtlasTexture:
	var info := anim_info(actor_id)
	var atlas := AtlasTexture.new()
	atlas.atlas = _anim_sheet(actor_id, anim_name(info, moving, pose, facing))
	atlas.region = Rect2(anim_frame_rect(info, moving, time, pose, facing, pose_time))
	return atlas


## 一段動畫可以有自己的格子大小（例如躺平的倒地 96×64，比一般 64×96 寬）。json 的動畫裡可以寫：
##   frame_width、frame_height：這一段每格多大（沒寫就跟整張一樣）
##   image：這一段放在另一張圖（同一個資料夾，例如 "hero_wide.png"；沒寫就是角色本身那張）
##   origin：[x, y]，這一段在圖裡從哪個像素開始排（沒寫是 [0, 0]），格子由左到右、再往下
##   hframes：這一段一排幾格（沒寫時：有自己格子大小的排成一排，否則跟整張一樣）
##   pivot：{x, y}，腳底在這一段格子裡的位置（沒寫：有自己格子大小的放底邊中間，否則跟整張一樣）
## 畫的時候把這一段的腳底對到一般格子的腳底，所以躺平的圖會往兩邊伸出去。
static func anim_layout(info: Dictionary, anim: String) -> Dictionary:
	var a: Dictionary = info.get("animations", {}).get(anim, {})
	var base := Vector2i(int(info.get("frame_width", 64)), int(info.get("frame_height", 96)))
	var own := a.has("frame_width") or a.has("frame_height")
	var size := Vector2i(int(a.get("frame_width", base.x)), int(a.get("frame_height", base.y)))
	var base_pivot := _pivot_of(info.get("pivot", {}), base)
	var pivot := _pivot_of(a["pivot"], size) if a.has("pivot") else (_pivot_of({}, size) if own else base_pivot)
	var origin_list: Array = a.get("origin", [0, 0])
	var columns := int(a.get("hframes", 1 << 16 if own else int(info.get("hframes", 1))))
	return {"size": size, "pivot": pivot, "base_size": base, "base_pivot": base_pivot,
		"origin": Vector2i(int(origin_list[0]), int(origin_list[1])), "columns": maxi(1, columns)}


static func _pivot_of(p: Dictionary, size: Vector2i) -> Vector2:
	return Vector2(float(p.get("x", size.x / 2.0)), float(p.get("y", size.y - 1)))


## 這一段動畫畫在哪：rect 是一般格子（64×96 那種）在畫面上的位置；回傳這一段實際要畫的範圍（腳底對齊）。
static func anim_place(info: Dictionary, anim: String, rect: Rect2) -> Rect2:
	var lay := anim_layout(info, anim)
	var k := rect.size / Vector2(lay["base_size"])
	return Rect2(rect.position + (Vector2(lay["base_pivot"]) - Vector2(lay["pivot"])) * k, Vector2(lay["size"]) * k)


## 腳底那條直線在畫面上的 x（左右翻轉以它為軸）。
static func anim_pivot_x(info: Dictionary, rect: Rect2) -> float:
	var base := Vector2(float(info.get("frame_width", 64)), float(info.get("frame_height", 96)))
	return rect.position.x + _pivot_of(info.get("pivot", {}), Vector2i(base)).x * rect.size.x / base.x


static func _anim_sheet(actor_id: String, anim: String) -> Texture2D:
	var a: Dictionary = anim_info(actor_id).get("animations", {}).get(anim, {})
	if a.has("image"):
		var own := _extra(ACTOR_DIR.path_join(String(a["image"])))
		if own != null:
			return own
	return _sheet(actor_id)


## 這個角色的動畫圖有沒有某個特殊動作。
static func has_pose(actor_id: String, pose: String) -> bool:
	var animations: Dictionary = anim_info(actor_id).get("animations", {})
	return animations.has(pose) or animations.has(pose + "_walk") or animations.has(pose + "_idle")


## 會播哪一段動畫（anim_frame_rect 和翻轉判斷共用）。
static func anim_name(info: Dictionary, moving: bool, pose := "", facing := Vector2i.RIGHT) -> String:
	var animations: Dictionary = info.get("animations", {})
	if pose != "":
		if animations.has(pose):
			return pose
		if animations.has(pose + ("_walk" if moving else "_idle")):
			return pose + ("_walk" if moving else "_idle")
	var base := "walk" if moving else "idle"
	# 騎馬圖（<id>_ride.json）沒有 walk／idle，用 ride（跑）和 ride_idle（停著）
	if not animations.has("idle") and animations.has("ride_idle"):
		base = "ride" if moving else "ride_idle"
	if facing.y > 0 and animations.has(base + "_down"):
		return base + "_down"
	if facing.y < 0 and animations.has(base + "_up"):
		return base + "_up"
	return base


## 正面、背面的動畫不左右翻（只有側面圖要依朝左朝右翻）。
static func anim_is_frontal(anim: String) -> bool:
	return anim.ends_with("_down") or anim.ends_with("_up")


## 一段動畫播一次要幾秒（一次性動作用；最後一格被重複墊長的不算進去）。
static func anim_seconds(actor_id: String, anim: String) -> float:
	var a: Dictionary = anim_info(actor_id).get("animations", {}).get(anim, {})
	if a.is_empty():
		return 0.0
	return float(_distinct_frames(a["frames"]).size()) / float(a.get("fps", 8))


## 去掉尾巴重複的格（美術先把倒地最後一格重複很多次，讓舊的循環播法看起來停住）。
static func _distinct_frames(frames: Array) -> Array:
	var out := frames.duplicate()
	while out.size() > 1 and out[-1] == out[-2]:
		out.pop_back()
	return out


static func anim_frame_rect(info: Dictionary, moving: bool, time: float, pose := "", facing := Vector2i.RIGHT, pose_time := -1.0) -> Rect2i:
	var animations: Dictionary = info["animations"]
	var picked := anim_name(info, moving, pose, facing)
	var anim: Dictionary = animations.get(picked, animations.get("idle", animations.values()[0]))
	var frames: Array = anim["frames"]
	var fps := float(anim.get("fps", 8))
	var index: int
	if not bool(anim.get("loop", true)) and pose_time >= 0.0:
		var once := _distinct_frames(frames)
		index = int(once[mini(int(floorf(pose_time * fps)), once.size() - 1)])
	else:
		index = int(frames[int(floorf(maxf(time, 0.0) * fps)) % frames.size()])
	var lay := anim_layout(info, picked)
	var columns: int = lay["columns"]
	var size: Vector2i = lay["size"]
	return Rect2i(Vector2i(lay["origin"]) + Vector2i(index % columns, index / columns) * size, size)


static func has_sheet(actor_id: String) -> bool:
	return _sheet(actor_id) != null


static func _sheet(actor_id: String) -> Texture2D:
	if not _sheets.has(actor_id):
		_sheets[actor_id] = _load_if_exists(ACTOR_DIR.path_join(actor_id + ".png"))
	return _sheets[actor_id]


static func _load_if_exists(path: String) -> Texture2D:
	if ResourceLoader.exists(path):
		return load(path) as Texture2D
	return null


## 道具圖示（assets/icons/items/<物品id>.png，32×32）。沒有就回傳 null，介面只寫名字。
static func item_icon(item_id: String) -> Texture2D:
	return _extra(ICON_DIR.path_join(item_id + ".png"))


## 介面用圖（assets/ui/<名字>.png），例如標題字 title_logo、冒泡框 bark_bubble。
static func ui_image(image_name: String) -> Texture2D:
	return _extra(UI_DIR.path_join(image_name + ".png"))


## 小物件圖（assets/sprites/props/<名字>.png），例如翻魚乾用的魚。
static func prop_image(image_name: String) -> Texture2D:
	return _lit(PROP_DIR.path_join(image_name + ".png"))


## 有法線貼圖（同名加 _n.png）而且開了 normal_maps 時，包成 CanvasTexture，2D 光照就會照它算立體的明暗。
static var _lit_cache: Dictionary = {}


static func _lit(path: String) -> Texture2D:
	var plain := _extra(path)
	if plain == null or not RenderSettings.on("normal_maps"):
		return plain
	if not _lit_cache.has(path):
		var normal := _load_if_exists(path.get_basename() + "_n.png")
		if normal == null:
			_lit_cache[path] = plain
		else:
			var wrapped := CanvasTexture.new()
			wrapped.diffuse_texture = plain
			wrapped.normal_texture = normal
			_lit_cache[path] = wrapped
	return _lit_cache[path]


## 水面動畫（assets/tiles/<名字>_frames.png）：每一列是一格動畫、每一欄是一種變化格，都是 32×32；沒有回傳 null。
static func tile_frames(tile_name: String) -> Texture2D:
	return _extra("res://assets/tiles".path_join(tile_name + "_frames.png"))


static var _prop_anims: Dictionary = {}


## 會動的物件（assets/sprites/props/<名字>.json，例如引潮燈的火焰）：回傳 {"frame": 格子大小, "columns", "frames", "fps"}；
## 沒有 json 或格式不對回傳空的，照一張靜態圖畫。json 照角色動畫的寫法，取第一段動畫。
static func prop_anim(image_name: String) -> Dictionary:
	if not _prop_anims.has(image_name):
		var info: Dictionary = {}
		var path := PROP_DIR.path_join(image_name + ".json")
		if FileAccess.file_exists(path):
			var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(path))
			if parsed is Dictionary and (parsed as Dictionary).has("animations") and not (parsed["animations"] as Dictionary).is_empty():
				var first: Dictionary = (parsed["animations"] as Dictionary).values()[0]
				info = {"frame": Vector2i(int(parsed.get("frame_width", 32)), int(parsed.get("frame_height", 32))),
					"columns": maxi(1, int(parsed.get("hframes", 1))), "frames": first.get("frames", [0]), "fps": float(first.get("fps", 6))}
		_prop_anims[image_name] = info
	return _prop_anims[image_name]


## 選單、商店、小遊戲共用的底框：有 assets/ui/panel_menu.png 就照九宮格畫上去並回傳 true；
## 沒有圖時回傳 false，由呼叫的介面自己用程式畫框。
static func draw_panel(canvas: CanvasItem, rect: Rect2) -> bool:
	return draw_nine(canvas, "panel_menu", rect, PANEL_MARGIN)


## 把 assets/ui/<名字>.png 當九宮格畫進 rect（四邊各留 margin 像素不拉伸，tint 可以帶透明度）；沒有圖回傳 false。
static func draw_nine(canvas: CanvasItem, image_name: String, rect: Rect2, margin: int, tint := Color.WHITE) -> bool:
	if not _nine.has(image_name):
		var tex := ui_image(image_name)
		var style: StyleBoxTexture = null
		if tex != null:
			style = StyleBoxTexture.new()
			style.texture = tex
			for side: Side in [SIDE_LEFT, SIDE_TOP, SIDE_RIGHT, SIDE_BOTTOM]:
				style.set_texture_margin(side, margin)
		_nine[image_name] = style
	var found: StyleBoxTexture = _nine[image_name]
	if found == null:
		return false
	found.modulate_color = tint
	found.draw(canvas.get_canvas_item(), rect)
	return true


static func _extra(path: String) -> Texture2D:
	if not _extras.has(path):
		_extras[path] = _load_if_exists(path)
	return _extras[path]


## 建築單張圖（assets/sprites/buildings/<建築id>.png）：寬度對齊建築佔的格子，底邊對齊，屋頂可以高出去。
static func building_image(building_id: String) -> Texture2D:
	return _lit(BUILDING_DIR.path_join(building_id + ".png"))


## 斜俯視分層的房子（CHANGELOG 0.32.0，美術規格見 docs/art/房子分層規格.md）：
## assets/sprites/buildings/<id>/ 底下 roof.png（屋頂、屋簷）、front.png（正面牆）、side.png（側牆）、shadow.png（地基陰影），
## 四張同樣大小；layout.json 寫 base（占地左下角、也就是正面牆左下貼地那一點，在圖裡的像素座標）和 footprint（占地幾格寬、幾格深）。
## 沒有這個資料夾回傳空字典，照舊用單張圖。回傳 {layout, roof, front, side, shadow, merged, roof_used}；缺的層是 null。
const BUILDING_LAYERS := ["shadow", "side", "front", "roof"]
static var _layered: Dictionary = {}


static func building_layers(building_id: String) -> Dictionary:
	if _layered.has(building_id):
		return _layered[building_id]
	var folder := BUILDING_DIR.path_join(building_id)
	var layout_path := folder.path_join("layout.json")
	var result := {}
	if FileAccess.file_exists(layout_path):
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(layout_path))
		if parsed is Dictionary:
			result["layout"] = parsed
			var merged: Image = null
			for layer: String in BUILDING_LAYERS:
				var tex := _load_if_exists(folder.path_join(layer + ".png"))
				result[layer] = tex
				if tex == null or layer == "shadow":
					continue
				var img := tex.get_image()
				if img.is_compressed():
					img.decompress()
				img.convert(Image.FORMAT_RGBA8)
				if merged == null:
					merged = img.duplicate()
				else:
					merged.blend_rect(img, Rect2i(Vector2i.ZERO, img.get_size()), Vector2i.ZERO)
				if layer == "roof":
					result["roof_used"] = Rect2(img.get_used_rect())
			result["merged"] = ImageTexture.create_from_image(merged) if merged != null else null
	_layered[building_id] = result
	return result


## 戰鬥特效精靈表（assets/vfx/<id>.png）。
static func vfx_image(vfx_id: String) -> Texture2D:
	return _extra(VFX_DIR.path_join(vfx_id + ".png"))


## 狀態圖示（assets/icons/status/<狀態id>.png，16×16）。
static func status_icon(status_id: String) -> Texture2D:
	return _extra(STATUS_ICON_DIR.path_join(status_id + ".png"))


static var _vfx_cache: Dictionary = {}


## data/art/vfx.json：特效尺寸幀數、招式和事件對應哪個特效。
static func vfx_table() -> Dictionary:
	if _vfx_cache.is_empty():
		var parsed: Variant = JSON.parse_string(FileAccess.get_file_as_string(VFX_PATH))
		_vfx_cache = parsed if parsed is Dictionary else {"effects": {}, "skills": {}, "events": {}}
	return _vfx_cache


## 圖示（assets/icons/<相對路徑>.png），例如 skills/tiaodeng、actions/guard。
static func icon(rel: String) -> Texture2D:
	return _extra("res://assets/icons".path_join(rel + ".png"))


## 遠景分層（assets/backgrounds/layers/<名字>.png，960×540，左右接得上），例如 sky_dusk、far、mist、near。
static func layer(layer_name: String) -> Texture2D:
	return _extra("res://assets/backgrounds/layers".path_join(layer_name + ".png"))


static var _tiles: Dictionary = {}  # "名字@格子大小" -> Array[Image] 或空陣列


## 地面圖塊（assets/tiles/<名字>.png）：一排 32×32 的變化格，切開並縮放成 cell 大小；沒有圖回傳空陣列。
static func tile_variants(tile_name: String, cell: int) -> Array:
	var key := "%s@%d" % [tile_name, cell]
	if not _tiles.has(key):
		var out: Array = []
		var tex := _extra("res://assets/tiles".path_join(tile_name + ".png"))
		if tex != null:
			var sheet := tex.get_image()
			sheet.decompress()
			sheet.convert(Image.FORMAT_RGBA8)
			var size := sheet.get_height()
			for i in sheet.get_width() / size:
				var one := sheet.get_region(Rect2i(i * size, 0, size, size))
				if size != cell:
					one.resize(cell, cell, Image.INTERPOLATE_NEAREST)
				out.append(one)
		_tiles[key] = out
	return _tiles[key]


## 地面交界組（assets/tiles/<名字>_edges.png）：4×4 共 16 格，每格和地面圖塊一樣大。
## 第 i 格畫「這種地面蓋到四個角」的樣子，i 的位元：左上 1、右上 2、左下 4、右下 8（位元是 1 的角是這種地面），
## 交界的毛邊可以伸進別的角，其他地方透明（露出下一層地面）。格子對齊在四格地面交會的那個點上（往左上偏半格）。沒有圖回傳空陣列，改用程式算交界。
static func tile_edges(tile_name: String, cell: int) -> Array:
	var key := "%s_edges@%d" % [tile_name, cell]
	if not _tiles.has(key):
		var out: Array = []
		var tex := _extra("res://assets/tiles".path_join(tile_name + "_edges.png"))
		if tex != null:
			var sheet := tex.get_image()
			sheet.decompress()
			sheet.convert(Image.FORMAT_RGBA8)
			var size := sheet.get_width() / 4
			for i in 16:
				var one := sheet.get_region(Rect2i((i % 4) * size, (i / 4) * size, size, size))
				if size != cell:
					one.resize(cell, cell, Image.INTERPOLATE_NEAREST)
				out.append(one)
		_tiles[key] = out
	return _tiles[key]


## 戰鬥時間軸的小頭像（assets/ui/faces/<人物id>.png，32×32）。
static func face(actor_id: String) -> Texture2D:
	return _extra("res://assets/ui/faces".path_join(actor_id + ".png"))
