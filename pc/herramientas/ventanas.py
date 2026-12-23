#!/usr/bin/env python3
"""Deriva el tema de ventanas «Onda» (Kvantum) desde KvArcDark: mismos trazos, colores de Onda y fondo de vidrio.

Uso: ventanas.py CARPETA_KvArcDark CARPETA_SALIDA
"""
import colorsys, os, re, sys
ent, sal = sys.argv[1:3]

def color(m):
    h = m.group(0); r, g, b = (int(h[i:i+2], 16) / 255 for i in (1, 3, 5))
    H, L, S = colorsys.rgb_to_hls(r, g, b)
    if .53 < H < .63 and S > .45:            # azul de seleccion -> coral de Onda
        r, g, b = colorsys.hls_to_rgb(.022, L * .93, .74)
    elif .55 < H < .72 and S < .35 and L < .62:  # grises azulados -> ciruela
        r, g, b = colorsys.hls_to_rgb(.768, L * .86, min(.34, S * 1.9 + .06))
    else:
        return h
    return "#%02x%02x%02x" % tuple(round(max(0, min(1, v)) * 255) for v in (r, g, b))

hexa = re.compile(r"#[0-9a-fA-F]{6}(?![0-9a-fA-F])")
svg = hexa.sub(color, open(os.path.join(ent, "KvArcDark.svg")).read())
cfg = open(os.path.join(ent, "KvArcDark.kvconfig")).read()
cfg = re.sub(r"#[0-9a-fA-F]{6}", color, cfg)
cambios = {
    "translucent_windows": "true", "blurring": "true", "popup_blurring": "true", "animate_states": "true",
    "transparent_dolphin_view": "true", "transparent_ktitle_label": "true", "blur_translucent": "true",
    "window.color": "#1e1528", "base.color": "#1c1326", "alt.base.color": "#251a30", "button.color": "#3a2a4a",
    "highlight.color": "#d9432f", "inactive.highlight.color": "#a83a34", "text.color": "#fdf0ea",
    "window.text.color": "#fdf0ea", "button.text.color": "#fdf0ea", "link.color": "#7fd0ff", "link.visited.color": "#c9a0ff",
    "comment": "Vidrio de Onda, derivado de KvArcDark", "scroll_width": "8", "layout_spacing": "7",
}
for k, v in cambios.items():
    cfg, n = re.subn(rf"(?m)^{re.escape(k)}=.*$", f"{k}={v}", cfg, count=1)
    if not n:
        raise SystemExit(f"falta la clave {k}")
cfg = cfg.replace("translucent_windows=true", "translucent_windows=true\nreduce_window_opacity=52\nreduce_menu_opacity=40", 1)
os.makedirs(sal, exist_ok=True)
open(os.path.join(sal, "Onda.svg"), "w").write(svg)
open(os.path.join(sal, "Onda.kvconfig"), "w").write(cfg)
