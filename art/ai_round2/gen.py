# -*- coding: utf-8 -*-
"""Round-2 batch generator: posts FLUX.1 dev fp8 workflows to local ComfyUI (127.0.0.1:8188)
and appends model / prompt / seed info to generation_log.txt.
Usage: python gen.py <job_name> [<job_name> ...]   (or "all")"""
import json, sys, time, uuid, urllib.request, shutil, os, datetime

HOST = "http://127.0.0.1:8188"
COMFY_OUT = r"C:\Users\User\ComfyUI\ComfyUI\output"
DEST = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(DEST, "raw")
LOG = os.path.join(DEST, "generation_log.txt")
CKPT = "flux1-dev-fp8.safetensors"
STEPS, GUIDANCE = 28, 3.5

CHAR = ("a handsome young Chinese man in his mid twenties, the last survivor of a fallen noble clan, dressed in Tang dynasty clothing. "
        "HEADWEAR: his hair is completely hidden under a black futou: a tight black silk cap wrapping the whole head, shaped like a smooth rounded black dome "
        "with a second rounded bump on top, two long narrow black ribbons tied at the back of the head hang down behind his neck to the shoulders; no topknot visible, no hairpin. "
        "ROBE: a deep teal-green Tang round-collar robe: the collar is a small ROUND ring hugging the base of the neck like a crew neck, "
        "fastened by a single knot at the right shoulder, the front of the chest is smooth with no crossed overlapping lapels, "
        "a narrow white inner collar line at the throat, narrow sleeves at the wrists. "
        "BELT: a dark brown leather diexie belt set with small square white jade plaques, with thin straps hanging from it. "
        "The robe is faded, salt-stained and slightly frayed at the hem from seawater. "
        "Black eyes, straight dark eyebrows, refined noble features, pale skin, clean-shaven, slightly gaunt cheeks, unsmiling")

SWORD = ("A Tang dynasty huandao sword hangs at his left hip: a long straight single-edged sword in a black lacquered scabbard, "
         "the hilt wrapped in dark cord and ending in a round iron ring pommel")

STYLE_PORTRAIT = ("Elegant refined Chinese historical game character illustration, delicate gongbi-inspired linework, "
                  "soft painterly shading, muted jade, ink and warm ivory palette, beautiful and graceful, high detail on fabric and face")
STYLE_BODY = ("Clean elegant Chinese historical game character concept art, delicate linework, soft painterly shading, "
              "muted jade and ink palette, accurate anatomy, whole figure visible from the top of the cap to the shoes with margin, "
              "single character, plain flat light grey background, no text, no shadow clutter")

