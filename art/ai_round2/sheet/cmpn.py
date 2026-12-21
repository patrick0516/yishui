import sys, glob
from PIL import Image
files = sorted(glob.glob(sys.argv[1])); n = len(files); w = 400
ims = [Image.open(f).convert("RGB") for f in files]
ims = [im.resize((w, round(im.height * w / im.width))) for im in ims]
H = max(im.height for im in ims)
o = Image.new("RGB", (w * n, H), "white")
for i, im in enumerate(ims): o.paste(im, (i * w, 0))
o.save(sys.argv[2]); print(files)
