"""buildings next to the hero sprite for scale: python sheet/bldprev.py out.png id id ..."""
import sys, os
from PIL import Image
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
hero = Image.open(os.path.join(D, "out/sprites/actors/hero.png")).convert("RGBA").crop((0, 0, 64, 96))
ims = [Image.open(os.path.join(D, f"out/scene/sprites/buildings/{b}.png")).convert("RGBA") for b in sys.argv[2:]]
W = sum(i.width + 20 for i in ims); H = max(i.height for i in ims) + 10
c = Image.new("RGBA", (W, H), (120, 140, 90, 255)); x = 0
for im in ims:
    c.alpha_composite(im, (x, H - im.height)); c.alpha_composite(hero, (x + im.width // 2 - 32, H - 96 - 2)); x += im.width + 20
c.resize((c.width * 2, c.height * 2), Image.NEAREST).save(sys.argv[1])
