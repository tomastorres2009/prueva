"""Por que Android no termina de despertar: mira por dentro."""
from pasos import *
m = Maquina(disco("androidmira"), f"{AQUI}/onda.iso", "androidmira"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(50); m.sh("pkill onda-bienvenida")
m.sh("nproc; grep -m1 'model name' /proc/cpuinfo; grep -o -w -E 'sse4_2|ssse3|avx2|popcnt' /proc/cpuinfo | sort | uniq -c; ls /dev/dri; cat /sys/class/drm/renderD*/device/uevent; cat /var/lib/waydroid/waydroid.cfg /var/lib/waydroid/waydroid_base.prop; cat /var/lib/waydroid/lxc/waydroid/config | head -60; df -h /var/lib/waydroid; zgrep -E 'BINDER|ASHMEM|MEMFD' /boot/config-$(uname -r)", 40)
m.como("systemd-run --user --collect --unit=ses waydroid session start"); time.sleep(100)
for i in range(3):
    m.sh("waydroid status; waydroid shell -- getprop | grep -E 'boot|egl|gralloc|init.svc' | head -90", 60); time.sleep(50)
m.sh("waydroid shell -- ps -A | tail -60", 40); m.sh("timeout 20 waydroid logcat -d 2>/dev/null | grep -E ' [EF] ' | cut -c1-230 | tail -90; echo ===; timeout 20 waydroid shell -- logcat -d -b crash | tail -50 | cut -c1-230; tail -60 /var/lib/waydroid/waydroid.log | cut -c1-230", 60)
m.sh("ls /sys/fs/cgroup | head -40; dmesg | tail -25 | cut -c1-200", 20); m.foto("fin"); m.apaga()
