#!/usr/bin/python3 -I
"""Lee el codigo QR o de barras de una foto: qr.py FOTO. Contesta {"t": texto, "que": "wifi" | "enlace" | "texto"}"""
import ctypes, json, re, sys
from PIL import Image
def lee(f):
    z = ctypes.CDLL("libzbar.so.0"); P = ctypes.c_void_p
    for n, r, *a in (("zbar_image_scanner_create", P), ("zbar_image_create", P), ("zbar_image_first_symbol", P, P), ("zbar_symbol_get_data", ctypes.c_char_p, P), ("zbar_image_set_format", None, P, ctypes.c_ulong), ("zbar_image_set_size", None, P, ctypes.c_uint, ctypes.c_uint),
                     ("zbar_image_set_data", None, P, ctypes.c_char_p, ctypes.c_ulong, P), ("zbar_scan_image", ctypes.c_int, P, P), ("zbar_image_scanner_set_config", ctypes.c_int, P, ctypes.c_int, ctypes.c_int, ctypes.c_int)): g = getattr(z, n); g.restype = r; g.argtypes = list(a)
    i = Image.open(f).convert("L"); i.thumbnail((1400, 1400)); b = i.tobytes(); s = z.zbar_image_scanner_create(); z.zbar_image_scanner_set_config(s, 0, 0, 1)
    m = z.zbar_image_create(); z.zbar_image_set_format(m, int.from_bytes(b"Y800", "little")); z.zbar_image_set_size(m, *i.size); z.zbar_image_set_data(m, b, len(b), None)
    if z.zbar_scan_image(s, m) <= 0: return {}
    t = z.zbar_symbol_get_data(z.zbar_image_first_symbol(m)).decode("utf-8", "replace"); r = {"t": t, "que": "enlace" if re.match(r"https?://\S+$", t) else "texto"}
    if t.upper().startswith("WIFI:"):
        c = {k: re.sub(r"\\(.)", r"\1", v) for k, v in re.findall(r"([A-Z]):((?:\\.|[^;\\])*);", t[5:])}; r = {"t": t, "que": "wifi", "red": c.get("S", ""), "clave": c.get("P", "")}
    return r
if __name__ == "__main__":
    try: print(json.dumps(lee(sys.argv[1]), ensure_ascii=False))
    except (OSError, IndexError) as e: print(json.dumps({"error": str(e)}))
