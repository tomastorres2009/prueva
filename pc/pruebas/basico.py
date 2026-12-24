"""Por que no abre el escritorio con graficos basicos."""
from pasos import *
B = "modprobe.blacklist=nvidia,nvidia_drm,nvidia_modeset,nvidia_uvm,nouveau"
d = disco("basico"); m = Maquina(d, f"{AQUI}/onda.iso", "basico"); m.prende(vivo=True, extra=f"nomodeset {B} onda.seguro=2")
m.hasta("systemctl is-active sddm | grep -x active", "sddm", 120); time.sleep(40); m.foto("basico")
m.sh("ls -l /dev/dri /dev/fb*; cat /proc/fb; grep -E 'SIMPLEDRM|FB_EFI|FB_VESA|SYSFB|DRM_BOCHS|DRM_OFDRM' /boot/config-*; dmesg | grep -iE 'fb0|simple|efifb|drm' | head -20")
m.sh("loginctl seat-status seat0 | head -12; loginctl show-seat seat0; ls /usr/share/xsessions /usr/share/wayland-sessions; cat /etc/sddm.conf /etc/sddm.conf.d/*; ps -eo args | grep -iE 'xorg|kwin|sddm|plasma' | grep -v grep | cut -c1-150")
m.sh("journalctl -b --no-pager | grep -iE 'sddm|kwin|xorg|seat' | cut -c1-210 | tail -50"); m.sh("grep -E '\\(EE\\)|\\(II\\) (LoadModule|modeset|FBDEV|VESA)|no screens' /var/log/Xorg.0.log /home/onda/.local/share/xorg/Xorg.0.log 2>/dev/null | tail -30")
m.apaga(True)
