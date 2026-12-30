# Contact sheet of rendered pieces, to look at them.   python sheet.py folder out.png [cols] [bg]
import sys, glob, os
from PIL import Image, ImageDraw
f = sorted(glob.glob(sys.argv[1] + '/*.png')); cols = int(sys.argv[3]) if len(sys.argv) > 3 else 2; W, H = 720, 200
s = Image.new('RGB', (W * cols, H * -(-len(f) // cols)), (176, 150, 120)); d = ImageDraw.Draw(s)
for i, p in enumerate(f):
    im = Image.open(p); im = im.resize((round(im.width * 180 / im.height), 180)); x, y = i % cols * W, i // cols * H; s.paste(im, (x, y + 14), im); d.text((x + 4, y + 2), os.path.basename(p)[:-4], fill=(0, 0, 0))
s.save(sys.argv[2])
