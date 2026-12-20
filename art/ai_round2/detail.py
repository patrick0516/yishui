# -*- coding: utf-8 -*-
"""Round-3 'detailer' inpaint for the hero design sheet.
Paint rough corrections onto a full image (PIL), build a mask, crop a tile, send the tile to local ComfyUI
(FLUX.1 dev fp8, masked inpaint via SetLatentNoiseMask + ImageCompositeMasked), paste the tile back.
Usage: python detail.py <pass_name> [seed ...]      passes are defined in sheet_passes.py"""
import os, sys, json, time, uuid, datetime, shutil
from PIL import Image, ImageDraw, ImageFilter, ImageChops
import gen

D = os.path.dirname(os.path.abspath(__file__))
SHEET = os.path.join(D, "sheet")


def paint(im, ops):
    d = ImageDraw.Draw(im)
    for op in ops:
        kind, xy, col = op[0], op[1], op[2]
        if kind == "behind":           # draw the wrapped op only where the image is still background (behind the figure)
            tmp = paint(im.copy(), [col]); key = im.convert("L").point(lambda v: 255 if v > 232 else 0)
            im.paste(tmp, (0, 0), key); d = ImageDraw.Draw(im); continue
        if kind == "blur":
            box = tuple(int(v) for v in xy); im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(col)), box[:2])
        elif kind == "chord":          # upper half of an ellipse (dome)
            d.chord(xy, 180, 360, fill=col)
        elif kind == "ring":
            c, w = col; d.ellipse(xy, outline=c, width=w)
        elif kind == "line":
            c, w = col; d.line(xy, fill=c, width=w, joint="curve")
        elif kind == "stain":          # soft translucent blotch: (colour, opacity 0..1, blur radius)
            c, a, r = col
            lay = Image.new("L", im.size, 0); ImageDraw.Draw(lay).ellipse(xy, fill=int(255 * a))
            lay = lay.filter(ImageFilter.GaussianBlur(r))
            im.paste(Image.composite(Image.new("RGB", im.size, c), im, lay), (0, 0))
        elif kind == "paste":          # (src_path, src_box, dst_box, feather)
            path, sbox, dbox, fe = col
            s = Image.open(path).convert("RGB").crop(sbox).resize((int(dbox[2] - dbox[0]), int(dbox[3] - dbox[1])), Image.LANCZOS)
            m = Image.new("L", s.size, 0); ImageDraw.Draw(m).ellipse([fe, fe, s.width - fe, s.height - fe], fill=255)
            m = m.filter(ImageFilter.GaussianBlur(fe / 2))
            key = s.convert("L").point(lambda v: 0 if v > 244 else 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(1))
            m = ImageChops.multiply(m, key)          # never paste the source's white background
            im.paste(s, (int(dbox[0]), int(dbox[1])), m)
        elif kind == "dash":           # stitched line
            c, w = col; (x0, y0), (x1, y1) = xy; n = max(2, int(((x1 - x0) ** 2 + (y1 - y0) ** 2) ** .5 // 10))
            for i in range(0, n, 2):
                t0, t1 = i / n, (i + 1) / n
                d.line([(x0 + (x1 - x0) * t0, y0 + (y1 - y0) * t0), (x0 + (x1 - x0) * t1, y0 + (y1 - y0) * t1)], fill=c, width=w)
        else:
            getattr(d, kind)(xy, fill=col)
        d = ImageDraw.Draw(im)
    return im


def make_mask(size, masks, grow, blur):
    m = Image.new("L", size, 0); dm = ImageDraw.Draw(m)
    for kind, xy in masks:
        if kind == "line":
            dm.line(xy, fill=255, width=30)
        elif kind == "chord":
            dm.chord(xy, 180, 360, fill=255)
        else:
            getattr(dm, kind)(xy, fill=255)
    if grow:
        m = m.filter(ImageFilter.MaxFilter(grow * 2 + 1))
    return m.filter(ImageFilter.GaussianBlur(blur))


def comfy(tile_rgba, prompt, seed, denoise, tag):
    tmp = os.path.join(SHEET, f"po_{tag}.png"); tile_rgba.save(tmp)
    name = gen.upload(tmp)                     # -> r2_po_<tag>.png  (masked-inpaint branch of gen.workflow)
    wf = gen.workflow(prompt, tile_rgba.width, tile_rgba.height, seed, f"yishui_r3/{tag}_s{seed}", name, denoise)
    pid = gen.post("/prompt", {"prompt": wf, "client_id": str(uuid.uuid4())})["prompt_id"]
    while True:
        time.sleep(3); h = gen.get(f"/history/{pid}")
        if pid in h:
            st = h[pid].get("status", {})
            if st.get("status_str") == "error":
                raise SystemExit("ComfyUI error: " + json.dumps(st)[:1500])
            if st.get("completed"):
                break
    img = h[pid]["outputs"]["8"]["images"][0]
    return Image.open(os.path.join(gen.COMFY_OUT, img["subfolder"], img["filename"])).convert("RGB")


def run_pass(p, seed):
    base = Image.open(os.path.join(D, p["base"])).convert("RGB")
    im = paint(base.copy(), p.get("paints", []))
    mask = make_mask(im.size, p["masks"], p.get("grow", 10), p.get("blur", 8))
    x0, y0, x1, y1 = p["tile"]; sc = p.get("scale", 1)
    mcrop = mask.crop((x0, y0, x1, y1))
    tile = im.crop((x0, y0, x1, y1)); malpha = ImageChops.invert(mcrop)
    if sc != 1:   # resize RGB and mask separately (PIL premultiplies RGBA on resize -> transparent pixels turn black)
        sz = (int((x1 - x0) * sc) // 16 * 16, int((y1 - y0) * sc) // 16 * 16)
        tile = tile.resize(sz, Image.LANCZOS); malpha = malpha.resize(sz, Image.LANCZOS)
    tile = tile.convert("RGBA"); tile.putalpha(malpha)
    tag = f"{p['name']}"
    t0 = time.time()
    hr = comfy(tile, p["prompt"], seed, p["denoise"], tag)
    if sc != 1:
        hr.save(os.path.join(SHEET, f"{p['name']}_s{seed}_hr.png"))
    res = hr.resize((x1 - x0, y1 - y0), Image.LANCZOS)
    out = base.copy(); out.paste(im.crop((x0, y0, x1, y1)), (x0, y0)); out.paste(res, (x0, y0), mcrop)
    # outside the tile nothing changes; inside, ComfyUI already composited repaint over painted guide
    path = os.path.join(SHEET, f"{p['name']}_s{seed}.png"); out.save(path)
    im.save(os.path.join(SHEET, f"{p['name']}_guide.png"))
    dt = time.time() - t0
    with open(gen.LOG, "a", encoding="utf-8") as f:
        f.write(f"=== sheet/{p['name']}_s{seed}.png\n"
                f"date: {datetime.datetime.now():%Y-%m-%d %H:%M}  ({dt:.0f}s)\n"
                f"model: {gen.CKPT} (FLUX.1 dev fp8, no LoRA)\n"
                f"mode: masked inpaint of tile {p['tile']} (x{p.get('scale', 1)}) of {p['base']} (PIL paint-over guide sheet/{p['name']}_guide.png), denoise {p['denoise']}\n"
                f"seed: {seed}\nsampler: euler / simple, {gen.STEPS} steps, cfg 1.0, flux guidance {gen.GUIDANCE}\n"
                f"note: {p.get('note', '')}\nprompt: {p['prompt']}\n\n")
    print(f"done {path} {dt:.0f}s", flush=True)
    return path


if __name__ == "__main__":
    import sheet_passes
    p = sheet_passes.PASSES[sys.argv[1]]()
    for s in (sys.argv[2:] or p["seeds"]):
        run_pass(p, int(s))
