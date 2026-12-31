"""Los dibujos del encendido, todos del mismo logo y a su tamaño real: menu de GRUB (instalado y USB), pantalla de carga y entrada al escritorio.
arranque.py      (desde pc/; necesita rsvg-convert)"""
import importlib.util, io, os, re, subprocess
from PIL import Image, ImageDraw, ImageFilter
A = "config/includes.chroot_after_packages"; G = f"{A}/usr/share/grub/themes/onda"; V = "config/bootloaders/grub-pc/live-theme"; P = f"{A}/usr/share/plymouth/themes/onda"; S = f"{A}/usr/share/plasma/look-and-feel/org.onda.desktop/contents/splash"
e = importlib.util.spec_from_file_location("letras", f"{A}/usr/lib/onda/grub/letras.py"); letras = importlib.util.module_from_spec(e); e.loader.exec_module(letras); letras.LETRA = f"{A}/usr/share/fonts/truetype/onda/Onest.ttf"


def logo(lado, aire=0):
    """Del dibujo original, a cuatro veces y reducido: bordes limpios. Con un resplandor suave alrededor."""
    b = subprocess.run(["rsvg-convert", "-w", str(lado * 4), "-h", str(lado * 4), f"{A}/usr/share/icons/hicolor/scalable/apps/onda.svg"], capture_output=True, check=True).stdout
    i = Image.open(io.BytesIO(b)).convert("RGBa").resize((lado, lado), Image.LANCZOS).convert("RGBA")
    if not aire: return i
    n = lado + 2 * aire; luz = Image.new("RGBA", (n, n), (226, 80, 90, 0)); m = Image.new("L", (n, n), 0); m.paste(i.getchannel("A").point(lambda v: v * 92 // 255), (aire, aire)); luz.putalpha(m.filter(ImageFilter.GaussianBlur(aire * .42))); luz.alpha_composite(i, (aire, aire)); return luz


def pastilla(w, h, color, borde=None):
    g = Image.new("RGBA", (w * 4, h * 4), color[:3] + (0,)); ImageDraw.Draw(g).rounded_rectangle((0, 0, w * 4 - 1, h * 4 - 1), h * 2, fill=color); return g.convert("RGBa").resize((w, h), Image.LANCZOS).convert("RGBA")


def barra(w, h):
    """Del naranja al rosado, con las puntas redondas"""
    g = Image.new("RGBA", (w, h)); a, b = (255, 178, 92), (226, 80, 120)
    for x in range(w): g.paste(tuple(round(a[k] + (b[k] - a[k]) * x / (w - 1)) for k in range(3)) + (255,), (x, 0, x + 1, h))
    g.putalpha(pastilla(w, h, (255, 255, 255, 255)).getchannel("A")); return g


# --- menu de encendido ---
f = Image.open(f"{A}/usr/share/wallpapers/Onda-Aurora/contents/images/2560x1440.jpg").convert("RGB").resize((1920, 1080), Image.LANCZOS)
som = Image.new("L", f.size, 0); ImageDraw.Draw(som).rectangle((0, 380, 1920, 1080), fill=95); f.paste((6, 4, 16), (0, 0), som.filter(ImageFilter.GaussianBlur(150)))     # para que las letras se lean
f = f.convert("RGBA"); l = logo(150, 60); f.alpha_composite(l, (960 - l.width // 2, 265 - l.height // 2)); f = f.convert("RGB")
VIVO = re.findall(r'^menuentry "([^"]+)"', re.sub(r" --class l[0-9a-f]+", "", open("config/bootloaders/grub-pc/grub.cfg", encoding="utf-8").read()), re.M)
for d, alto in ((G, "44%"), (V, "400")):
    f.save(f"{d}/fondo.png", optimize=True); letras.dibuja("Flechas para elegir, Enter para entrar", f"{d}/pie.png", alto=40, ancho=700, tam=20, peso=460, color=(222, 210, 224), centro=True)
    for k in ("nw", "n", "ne", "w", "c", "e", "sw", "s", "se"): Image.new("RGBA", (16, 16), (0, 0, 0, 0)).save(f"{d}/nada_{k}.png")      # el mismo margen que lleva el renglon elegido, para que nada salte
    for n, i in (("riel_c", pastilla(360, 6, (255, 255, 255, 60))), ("va_c", barra(360, 6))): g = Image.new("RGBA", (360, 40), (0, 0, 0, 0)); g.paste(i, (0, 17)); g.save(f"{d}/{n}.png")      # GRUB no deja barras mas bajas que un renglon: la finita va en el medio
    open(f"{d}/letras.txt", "w").write(f'''title-text: ""
desktop-image: "fondo.png"
desktop-image-scale-method: "crop"
terminal-font: "Unifont Regular 16"
terminal-left: "0"
terminal-top: "0"
terminal-width: "100%"
terminal-height: "100%"
terminal-border: "0"
+ boot_menu {{
  left = 50%-355
  top = 42%
  width = 710
  height = {alto}
  item_font = "Onda Regular 20"
  selected_item_font = "Onda Regular 20"
  item_color = "#ffffff00"
  selected_item_color = "#ffffff00"
  item_height = 24
  item_padding = 0
  item_spacing = 38
  icon_width = {letras.ANCHO}
  icon_height = {letras.ALTO}
  item_icon_space = 0
  scrollbar = false
  item_pixmap_style = "nada_*.png"
  selected_item_pixmap_style = "sel_*.png"
}}
+ progress_bar {{
  id = "__timeout__"
  left = 50%-180
  top = 100%-122
  width = 360
  height = 40
  text = ""
  bar_style = "riel_*.png"
  highlight_style = "va_*.png"
}}
+ image {{
  left = 50%-350
  top = 100%-78
  width = 700
  height = 40
  file = "pie.png"
}}
''')
s = open("config/bootloaders/grub-pc/grub.cfg", encoding="utf-8").read(); s = re.sub(r" --class l[0-9a-f]{12}", "", s)
for t in VIVO: c = letras.clase(t); os.makedirs(f"{V}/icons", exist_ok=True); letras.dibuja(t, f"{V}/icons/{c}.png"); s = s.replace(f'menuentry "{t}"', f'menuentry "{t}" --class {c}')
open("config/bootloaders/grub-pc/grub.cfg", "w", encoding="utf-8").write(s)
# --- carga y entrada al escritorio: los mismos dibujos en los mismos lugares ---
DICE = ["Preparando tus cosas…", "Despertando la gráfica…", "Acomodando el escritorio…", "Afinando el sonido y el wifi…", "Ya casi está…"]
# Lo que GRUB deja puesto mientras se carga el sistema: igual al primer cuadro de la pantalla de carga
g = Image.new("RGB", (1, 1080)); a, b = (23, 10, 26), (43, 15, 36)
for y in range(1080): g.putpixel((0, y), tuple(round(a[k] + (b[k] - a[k]) * y / 1079) for k in range(3)))
g = g.resize((1920, 1080)).convert("RGBA"); l = logo(176, 72); g.alpha_composite(l, (960 - l.width // 2, 480 - l.height // 2)); g.alpha_composite(pastilla(320, 8, (255, 255, 255, 46)), (800, 630)); g.convert("RGB").save(f"{G}/carga.png", optimize=True)
for d in (P, S):
    logo(176, 72).save(f"{d}/logo.png", optimize=True); pastilla(320, 8, (255, 255, 255, 46)).save(f"{d}/riel.png"); barra(320, 8).save(f"{d}/barra.png")
    letras.dibuja("Te damos la bienvenida a Onda", f"{d}/hola.png", alto=56, ancho=760, tam=32, peso=640, centro=True, sombra=0)
    for i, t in enumerate(DICE): letras.dibuja(t, f"{d}/dice{i}.png", alto=36, ancho=560, tam=20, peso=480, color=(226, 208, 222), centro=True, sombra=0)
print("listo:", len(VIVO), "entradas de la USB")
