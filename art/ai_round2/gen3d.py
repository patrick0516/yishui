# -*- coding: utf-8 -*-
"""Image -> 3D trial: TRELLIS.2 (MIT, 4B) with ComfyUI's own nodes, local only (127.0.0.1:8188).
python gen3d.py <id> [seed]  -> raw3d/<id>_s<seed>.glb (decimated, unwrapped, base colour baked)"""
import os, sys, time, json, urllib.request
import numpy as np
from PIL import Image
from scipy import ndimage as nd
import gen
from style_assets import key
SRC = {"shop": ("h3b_shop_d45_s9101", 9000), "banyan": ("st_v2_banyan_s8201", 14000), "well": ("st_well_s8101", 5000), "shop_stall": ("st_stall_s8101", 7000)}


def prepare(n):
    """cut out, centred on a black square with a little margin, as the model expects"""
    im = Image.open(f"raw/{SRC[n][0]}.png"); a = key(im, shadow=n != "shop", white=n == "shop", holes=n != "shop"); al = a[..., 3] > 110
    if n in ("well", "shop_stall"):                                                                                # painted soil and ground shadow are not part of the thing
        r, g, b = a[..., 0], a[..., 1], a[..., 2]; H, W = al.shape; low = np.arange(H)[:, None] > H * {"banyan": .82, "well": .74, "shop_stall": .885}[n]
        soil = low & ((r > 150) & (r > b + 18) & (r - g < 60) & (g > 110) | (np.abs(r - b) < 45) & (b >= r - 4) & (r > 95)); soil = nd.binary_opening(soil, iterations=2)
        q = nd.binary_propagation(~al & low, mask=(~al | soil) & low); al &= ~nd.binary_dilation(q & soil, iterations=2)
    if n == "well": s = np.zeros_like(al); s[int(H * .29):int(H * .605), int(W * .488):int(W * .535)] = True; al &= ~s                       # the painted stream of water
    lab, m = nd.label(al); sz = nd.sum(al, lab, range(1, m + 1)); al &= np.isin(lab, 1 + np.where(sz > 60)[0]); a[~al] = 0; ys, xs = np.where(al); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
    s = round(max(a.shape[:2]) * 1.06); c = Image.new("RGB", (s, s)); p = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), "RGBA"); c.paste(p, ((s - p.width) // 2, (s - p.height) // 2), p)
    os.makedirs("sketches", exist_ok=True); f = f"sketches/3d_{n}.png"; c.resize((1024, 1024), Image.LANCZOS).save(f); return f


def flow(n, img, seed, res=1024, tex=1024):
    N = {}; k = lambda i, t, **kw: N.__setitem__(i, dict(class_type=t, inputs=kw))
    ks = lambda i, model, pos, neg, lat, steps, cfg, sch="normal": k(i, "KSampler", model=model, positive=pos, negative=neg, latent_image=lat, seed=seed, steps=steps, cfg=cfg, sampler_name="euler", scheduler=sch, denoise=1.0)
    k("img", "LoadImage", image=img); k("cv", "CLIPVisionLoader", clip_name="dino_v3_L_naf_fp32.safetensors"); k("sv", "VAELoader", vae_name="trellis_2_shape_vae_bf16.safetensors"); k("tv", "VAELoader", vae_name="trellis_2_texture_vae_bf16.safetensors")
    k("m", "UNETLoader", unet_name="trellis_2_int8_convrot.safetensors", weight_dtype="default"); k("c", "Trellis2Conditioning", clip_vision_model=["cv", 0], image=["img", 0])
    k("o1", "CFGOverride", model=["m", 0], cfg=1.0, start_percent=.667, end_percent=1.0); k("r1", "RescaleCFG", model=["o1", 0], multiplier=.7); k("s1", "ModelSamplingSD3", model=["r1", 0], shift=5.0)
    k("o2", "CFGOverride", model=["m", 0], cfg=1.0, start_percent=.769, end_percent=1.0); k("r2", "RescaleCFG", model=["o2", 0], multiplier=.5)
    k("e", "EmptyTrellis2LatentStructure", batch_size=1); ks("k1", ["s1", 0], ["c", 0], ["c", 1], ["e", 0], 12, 7.5); k("vs", "VaeDecodeStructureTrellis2", samples=["k1", 0], vae=["sv", 0], resolution="32")
    k("st", "Trellis2ShapeStage", positive=["c", 0], negative=["c", 1], voxel=["vs", 0]); ks("k2", ["r2", 0], ["st", 0], ["st", 1], ["st", 2], 20, 7.5)
    k("up", "Trellis2UpsampleStage", positive=["st", 0], negative=["st", 1], shape_latent=["k2", 0], vae=["sv", 0], target_resolution=res); ks("k3", ["r2", 0], ["up", 0], ["up", 1], ["up", 2], 12, 7.5, "simple")
    k("ds", "VaeDecodeShapeTrellis", samples=["k3", 0], vae=["sv", 0]); k("tt", "Trellis2TextureStage", positive=["up", 0], negative=["up", 1], shape_latent=["k3", 0]); ks("k4", ["m", 0], ["tt", 0], ["tt", 1], ["tt", 2], 12, 1.0)
    k("dt", "VaeDecodeTextureTrellis", samples=["k4", 0], vae=["tv", 0], shape_subdivides=["ds", 1])
    k("rm", "RemeshMesh", mesh=["ds", 0], resolution=512, sign_mode="solid", **{"sign_mode.fill": 20.0, "sign_mode.qef": False}, band=1.0, project_back=0.0, fix_poles=False, smooth_iters=2, drop_small_components=.01, precluster_max_verts=20000000); k("dm", "DecimateMesh", mesh=["rm", 0], target_face_count=SRC[n][1], placement_mode="midpoint"); k("sn", "MeshSmoothNormals", mesh=["dm", 0], crease_angle=40.0)
    k("uw", "UnwrapMesh", mesh=["sn", 0], segmenter="pec", resolution=tex, padding=2, weld_distance=.0002); k("bk", "BakeTextureFromVoxel", mesh=["uw", 0], voxel_colors=["dt", 0], texture_size=tex, reference_mesh=["ds", 0])
    k("ap", "ApplyTextureToMesh", mesh=["uw", 0], base_color=["bk", 0]); k("out", "SaveGLB", mesh=["ap", 0], filename_prefix=f"yishui_r2/3d_{n}_s{seed}"); return N


def run(n, seed=42):
    os.makedirs("raw3d", exist_ok=True); f = prepare(n); t0 = time.time(); r = gen.post("/prompt", {"prompt": flow(n, gen.upload(f), seed)}); pid = r["prompt_id"]
    while True:
        time.sleep(2); h = gen.get(f"/history/{pid}")
        if pid in h: break
    st = h[pid]["status"]
    if st["status_str"] != "success": print(json.dumps([m for m in st["messages"] if "error" in m[0]])[:1500]); return
    o = next(iter(h[pid]["outputs"]["out"].values()))[0]; b = urllib.request.urlopen(f"{gen.HOST}/view?filename={o['filename']}&subfolder={o['subfolder']}&type={o['type']}").read()
    open(f"raw3d/{n}_s{seed}.glb", "wb").write(b); print(n, len(b), f"{time.time() - t0:.0f}s")


if __name__ == "__main__": run(sys.argv[1], int(sys.argv[2]) if len(sys.argv) > 2 else 42)
