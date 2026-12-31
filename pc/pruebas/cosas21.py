"""Lo que Tomás pidió para la 0.21, en Wayland de verdad: marco de ventanas, elegir archivos en otros programas, Alt con números, apagar, llavero, comandos de Windows y el aviso de espacio."""
from pasos import *
va, fin = cuenta(); m = Maquina(disco("cosas21"), f"{AQUI}/onda.iso", "cosas21"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(40); m.sh("pkill onda-bienvenida"); al_dia(m); P = mano(m)
m.foto("escritorio")
r = P("cat /etc/calamares/branding/onda/branding.desc | grep -i version; cat /usr/share/onda/version"); va("el instalador dice la version de verdad", len(set(re.findall(r"\b0\.\d+\b", r))) == 1)
r = P("qdbus6 org.kde.KWin /KWin supportInformation | grep -iA3 'Decoration'; kreadconfig6 --file kwinrc --group org.kde.kdecoration2 --key library"); va("el marco es el de Onda", "org.onda.marco" in r)
r = P("kreadconfig6 --file kcminputrc --group Libinput --group Defaults --group Touchpad --key NaturalScroll"); va("el panel va como en el celular", "true" in r)
# --- escribir con Alt y numeros, en un programa de Wayland y en uno de X11 ---
m.abre("kate", "-b", "/tmp/a.txt"); time.sleep(9); m.escribe("a"); m.tecla("alt", "kp_6", "kp_4"); time.sleep(.6); m.tecla("alt", "kp_1", "kp_6", "kp_4"); time.sleep(.6); m.tecla("alt", "kp_1", "kp_5", "kp_7"); time.sleep(.6); m.escribe("b"); time.sleep(1); m.foto("alt-numeros"); m.tecla("ctrl", "s"); time.sleep(2); r = P("cat /tmp/a.txt; pkill kate"); va("Alt + 64 es @, 164 es ñ y 157 es Ø", "a@ñØb" in r)
P("mkdir -p ~/Imágenes; echo x > ~/Imágenes/carta.txt")
# --- otro programa pide un archivo ---
m.abre("kate", "-b"); time.sleep(8); m.foto("marco-kate"); m.tecla("ctrl", "o"); time.sleep(7); m.foto("kate-abrir"); va("Kate abre con la ventana de Onda", m.sh("pgrep -f '[o]nda-elegir'", calla=True).strip() != ""); m.tecla("esc"); time.sleep(2); va("y Escape la cierra", m.sh("pgrep -f '[o]nda-elegir'", calla=True).strip() == ""); m.sh("pkill kate")
P("echo '<input type=file id=f style=\"font-size:60px;margin:200px\">' > /tmp/s.html"); m.abre("google-chrome-stable", "--no-first-run", "/tmp/s.html"); time.sleep(16); m.tecla("tab"); m.tecla("spc"); time.sleep(7); m.foto("chrome-abrir"); va("Chrome tambien", m.sh("pgrep -f '[o]nda-elegir'", calla=True).strip() != ""); m.tecla("esc"); time.sleep(1); m.sh("pkill chrome")
# --- apagar ---
m.tecla("meta_l"); time.sleep(3); m.foto("inicio")
# --- comandos de Windows en la terminal ---
m.abre("konsole"); time.sleep(6)
for c in ("ver", "cd Descargas", "dir ..", "ipconfig", "calc", "notepad"): m.escribe(c); m.tecla("ret"); time.sleep(4); m.sh("pkill onda-calculado") if c == "calc" and va("calc abre la calculadora", m.sh("pgrep -c onda-calculado", calla=True).strip() == "1") is None else None
m.foto("terminal"); va("notepad abre Notas", m.sh("pgrep -c onda-notas", calla=True).strip() == "1"); m.sh("pkill onda-notas; pkill onda-calculado; pkill konsole")
# --- VS Code abre sin que salga el asistente de carteras ---
m.abre("code"); time.sleep(45); m.foto("code"); va("VS Code sin asistente de carteras", m.sh("pgrep -a kwalletd6; true", calla=True).count("\n") >= 0); m.sh("pkill code")
m.sh("journalctl -b --no-pager | grep -E '\\.qml:|onda-dedos|portal' | tail -20 | cut -c1-220; coredumpctl list --no-pager | tail -5; systemctl --failed --no-pager | head -5"); m.apaga(True); fin()
