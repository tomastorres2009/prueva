#!/usr/bin/env python3
"""Saca de las apps la lista de paginas para el buscador del menu de inicio, asi una pagina nueva se encuentra sola. busca.py SALIDA.json"""
import json, os, re, sys
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../fuentes/apps"); r = []
for q, orden, de in (("Ajustes", "onda-ajustes", "Ajustes"), ("Centro", "onda-centro", "Centro de tu PC"), ("Herramientas", "onda-herramientas", "Herramientas"), ("Defensa", "onda-defensa", "Defensa"), ("Bienvenida", "onda-bienvenida", "Bienvenida"), ("Estudio", "onda-estudio", "Estudio")):
    s = open(f"{A}/{q}.qml", encoding="utf-8").read(); s = s[s.index("secciones:"):]; s = s[:s.index("\n    ]") if "\n    ]" in s else s.index("] ") if "] " in s[:6000] else 9000]
    for m in re.finditer(r'\{ id: "([a-z0-9]+)",(?: en: "[a-z]+",)? dice: "([^"]+)"([^}]*)\}', s):
        g = lambda k: (re.search(k + r': "([^"]*)"', m[3]) or [0, ""])[1]
        r.append({"id": f"{orden[5:]}:{m[1]}", "orden": [orden, m[1]], "dice": m[2], "de": de, "icono": orden, "busca": g("busca"), "sub": g("sub")})
assert len(r) > 60 and len({x["id"] for x in r}) == len(r), len(r)
open(sys.argv[1], "w", encoding="utf-8").write(json.dumps(r, ensure_ascii=False, indent=0) + "\n"); print(len(r), "paginas")