JOBS = {
  # ---------- portraits ----------
  "portrait_cold": dict(w=896, h=1152, seeds=[2101, 2102, 2103], prompt=(
      f"Bust portrait, three-quarter view, chest up. {CHAR}. "
      "Expression: cold, calm and reserved, lips closed, steady quiet gaze slightly past the viewer, guarded but not angry, a sense of hidden grief. "
      f"Soft cool moonlight from the left, faint warm lantern glow from the right. {STYLE_PORTRAIT}. Simple dark teal misty background, no text")),
  "portrait_melancholy": dict(w=896, h=1152, seeds=[2201, 2202, 2203], prompt=(
      f"Bust portrait, three-quarter view, chest up. {CHAR}. "
      "Expression: gentle melancholy, eyes lowered, looking down and aside as if remembering his lost family, soft sorrowful brows, calm mouth, quiet dignity, not angry. "
      f"Overcast seaside light, a few loose strands of hair blown by sea wind. {STYLE_PORTRAIT}. Simple pale grey-blue background with faint sea mist, no text")),
  "portrait_resolve": dict(w=896, h=1152, seeds=[2301, 2302, 2303], prompt=(
      f"Bust portrait, three-quarter view, chest up. {CHAR}. "
      "Expression: quiet determination, looking directly at the viewer with clear focused dark eyes, the faintest hint of a restrained smile, composed and noble, not fierce. "
      f"Warm golden dusk light on his face. {STYLE_PORTRAIT}. Simple warm ochre and teal gradient background, no text")),
  # ---------- full body ----------
  "body_front": dict(w=832, h=1216, seeds=[3101, 3102, 3103], prompt=(
      f"Full body character reference, standing upright facing the viewer, front view, arms relaxed at his sides, feet slightly apart. {CHAR}. "
      f"The robe falls to the ankles, black leather Tang boots. {SWORD}. Calm reserved expression. {STYLE_BODY}")),
  "body_side": dict(w=832, h=1216, seeds=[3201, 3202, 3203, 3204], prompt=(
      f"Full body character reference, strict side profile view, the man stands facing to the right, body turned ninety degrees, only one eye visible, "
      f"arms relaxed. {CHAR}. The robe falls to the ankles, black leather Tang boots. {SWORD}, clearly visible in profile. "
      f"Calm reserved expression. {STYLE_BODY}")),
  "body_walk": dict(w=832, h=1216, seeds=[3301, 3302, 3303, 3304], prompt=(
      f"Full body character reference, strict side profile view, the man walks to the right mid-stride, one leg stepping forward, arms swinging gently, "
      f"only one eye visible. {CHAR}. The robe falls to the ankles and sways with the step, black leather Tang boots. {SWORD}. "
      f"Calm reserved expression. {STYLE_BODY}")),
  # ---------- harbor ----------
  "harbor_dusk": dict(w=1344, h=768, seeds=[4101, 4102, 4103], prompt=(
      "Wide scenic view of a Tang dynasty Chinese fishing harbor town at golden dusk. Two-storey wooden timber-frame buildings with dark wooden pillars, "
      "lattice windows, curved grey tiled roofs with upturned eaves and dougong brackets line the waterfront. Rows of glowing red and amber paper lanterns "
      "hang from the eaves and from tall bamboo poles. Many Chinese junk sailing ships with brown battened fan-shaped sails are moored along long wooden piers, "
      "fishing nets drying on bamboo racks, small sampans on calm reflective water, misty green mountains behind. "
      "No street lamps, no electric lights, no western buildings, no modern objects. "
      "Beautiful cinematic lighting, warm lantern glow against a teal and violet evening sky, painterly elegant Chinese game background art, high detail, no text, no people in foreground")),
  "harbor_morning": dict(w=1344, h=768, seeds=[4201, 4202, 4203], prompt=(
      "Side-view panoramic game background of a Tang dynasty Chinese fishing port in soft early morning mist. Wooden stilt houses and warehouses with dark timber frames "
      "and curved grey tile roofs, a wooden harbor gate with a hanging plaque, unlit paper lanterns hanging under the eaves, a stone and timber quay. "
      "Many Chinese junks with tall battened sails crowd the harbor, some sails half-raised, gulls, distant islands. "
      "Shafts of pale golden sunlight through the sea mist, gentle reflections on the water. "
      "No street lamps, no electric lights, no western buildings. Painterly elegant Chinese game background art, refined, high detail, no text")),
}

# Inpaint prompt for paint-over passes: no "Tang/Chinese robe" words (they pull FLUX back to a crossed hanfu collar);
# describe geometry only.
INPAINT_BUST = (
    "Painterly portrait of a handsome young man with a cold, calm, reserved expression. "
    "He wears a smooth deep teal silk robe with a ROUND CREW-NECK neckline: a neat circular collar band hugging the base of his neck, "
    "a thin ivory undershirt rim showing inside the round neckline, a small cloth knot on the right shoulder, "
    "the chest is one smooth fabric panel with soft folds and no lapels, faded and slightly worn. "
    "On his head a black silk cap with a smooth rounded black silk top, no visible hair on top. "
    "Elegant refined digital painting, soft painterly shading, muted jade palette, dark teal misty background")

BODY_INPAINT = ("Full body of a young man in a long deep teal silk robe with a ROUND CREW-NECK collar band around the base of his neck, "
      "thin ivory undershirt rim at the neck, smooth chest with no lapels, soft folds. Black silk cap (futou) with a smooth rounded black silk knob on top, "
      "black ribbons hanging behind. At his hip a straight single-edged sword in a black scabbard, the hilt ends in a round iron ring pommel, small plain iron guard. "
      "Clean elegant Chinese historical game character concept art, soft shading, plain light background")
