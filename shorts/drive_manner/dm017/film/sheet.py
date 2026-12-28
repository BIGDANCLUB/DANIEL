import sys, json, glob
from PIL import Image, ImageDraw
d, out = sys.argv[1], sys.argv[2]; cols = int(sys.argv[3]) if len(sys.argv) > 3 else 8; W = int(sys.argv[4]) if len(sys.argv) > 4 else 270
F = sorted(glob.glob(d + '/*.jpg')); H = W * 16 // 9; m = Image.new('RGB', (cols * W, -(-len(F) // cols) * H))
for k, f in enumerate(F):
    x, y = k % cols * W, k // cols * H; m.paste(Image.open(f).resize((W, H)), (x, y)); ImageDraw.Draw(m).text((x + 4, y + 3), json.load(open(f + '.json'))['cut'], fill='#0f0')
m.save(out, quality=88)
