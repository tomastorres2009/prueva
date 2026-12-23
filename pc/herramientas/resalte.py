#!/usr/bin/env python3
"""Redondea menus y resaltes del tema Kvantum de Onda, en vidrio: resalte.py CARPETA_ONDA (con Onda.svg y Onda.kvconfig)

Se puede correr las veces que haga falta: quita las piezas anteriores y pone las suyas al final del SVG.
"""
import re, sys
D = sys.argv[1]; s = open(D + "/Onda.svg", encoding="utf-8").read(); k = open(D + "/Onda.kvconfig", encoding="utf-8").read()
s = re.sub(r'<g id="onda-resalte">.*?</g><!--fin-->', "", s, flags=re.S)
LADOS = ("", "-top", "-bottom", "-left", "-right", "-topleft", "-topright", "-bottomleft", "-bottomright")


def piezas(n, r, color, op, x, y):
    global s
    for l in LADOS:
        s = re.sub(r'<(path|rect|use)\b[^>]*\bid="%s"[^>]*?(/>|>.*?</\1>)' % re.escape(n + l), "", s, count=1, flags=re.S)
    c = r * .5523; L = 24; a = f'fill="{color}" fill-opacity="{op}"'
    e = lambda sx, sy: "M{0} {1}C{0} {2} {3} {4} {5} {4}L{5} {1}Z".format(*(f"{v:.3f}" for v in (0 if sx else r, r if sy else 0, (r - c) if sy else c, (r - c) if sx else c, 0 if sy else r, r if sx else 0)))
    p = [("", r, r, L, L, None), ("-top", r, 0, L, r, None), ("-bottom", r, r + L, L, r, None), ("-left", 0, r, r, L, None), ("-right", r + L, r, r, L, None),
         ("-topleft", 0, 0, r, r, e(1, 1)), ("-topright", r + L, 0, r, r, e(0, 1)), ("-bottomleft", 0, r + L, r, r, e(1, 0)), ("-bottomright", r + L, r + L, r, r, e(0, 0))]
    return "".join(f'<path id="{n}{l}" transform="translate({x + px} {y + py})" d="{d or f"M0 0h{w}v{h}h{-w}z"}" {a}/>' for l, px, py, w, h, d in p)


todo, y = "", 3000
for n, r, col, op in (("menu-normal", 12, "#3c264a", 1), ("menuitem-toggled", 7, "#ffffff", .24), ("menuitem-pressed", 7, "#ffffff", .34), ("menubaritem-toggled", 6, "#ffffff", .22), ("menubaritem-pressed", 6, "#ffffff", .32),
                      ("itemview-toggled", 6, "#ffffff", .26), ("itemview-pressed", 6, "#ffffff", .32), ("itemview-focused", 6, "#ffffff", .12)):
    todo += piezas(n, r, col, op, 3000, y); y += 60
i = s.rindex("</svg>"); s = s[:i] + f'<g id="onda-resalte">{todo}</g><!--fin-->' + s[i:]
open(D + "/Onda.svg", "w", encoding="utf-8").write(s)


def pon(sec, **v):
    global k
    a = k.index(f"[{sec}]"); b = k.find("\n[", a + 1); b = len(k) if b < 0 else b; t = k[a:b].rstrip("\n")
    for c, x in v.items():
        c = c.replace("_", "."); t, n = re.subn(rf"(?m)^{re.escape(c)}=.*$", f"{c}={x}", t)
        if not n: t += f"\n{c}={x}"
    k = k[:a] + t + "\n" + k[b:]


m = lambda f, h, v: dict(frame="true", frame_top=f, frame_bottom=f, frame_left=f, frame_right=f, text_margin_top=v, text_margin_bottom=v, text_margin_left=h, text_margin_right=h)
pon("Menu", **{**m(12, 0, 0)}); pon("MenuItem", **{**m(7, 5, 0), "text_margin_right": 3}); pon("ItemView", **m(6, 1, 0)); pon("MenuBarItem", **m(6, 3, 0)); pon("MenuBarItem", interior="true", text_normal_color="#ffffffe0")
k = re.sub(r"(?m)^menu_shadow_depth=.*", "menu_shadow_depth=0", k)   # la sombra la pone KWin; la de aqui era cuadrada
open(D + "/Onda.kvconfig", "w", encoding="utf-8").write(k)
