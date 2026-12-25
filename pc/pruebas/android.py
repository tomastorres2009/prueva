"""Android de fabrica: que este preparado sin descargar nada, que despierte, abra una app, instale un APK y se apague."""
from pasos import *
import base64
m = Maquina(disco("android"), f"{AQUI}/onda.iso", "android"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(70); m.sh("pkill onda-bienvenida")
def P(o, espera=60):
    b = base64.b64encode(f"export NO_COLOR=1 QT_FORCE_STDERR_LOGGING=1; ( {o} ) >/tmp/sal 2>&1; touch /tmp/fin".encode()).decode()
    m.sh("rm -f /tmp/sal /tmp/fin; true"); m.abre("bash", "-c", f"'echo {b} | base64 -d | bash'"); return m.sh(f"for i in $(seq {espera}); do [ -e /tmp/fin ] && break; sleep 1; done; cat /tmp/sal", espera + 15)
m.sh("systemctl status onda-android --no-pager | tail -12; free -m; ls -la /usr/share/waydroid-extra/images /dev/binder* /dev/*binder; grep -v '^ro' /var/lib/waydroid/waydroid.cfg; ufw status | head -30", 40)
r = P("onda android; onda android abre; sleep 25; onda android", 400); m.foto("completo"); time.sleep(40); m.foto("completo-2")
m.sh("cat /run/user/1000/onda-android.txt; waydroid status; waydroid shell -- getprop sys.boot_completed; ip a show waydroid0; waydroid shell -- ping -c1 -W3 8.8.8.8 | tail -2; free -m; journalctl -b --no-pager | grep -iE 'waydroid|lxc|DENIED' | tail -40 | cut -c1-220", 60)
m.abre("onda-android"); time.sleep(8); m.foto("app")
m.sh("curl -fsSL -m 90 -o /tmp/f.apk https://f-droid.org/F-Droid.apk; ls -l /tmp/f.apk; chmod 644 /tmp/f.apk", 100)
i = P("onda android instala /tmp/f.apk; onda android F-Droid; sleep 15", 500); m.foto("instalada")
P("onda android apaga; sleep 3; onda android; onda subtitulos estado", 90); m.sh("free -m; waydroid status"); m.foto("apagado"); m.apaga()
if "Android abierto" not in r or "Instalada" not in i: raise SystemExit("Android no paso la prueba")
print("Todo lo comprobado salió bien")