TANG_ROOF = ("Painterly elegant Chinese game background art of Tang dynasty wooden halls by a harbor. "
             "Tang dynasty roofs: broad hipped and gabled roofs with gentle shallow curves, long straight main ridges, "
             "deep overhanging eaves supported by large dougong bracket sets, eave corners only slightly lifted, no sharply curled upturned corners, "
             "a chiwen owl-tail ornament rising at each end of the main ridge, dark grey clay tiles, simple and majestic.")

TANG_ROOF2 = ("Painterly elegant Chinese game background art. Wooden halls in authentic Tang dynasty architecture like the Great East Hall of Foguang Temple "
              "and Toshodai-ji: wide low-pitched roofs, almost straight eaves with only a very gentle curve, deep overhanging eaves resting on big simple dougong brackets, "
              "a straight main ridge with a chiwen owl-tail ornament at each end, dark grey tiles, heavy and calm. No curled or hooked roof corners.")

# ---- prompt-wording tests for headwear / collar ----
_T_STYLE = "Elegant refined Chinese historical game character illustration, delicate linework, soft painterly shading, muted jade and ink palette. Simple dark teal misty background, no text"
JOBS.update({
  "test_a": dict(w=896, h=1152, seeds=[9001, 9002], prompt=(
      "Bust portrait, front three-quarter view. A handsome young Tang dynasty nobleman in his twenties, dressed like the gentlemen in Tang dynasty tomb murals. "
      "He wears a black futou hat: a soft black silk hat with a tall smooth rounded crown that completely covers his hair, the hat is one single smooth black shape, "
      "two black silk tails hang from the back of the hat. His robe is a deep teal Tang round-neck robe styled like a Persian kaftan: the neckline is a perfect small circle "
      "close around his neck, a round collar like a crew-neck, there is no V-neck and no wrap. Brown leather belt with white jade plaques. "
      "Black eyes, refined noble face, cold reserved calm expression, unsmiling. " + _T_STYLE)),
  "test_b": dict(w=896, h=1152, seeds=[9003, 9004], prompt=(
      "Bust portrait of a young man in Tang dynasty round-collar robe (yuanlingpao) and black futou headscarf, historically accurate Tang dynasty menswear as in the "
      "Tang tomb murals of Prince Zhanghuai. Round neck collar, the robe closes at the right shoulder with a small button, the chest is a smooth single panel. "
      "Black futou hat covers all hair with two hanging tails. Deep teal-green faded robe, leather belt with jade plaques. "
      "Handsome noble face, black eyes, cold quiet expression, slight melancholy, unsmiling. " + _T_STYLE)),
  "test_c": dict(w=896, h=1152, seeds=[9005, 9006], prompt=(
      "Bust portrait of a handsome young East Asian nobleman, 7th century. He wears a long deep teal silk caftan with a round crew neckline that is "
      "fastened on his right shoulder, a narrow white undershirt collar visible inside the round neckline, a brown leather belt with white jade plaques. "
      "On his head a black silk cloth cap that wraps the whole head tightly, its top rises into a smooth rounded knob, and two long black ribbons hang from "
      "the back of the cap down to his shoulders. Black eyes, cold calm reserved expression, unsmiling. " + _T_STYLE)),
  "test_i2i_80": dict(w=896, h=1152, seeds=[9007, 9008], init="sketches/bust.png", denoise=0.80, prompt=(
      f"Bust portrait, front view, chest up. {CHAR}. Expression: cold, calm and reserved, quiet gaze, guarded but not angry. "
      f"{STYLE_PORTRAIT}. Simple dark teal misty background, no text")),
  "test_n82": dict(w=896, h=1152, seeds=[9011, 9012], init="sketches/bust_n.png", denoise=0.82, prompt=(
      f"Bust portrait, front view, chest up. {CHAR}. Expression: cold, calm and reserved, quiet gaze, guarded but not angry. "
      f"{STYLE_PORTRAIT}. Simple dark teal misty background, no text")),
  "test_pass2": dict(w=896, h=1152, seeds=[9013, 9014], init="raw/test_i2i_80_s9008.png", denoise=0.55, prompt=(
      f"Bust portrait, front view, chest up. {CHAR}. Expression: cold, calm and reserved, quiet gaze, guarded but not angry. "
      f"{STYLE_PORTRAIT}, richly detailed silk texture with fine embroidery-free weave, subtle wear, soft rim light. Simple dark teal misty background, no text")),
  "test_pass3_62": dict(w=896, h=1152, seeds=[9015, 9016], init="raw/test_pass2_s9014.png", denoise=0.62, prompt=(
      f"Bust portrait, front view, chest up. {CHAR}. Expression: cold, calm and reserved, quiet gaze, guarded but not angry. "
      "Semi-realistic Chinese fantasy game art, highly detailed digital painting, volumetric soft shading, realistic silk fabric folds and texture, "
      "detailed face with subtle skin shading, cinematic moody lighting, beautiful and elegant. Dark teal misty background, no text")),
  "test_pass3_70": dict(w=896, h=1152, seeds=[9017, 9018], init="raw/test_pass2_s9014.png", denoise=0.70, prompt=(
      f"Bust portrait, front view, chest up. {CHAR}. Expression: cold, calm and reserved, quiet gaze, guarded but not angry. "
      "Semi-realistic Chinese fantasy game art, highly detailed digital painting, volumetric soft shading, realistic silk fabric folds and texture, "
      "detailed face with subtle skin shading, cinematic moody lighting, beautiful and elegant. Dark teal misty background, no text")),
  "test_po_cold": dict(w=896, h=1152, seeds=[9019, 9020, 9021], init="sketches/po_cold.png", denoise=0.80, prompt=(
      f"Bust portrait, three-quarter view, chest up. {CHAR}. Expression: cold, calm and reserved, guarded but not angry. "
      f"{STYLE_PORTRAIT}. Simple dark teal misty background, no text")),
  "test_po2_cold": dict(w=896, h=1152, seeds=[9022, 9023, 9024], init="sketches/po_cold.png", denoise=0.66, note="guide v2", prompt=(
      f"Bust portrait, three-quarter view, chest up. {CHAR}. Expression: cold, calm and reserved, guarded but not angry. "
      f"{STYLE_PORTRAIT}. Simple dark teal misty background, no text")),
  "test_po3_cold": dict(w=896, h=1152, seeds=[9025, 9026, 9027], init="sketches/po_cold.png", denoise=0.72, prompt=(
      f"Bust portrait, three-quarter view, chest up. {CHAR}. Expression: cold, calm and reserved, guarded but not angry. "
      f"{STYLE_PORTRAIT}. Simple dark teal misty background, no text")),
  "test_po4_60": dict(w=896, h=1152, seeds=[9028, 9029], init="sketches/po_cold.png", denoise=0.60, prompt=INPAINT_BUST),
  "test_po4_68": dict(w=896, h=1152, seeds=[9030, 9031], init="sketches/po_cold.png", denoise=0.68, prompt=INPAINT_BUST),
  "po_cold2": dict(w=896, h=1152, seeds=[2113, 2114], init="sketches/po_cold2.png", denoise=0.62, prompt=(
      "Painterly portrait of a handsome young man. Deep teal silk robe with a round crew-neck collar, the chest shows soft natural silk folds and creases, "
      "slightly faded and salt-stained fabric, subtle worn texture. Elegant refined digital painting, soft painterly shading, muted jade palette")),
  "po_mel": dict(w=896, h=1152, seeds=[2211, 2212, 2213], init="sketches/po_mel.png", denoise=0.62, prompt=(
      "Elegant illustration of a handsome young man with a gentle melancholy expression, eyes lowered. "
      "He wears a deep teal silk robe with a ROUND CREW-NECK neckline: a neat circular collar band hugging the base of his neck, "
      "a thin ivory undershirt rim showing inside the round neckline, a small cloth knot on the right shoulder, "
      "the chest is one smooth fabric panel with soft natural folds and no lapels, faded and slightly worn. "
      "On his head a black silk cap with a smooth rounded black silk top, no visible hair on top. "
      "Refined Chinese illustration, delicate linework, soft shading, muted jade palette, pale misty sea background")),
  "po_mel2": dict(w=896, h=1152, seeds=[2221], init="sketches/po_mel2.png", denoise=0.45, prompt=(
      "Plain pale cream misty sky background behind a young man's shoulder, soft and clean, refined Chinese illustration")),
  "po_res": dict(w=896, h=1152, seeds=[2311, 2312, 2313, 2314], init="sketches/po_res.png", denoise=0.58, prompt=(
      "Close-up of a handsome young East Asian man's face with black eyes, looking straight at the viewer with a clear, steady, determined gaze, "
      "the faintest restrained hint of a smile at one corner of the lips, composed and noble, quietly resolute, not fierce, not cheerful. "
      "Elegant refined digital painting, soft painterly shading")),
  "po_coldface": dict(w=896, h=1152, seeds=[2121, 2122, 2123], init="sketches/po_res.png", denoise=0.58, prompt=(
      "Close-up of a handsome young East Asian man's face with black eyes, cold and aloof, lips closed in a straight line, unsmiling, "
      "eyes glancing slightly to the side away from the viewer, guarded, weary and distant, a trace of hidden grief, calm, not angry. "
      "Elegant refined digital painting, soft painterly shading")),
  "harbor_dusk2": dict(w=1344, h=768, seeds=[4111, 4112, 4113], prompt=(
      "Wide scenic view of an ancient Tang dynasty Chinese fishing harbor town at golden dusk. Waterfront of two-storey wooden timber-frame halls with dark red pillars, "
      "lattice windows, broad gently curved grey tile roofs with deep overhanging eaves and heavy dougong bracket sets, restrained Tang dynasty architecture, "
      "no exaggerated upturned roof corners. Strings of glowing red and amber paper lanterns hang under the eaves and on bamboo poles along the wooden piers. "
      "A crowded harbor of many Chinese junks: wooden ships with high sterns and brown fan-shaped sails stiffened by many horizontal bamboo battens, "
      "some sails furled, small sampans, fishing nets drying on racks. No street lamps, no electric lights, no western ships, no modern objects. "
      "Beautiful cinematic lighting, warm lantern glow reflected on calm water against a teal and violet evening sky, misty mountains, "
      "painterly elegant Chinese game background art, high detail, no text")),
  "po_side": dict(w=832, h=1216, seeds=[3211, 3212, 3213], init="sketches/po_side.png", denoise=0.62, prompt=(
      "Full body side view of a young man in a long deep teal silk robe with a ROUND CREW-NECK collar band around the base of his neck, "
      "thin ivory undershirt rim at the neck, smooth chest with no lapels. Black silk cap with a smooth rounded black silk top and two black ribbons hanging behind. "
      "At his hip a straight single-edged sword in a black scabbard, the hilt ends in a round iron ring pommel, small plain iron guard. "
      "Clean elegant Chinese historical game character concept art, soft shading, plain light background")),
  "po_side2": dict(w=832, h=1216, seeds=[3221, 3222], init="sketches/po_side2.png", denoise=0.50, prompt=(
      "Side view of a young man. His head is wrapped in a smooth black silk cloth cap with soft folds, a rounded black silk top, two black ribbons hanging behind. "
      "Dark brown leather belt with small square white jade plaques. A straight sword hilt wrapped in dark cord ends in a round iron ring pommel. "
      "Deep teal silk robe. Clean elegant Chinese historical game character concept art, soft shading, plain light background")),
  "po_side3": dict(w=832, h=1216, seeds=[3231, 3232, 3233], init="sketches/po_side2.png", denoise=0.55, prompt=(
      "Side view of a young man. His head is wrapped in a smooth rounded black silk cloth cap (futou) with soft folds, a rounded black silk knob on top, two black ribbons hanging behind. "
      "Dark brown leather belt with small square white jade plaques. A straight sword hilt wrapped in dark cord ends in a round iron ring pommel. "
      "Deep teal silk robe. Clean elegant Chinese historical game character concept art, soft shading, plain light background")),
  "po_walk": dict(w=832, h=1216, seeds=[3311, 3312, 3313], init="sketches/po_walk.png", denoise=0.62, prompt=BODY_INPAINT),
  "po_front": dict(w=832, h=1216, seeds=[3111, 3112, 3113], init="sketches/po_front.png", denoise=0.62, prompt=BODY_INPAINT),
  "po_walk2": dict(w=832, h=1216, seeds=[3321, 3322, 3323], init="sketches/po_walk.png", denoise=0.55, prompt=BODY_INPAINT.replace(
      "ROUND CREW-NECK collar band around the base of his neck", "LOW ROUND collar: a flat round band lying low around the base of the neck like a crew-neck tunic, NOT a standing collar, the whole neck visible above it")),
  "po_front2": dict(w=832, h=1216, seeds=[3121, 3122, 3123], init="sketches/po_front.png", denoise=0.62, prompt=BODY_INPAINT),
  "po_h1": dict(w=1344, h=768, seeds=[4121, 4122], init="sketches/po_h1.png", denoise=0.72, prompt=TANG_ROOF + " Golden dusk, warm red lantern glow under the eaves, teal and violet evening sky, misty karst mountains."),
  "po_h2": dict(w=1344, h=768, seeds=[4221, 4222], init="sketches/po_h2.png", denoise=0.72, prompt=TANG_ROOF + " Soft early morning sea mist, pale golden sunlight, quiet harbor."),
  "po_h1b": dict(w=1344, h=768, seeds=[4131, 4132, 4133], init="sketches/po_h1b.png", denoise=0.82, prompt=TANG_ROOF2 + " Golden dusk, warm red lantern glow under the eaves, teal and violet evening sky."),
  "po_h2b": dict(w=1344, h=768, seeds=[4231, 4232], init="sketches/po_h2b.png", denoise=0.82, prompt=TANG_ROOF2 + " Soft early morning sea mist, pale golden sunlight."),
  "po_h1s": dict(w=1344, h=768, seeds=[4141], init="sketches/po_h1s.png", denoise=0.5, prompt="Seamless painterly Chinese game background, Tang dynasty harbor town at golden dusk, soft continuous sky and mist, lanterns, calm water."),
  "po_h2s": dict(w=1344, h=768, seeds=[4241], init="sketches/po_h2s.png", denoise=0.5, prompt="Seamless painterly Chinese game background, Tang dynasty harbor in soft morning sea mist, continuous pale golden sky, misty trees and mountains."),
  # ---- round 3 gate: protagonist (Pei Jin / "Haisheng") design sheet candidates, per docs/design/art_list.md + 07 section 3 ----
  "hero_sheet_cand": dict(w=1216, h=832, seeds=[5101, 5102, 5103, 5104], prompt=(
      "full-body character design sheet for a 2D pixel art RPG, Tang dynasty inspired fictional wuxia setting, front view, side view and back view of the same "
      "character side by side, standing neutral pose, clear readable silhouette, flat colors with simple two-tone shading, thick clean outline, plain white background, feet visible, "
      "a lean tall man in his late twenties, pale face, faint shadows under the eyes, dark brown eyes with half-lowered eyelids, straight calm eyebrows, closed lips in a neutral line, "
      "black hair in a topknot wrapped with a faded dark blue cloth headwrap with two ties hanging at the back, wearing a deep ink-green Tang round-collar robe with subtle woven roundel pattern, "
      "side slits at the hem, sleeves and hem bleached by seawater and torn, mended with coarse light hemp stitches and a pale patch on the cuff, white inner collar visible, "
      "a plain hemp rope tied as belt, barefoot in straw sandals, upright posture, tired and cold yet dignified")),
  # ---- round 3b: hero opening sheet v2 (adult proportions, narrow sleeves) ----
  "hero_sheet_v2": dict(w=1216, h=832, seeds=[5201, 5202, 5203, 5204], prompt=(
      "full-body character design sheet for a 2D pixel art RPG, Tang dynasty inspired fictional wuxia setting, front view, side view and back view of the same "
      "character side by side, standing neutral pose, clear readable silhouette, flat colors with simple two-tone shading, thick clean outline, plain white background, feet visible, "
      "a tall slender grown man around twenty-eight with realistic adult proportions, seven and a half heads tall, small head, long legs, broad but thin shoulders, "
      "a long narrow gaunt face with high cheekbones, sunken tired eyes under heavy lids, thin straight eyebrows, thin closed lips, gloomy and aloof yet clearly of noble birth, upright refined posture, "
      "a plain dark grey soft cloth futou cap wrapped tightly over his head with a rounded crown and two short cloth tails hanging at the back of the neck, "
      "a faded deep ink-teal Tang round-collar robe with a small round collar closed at the right shoulder, NARROW TIGHT SLEEVES fitted to the forearm, "
      "the robe reaches the shins with side slits showing white trousers, the sleeves and hem bleached by seawater with pale salt stains and mended with coarse hemp-stitched patches, "
      "a hemp rope tied as a belt, woven straw sandals, a long straight sword wrapped in old cloth carried diagonally on his back")),
  "bust_open": dict(w=832, h=1216, seeds=[5301, 5302, 5303, 5304], prompt=(
      "half-body character portrait for a Chinese wuxia RPG, fictional dynasty inspired by Tang dynasty clothing, refined painterly illustration, soft side light from the left, "
      "muted cool colors with low saturation, calm composition, plain warm parchment background, single character, facing three-quarter to the right, "
      "a tall slender grown man around twenty-eight, long gaunt face with high cheekbones, tired heavy-lidded dark eyes, thin straight eyebrows, thin closed lips, "
      "gloomy, aloof and weary yet clearly of noble birth, a few loose strands of black hair at his temples, "
      "a plain dark grey soft cloth futou cap wrapped tightly over his head with a rounded crown, "
      "a faded deep ink-teal robe with a small round collar closed at the right shoulder and a thin white inner collar, narrow fitted sleeves, "
      "the fabric bleached by seawater with pale salt stains, a pale patch with coarse hemp stitches on the cuff, a hemp rope tied as a belt, "
      "the cloth-wrapped grip and iron ring pommel of a sword showing above his right shoulder, arms relaxed")),
  "test_i2i_88": dict(w=896, h=1152, seeds=[9009, 9010], init="sketches/bust.png", denoise=0.88, prompt=(
      f"Bust portrait, front view, chest up. {CHAR}. Expression: cold, calm and reserved, quiet gaze, guarded but not angry. "
      f"{STYLE_PORTRAIT}. Simple dark teal misty background, no text")),
})


