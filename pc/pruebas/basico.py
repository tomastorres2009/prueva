"""Graficos basicos y sin NVIDIA: que la entrada y el escritorio abran en los dos rescates."""
from pasos import *
B = "modprobe.blacklist=nvidia,nvidia_drm,nvidia_modeset,nvidia_uvm,nouveau"; d = disco("basico"); mal = []
for n, x in ((2, f"nomodeset {B} onda.seguro=2"), (1, f"{B} onda.seguro=1")):
    m = Maquina(d, f"{AQUI}/onda.iso", f"rescate{n}"); m.prende(vivo=True, extra=x); m.hasta("systemctl is-active sddm | grep -x active", "sddm", 120)
    if os.environ.get("ARREGLOS") == "si":
        m.trae("usr/lib/onda/basico.sh", "usr/lib/systemd/system/onda-basico.service", "usr/lib/systemd/system/sddm.service.d/onda-basico.conf", "etc/xdg/plasma-workspace/env/onda-basico.sh") if m.sh("mkdir -p /usr/lib/systemd/system/sddm.service.d; echo ya", 20) else None
        m.sh("ln -sfn /run/onda/sddm.conf /etc/sddm.conf.d/zzz-onda-basico.conf; chmod 644 /usr/lib/systemd/system/*/onda-basico.conf; systemctl daemon-reload; systemctl start onda-basico; systemctl reset-failed; loginctl terminate-user onda; systemctl restart sddm", 60)
    t = time.time()
    while time.time() - t < 150 and not re.search(r"^\d+$", m.sh("pgrep -x onda-isla | head -1", 10, True), re.M): time.sleep(4)
    time.sleep(35); m.foto("escritorio"); r = m.sh("pgrep -x plasmashell >/dev/null && echo PLASMA; pgrep -x onda-isla >/dev/null && echo ISLA; loginctl show-session $(loginctl | awk '/onda/{print $1; exit}') -p Type; cat /run/onda/basico.env; tail -3 /var/log/Xorg.0.log | cut -c1-150; journalctl -b --no-pager | grep -iE 'kwin|sddm' | tail -8 | cut -c1-180", 30)
    m.como("onda-ajustes --version >/dev/null 2>&1; true"); m.abre("onda-ajustes"); time.sleep(15); m.foto("ajustes")
    if "PLASMA" not in r: mal.append(n)
    m.apaga(True)
if mal: raise SystemExit(f"no abren: {mal}")
