import sys, glob, os
from PIL import Image
d, start, end, out = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), sys.argv[4]
files = [os.path.join(d, f"{i}.png") for i in range(start, end + 1) if os.path.exists(os.path.join(d, f"{i}.png"))]
ims = [Image.open(f).convert('RGB') for f in files]
w, h = 900, int(900 * ims[0].height / ims[0].width)
ims = [im.resize((w, h)) for im in ims]
rows = (len(ims) + 1) // 2
c = Image.new('RGB', (w * 2 + 10, rows * (h + 10)), (120, 120, 120))
for k, im in enumerate(ims):
    c.paste(im, ((k % 2) * (w + 10), (k // 2) * (h + 10)))
c.save(out)
