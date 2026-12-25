#!/usr/bin/env python3
"""Anota cada archivo de Onda con su huella, para que las actualizaciones sepan que es suyo y que cambio la persona. manifiesto.py CARPETA_INCLUDES"""
import hashlib, json, os, sys
B = sys.argv[1]; M = "usr/share/onda/manifiesto.json"; a = {}
for d, ds, fs in os.walk(B):
    for n in sorted(fs + [x for x in ds if os.path.islink(f"{d}/{x}")]):
        r = os.path.relpath(f"{d}/{n}", B)
        if r == M or "__pycache__" in r: continue
        a[r] = ["enlace", 0] if os.path.islink(f"{d}/{n}") else [hashlib.sha256(open(f"{d}/{n}", "rb").read()).hexdigest(), 0o755 if os.stat(f"{d}/{n}").st_mode & 0o111 else 0o644]
os.makedirs(os.path.dirname(f"{B}/{M}"), exist_ok=True); json.dump({"a": dict(sorted(a.items()))}, open(f"{B}/{M}", "w"), ensure_ascii=False, indent=0); print(len(a), "archivos")
