#!/usr/bin/python3
"""Emparejar celulares por la red de la casa (KDE Connect), contado paso a paso para la ventana.

  celular.py busca        va diciendo que equipos ve, hasta que la ventana lo cierra
  celular.py mira         el celular emparejado, para el menu de inicio: si esta cerca, su carga y sus avisos
  celular.py suena ID     lo hace sonar
  celular.py une ID       pide emparejar y cuenta como va: espera (con la clave para comparar), listo o fallo
"""
import json, os, re, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "esparki"))
from recado import Fallo, pide
S, D = "org.kde.kdeconnect", "org.kde.kdeconnect.device"
APP = "https://play.google.com/store/apps/details?id=org.kde.kdeconnect_tp"
def dice(**d): print(json.dumps(d, ensure_ascii=False), flush=True)
def ruta(i): return f"/modules/kdeconnect/devices/{i}"
def dato(i, k, d=None):
    try: return pide(S, ruta(i), "org.freedesktop.DBus.Properties", "Get", D, k, espera=3)
    except Fallo: return d


def ficha(i):
    e = dato(i, "pairState", 0)
    return {"id": i, "nombre": str(dato(i, "name", "Equipo"))[:60], "tipo": str(dato(i, "type", "")), "listo": e == 3 or dato(i, "isPaired", False) is True, "pide": e == 2}


def busca():
    import segno
    dice(qr=["".join(str(int(x)) for x in f) for f in segno.make(APP, error="m").matrix])
    vuelta = 0
    while True:
        try:
            # Vuelve a llamar por la red cada tanto: el celular pudo prender el wifi recien.
            if vuelta % 5 == 0: pide(S, "/modules/kdeconnect", "org.kde.kdeconnect.daemon", "forceOnNetworkChange", espera=5)
            l = pide(S, "/modules/kdeconnect", "org.kde.kdeconnect.daemon", "devices", True, False, espera=5) or []
            dice(equipos=[ficha(i) for i in l if re.fullmatch(r"[A-Za-z0-9_]{1,64}", i)])
        except Fallo: dice(equipos=[], nota="No pude abrir KDE Connect")
        vuelta += 1; time.sleep(1.5)


def une(i):
    if not re.fullmatch(r"[A-Za-z0-9_]{1,64}", i): dice(fase="fallo", nota="Ese equipo no existe"); return 1
    try:
        if ficha(i)["listo"]: dice(fase="listo"); return 0
        # Si el celular lo pidio primero, basta con aceptar.
        pide(S, ruta(i), D, "acceptPairing" if dato(i, "pairState", 0) == 2 else "requestPairing", espera=10)
    except Fallo: dice(fase="fallo", nota="El equipo no contestó"); return 1
    ini = time.time(); clave = None; pedido = False
    while time.time() - ini < 35:
        e = dato(i, "pairState", 0)
        if e == 3 or dato(i, "isPaired", False) is True: dice(fase="listo"); return 0
        if e in (1, 2): pedido = True
        elif pedido: dice(fase="fallo", nota="En el celular dijeron que no"); return 1
        k = dato(i, "verificationKey", "") or ""
        if k != clave: clave = k; dice(fase="espera", clave=str(k)[:16])
        time.sleep(0.4)
    try: pide(S, ruta(i), D, "cancelPairing", espera=4)
    except Fallo: pass
    dice(fase="fallo", nota="Nadie aceptó a tiempo"); return 1


def enlazados():
    """Sin ningun celular enlazado no hay a quien preguntarle: asi no se prende KDE Connect para nada."""
    try: return any(re.fullmatch(r"[0-9a-f_-]{16,}", x) for x in os.listdir((os.environ.get("XDG_CONFIG_HOME") or os.path.expanduser("~/.config")) + "/kdeconnect"))
    except OSError: return False
def mira():
    P = "org.freedesktop.DBus.Properties"
    if not enlazados(): dice(hay=False); return 0
    try: l = [i for i in pide(S, "/modules/kdeconnect", "org.kde.kdeconnect.daemon", "devices", False, True, espera=5) or [] if re.fullmatch(r"[A-Za-z0-9_]{1,64}", i)]
    except Fallo: l = []
    l = [i for i in l if str(dato(i, "type", "")) in ("smartphone", "phone", "tablet")] or l
    if not l: dice(hay=False); return 0
    i = next((x for x in l if dato(x, "isReachable", False) is True), l[0]); cerca = dato(i, "isReachable", False) is True
    r = {"hay": True, "id": i, "nombre": str(dato(i, "name", "Tu celular"))[:60], "cerca": cerca, "carga": -1, "cargando": False, "avisos": []}
    if cerca:
        def de(rama, inter, k, d=None):
            try: return pide(S, ruta(i) + rama, P, "Get", inter, k, espera=3)
            except Fallo: return d
        c = de("/battery", D + ".battery", "charge", -1); r["carga"] = int(c) if isinstance(c, int) else -1; r["cargando"] = de("/battery", D + ".battery", "isCharging", False) is True
        N = D + ".notifications"
        try: ids = pide(S, ruta(i) + "/notifications", N, "activeNotifications", espera=3) or []
        except Fallo: ids = []
        for n in [x for x in ids if re.fullmatch(r"[A-Za-z0-9_]{1,64}", str(x))][:12]:
            v = {k: str(de(f"/notifications/{n}", N + ".notification", q, "") or "").strip()[:140] for k, q in (("app", "appName"), ("titulo", "title"), ("texto", "text"))}
            if v["titulo"] or v["texto"]: r["avisos"].append(v)
    dice(**r); return 0


def suena(i):
    if not re.fullmatch(r"[A-Za-z0-9_]{1,64}", i): return 2
    try: pide(S, ruta(i) + "/findmyphone", D + ".findmyphone", "ring", espera=5); return 0
    except Fallo: return 1


if __name__ == "__main__":
    a = sys.argv[1:]
    try: sys.exit(busca() if a == ["busca"] else mira() if a == ["mira"] else suena(a[1]) if len(a) == 2 and a[0] == "suena" else une(a[1]) if len(a) == 2 and a[0] == "une" else 2)
    except (KeyboardInterrupt, BrokenPipeError): os._exit(0)
