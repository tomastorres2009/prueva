#!/usr/bin/python3 -I
"""La luz calida. Todos los botones (Ajustes, centro de control, widgets, voz, onda) pasan por aca.

noche.py estado | si | no | cambia | tono KELVIN | cuando siempre|HH:MM HH:MM      (JSON)

KWin solo se entera si el cambio se escribe avisando (--notify); sin eso quedaba guardado y se veia recien al reiniciar.
Despues se le pregunta a KWin si de verdad lo hizo: lo que se contesta es lo que hay en la pantalla, no lo que se pidio.
"""
import json, os, re, subprocess, sys, time
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "esparki"))
from recado import Fallo, pide
def corre(*o): return subprocess.run(o, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=20).stdout.strip()
def lee(k, d): return corre("kreadconfig6", "--file", "kwinrc", "--group", "NightColor", "--key", k, "--default", d)
def pon(**k):
    for n, v in k.items(): corre("kwriteconfig6", "--notify", "--file", "kwinrc", "--group", "NightColor", "--key", n, *(["--type", "bool", str(v).lower()] if isinstance(v, bool) else [str(v)]))
def vivo(k):
    try: return pide("org.kde.KWin", "/org/kde/KWin/NightLight", "org.freedesktop.DBus.Properties", "Get", "org.kde.KWin.NightLight", k, espera=4)
    except Fallo: return None
def hora(t, d): t = re.sub(r"\D", "", t); t = t if len(t) == 4 else d; return t[:2] + ":" + t[2:]
def estado():
    t = lee("Mode", "Constant") == "Timings"
    return {"si": lee("Active", "false") == "true", "ahora": vivo("running") is True, "grados": vivo("currentTemperature") or 6500, "tono": int(lee("NightTemperature", "4000") or 4000), "horario": t, "desde": hora(lee("EveningBeginFixed", "1800"), "1800"), "hasta": hora(lee("MorningBeginFixed", "0600"), "0600")}
def prende(si):
    if si and lee("Mode", "") not in ("Constant", "Timings"): pon(Mode="Constant")
    if si and not lee("NightTemperature", ""): pon(NightTemperature=4000)
    pon(Active=si); fin = time.monotonic() + 2.5
    while vivo("enabled") is not si and time.monotonic() < fin: time.sleep(.1)
    if vivo("enabled") is not si: pon(Active=not si); time.sleep(.2); pon(Active=si); time.sleep(.5)      # ya estaba escrito asi, pero sin que KWin lo supiera
def main(a):
    if a == ["estado"]: pass
    elif a in (["si"], ["no"]): prende(a == ["si"])
    elif a == ["cambia"]: prende(vivo("enabled") is not True)
    elif len(a) == 2 and a[0] == "tono" and a[1].isdigit() and 1500 <= int(a[1]) <= 6000: pon(NightTemperature=int(a[1]))
    elif a == ["cuando", "siempre"]: pon(Mode="Constant")
    elif len(a) == 3 and a[0] == "cuando" and all(re.fullmatch(r"([01]\d|2[0-3]):[0-5]\d", x) for x in a[1:]): pon(EveningBeginFixed=a[1].replace(":", ""), MorningBeginFixed=a[2].replace(":", ""), TransitionTime=10, Mode="Timings")
    else: print(__doc__); return 2
    print(json.dumps(estado())); return 0
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
