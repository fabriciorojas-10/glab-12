# Hoja de contacto para revisar capturas: python hoja.py salida.png archivo1 archivo2 ...
import sys, os
from PIL import Image, ImageDraw
salida, fs = sys.argv[1], sys.argv[2:]
W = 700
th = []
for f in fs:
    im = Image.open(f)
    r = W / im.width if im.width > 900 else 0.5
    th.append((f, im.size, im.resize((int(im.width * r), int(im.height * r)))))
cols = 3
rows = [th[i:i + cols] for i in range(0, len(th), cols)]
H = sum(max(t.height for _, _, t in r) + 24 for r in rows)
s = Image.new('RGB', ((W + 10) * cols, H), '#999')
d = ImageDraw.Draw(s)
y = 0
for r in rows:
    x = 0
    for f, size, t in r:
        d.text((x + 4, y + 4), f"{os.path.basename(f)} {size}", fill='red')
        s.paste(t, (x, y + 20))
        x += W + 10
    y += max(t.height for _, _, t in r) + 24
s.save(salida)
