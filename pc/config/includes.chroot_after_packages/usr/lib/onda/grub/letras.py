#!/usr/bin/python3 -I
"""Las letras del menu de encendido, sin escalones. GRUB dibuja el texto en blanco o negro, sin suavizar: aqui cada renglon se vuelve una imagen.

letras.py filtra            lee un pedazo del menu y le pone a cada entrada el nombre de su imagen (y la dibuja)
letras.py elige MENU        dice que tema usar: el de imagenes solo si TODAS las entradas tienen la suya; si no, el de letras
letras.py dibuja CARPETA TEXTO...   (para la USB)
"""
import hashlib, os, re, sys
TEMA = "/usr/share/grub/themes/onda"; LETRA = "/usr/share/fonts/truetype/onda/Onest.ttf"; ANCHO, ALTO = 580, 46
DICHO = re.compile(r"\s*echo\s+(?:'[^']*'|\"[^\"]*\")\s*$"); LOGO = 'if [ -n "${onda_carga}" ]; then background_image -m stretch "${onda_carga}"; clear; fi'
ENTRADA = re.compile(r"""^(\s*(?:menuentry|submenu)\s+)('[^'\\$]*'|"[^"\\$]*")(.*)$""")
def clase(t): return "l" + hashlib.sha1(t.encode()).hexdigest()[:12]


def dibuja(t, donde, alto=ALTO, ancho=ANCHO, tam=23, peso=560, color=(255, 255, 255), centro=False, sombra=110):
    from PIL import Image, ImageDraw, ImageFilter, ImageFont
    f = ImageFont.truetype(LETRA, tam)
    try: f.set_variation_by_axes([peso])
    except OSError: pass
    while f.getlength(t) > ancho - 12 and len(t) > 4: t = t.rstrip("…")[:-1].rstrip() + "…"
    x = (ancho - f.getlength(t)) / 2 if centro else 4; y = alto / 2
    base = Image.new("RGBA", (ancho, alto), (8, 4, 14, 0)); som = Image.new("L", (ancho, alto), 0); ImageDraw.Draw(som).text((x, y + 1), t, font=f, fill=sombra, anchor="lm")
    base.putalpha(som.filter(ImageFilter.GaussianBlur(2.2)))
    letras = Image.new("RGBA", (ancho, alto), color + (0,)); m = Image.new("L", (ancho, alto), 0); ImageDraw.Draw(m).text((x, y), t, font=f, fill=255, anchor="lm"); letras.putalpha(m)
    n = donde + ".nuevo"; Image.alpha_composite(base, letras).save(n, "PNG"); os.replace(n, donde)


def filtra(s, carpeta):
    l = []; onda = False
    for r in s.split("\n"):
        m = ENTRADA.match(r)
        if m: onda = m[1].strip() == "menuentry" and re.search(r"--class onda\b", m[3]) is not None and r.rstrip().endswith("{")
        if m and m[2][1:-1].strip():
            c = clase(m[2][1:-1]); f = f"{carpeta}/{c}.png"
            try:
                if not os.path.exists(f): os.makedirs(carpeta, exist_ok=True); dibuja(m[2][1:-1], f)
                r = f"{m[1]}{m[2]} --class {c}{m[3]}"
            except Exception as e: print("letras:", e, file=sys.stderr)     # sin imagen: elige() se queda con el tema de siempre
        # El texto de Linux al cargar se cambia por el logo: queda puesto hasta que el sistema toma la pantalla.
        if onda and not m and DICHO.match(r): continue
        l.append(r)
        if onda and m: l.append("\t" + LOGO)
    return "\n".join(l)


def completo(s, carpeta):
    v = [r for r in s.split("\n") if re.match(r"\s*(menuentry|submenu)\s", r)]
    return bool(v) and all(any(os.path.exists(f"{carpeta}/{c}.png") for c in re.findall(r"--class (l[0-9a-f]{12})\b", r)) for r in v)


def main(a):
    I = TEMA + "/icons"
    if a == ["filtra"]: sys.stdout.write(filtra(sys.stdin.read(), I))
    elif len(a) == 2 and a[0] == "elige":
        with open(a[1], encoding="utf-8", errors="replace") as f: s = f.read()
        if completo(s, I) and os.path.exists(TEMA + "/letras.txt"):
            print("insmod regexp\nif regexp --set=1:onda_tema '^(.*)/theme\\.txt$' \"${theme}\"; then\n\tset theme=\"${onda_tema}/letras.txt\"\n\texport theme\n\tif [ -e \"${onda_tema}/carga.png\" ]; then\n\t\tinsmod gfxterm_background\n\t\tset onda_carga=\"${onda_tema}/carga.png\"\n\t\texport onda_carga\n\tfi\nfi")
    elif len(a) > 2 and a[0] == "dibuja":
        os.makedirs(a[1], exist_ok=True)
        for t in a[2:]: dibuja(t, f"{a[1]}/{clase(t)}.png"); print(clase(t), t)
    else: return 2
    return 0


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
