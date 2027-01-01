"""Que Claude vea y maneje la PC: apagado no puede nada, prenderlo pide la clave, ve, toca, escribe y ordena; lo de administrador lo acepta la persona, y pararlo corta todo."""
from pasos import *
import base64, json, re, shlex
CLAVE = "mareazul72"; va, fin = cuenta(); m = Maquina(disco("claude"), f"{AQUI}/onda.iso", "claude"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(50); m.sh("pkill onda-bienvenida"); al_dia(m)
if os.environ.get("ARREGLOS") == "si":      # el atajo nuevo se anota al entrar, como despues de actualizar y reiniciar
    m.sh("loginctl terminate-user onda; sleep 4; systemctl restart sddm", 60)
    for _ in range(3):
        time.sleep(40)
        if m.sh("pgrep -x plasmashell", 15, True): break
        m.sh("systemctl restart sddm", 40)
    time.sleep(45); m.sh("pkill onda-bienvenida")
# la sesion de prueba deja hacer todo sin clave: aca se pone como en una PC instalada
m.sh(f"echo onda:{CLAVE} | chpasswd; ls /etc/polkit-1/rules.d /usr/share/polkit-1/rules.d /var/lib/polkit-1 2>/dev/null; grep -lis live /etc/polkit-1/rules.d/* /usr/share/polkit-1/rules.d/*; rm -f /etc/polkit-1/rules.d/*live* /usr/share/polkit-1/rules.d/*live*; id onda; systemctl restart polkit; ls -l /usr/lib/onda/claude*.py")
m.trae_a("pruebas/claude_dentro.py", "/tmp/dentro.py"); P = mano(m)
def C(n, d=None, foto="", espera=60): return P(f"python3 /tmp/dentro.py {n} {shlex.quote(json.dumps(d or {}))} {foto}", espera)
def suelto(o): b = base64.b64encode(f"export LANG=es_CO.UTF-8 NO_COLOR=1; ( {o} ) >/tmp/suelto 2>&1; echo FIN >>/tmp/suelto".encode()).decode(); m.sh("rm -f /tmp/suelto", calla=True); m.abre("bash", "-c", f"'echo {b} | base64 -d | bash'")
def llega(t, s=40): return "si" in m.sh(f"for i in $(seq {s}); do grep -q FIN /tmp/suelto 2>/dev/null && break; sleep 1; done; cat /tmp/suelto | cut -c1-300; grep -qF {shlex.quote(t)} /tmp/suelto && echo si", s + 15).splitlines()[-1:]
def dentro(n, d): return f"python3 /tmp/dentro.py {n} {shlex.quote(json.dumps(d))}"

va("la app ve las siete herramientas", "pantalla raton teclado ventanas abre orden administrador" in C("lista")); va("apagado no ve nada", "NO El control" in C("pantalla")); va("apagado no corre nada", "NO El control" in C("orden", {"orden": "id"}))
P("mkdir -p ~/.config/Claude; echo '{\"tema\": 7, \"mcpServers\": {\"otro\": {\"command\": \"x\"}}}' > ~/.config/Claude/claude_desktop_config.json; mkdir -p /run/onda-claude 2>&1; echo -1 > /run/onda-claude/1000"); va("nadie se da el permiso solo", "NO El control" in C("pantalla"))
suelto("onda claude si 60"); time.sleep(8); m.foto("pide-la-clave"); m.escribe(CLAVE); m.tecla("ret"); va("con la clave se prende", llega("Claude puede manejar")); m.sh("ls -l /run/onda-claude; cat /home/onda/.config/Claude/claude_desktop_config.json; journalctl _SYSTEMD_USER_UNIT=app-org.onda.Claude@onda.service --no-pager -o cat | tail")
c = P("cat ~/.config/Claude/claude_desktop_config.json", calla=True); va("se conecta sin borrar lo que habia", all(x in c for x in ('"tema": 7', '"otro"', '"onda"', "claude.py")))
r = C("pantalla", {}, "/tmp/ve.jpg"); m.foto("isla-usando"); va("ve la pantalla", "IMAGEN" in r and "ffd8" in r); w, h = map(int, (re.search(r"mide (\d+) × (\d+)", r) or re.search(r"()()", "")).groups()) if "mide" in r else (1600, 900)
m.sh("identify /tmp/ve.jpg; ffmpeg -v error -i /tmp/ve.jpg -vf scale=8:8,format=gray -f rawvideo - | od -An -tu1 | head -3"); m.abre("onda-galeria", "/tmp/ve.jpg"); time.sleep(7); m.foto("lo-que-ve-claude"); m.sh("pkill -f ^onda-galeria")
C("raton", {"accion": "mover", "x": w * .25, "y": h * .75, "mira": False}); r = P("""python3 -I -c "import sys; sys.path[:0]=['/usr/lib/onda','/usr/lib/onda/esparki']; import ventanas as v; print(v.kwin('VUELVE(JSON.stringify([workspace.cursorPos.x/workspace.workspaceWidth, workspace.cursorPos.y/workspace.workspaceHeight]));', True))" """); n = re.search(r"\[([\d.]+),([\d.]+)\]", r); va("el puntero va donde dice", bool(n) and abs(float(n[1]) - .25) < .01 and abs(float(n[2]) - .75) < .01)
va("abre una app", "SI Abriendo" in C("abre", {"que": "terminal"})); time.sleep(8); C("teclado", {"texto": "echo mañana será ñandú > /tmp/hecho\n"}); time.sleep(2); m.foto("escribe"); va("escribe con tildes", "mañana será ñandú" in P("cat /tmp/hecho"))
r = C("ventanas", {}); i = re.search(r'"id": "([^"]+)", "app": "org.kde.konsole"', r); va("dice que ventanas hay", bool(i))
if i: C("ventanas", {"accion": "cierra", "ventana": i[1]}); time.sleep(2); va("cierra una ventana", "org.kde.konsole" not in C("ventanas"))
r = C("orden", {"orden": "id -u; pwd; exit 3"}); va("corre una orden como la persona", "1000" in r and "/home/onda" in r and "código 3" in r); va("corta lo que se demora", "cortó por tiempo" in C("orden", {"orden": "sleep 60", "tope": 2})); va("de lo largo guarda las dos puntas", "faltan" in P(dentro("orden", {"orden": "seq 1 60000"}) + " | grep -a faltan"))
va("una orden que engaña a la vista no pasa", "NO La orden tiene" in C("administrador", {"orden": "echo <!-- a -->", "motivo": "x"}) and "NO La orden va en un solo" in C("administrador", {"orden": "echo a\nrm b", "motivo": "x"}))
suelto(dentro("administrador", {"orden": "id -u > /root/hecho; echo listo-raiz", "motivo": "probar"})); time.sleep(6); m.foto("pide-administrador"); r = C("pantalla"); va("mientras se escribe la clave no mira", "NO La persona está escribiendo su clave" in r); va("ni toca", "NO La persona está" in C("teclado", {"texto": "a"})); m.sh("ls /root/hecho 2>&1"); m.escribe(CLAVE); m.tecla("ret"); va("con la clave lo hace", llega("listo-raiz") and m.sh("cat /root/hecho", calla=True).strip().endswith("0"))
suelto(dentro("administrador", {"orden": "touch /root/no", "motivo": "probar"})); time.sleep(6); m.foto("pregunta-otra-vez"); m.tecla("esc"); va("si dice que no, no se hace", llega("NO La persona no dio el permiso") and "si" not in m.sh("[ -e /root/no ] && echo si", calla=True).split())
m.sh("loginctl lock-sessions"); time.sleep(5); va("bloqueada no mira", "NO La pantalla está bloqueada" in C("pantalla")); m.sh("loginctl unlock-sessions"); time.sleep(4)
d = P("onda claude", calla=True); va("el diario dice lo que paso", "Aceptaste y se hizo como administrador: id -u" in d or "No se hizo" in d); P("cat ~/.local/state/onda/claude.jsonl"); m.abre("onda-ajustes", "claude"); time.sleep(8); m.foto("ajustes"); m.sh("pkill -x onda-ajustes")
suelto(dentro("orden", {"orden": "sleep 987", "tope": 1000})); time.sleep(4); va("la orden larga anda", "si" in m.sh("pgrep -f '^sleep 987' && echo si", calla=True)); m.tecla("ctrl", "alt", "esc"); time.sleep(6); m.foto("parado")
va("Ctrl + Alt + Esc lo para y corta la orden", "nada" in m.sh("pgrep -f '^sleep 987' || [ -e /run/onda-claude/1000 ] || [ -e /run/user/1000/onda-claude.sock ] || echo nada", calla=True)); va("y ya no puede", "NO El control" in C("pantalla"))
P("onda claude; onda claude olvida; cat ~/.config/Claude/claude_desktop_config.json"); c = P("cat ~/.config/Claude/claude_desktop_config.json", calla=True); va("al desconectar queda lo de antes", '"otro"' in c and "claude.py" not in c)
m.sh("journalctl -b --no-pager | grep -iE '\\.qml:[0-9]+|Traceback|onda.Claude' | grep -v kde | cut -c1-230 | sort | uniq -c | tail -14", 30); m.apaga(True); fin()
