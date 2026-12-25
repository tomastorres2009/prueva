"""Quien prendio el avisador de la Tienda y el motor del antivirus."""
from pasos import *
m = Maquina(disco("quien"), f"{AQUI}/onda.iso", "quien"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(60)
m.sh("p=$(pgrep -f DiscoverNotifier); cat /proc/$p/cgroup; ps -o pid,ppid,lstart,args -p $p,$(ps -o ppid= -p $p); ls -la /etc/xdg/autostart/ | grep -i disc; cat /etc/xdg/autostart/org.kde.discover.notifier.desktop; ls -la /etc/systemd/user/ | head -40; grep -rl DiscoverNotifier /etc /usr/share /usr/lib/systemd /home 2>/dev/null; tr '\\0' '\\n' < /proc/$p/environ | grep -E 'XDG_CONF|DESKTOP|ACTIV'", 60)
m.sh("systemctl is-enabled clamav-daemon.service clamav-daemon.socket; systemctl status clamav-daemon.service clamav-daemon.socket onda-guardia clamav-freshclam --no-pager -l | cut -c1-200; journalctl -b --no-pager | grep -iE 'clam|onda-guardia' | cut -c1-200 | head -50; cat /etc/onda/defensa.json; pgrep -af clam; ss -xp | grep -i clam", 60)
time.sleep(420); m.sh("systemctl is-active clamav-daemon.service; journalctl -b --no-pager | grep -iE 'clam|onda-guardia' | cut -c1-200 | tail -20; free -m"); m.apaga()
