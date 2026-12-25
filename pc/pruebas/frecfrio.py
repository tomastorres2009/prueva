"""Por que tarda la primera apertura: se mira que archivos lee y se repite con y sin la lista de letras, siempre con la memoria vacia para que las dos veces sean en frio."""
from pasos import *
m = Maquina(disco("frecfrio"), f"{AQUI}/onda.iso", "frecfrio"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio"); m.hasta("pgrep -x onda-bienvenida", "bienvenida"); time.sleep(25); m.sh("pkill onda-bienvenida; systemctl stop packagekit")
subprocess.Popen(["python3", "-m", "http.server", "8125", "-d", f"{AQUI}/f"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
m.sh("curl -fsS http://10.0.2.2:8125/frecuencia.deb -o /tmp/frecuencia.deb; dpkg -i /tmp/frecuencia.deb 2>&1 | tail -1", 180)
m.sh("du -sh /usr/share/fonts; ls -d /home/onda/.cache/fontconfig; ls /home/onda/.cache/fontconfig | sed 's/.*le64/le64/' | sort | uniq -c; ls /var/cache/fontconfig | sed 's/.*le64/le64/' | sort | uniq -c")
def vez(como, orden="frecuencia --ozone-platform=x11", quien="frecuencia"):
    m.sh("sync; echo 3 > /proc/sys/vm/drop_caches", calla=True); m.sh("date +%s%N > /tmp/t0", calla=True)
    m.abre("--setenv=XDG_CURRENT_DESKTOP=KDE", "--setenv=DISPLAY=:0", "--setenv=XAUTHORITY=$(ls /run/user/1000/xauth_* | head -1)", orden, "--remote-debugging-port=9333")
    m.sh(f"for i in $(seq 1200); do [ $((i % 30)) = 20 ] && ls -l /proc/$(pgrep -xo {quien})/fd 2>/dev/null | grep -oE '/usr/share.*|/var/cache/font.*' | head -2; curl -fs http://127.0.0.1:9333/json/version >/dev/null 2>&1 && break; sleep .1; done; echo '{como}:' $(( ($(date +%s%N) - $(cat /tmp/t0)) / 1000000 )) ms", 130)
    m.sh(f"pkill -x {quien}; ls /home/onda/.cache/fontconfig | sed 's/.*le64/le64/' | sort | uniq -c"); time.sleep(4)
vez("primera"); vez("con la lista ya hecha"); m.sh("rm -f /home/onda/.cache/fontconfig/*"); vez("otra vez sin la lista")
m.sh("rm -f /home/onda/.cache/fontconfig/*"); vez("Chrome sin la lista", "google-chrome-stable --ozone-platform=x11 --no-first-run --user-data-dir=/tmp/cr", "chrome"); vez("Chrome con la lista", "google-chrome-stable --ozone-platform=x11 --no-first-run --user-data-dir=/tmp/cr", "chrome"); vez("Frecuencia con la lista de Chrome")
m.apaga()
