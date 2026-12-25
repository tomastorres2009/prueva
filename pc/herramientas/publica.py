#!/usr/bin/env python3
"""Prepara una actualizacion de Onda: publica.py VERSION "NOTA" CLAVE.pem DIRECCION SALIDA [frecuencia.deb]
Deja en SALIDA los paquetes y «estable»: la linea que cada Onda mira (firma y datos en un solo renglon)."""
import base64, glob, hashlib, json, os, re, shutil, subprocess, sys, tarfile
v, nota, clave, url, sale, *otros = sys.argv[1:]; P = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); I = f"{P}/config/includes.chroot_after_packages"
assert re.fullmatch(r"\d+(\.\d+){1,3}", v), "la version va asi: 0.13.1"
os.makedirs(sale, exist_ok=True); open(f"{I}/usr/share/onda/version", "w").write(v + "\n"); subprocess.run([sys.executable, f"{P}/herramientas/manifiesto.py", I], check=True)
FONDOS = "usr/share/wallpapers/"; todo = json.load(open(f"{I}/usr/share/onda/manifiesto.json"))["a"]; partes = []
def limpia(t): t.uid = t.gid = 0; t.uname = t.gname = "root"; t.mtime = 0; return t
def arma(n, l):
    with tarfile.open(f"{sale}/{n}", "w:xz") as t: [t.add(f"{I}/{r}", r, recursive=False, filter=limpia) for r in l]
def parte(n, **k): partes.append({"n": n, "url": f"{url}/{n}", "sha256": hashlib.sha256(open(f"{sale}/{n}", "rb").read()).hexdigest(), **k})
arma(f"onda-{v}.tar.xz", [r for r in todo if not r.startswith(FONDOS)] + ["usr/share/onda/manifiesto.json"]); parte(f"onda-{v}.tar.xz")
arma(f"fondos-{v}.tar.xz", [r for r in todo if r.startswith(FONDOS)]); parte(f"fondos-{v}.tar.xz", solo=FONDOS)
for d in sorted(glob.glob(f"{P}/config/packages.chroot/onda-*.deb")) + otros:
    c = lambda k: subprocess.run(["dpkg-deb", "-f", d, k], capture_output=True, text=True, check=True).stdout.strip(); n = os.path.basename(d); shutil.copy(d, f"{sale}/{n}"); parte(n, deb=c("Package"), v=c("Version"))
l = json.dumps({"version": v, "nota": nota, "partes": partes}, ensure_ascii=False, separators=(",", ":")).encode(); open(f"{sale}/l", "wb").write(l)
subprocess.run(["openssl", "pkeyutl", "-sign", "-rawin", "-inkey", clave, "-in", f"{sale}/l", "-out", f"{sale}/f"], check=True)
open(f"{sale}/estable", "wb").write(base64.b64encode(open(f"{sale}/f", "rb").read()) + b" " + l + b"\n"); os.unlink(f"{sale}/l"); os.unlink(f"{sale}/f"); print("lista:", v, [p["n"] for p in partes])
