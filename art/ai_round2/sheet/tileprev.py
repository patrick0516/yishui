"""preview: each ground sheet laid as a random 8x5 field (variants mixed), plus its _edges sheet; x3 nearest"""
import sys, os, random, glob
from PIL import Image
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
names = sys.argv[2:]; out = sys.argv[1]
W, H, T = 8, 5, 32
rows = []
for n in names:
    sh = Image.open(os.path.join(D, "out", "tiles", n + ".png")).convert("RGBA")
    k = sh.width // T; rng = random.Random(5)
    f = Image.new("RGBA", (W * T + 4 * T + 8, H * T), (255, 0, 255, 255))
    for y in range(H):
        for x in range(W):
            i = rng.randrange(k); f.alpha_composite(sh.crop((i * T, 0, i * T + T, T)), (x * T, y * T))
    e = os.path.join(D, "out", "tiles", n + "_edges.png")
    if os.path.exists(e):
        f.alpha_composite(Image.open(e).convert("RGBA").crop((0, 0, 128, 128)), (W * T + 8, 0))
    rows.append(f)
c = Image.new("RGBA", (rows[0].width, sum(r.height + 4 for r in rows)), (0, 0, 0, 255)); y = 0
for r in rows: c.alpha_composite(r, (0, y)); y += r.height + 4
c.resize((c.width * 2, c.height * 2), Image.NEAREST).save(out)
