"""La pantalla de entrada con graficos basicos, como en una PC ya instalada (sin entrada automatica)."""
from pasos import *
B = "modprobe.blacklist=nvidia,nvidia_drm,nvidia_modeset,nvidia_uvm,nouveau"
m = Maquina(disco("entrada"), f"{AQUI}/onda.iso", "entrada"); m.prende(vivo=True, extra=f"nomodeset {B} onda.seguro=2"); m.hasta("systemctl is-active sddm | grep -x active", "sddm", 120)
m.sh("mkdir -p /usr/lib/systemd/system/sddm.service.d", 20); m.trae("usr/lib/onda/basico.sh", "usr/lib/systemd/system/onda-basico.service", "usr/lib/systemd/system/sddm.service.d/onda-basico.conf", "etc/xdg/plasma-workspace/env/onda-basico.sh")
m.sh("ln -sfn /run/onda/sddm.conf /etc/sddm.conf.d/zzz-onda-basico.conf; mv /etc/sddm.conf /root/; echo onda:mareazul72 | chpasswd; systemctl daemon-reload; systemctl start onda-basico; systemctl stop sddm; sleep 3; date +%T > /tmp/t; systemctl reset-failed; systemctl start sddm", 60)
time.sleep(25); m.foto("entrada"); m.sh("journalctl -b --no-pager --since $(cat /tmp/t) | grep -v audit | cut -c1-220 | tail -70; coredumpctl list --no-pager | tail; grep -E '\\(EE\\)|FBDEV|VESA|modeset' /var/log/Xorg.0.log | tail -20; tr '\\0' '\\n' < /proc/$(pgrep -x Xorg | head -1)/environ | grep -E 'GL|SOFT'; ps -eo args | grep greeter | head -3", 60)
m.escribe("mareazul72"); m.tecla("ret"); time.sleep(45); m.foto("adentro"); m.sh("pgrep -x plasmashell; loginctl; journalctl -b --no-pager | grep -iE 'coredump|sddm' | tail -20 | cut -c1-200"); m.apaga(True)
