"""Va por cada pagina de Ajustes, toca lo que hay y mira si de verdad cambio. Corre dentro de la sesion. ajustes_dentro.py SALIDA.json PAGINA[,PAGINA...]
Interruptores: se tocan, se espera y tienen que seguir tocados; despues se devuelven. Listas: se elige otra opcion, tiene que quedar aun al volver a entrar; despues se devuelve.
Renglones con flecha: tienen que llevar a algun lado, y nunca a una ventana de KDE."""
import json, re, subprocess, sys, time, warnings
warnings.simplefilter("ignore"); sys.path.insert(0, "/usr/lib/onda/esparki"); sys.path.insert(0, "/usr/lib/onda")
from manos import Atspi, E, R, nombre, recorre, seguro
from recado import Variante, pide
PELIGRO = re.compile(r"reinici|apagar la pc|apagar$|suspend|dormir$|borrar|quitar|cerrar sesi|dejar nuevos|format|actualizar|instalar|desinstal|olvid|desconect|restaurar|volver a|windows$|cifrar|limpiar|vaciar|prueba$|probar$|cancelar|guardar|trae|grabar|enviar|mandar|bloquear ahora|crear|detener|medir|analiz|buscar|revisar|cambiar foto|arregl|no (me )?|nube|claude|invitad", re.I)
NO_TOCA = re.compile(r"^(wifi|bluetooth|modo avi|entrar sin contrase|zona|encendida|ver esta pc|que claude|permitir que claude|control de claude|bloquear lo que intente|usar.*nvidia|solo |durante|direcci[oó]n fija|idioma,|fondo, ciruela|letra, onest)|celular|invitad|administrador|cifr", re.I)      # cortan la prueba, o dependen de aparatos que aca no hay
AJENAS = re.compile(r"kcmshell|systemsettings|kinfocenter|discover|kwalletmanager|org\.kde\.(?!plasmashell|krunner)", re.I)
try: pide("org.a11y.Bus", "/org/a11y/bus", "org.freedesktop.DBus.Properties", "Set", "org.a11y.Status", "IsEnabled", Variante(True))
except Exception: pass
def corre(*o): return subprocess.run(o, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=30).stdout.strip()
def app():
    for _ in range(40):
        d = Atspi.get_desktop(0)
        for i in range(seguro(d.get_child_count, 0)):
            a = seguro(lambda: d.get_child_at_index(i))
            if a is not None and "onda-ajustes" in (seguro(a.get_name) or "") or a is not None and (seguro(a.get_name) or "") == "Ajustes":
                for j in range(seguro(a.get_child_count, 0)):
                    w = seguro(lambda: a.get_child_at_index(j))
                    if w is not None: return w
        time.sleep(.3)
def todo(roles): w = app(); return [] if w is None else [(x, rol, s, nombre(x)) for x, rol, s in recorre(w, roles, 9000, 8)]
def boton(x):
    n = seguro(x.get_n_actions, 0); d = [(seguro(lambda i=i: x.get_action_name(i)) or "").lower() for i in range(n)]
    for q in ("press", "click", "toggle"):
        if q in d: return bool(seguro(lambda: x.do_action(d.index(q))))
    return bool(n and seguro(lambda: x.do_action(0)))
def ve(p): subprocess.run(["onda-ajustes", p], stdin=subprocess.DEVNULL, timeout=30); time.sleep(1.1)
def dentro(p):
    for _ in range(40):      # algunas cosas cierran y abren el escritorio: se espera como esperaria la persona
        if not subprocess.run(["systemctl", "--user", "is-active", "-q", "plasma-plasmashell"]).returncode or not corre("pgrep", "-x", "plasmashell") == "": break
        time.sleep(1)
    ve("acerca" if p != "acerca" else "general"); ve(p); time.sleep(1.2)
LADO = {"Volver", "Cerrar", "Minimizar", "Agrandar", "Maximizar", "Restaurar"}
def interruptores():
    l = {}; v = []
    for x, rol, s, n in todo({R.CHECK_BOX}): l[n] = l.get(n, -1) + 1; v.append((n, l[n], x, s.contains(E.CHECKED)))
    return v
def filas(): return [(n, x) for x, rol, s, n in todo({R.PUSH_BUTTON}) if n and n not in LADO]
def ventanas(): return corre("gdbus", "call", "--session", "-d", "org.kde.KWin", "-o", "/org/onda/Dedos", "-m", "org.onda.Dedos.Ventanas")
def huella(): return [n for _, _, _, n in todo({R.PUSH_BUTTON, R.CHECK_BOX, R.RADIO_BUTTON, R.LABEL, R.MENU_ITEM, R.ENTRY, R.TEXT, R.LIST_ITEM, R.SLIDER, R.PAGE_TAB})]


