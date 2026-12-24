"""Junta los 48 cuadros de cada modelo en una sola imagen: hojas.py CUADROS DESTINO"""
import glob, os, sys
from PIL import Image
de, a = sys.argv[1:3]; N, C, L = 48, 8, 440
for d in sorted(glob.glob(de + "/*/")):
    f = sorted(glob.glob(d + "*.png"))
    if len(f) != N: print("faltan cuadros en", d); continue
    o = Image.new("RGBA", (L * C, L * N // C))
    for i, x in enumerate(f): o.paste(Image.open(x).convert("RGBA").resize((L, L)), (i % C * L, i // C * L))
    s = f"{a}/{os.path.basename(d[:-1])}.webp"; o.save(s, quality=84, method=6, alpha_quality=90); print(s, os.path.getsize(s) // 1024, "KB")