def post(path, data):
    req = urllib.request.Request(HOST + path, data=json.dumps(data).encode(), headers={"Content-Type": "application/json"})
    return json.loads(urllib.request.urlopen(req).read())


def get(path):
    return json.loads(urllib.request.urlopen(HOST + path).read())


def upload(path):
    """Upload a guide sketch to ComfyUI's input folder via its API (multipart)."""
    b = uuid.uuid4().hex
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"image\"; filename=\"r2_{os.path.basename(path)}\"\r\n"
            f"Content-Type: image/png\r\n\r\n").encode() + open(path, "rb").read() + \
           f"\r\n--{b}\r\nContent-Disposition: form-data; name=\"overwrite\"\r\n\r\ntrue\r\n--{b}--\r\n".encode()
    req = urllib.request.Request(HOST + "/upload/image", data=body, headers={"Content-Type": f"multipart/form-data; boundary={b}"})
    return json.loads(urllib.request.urlopen(req).read())["name"]


def workflow(prompt, w, h, seed, prefix, init=None, denoise=1.0):
    wf = workflow_t2i(prompt, w, h, seed, prefix)
    if init:
        wf["9"] = {"class_type": "LoadImage", "inputs": {"image": init}}
        wf["10"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["9", 0], "vae": ["1", 2]}}
        wf["6"]["inputs"]["latent_image"] = ["10", 0]
        if init.startswith("r2_po_"):  # paint-over guide: alpha holds the inpaint mask
            wf["11"] = {"class_type": "SetLatentNoiseMask", "inputs": {"samples": ["10", 0], "mask": ["9", 1]}}
            wf["6"]["inputs"]["latent_image"] = ["11", 0]
            # paste only the repainted area back onto the untouched original pixels
            wf["12"] = {"class_type": "ImageCompositeMasked", "inputs": {"destination": ["9", 0], "source": ["7", 0], "x": 0, "y": 0,
                                                                         "resize_source": False, "mask": ["9", 1]}}
            wf["8"]["inputs"]["images"] = ["12", 0]
        wf["6"]["inputs"]["denoise"] = denoise
        del wf["5"]
    return wf