def prueba(p):
    r = {"pagina": p, "bien": 0, "mal": [], "raro": []}; dentro(p); ini = huella()
    if len(ini) < 4: r["mal"].append("la pagina sale vacia"); return r
    for n, k, _, antes in interruptores():
        if NO_TOCA.search(n): continue
        def esta():
            return next((c for m, j, _, c in interruptores() if (m, j) == (n, k)), None)
        def toca():
            x = next((x for m, j, x, _ in interruptores() if (m, j) == (n, k)), None); return x is not None and boton(x)
        if not toca(): r["raro"].append(f"interruptor «{n}»: no se dejo tocar"); continue
        time.sleep(2.6); a = esta(); time.sleep(1.6); b = esta()
        if a == antes: r["mal"].append(f"interruptor «{n}»: no cambio")
        elif b == antes: r["mal"].append(f"interruptor «{n}»: cambio y se devolvio solo")
        else:
            dentro(p); c = esta()
            if c == antes: r["mal"].append(f"interruptor «{n}»: al volver a entrar salia como antes")
            else: r["bien"] += 1
        if esta() not in (antes, None): toca(); time.sleep(1.8)
    for n in dict.fromkeys(n for n, _ in filas()):
        clave = n.split(", ")[0]
        if PELIGRO.search(n) or NO_TOCA.search(n): continue
        dentro(p); x = next((x for m, x in filas() if m == n), None)
        if x is None: continue
        h0, v0 = huella(), ventanas(); boton(x); time.sleep(1.5); op = [(y, m) for y, rol, s, m in todo({R.MENU_ITEM, R.RADIO_MENU_ITEM, R.CHECK_MENU_ITEM, R.LIST_ITEM})]; v1 = ventanas()
        if v1 != v0:
            nueva = corre("bash", "-c", "ps -eo comm,args --no-headers | grep -E '^(kcmshell6|systemsettings|kinfocenter|plasma-discover|kwalletmanager)' | head -1")
            if nueva or AJENAS.search(v1.replace(v0, "")): r["mal"].append(f"«{clave}» abre una ventana ajena: {nueva or v1[-200:]}"); corre("pkill", "-f", "kcmshell6|systemsettings|kinfocenter|plasma-discover|kwalletmanager")
            else: r["bien"] += 1
            subprocess.run("for a in $(ps -eo comm,args | grep -oE '^onda-[a-z]+' | sort -u | grep -vE 'onda-(ajustes|isla)'); do pkill -x $a; done", shell=True); time.sleep(.8); continue
        if n.endswith(", Elegir"): r["bien"] += len(op) > 1; continue      # una lista para agregar, no guarda nada
        if ", " in n and len(op) > 1:      # una lista: se elige otra y tiene que quedar
            vale = n.split(", ", 1)[1]; otra = next(((y, m) for y, m in op if m and m != vale and not m.startswith(vale + " ") and not re.search(r"otro|…|\.\.\.|^(5120|4096|3840|2560) ×", m)), None)
            if not otra: continue
            boton(otra[0]); time.sleep(2.4); dentro(p); q = next((m for m, _ in filas() if m.split(", ")[0] == clave), None)
            if q is None: r["raro"].append(f"lista «{clave}»: ya no esta despues de elegir «{otra[1]}»"); continue
            if q == n: r["mal"].append(f"lista «{clave}»: elegi «{otra[1]}» y sigue en «{vale}»"); continue
            r["bien"] += 1; x = next((x for m, x in filas() if m == q), None); x is not None and boton(x); time.sleep(1.2)
            y = next((y for y, rol, s, m in todo({R.MENU_ITEM, R.RADIO_MENU_ITEM, R.CHECK_MENU_ITEM, R.LIST_ITEM}) if m == vale), None); y is not None and boton(y); time.sleep(1.4); continue
        h1 = huella()
        for _ in range(6):      # Chrome y los archivos tardan en abrir
            if h1 != h0 or ventanas() != v0: break
            time.sleep(1.2); h1 = huella()
        if h1 == h0 and ventanas() == v0: r["raro"].append(f"«{clave}»: no se vio que hiciera nada")
        else: r["bien"] += 1
        if ventanas() != v0: subprocess.run("pkill chrome; pkill soffice; pkill -f claude-desktop; for a in $(ps -eo comm | grep -oE '^onda-[a-z]+' | sort -u | grep -vE 'onda-(ajustes|isla)'); do pkill $a; done", shell=True); time.sleep(1.5)
    return r


if __name__ == "__main__":
    subprocess.Popen(["onda-ajustes"], stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=open("/tmp/ajustes.err", "w"), start_new_session=True); time.sleep(6); todos = []
    for p in sys.argv[2].split(","):
        try: r = prueba(p)
        except Exception as e: r = {"pagina": p, "bien": 0, "mal": ["la prueba se cayo: " + repr(e)[:200]], "raro": []}
        todos.append(r); print(json.dumps(r, ensure_ascii=False), flush=True)
        with open(sys.argv[1], "w") as f: json.dump(todos, f, ensure_ascii=False)
