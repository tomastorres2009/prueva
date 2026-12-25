#!/usr/bin/python3 -I
"""El modo claro sale del oscuro: cada color fijo de las pantallas se vuelve una pareja que cambia sola con el sistema.

colores_claro.py ARCHIVO.qml|CARPETA ...   (los que ya pasaron se dejan igual)
Lo que tiene que ser blanco siempre, por ir sobre un color o una foto, se escribe "white" y no se toca.
"""
import colorsys, os, re, sys
VE = "Application.styleHints.colorScheme===1"
# Estas van siempre oscuras: fotos y video a toda pantalla, y el modo de juego.
SIEMPRE = {"Gaming.qml", "Visor.qml", "Signo.qml.x"}


def claro(h, texto=False):
    """El par claro de un color #rgb, #rrggbb o #aarrggbb."""
    s = h[1:]
    if len(s) == 3: s = "".join(c * 2 for c in s)
    a, s = (int(s[:2], 16), s[2:]) if len(s) == 8 else (255, s)
    r, g, b = (int(s[i:i + 2], 16) / 255 for i in (0, 2, 4)); H, L, S = colorsys.rgb_to_hls(r, g, b)
    if a < 255:
        if L > .9:                                   # velo blanco: tarjetas, bordes, resaltes
            if a >= 0x66: return "#%02x2a1634" % min(255, round(a * .86))
            return "#%02x3a1f4a" % max(8, round(a * .62))
        if L < .06: return "#%02x2a1634" % round(a * .32)    # pozo negro
        if L < .3: return "#%02xf7f1f6" % min(238, round(a * .5 + 128))     # fondo de ventana
        return h
    if S > .42 and .22 < L < .74: return h           # los colores con caracter no cambian
    if L > .97 or (L > .86 and max(r, g, b) - min(r, g, b) < .12): return "#2a1634"
    if L >= .74: r, g, b = colorsys.hls_to_rgb(H, .34, min(.75, S))      # pasteles que eran texto
    elif L < .3: r, g, b = colorsys.hls_to_rgb(H, 1 - L * .42, min(.5, S))
    else: r, g, b = colorsys.hls_to_rgb(H, 1 - L, S)
    return "#%02x%02x%02x" % tuple(round(max(0, min(1, v)) * 255) for v in (r, g, b))


def pasa(t):
    if VE in t: return t
    fuera = re.compile(r'(//[^\n]*|tono: *"#[0-9a-fA-F]+")|"(#(?:[0-9a-fA-F]{8}|[0-9a-fA-F]{6}|[0-9a-fA-F]{3}))"')
    def uno(m):
        if m[1]: return m[1]
        n = claro(m[2]); return m[0] if n == m[2] else f'({VE}?"{n}":"{m[2]}")'
    return fuera.sub(uno, t)


def main(l):
    for x in l:
        fs = [x] if os.path.isfile(x) else [os.path.join(d, f) for d, _, v in os.walk(x) for f in v]
        for f in fs:
            if not f.endswith(".qml") or os.path.basename(f) in SIEMPRE: continue
            with open(f, encoding="utf-8") as g: t = g.read()
            n = pasa(t)
            if n != t:
                with open(f, "w", encoding="utf-8") as g: g.write(n)


if __name__ == "__main__": main(sys.argv[1:])
