# -*- coding: utf-8 -*-
"""Minimal glb reader / writer (numpy only): one node per part, base colour texture, nearest filter, rough and non-metallic."""
import io, json, struct
import numpy as np
from PIL import Image
CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}; NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read(f):
    b = open(f, "rb").read(); n = struct.unpack("<I", b[12:16])[0]; j = json.loads(b[20:20 + n]); B = b[20 + n + 8:]
    def acc(i):
        a = j["accessors"][i]; v = j["bufferViews"][a["bufferView"]]; o = v.get("byteOffset", 0) + a.get("byteOffset", 0); k = NC[a["type"]]; r = np.frombuffer(B, CT[a["componentType"]], a["count"] * k, o); return r.reshape(-1, k) if k > 1 else r
    p = j["meshes"][0]["primitives"][0]; A = p["attributes"]; im = None
    if j.get("images"): v = j["bufferViews"][j["images"][0]["bufferView"]]; im = Image.open(io.BytesIO(B[v.get("byteOffset", 0):v.get("byteOffset", 0) + v["byteLength"]])).convert("RGB")
    return acc(A["POSITION"]).astype(float), acc(A["TEXCOORD_0"]).astype(float) if "TEXCOORD_0" in A else None, acc(p["indices"]).astype(int).reshape(-1, 3), im


def write(f, parts, extras=None):
    """parts: [(name, V, N, UV, F, PIL image, dict(alpha=bool, double=bool))]; images shared by identity"""
    j = dict(asset=dict(version="2.0", generator="yishui art/ai_round2"), scene=0, scenes=[dict(nodes=list(range(len(parts))))], nodes=[], meshes=[], materials=[], textures=[], images=[], samplers=[dict(magFilter=9728, minFilter=9728, wrapS=10497, wrapT=10497)], accessors=[], bufferViews=[], buffers=[]); B = bytearray(); seen = {}
    if extras: j["asset"]["extras"] = extras
    def view(d, target=None):
        while len(B) % 4: B.append(0)
        v = dict(buffer=0, byteOffset=len(B), byteLength=len(d)); B.extend(d); v.update(target=target) if target else None; j["bufferViews"].append(v); return len(j["bufferViews"]) - 1
    def acc(a, ty, ct, target, mm=False):
        d = dict(bufferView=view(a.tobytes(), target), componentType=ct, count=len(a), type=ty)
        if mm: d.update(min=a.min(0).tolist(), max=a.max(0).tolist())
        j["accessors"].append(d); return len(j["accessors"]) - 1
    for i, (name, V, N, UV, F, im, o) in enumerate(parts):
        if id(im) not in seen:
            s = io.BytesIO(); im.save(s, "PNG", optimize=True); j["images"].append(dict(bufferView=view(s.getvalue()), mimeType="image/png", name=name)); j["textures"].append(dict(sampler=0, source=len(j["images"]) - 1)); seen[id(im)] = len(j["textures"]) - 1
        m = dict(name=name, pbrMetallicRoughness=dict(baseColorTexture=dict(index=seen[id(im)]), metallicFactor=0, roughnessFactor=1), doubleSided=o.get("double", False))
        if o.get("alpha"): m.update(alphaMode="MASK", alphaCutoff=.5)
        if o.get("glow"): m.update(emissiveTexture=dict(index=seen[id(im)]), emissiveFactor=[.9, .9, .9])
        j["materials"].append(m)
        at = dict(POSITION=acc(np.asarray(V, np.float32), "VEC3", 5126, 34962, True), NORMAL=acc(np.asarray(N, np.float32), "VEC3", 5126, 34962), TEXCOORD_0=acc(np.asarray(UV, np.float32), "VEC2", 5126, 34962))
        j["meshes"].append(dict(name=name, primitives=[dict(attributes=at, indices=acc(np.asarray(F, np.uint32).ravel(), "SCALAR", 5125, 34963), material=i)])); j["nodes"].append(dict(name=name, mesh=i))
    while len(B) % 4: B.append(0)
    j["buffers"] = [dict(byteLength=len(B))]; h = json.dumps(j, ensure_ascii=False).encode(); h += b" " * (-len(h) % 4)
    open(f, "wb").write(struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(h) + 8 + len(B)) + struct.pack("<I4s", len(h), b"JSON") + h + struct.pack("<I4s", len(B), b"BIN\0") + bytes(B))
