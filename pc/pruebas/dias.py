"""Lo nuevo de la 0.13 en la ISO armada: portapapeles, texto de la pantalla, gestos y las apps de todos los días."""
from pasos import *
import base64
m = Maquina(disco("dias"), f"{AQUI}/onda.iso", "dias"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(60); m.sh("pkill onda-bienvenida")
def V(o): return m.abre("bash", "-c", f"'echo {base64.b64encode(o.encode()).decode()} | base64 -d | bash'")
def P(o, espera=60):
    m.sh("rm -f /tmp/sal /tmp/fin; true"); V(f"export NO_COLOR=1; ( {o} ) >/tmp/sal 2>&1; touch /tmp/fin"); return m.sh(f"for i in $(seq {espera}); do [ -e /tmp/fin ] && break; sleep 1; done; cat /tmp/sal", espera + 15)
mal = []
def pide(dice, r, que):
    if que not in r: mal.append(dice); print("MAL:", dice)
# Portapapeles
P("systemctl --user is-active onda-portapapeles; echo -n 'https://frecuencia.org' | wl-copy; sleep 1; echo -n 'Hola desde la prueba' | wl-copy; sleep 1; echo -n 'clave' | wl-copy -t x-kde-passwordManagerHint; sleep 1"); pide("guarda lo copiado", P("onda portapapeles"), "Hola desde la prueba")
m.tecla("meta_l", "v"); time.sleep(5); m.foto("portapapeles"); m.tecla("esc"); time.sleep(1)
V("kdialog --title Letrero --msgbox 'Factura 4821 de la panaderia'"); time.sleep(4); m.tecla("meta_l", "shift", "t"); time.sleep(8); m.foto("recoge"); m.tecla("esc"); m.sh("pkill spectacle; pkill kdialog; true")
# Alarma: la despierta systemd
pide("alarma", P("onda alarma $(date -d '2 minutes' +%H:%M) Prueba; systemctl --user list-timers --no-pager | grep onda"), "onda-alarma"); time.sleep(125); m.foto("alarma"); m.sh("pgrep -af 'alarmas.py suena'; pactl list short sink-inputs 2>/dev/null; true"); m.tecla("ret"); time.sleep(3)
pide("apaga la alarma", m.sh("pgrep -f 'alarmas.py suena' >/dev/null && echo sigue || echo callada"), "callada"); m.foto("apagada"); m.sh("pkill onda-alarmas")
# Calendario: aviso en un minuto
P("python3 -I /usr/lib/onda/calendario.py pon \"{\\\"que\\\":\\\"Aviso de prueba\\\",\\\"dia\\\":\\\"$(date -d '1 minute' +%F)\\\",\\\"hora\\\":\\\"$(date -d '1 minute' +%H:%M)\\\",\\\"avisa\\\":0}\"; systemctl --user list-timers --no-pager | grep agenda; onda agenda"); time.sleep(68); m.foto("aviso")
for a in ("calculadora", "calendario", "notas nueva", "grabadora"): V("onda-" + a); time.sleep(8); m.foto(a.split()[0]); m.sh("pkill -f onda-" + a.split()[0])
P("onda clima Bogotá; onda cambio 50 usd cop; onda calcula 12*12; onda nota hola; onda nota; onda esparki 'qué tengo hoy'", 90); V("onda-clima"); time.sleep(9); m.foto("clima"); m.sh("pkill onda-clima")
# Grabadora: lo que suena en la PC, hablado por Esparki, y pasado a texto
P("(sleep 2; onda esparki 'cuánto es 25 por 4') & timeout 14 python3 -I /usr/lib/onda/grabadora.py graba pc | tail -1", 40); P("cd ~/Documentos/Grabaciones; for f in *.ogg; do python3 -I /usr/lib/onda/grabadora.py texto \"$f\"; done", 120)
# Traductor, camara (una de mentira que trae el nucleo) y aviso de version nueva
pide("traductor", P("onda traduce 'Buenos días, ¿cómo estás?'"), "Good morning"); V("onda-traductor 'Me gusta mucho esta canción'"); time.sleep(9); m.foto("traductor"); m.sh("pkill onda-traductor")
m.sh("modprobe vivid n_devs=1 node_types=0x1; sleep 2; ls -l /dev/video*; usermod -aG video user 2>/dev/null; chmod a+rw /dev/video* /dev/media* 2>/dev/null; true"); V("onda-camara"); time.sleep(10); m.foto("camara"); m.tecla("spc"); time.sleep(3); m.foto("camara-foto"); m.sh("ls -la /home/*/*/C*mara/ 2>&1 | tail -4; pkill onda-camara")
m.sh("mkdir -p /var/lib/onda; echo '{\"version\":\"9.9\",\"nota\":\"Prueba del aviso\",\"partes\":[],\"bajada\":true,\"vista\":1}' > /var/lib/onda/nueva.json; chmod a+r /var/lib/onda/nueva.json"); time.sleep(5); m.foto("version-nueva"); V("onda-ajustes actualizar"); time.sleep(8); m.foto("actualizar"); m.sh("pkill onda-ajustes")
# Panel de la hora con «Lo que viene»
m.clic(ANCHO - 62, ALTO - 28); time.sleep(3); m.foto("lo-que-viene"); m.tecla("esc")
# Subtitulos: Esparki habla y la isla lo escribe
P("onda subtitulos si; sleep 25; onda esparki 'cuánto es 25 por 4'", 60); time.sleep(5); m.foto("subtitulos"); P("onda subtitulos no"); V("onda-defensa copias"); time.sleep(8); m.foto("copias"); m.sh("pkill onda-defensa")
# Gestos, con un panel tactil de mentira
V("onda-notas"); V("onda-calculadora"); time.sleep(8)
c = base64.b64encode(open(f"{AQUI}/panelvirtual.py" if os.path.exists(f"{AQUI}/panelvirtual.py") else os.path.join(os.path.dirname(os.path.abspath(__file__)), "panelvirtual.py"), "rb").read()).decode()
m.sh("true > /tmp/panel.b64"); [m.sh(f"echo -n {c[i:i + 900]} >> /tmp/panel.b64", calla=True) for i in range(0, len(c), 900)]; m.sh("base64 -d /tmp/panel.b64 > /tmp/panel.py")
for g in ("3 arriba", "3 abajo", "4 junta", "4 abre", "4 abajo"):
    m.sh(f"python3 /tmp/panel.py '{g}'"); m.foto("gesto-" + g.replace(" ", "-")); m.tecla("esc"); time.sleep(1.5)
m.sh("journalctl -b --no-pager | grep -E '\\.qml:|onda-[a-z]+\\[|Traceback|panel' | tail -25 | cut -c1-220; systemctl --failed --no-pager | head -5; coredumpctl list --no-pager | tail -4; free -m | sed -n 2p"); m.apaga()
print("Salió mal:", mal) if mal else print("Todo lo comprobado salió bien")
raise SystemExit(bool(mal))
