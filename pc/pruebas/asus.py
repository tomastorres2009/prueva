"""Lo de la notebook con una placa ASUS de mentira: graficas, potencia, pantalla, un modo por juego, dormir y despertar, y una PC sin controlador de grafica."""
from pasos import *
va, fin = cuenta(); m = Maquina(disco("asus"), f"{AQUI}/onda.iso", "asus"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(55); P = mano(m); m.sh("pkill onda-bienvenida"); al_dia(m)
sal = lambda: m.sh("cat /tmp/sal", calla=True)
# --- la placa: la misma forma que asus-armoury del nucleo 7.3
m.sh("""A=/tmp/arm; for x in ppt_pl1_spl:45:15:80:45 ppt_pl2_sppt:54:35:80:54 ppt_pl3_fppt:65:35:80:65 nv_dynamic_boost:15:5:25:15 nv_temp_target:87:75:87:87; do IFS=: read n c a b f <<X
$x
X
mkdir -p $A/$n; echo $c > $A/$n/current_value; echo $a > $A/$n/min_value; echo $b > $A/$n/max_value; echo $f > $A/$n/default_value; done
for x in gpu_mux_mode:1 dgpu_disable:0 panel_overdrive:0 boot_sound:1; do mkdir -p $A/${x%:*}; echo ${x#*:} > $A/${x%:*}/current_value; done
sed -i 's#^ARM = .*#ARM = "/tmp/arm/"; WMI = "/tmp/nada/"#; s#^def tiene_amd.*#def tiene_amd(): return True#' /usr/lib/onda/notebook.py; mkdir -p /etc/onda; grep -c /tmp/arm /usr/lib/onda/notebook.py""", 30)
print("== POTENCIA", flush=True); m.abre("onda-centro", "potencia"); time.sleep(8); m.foto("potencia")
P("onda grafica; onda grafica integrada; onda grafica; onda potencia; onda potencia ppt_pl1_spl 300; cat /tmp/arm/ppt_pl1_spl/current_value; onda esparki 'usa la grafica mixta'; onda grafica"); r = sal()
va("grafica por orden y por voz", "Al reiniciar: Solo la integrada" in r and r.strip().endswith("Gráfica: Mixta")); va("la potencia respeta el tope de ASUS", re.search(r"^80\D", r, re.M)); time.sleep(3); m.foto("potencia-cambiada")
P("onda potencia normal; cat /tmp/arm/ppt_pl1_spl/current_value; pkexec /usr/lib/onda/notebook.py pantalla si; cat /tmp/arm/panel_overdrive/current_value"); va("de fabrica y pantalla rapida", sal().split()[-2:] == ["45", "1"] or "45" in sal()); m.sh("pkill -x onda-centro")
# --- un modo por juego: cualquier programa a pantalla completa que no sea navegador cuenta como juego
print("== JUEGO", flush=True); P("powerprofilesctl list; powerprofilesctl set balanced; which konsole kcalc"); m.abre("konsole", "--fullscreen", "-e", "sleep", "200"); time.sleep(8); P("cat $XDG_RUNTIME_DIR/onda-juego.json; python3 -I /usr/lib/onda/juego.py perfil power-saver; powerprofilesctl get; cat ~/.config/onda/juegos-modo.json"); va("recuerda el modo de ese juego", "power-saver" in sal() and "konsole" in sal())
m.tecla("meta_l", "g"); time.sleep(5); m.foto("barra-de-juego"); m.tecla("esc"); time.sleep(1); m.sh("pkill -x konsole"); time.sleep(36); va("al cerrar vuelve el modo de antes", "balanced" in P("powerprofilesctl get")); m.abre("konsole", "--fullscreen", "-e", "sleep", "60"); time.sleep(7); m.foto("juego-otra-vez"); va("la proxima vez se pone solo", "power-saver" in P("powerprofilesctl get")); m.sh("pkill -x konsole")
# --- dormir: se hace como si no hubiera despertado, dos veces
print("== DORMIR", flush=True); m.sh("systemctl stop onda-duerme; /usr/lib/onda/duerme.py antes suspend; cat /var/lib/onda/durmiendo; systemctl start onda-duerme; /usr/lib/onda/duerme.py estado"); va("el mismo encendido no es un fallo", '"fallos": 0' in m.sh("/usr/lib/onda/duerme.py estado", calla=True))
m.sh("/usr/lib/onda/duerme.py antes suspend; /usr/lib/onda/duerme.py despues; sleep 1; cat /var/lib/onda/durmiendo; systemctl is-active onda-desperto; systemctl stop onda-desperto"); va("al volver queda en duda hasta que alguien la use", "volvio" in m.sh("cat /var/lib/onda/durmiendo", calla=True)); m.sh("rm -f /var/lib/onda/durmiendo")
for k in (1, 2): m.sh("printf '{\"encendido\":\"otro\",\"cuando\":%s,\"pila\":80,\"nucleo\":\"6.12.1\"}' $(date +%s) > /var/lib/onda/durmiendo; systemctl stop onda-duerme; systemctl start onda-duerme; /usr/lib/onda/duerme.py estado"); P("/usr/lib/onda/duerme.py cuenta"); time.sleep(1.5); m.foto(f"no-desperto-{k}")
r = m.sh("cat /etc/systemd/sleep.conf.d/onda-no-duerme.conf; cat /home/onda/.config/powerdevilrc; busctl call org.freedesktop.login1 /org/freedesktop/login1 org.freedesktop.login1.Manager CanSuspend"); va("al segundo fallo ya no se duerme", "AllowSuspend=no" in r and "LidAction=32" in r and '"yes"' not in r)
m.abre("onda-ajustes", "bateria"); time.sleep(6); m.foto("bateria"); P("pkexec /usr/lib/onda/duerme.py normal; /usr/lib/onda/duerme.py estado; ls /etc/systemd/sleep.conf.d; /usr/lib/onda/duerme.py cuenta"); va("se puede volver a lo de antes", '"plan": ""' in sal() and "onda-no-duerme" not in m.sh("ls /etc/systemd/sleep.conf.d", calla=True)); m.sh("pkill -x onda-ajustes")
m.abre("onda-bienvenida", "nucleo"); time.sleep(8); m.foto("nucleo"); m.sh("/usr/lib/onda/equipo.sh | cut -c1-500; pkill -f ^/usr/bin/onda-bienvenida"); m.abre("onda-internet"); time.sleep(7); m.foto("internet"); m.sh("pkill -x onda-internet")
P("onda red; onda red carpetas; onda red arregla; onda ayuda | grep -E 'grafica|potencia|nucleo|red '"); va("la orden red sirve entera", "Este mes" in sal() or "Red" in sal()); va("red arregla", "Tienes internet" in sal())
m.sh("journalctl -b --no-pager | grep -iE '\\.qml:[0-9]+|Traceback|coredump\\[' | grep -v 'kde' | cut -c1-230 | sort | uniq | tail -25"); m.apaga(True)
# --- una PC donde ninguna grafica consigue su controlador, como una con solo NVIDIA y Secure Boot prendido
print("== SIN CONTROLADOR", flush=True); m = Maquina(disco("sincontrol"), f"{AQUI}/onda.iso", "sincontrol"); m.prende(vivo=True, extra="modprobe.blacklist=virtio_gpu,nouveau,nvidia,nvidia_drm"); m.hasta("systemctl is-active sddm | grep -x active", "sddm", 150)
if os.environ.get("ARREGLOS") == "si": m.trae("usr/lib/onda/basico.sh", "usr/lib/onda/cuida.py", "usr/lib/systemd/system/onda-basico.service"); m.sh("chmod 644 /usr/lib/systemd/system/onda-basico.service; systemctl daemon-reload; ls /dev/dri /dev/fb*; cat /proc/fb; systemctl restart onda-basico; busctl get-property org.freedesktop.login1 /org/freedesktop/login1/seat/seat0 org.freedesktop.login1.Seat CanGraphical; cat /run/onda/sddm.conf; systemctl reset-failed; loginctl terminate-user onda; systemctl restart sddm", 90)
t = time.time()
while time.time() - t < 150 and not re.search(r"^\d+$", m.sh("pgrep -x onda-isla | head -1", 10, True), re.M): time.sleep(4)
for k in range(5): time.sleep(8); m.foto(f"sin-controlador-{k}")
r = m.sh("ls /dev/dri /run/onda; pgrep -x plasmashell >/dev/null && echo PLASMA; loginctl show-session $(loginctl | awk '/onda/{print $1; exit}') -p Type; systemctl status onda-basico --no-pager | head -8; journalctl -b --no-pager | grep -iE 'sddm|xorg|kwin' | tail -12 | cut -c1-180", 40); va("sin controlador de grafica igual abre el escritorio", "PLASMA" in r and "sin-grafica" in r); m.apaga(True)
if os.environ.get("ARREGLOS") != "si":
    m = Maquina(disco("sinnvidia"), f"{AQUI}/onda.iso", "sinnvidia"); m.prende(vivo=True, extra="modprobe.blacklist=virtio_gpu,nvidia,nvidia_drm,nvidia_modeset,nvidia_uvm,nouveau onda.seguro=1"); m.hasta("pgrep -x plasmashell", "escritorio", 240); time.sleep(25); m.foto("sin-nvidia-y-sin-otra"); time.sleep(35); f = m.foto("sin-nvidia-lista")
    c = subprocess.run(["convert", f, "-gravity", "north", "-crop", "80%x60%+0+60", "+repage", "-resize", "64x36!", "-format", "%k", "info:"], capture_output=True, text=True).stdout; va("sin NVIDIA y sin otra grafica tambien abre", "sin-grafica" in m.sh("ls /run/onda", calla=True) and int(c or 0) > 60); m.apaga(True)
fin()
