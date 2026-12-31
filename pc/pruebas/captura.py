"""La captura y la grabacion en Wayland de verdad: cuatro dedos en un panel de mentira, las teclas, marcar, el texto, la pagina larga y el video con sonido.
Y la Biblioteca de IA con el motor y un modelo de verdad, en un disco aparte porque en vivo la carpeta esta en la memoria."""
from pasos import *
import base64
m = Maquina(disco("captura"), f"{AQUI}/onda.iso", "captura"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(35); m.sh("pkill onda-bienvenida"); al_dia(m); malos = []
def V(o): return m.abre("bash", "-c", f"'echo {base64.b64encode(o.encode()).decode()} | base64 -d | bash'")
def P(o, espera=60):
    m.sh("rm -f /tmp/sal /tmp/fin; true", calla=True); V(f"export NO_COLOR=1; ( {o} ) >/tmp/sal 2>&1; touch /tmp/fin"); return m.sh(f"for i in $(seq {espera}); do [ -e /tmp/fin ] && break; sleep 1; done; cat /tmp/sal", espera + 15)
def va(q, si): print("BIEN " if si else "MAL  ", q, flush=True); si or malos.append(q)
C = "ls ~/Imágenes/Capturas 2>/dev/null | wc -l"; ult = "\"$HOME/Imágenes/Capturas/$(ls -t ~/Imágenes/Capturas | head -1)\""
def cuantas(): return int((re.findall(r"\d+", P(C)) or ["-1"])[-1])
subprocess.run(["true"]); m.sh("echo " + base64.b64encode(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "panelvirtual.py"), "rb").read()).decode() + " | base64 -d > /tmp/pv.py")
P("onda ajustes gestos; sleep 6; gdbus call --session -d org.kde.KWin -o /org/onda/Dedos -m org.onda.Dedos.Ventanas; gdbus call --session -d org.kde.kglobalaccel -o /component/kwin -m org.kde.kglobalaccel.Component.shortcutNames | tr ',' '\\n' | grep -i dedos"); m.foto("gestos")
# --- los dedos ---
a = cuantas(); m.sh("python3 /tmp/pv.py '4 abajo'", 40); time.sleep(2); m.foto("cuatro-abajo"); va("cuatro dedos abajo capturan", cuantas() == a + 1)
m.sh("(python3 /tmp/pv.py '4 quietos' >/dev/null 2>&1 &)"); time.sleep(7.5); f = m.foto("cuatro-quietos"); a = cuantas(); m.tecla("ret"); time.sleep(3); m.foto("guardada"); va("cuatro quietos abren el recuadro y Enter guarda", cuantas() == a + 1)
P(f"file {ult}; wl-paste -l | head -3")
m.sh("(python3 /tmp/pv.py '4 arriba' >/dev/null 2>&1 &)"); time.sleep(6.5); m.foto("cuatro-arriba-esparki"); m.tecla("esc"); time.sleep(6)
# --- las teclas ---
a = cuantas(); m.tecla("meta_l", "print"); time.sleep(3); va("Windows + Impr captura todo", cuantas() == a + 1)
m.tecla("print"); time.sleep(3); m.foto("impr"); m.clic(700, 500, .5); m.tecla("ctrl", "a"); time.sleep(1); m.foto("toda"); m.tecla("esc"); time.sleep(1)
m.abre("onda-calculadora"); time.sleep(7); a = cuantas(); m.tecla("alt", "print"); time.sleep(4); va("Alt + Impr captura la ventana", cuantas() == a + 1); P(f"file {ult}"); m.sh("pkill onda-calculado; true")
# --- el texto y quien espera la respuesta ---
V("kdialog --title Letrero --msgbox 'Factura 4821 de la panaderia'"); time.sleep(4); m.tecla("meta_l", "shift", "t"); time.sleep(3); m.foto("texto"); m.tecla("ret"); time.sleep(8); m.foto("texto-leido"); va("copia el texto del recuadro", "4821" in P("wl-paste")); m.sh("pkill kdialog; pkill onda-portapapel; true")
# --- pagina larga ---
P("python3 -c \"open('/tmp/p.html','w').write('<meta charset=utf-8><body style=font:22px\\ sans-serif>'+''.join(f'<p>Renglon {i}, con palabras distintas {i*7919%9973}</p>' for i in range(160)))\"; (setsid firefox-esr --new-window /tmp/p.html >/dev/null 2>&1 &); sleep 14")
m.tecla("print"); time.sleep(3); m.foto("larga-antes"); P("gdbus introspect --session -d org.onda.Isla -o /org/onda/Captura | grep -c Toma")
# --- grabar, con pausa ---
m.tecla("esc"); time.sleep(1); P("python3 -c \"import wave,math,array; w=wave.open('/tmp/la.wav','wb'); w.setparams((1,2,48000,0,'NONE','')); w.writeframes(array.array('h',(int(12000*math.sin(i*.0576)) for i in range(48000*60))).tobytes())\"; pactl set-sink-mute @DEFAULT_SINK@ 0; pactl set-sink-volume @DEFAULT_SINK@ 80%"); V("paplay /tmp/la.wav >/dev/null 2>&1"); m.tecla("meta_l", "alt", "r"); time.sleep(3); m.foto("graba-elige"); m.tecla("ret"); time.sleep(6); m.foto("grabando"); P("gdbus call --session -d org.onda.Graba -o /org/onda/Graba -m org.onda.Graba.Estado; onda captura pausa; sleep 2; gdbus call --session -d org.onda.Graba -o /org/onda/Graba -m org.onda.Graba.Estado"); m.foto("pausa"); P("onda captura pausa; sleep 5"); m.clic(960, 30, 2); m.foto("isla-abierta"); m.tecla("meta_l", "alt", "r"); time.sleep(6); m.foto("video-listo"); m.sh("pkill speaker-test; true")
r = P("f=\"$HOME/Vídeos/Capturas/$(ls -t ~/Vídeos/Capturas ~/Videos/Capturas 2>/dev/null | grep mp4 | head -1)\"; ls -la \"$f\"; ffprobe -v error -show_entries stream=codec_name,width,height,duration -of compact \"$f\"; ffmpeg -v info -i \"$f\" -af volumedetect -vn -f null - 2>&1 | grep mean_vol; ffmpeg -y -v error -i \"$f\" -frames:v 1 /tmp/cuadro.png && python3 -c \"from PIL import Image, ImageStat; print('claro', ImageStat.Stat(Image.open('/tmp/cuadro.png').convert('L')).mean)\"")
d = [float(x) for x in re.findall(r"codec_name=(?:h264|vp9|vp8).*?duration=([\d.]+)", r)]; va("graba en H.264, con la pausa afuera", "h264" in r and bool(d) and 7 < d[0] < 16); va("el video tiene sonido", "aac" in r and "mean_volume" in r and "-91" not in r); va("y no sale negro", (float((re.findall(r"claro \[([\d.]+)", r) or [0])[0]) > 8))
m.sh("pkill firefox-esr; journalctl -b --no-pager | grep -iE 'onda-isla|onda-graba|onda-dedos|ScreenShot|screencast' | tail -25 | cut -c1-240")
# --- la biblioteca con el motor de verdad ---
m.sh("mkfs.ext4 -qF /dev/nvme0n1 && mkdir -p /home/onda/.local/share/onda/ia && mount /dev/nvme0n1 /home/onda/.local/share/onda/ia && chown -R onda: /home/onda/.local/share/onda && df -h /home/onda/.local/share/onda/ia | tail -1", 60)
P("onda ia; systemctl --user is-enabled onda-ia.socket; systemctl --user is-active onda-ia.socket onda-ia.service"); V("onda-ia"); time.sleep(9); m.foto("biblioteca")
r = P("onda ia baja lfm3 2>&1 | tail -5; onda ia | head -12; systemctl --user is-active onda-ia.service; ls ~/.local/share/onda/ia/motor/lib/ollama | head", 900); va("baja el motor y un modelo de verdad", "●" in r)
r = P("echo '{\"modelo\": \"lfm3\", \"mensajes\": [{\"quien\": \"tu\", \"texto\": \"¿Cuál es la capital de Colombia? Una palabra.\"}]}' | python3 -I /usr/lib/onda/ia.py charla", 200); va("y conversa", "Bogot" in "".join(re.findall(r'"t": "([^"]*)"', r)))
P("onda esparki 'baja un poco el brillo y ábreme los documentos'; sleep 2; cat ~/.config/esparki.json", 240); time.sleep(3); m.foto("biblioteca-con-modelo")
m.sh("free -m | sed -n 2p; systemctl --failed --no-pager | head -5; coredumpctl list --no-pager | tail -6; journalctl -b --no-pager | grep -E '\\.qml:' | tail -12 | cut -c1-220"); print("MALOS:", malos, flush=True); m.apaga()
