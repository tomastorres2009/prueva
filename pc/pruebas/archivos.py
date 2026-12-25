#!/usr/bin/python3
"""Pruebas del motor de Archivos, en una casa de mentira. Uso: python3 pruebas/archivos.py"""
import json, os, signal, subprocess, sys, tempfile, time, zipfile
M = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "config/includes.chroot_after_packages/usr/lib/onda/archivos.py")
if not os.path.exists(M): M = "/usr/lib/onda/archivos.py"
C = os.path.realpath(tempfile.mkdtemp(prefix="onda-arch-")); os.environ["HOME"] = C; bien = mal = 0
OTRO = os.path.realpath(tempfile.mkdtemp(prefix="onda-otro-", dir="/dev/shm"))     # otro disco de verdad
def va(*a, dato=""):
    r = subprocess.run([sys.executable, "-B", M, *a], capture_output=True, text=True, input=dato); l = [json.loads(x) for x in r.stdout.splitlines()]
    if r.stderr: print(r.stderr)
    return l[-1] if l else {}
def ve(que, ok):
    global bien, mal
    if ok: bien += 1
    else: mal += 1; print("FALLA:", que)
def pon(r, t="hola"): os.makedirs(os.path.dirname(f"{C}/{r}"), exist_ok=True); open(f"{C}/{r}", "w").write(t); return f"{C}/{r}"
def dice(r): return open(r if r[0] == "/" else f"{C}/{r}").read()
def hay(r): return os.path.lexists(r if r[0] == "/" else f"{C}/{r}")
limpio = lambda: not [f for b, d, fs in list(os.walk(C)) + list(os.walk(OTRO)) for f in fs + d if f.startswith(".onda-parte-")]

for d in ("A", "B"): os.mkdir(f"{C}/{d}")
a = pon("A/uno.txt", "1"); r = va("copia", f"{C}/B", "ambos", a); ve("copia", r["hechos"] == 1 and dice("B/uno.txt") == "1" and hay("A/uno.txt"))
va("deshace"); ve("deshacer copia", not hay("B/uno.txt") and hay("A/uno.txt"))
pon("B/uno.txt", "viejo"); ve("choca", va("choca", f"{C}/B", a)["l"] == ["uno.txt"])
va("copia", f"{C}/B", "ambos", a); ve("guardar los dos", dice("B/uno.txt") == "viejo" and dice("B/uno (2).txt") == "1")
va("copia", f"{C}/B", "salta", a); ve("saltar", dice("B/uno.txt") == "viejo")
va("mueve", f"{C}/B", "reemplaza", a); ve("reemplazar", dice("B/uno.txt") == "1" and not hay("A/uno.txt")); ve("lo reemplazado queda en la papelera", [x["n"] for x in va("especial", "papelera")["l"]].count("uno.txt") >= 1)
va("deshace"); ve("deshacer reemplazo", dice("B/uno.txt") == "viejo" and dice("A/uno.txt") == "1")
r = va("copia", f"{C}/A", "ambos", a); ve("copiar en el mismo lugar", hay("A/uno (2).txt"))
pon("A/car/x/1.txt", "n"); pon("A/car/2.txt", "n"); pon("B/car/x/1.txt", "v"); pon("B/car/3.txt", "v")
va("copia", f"{C}/B", "reemplaza", f"{C}/A/car"); ve("juntar carpetas", dice("B/car/x/1.txt") == "n" and hay("B/car/2.txt") and dice("B/car/3.txt") == "v")
va("deshace"); ve("deshacer juntar", dice("B/car/x/1.txt") == "v" and not hay("B/car/2.txt") and hay("B/car/3.txt"))
ve("dentro de si misma", "error" in va("mueve", f"{C}/A/car/x", "ambos", f"{C}/A/car")); ve("sigue ahi", hay("A/car/2.txt"))
va("mueve", OTRO, "ambos", f"{C}/A/car"); ve("mover a otro disco", dice(OTRO + "/car/x/1.txt") == "n" and not hay("A/car")); va("deshace"); ve("volver de otro disco", dice("A/car/x/1.txt") == "n" and not hay(OTRO + "/car"))
os.symlink("uno.txt", f"{C}/A/lazo"); va("copia", f"{C}/B", "ambos", f"{C}/A/lazo"); ve("enlace se copia como enlace", os.readlink(f"{C}/B/lazo") == "uno.txt")
va("bota", a); ve("papelera", not hay("A/uno.txt")); va("deshace"); ve("sacar de la papelera", dice("A/uno.txt") == "1")
va("bota", a); p = next(x for x in va("especial", "papelera")["l"] if x["de"] == a); pon("A/uno.txt", "otro"); va("restaura", p["r"]); ve("restaurar sin pisar", dice("A/uno.txt") == "otro" and hay("A/uno (3).txt"))
ve("borrar fuera de la papelera se niega", "error" in va("borra", a) and hay("A/uno.txt")); ve("no bota la casa", "error" in va("bota", C) and hay("A"))
b = pon("B/raro 'x\" $(touch malo);.txt"); va("bota", b); q = next(x for x in va("especial", "papelera")["l"] if x["de"] == b); va("borra", q["r"]); ve("borrar para siempre", not os.path.lexists(q["r"])); ve("nada raro corrió", not hay("malo") and not os.path.exists("malo"))
r = va("crea", f"{C}/A", "carpeta", "Nueva"); ve("carpeta nueva", os.path.isdir(f"{C}/A/Nueva")); r = va("crea", f"{C}/A", "carpeta", "Nueva"); ve("otra igual", r["nuevos"] == [f"{C}/A/Nueva (2)"]); ve("nombre malo", "error" in va("crea", f"{C}/A", "carpeta", "../x") and "error" in va("crea", f"{C}/A", "texto", " "))
va("renombra", f"{C}/A/Nueva", "Vieja"); ve("renombrar", hay("A/Vieja")); ve("renombrar sobre otro se niega", "error" in va("renombra", f"{C}/A/Vieja", "uno.txt") and dice("A/uno.txt") == "otro"); va("deshace"); ve("deshacer nombre", hay("A/Nueva"))
for t in ("zip", "7z", "tar.gz"):
    r = va("comprime", f"{C}/A", t, f"{C}/A/car", f"{C}/A/uno.txt"); z = r.get("nuevos", [""])[0]; ve("comprimir " + t, z.endswith("A." + t)); os.makedirs(f"{C}/S-{t}"); r = va("extrae", z, f"{C}/S-{t}"); ve("extraer " + t, dice(f"S-{t}/A/car/x/1.txt") == "n" if hay(f"S-{t}/A/car") else False); x = va("previa", z); ve("ver adentro " + t, x.get("archivos") == 3 and any("car/x/1.txt" in y for y in x["dentro"]))