def workflow_t2i(prompt, w, h, seed, prefix):
    return {
        "1": {"class_type": "CheckpointLoaderSimple", "inputs": {"ckpt_name": CKPT}},
        "2": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["1", 1]}},
        "3": {"class_type": "FluxGuidance", "inputs": {"conditioning": ["2", 0], "guidance": GUIDANCE}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": "", "clip": ["1", 1]}},
        "5": {"class_type": "EmptySD3LatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "6": {"class_type": "KSampler", "inputs": {"model": ["1", 0], "positive": ["3", 0], "negative": ["4", 0], "latent_image": ["5", 0],
                                                   "seed": seed, "steps": STEPS, "cfg": 1.0, "sampler_name": "euler", "scheduler": "simple", "denoise": 1.0}},
        "7": {"class_type": "VAEDecode", "inputs": {"samples": ["6", 0], "vae": ["1", 2]}},
        "8": {"class_type": "SaveImage", "inputs": {"images": ["7", 0], "filename_prefix": prefix}},
    }


def run(name, job):
    os.makedirs(RAW, exist_ok=True)
    init_name = upload(os.path.join(DEST, job["init"])) if job.get("init") else None
    for seed in job["seeds"]:
        out = os.path.join(RAW, f"{name}_s{seed}.png")
        if os.path.exists(out):
            print("skip", out); continue
        t0 = time.time()
        r = post("/prompt", {"prompt": workflow(job["prompt"], job["w"], job["h"], seed, f"yishui_r2/{name}_s{seed}", init_name, job.get("denoise", 1.0)), "client_id": str(uuid.uuid4())})
        pid = r["prompt_id"]
        while True:
            time.sleep(3)
            hist = get(f"/history/{pid}")
            if pid in hist:
                st = hist[pid].get("status", {})
                if st.get("status_str") == "error":
                    print("ERROR", json.dumps(st)[:2000]); sys.exit(1)
                if st.get("completed"):
                    break
        img = hist[pid]["outputs"]["8"]["images"][0]
        shutil.copy(os.path.join(COMFY_OUT, img["subfolder"], img["filename"]), out)
        dt = time.time() - t0
        print(f"done {out} {dt:.0f}s", flush=True)
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(f"=== raw/{name}_s{seed}.png\n"
                    f"date: {datetime.datetime.now():%Y-%m-%d %H:%M}  ({dt:.0f}s)\n"
                    f"model: {CKPT} (FLUX.1 dev fp8, no LoRA)\n"
                    f"size: {job['w']}x{job['h']}\nseed: {seed}\n"
                    + (f"mode: img2img from {job['init']} (hand-made PIL shape guide), denoise {job['denoise']}\n" if job.get("init") else "mode: txt2img\n") +
                    f"sampler: euler / simple, {STEPS} steps, cfg 1.0, flux guidance {GUIDANCE}\n"
                    f"prompt: {job['prompt']}\nnegative: (none; FLUX dev ignores negative at cfg 1.0)\n\n")


if __name__ == "__main__":
    names = list(JOBS) if sys.argv[1:] == ["all"] else sys.argv[1:]
    for n in names:
        run(n, JOBS[n])










