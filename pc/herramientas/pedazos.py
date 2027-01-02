#!/usr/bin/python3
"""Parte la ISO en pedazos que «Preparar Onda» junta solo: GitHub no deja subir archivos de mas de 2 GB. pedazos.py ONDA.iso CARPETA [MB]
Cada pedazo es un zip sin comprimir con su parte y la huella de esa parte; el ultimo trae tambien la de la imagen entera."""
import hashlib, os, sys, zipfile
iso, sale = sys.argv[1:3]; cada = int((sys.argv + ["1900"])[3]) << 20; n = os.path.getsize(iso); de = -(-n // cada); b = os.path.basename(iso)[:-4]; os.makedirs(sale, exist_ok=True); toda = hashlib.sha256()
with open(iso, "rb") as f:
    for i in range(1, de + 1):
        h = hashlib.sha256(); falta = min(cada, n - f.tell()); r = f"{sale}/{b}-parte-{i}-de-{de}.zip"
        with zipfile.ZipFile(r, "w", zipfile.ZIP_STORED) as z:
            with z.open(zipfile.ZipInfo(f"{b}.{i:02}.parte"), "w", force_zip64=True) as w:
                while falta:
                    d = f.read(min(1 << 22, falta)); falta -= len(d); h.update(d); toda.update(d); w.write(d)
            z.writestr(f"{b}.{i:02}.sha256", f"{h.hexdigest()}  {b}.{i:02}.parte\n")
            if i == de: z.writestr(f"{b}.iso.sha256", f"{toda.hexdigest()}  {b}.iso\n")
        print(r, os.path.getsize(r))
print("huella", toda.hexdigest())