with zipfile.ZipFile(f"{C}/malo.zip", "w") as z: z.writestr("../../fuera.txt", "x"); z.writestr("ok.txt", "x")
va("extrae", f"{C}/malo.zip", f"{C}/B"); ve("zip con trampa no se sale", not os.path.exists(os.path.dirname(C) + "/fuera.txt") and not hay("fuera.txt"))
pon("roto.zip", "esto no es un zip"); ve("zip roto", "error" in va("extrae", f"{C}/roto.zip", f"{C}/B"))
if not subprocess.run(["which", "zip"], capture_output=True).returncode:
    subprocess.run(["zip", "-q", "-P", "clave1", "conclave.zip", "A/uno.txt"], cwd=C); ve("pide la clave", va("extrae", f"{C}/conclave.zip", f"{C}/B").get("clave") is True); ve("clave mala", va("extrae", f"{C}/conclave.zip", f"{C}/B", dato="nope").get("mala") is True); r = va("extrae", f"{C}/conclave.zip", f"{C}/B", dato="clave1"); ve("con clave", r.get("hechos") == 1)
# cancelar a la mitad
with open(f"{C}/grande.bin", "wb") as f:
    for _ in range(60): f.write(os.urandom(1 << 20))
os.makedirs(f"{C}/G"); [os.link(f"{C}/grande.bin", f"{C}/G/{i}.bin") for i in range(12)]
h = subprocess.Popen([sys.executable, "-B", M, "copia", OTRO, "ambos", f"{C}/G"], stdout=subprocess.PIPE, text=True); h.stdout.readline(); h.stdout.readline(); h.send_signal(signal.SIGTERM); h.wait(); ve("cancelar no deja basura", limpio() and h.returncode == 143); ve("cancelar deja enteros", all(os.path.getsize(f"{OTRO}/G/{x}") == 60 << 20 for x in os.listdir(OTRO + "/G")))
ve("no cabe", "cabe" in va("copia", OTRO, "ambos", *[f"{C}/G"] * 1).get("error", "cabe"))
s1, s2 = pon("R/foto.bin", "x" * 300000), pon("R/copia de foto.bin", "x" * 300000); pon("R/otra.bin", "y" * 300000); os.utime(s1, (1, 1)); r = subprocess.run([sys.executable, "-B", M, "repetidos", f"{C}/R"], capture_output=True, text=True).stdout.splitlines(); ve("repetidos", len(r) == 2 and json.loads(r[0])["rutas"] == [s1, s2])
r = subprocess.run([sys.executable, "-B", M, "busca", C, "FÓTO copia"], capture_output=True, text=True).stdout.splitlines(); ve("buscar sin tildes", [json.loads(x)["n"] for x in r] == ["copia de foto.bin"])
va("favorito", f"{C}/A", "si"); ve("favorito", va("especial", "favoritos")["l"][0]["r"] == f"{C}/A" and f"{C}/A" in va("lugares")["favoritos"]); ve("texto adentro", va("previa", f"{C}/A/uno.txt")["texto"] == "otro"); ve("vaciar", va("vacia").get("listo") and not va("especial", "papelera")["l"]); ve("nada a medias", limpio())
[pon(f"O/{x}", x) for x in ("a.jpg", "b.PNG", "c.pdf", "d.txt", "solo.mp3", "x.desktop", "y.crdownload")]; r = va("ordena", f"{C}/O"); ve("pilas", r.get("hechos") == 4 and hay("O/Fotos/a.jpg") and hay("O/Documentos/d.txt") and hay("O/solo.mp3") and hay("O/x.desktop")); va("deshace"); ve("deshacer pilas", hay("O/a.jpg") and hay("O/d.txt")); ve("no ordena la casa", "error" in va("ordena", C))
import shutil; shutil.rmtree(C); shutil.rmtree(OTRO)
print(f"{bien} bien, {mal} mal"); sys.exit(bool(mal))
