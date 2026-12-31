"""Lo de la 0.22, en Wayland de verdad: barras de Ajustes que se aplican al momento, transparencia en todo, menu con celular, caja Buscar, el tiempo y documentos en la busqueda."""
from pasos import *
va, fin = cuenta(); m = Maquina(disco("cosas22"), f"{AQUI}/onda.iso", "cosas22"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(40); m.sh("pkill onda-bienvenida"); al_dia(m); P = mano(m); P("systemctl --user restart plasma-plasmashell"); time.sleep(25)
P("mkdir -p ~/Documentos; echo x > ~/Documentos/'redes sociales.txt'")
P("nohup /usr/bin/python3 /usr/lib/onda/barra.py estrena >/tmp/estrena 2>&1 &"); time.sleep(75); m.foto("barra"); va("el tiempo llega solo a la barra", '"clima": true' in P("/usr/bin/python3 /usr/lib/onda/barra.py estado"))
P("nohup /usr/lib/x86_64-linux-gnu/libexec/kf6/baloo_file >/dev/null 2>&1 &"); time.sleep(15)
m.tecla("meta_l"); time.sleep(4); m.foto("inicio"); m.escribe("redes"); time.sleep(6); m.foto("busca"); m.tecla("esc"); m.tecla("esc"); time.sleep(1)
m.tecla("meta_l"); time.sleep(3); m.escribe("calculadora"); time.sleep(5); m.foto("busca-app"); m.tecla("ret"); time.sleep(6); va("Entrar abre lo elegido", m.sh("pgrep -c 'kcalc|onda-calculado'", calla=True).strip() not in ("", "0")); m.sh("pkill kcalc; pkill onda-calculado")
# --- las barras de Ajustes ---
m.abre("dolphin"); time.sleep(7); m.abre("onda-ajustes", "apariencia"); time.sleep(9); m.foto("ajustes")
for n in (0, 100, 50):
    P(f"python3 -I /usr/lib/onda/transparencia.py pon {n}", 60); time.sleep(3); m.foto(f"transparencia-{n}")
r = P("kreadconfig6 --file plasmarc --group Theme --key name; ls ~/.local/share/plasma/desktoptheme; grep opacityactive ~/.config/kwinrulesrc"); va("en 50 queda como de fabrica", "opacityactive=88" in r and "onda-paso" not in r)
for e in ("forceblur", "kwin4_effect_shapecorners"): va(f"KWin conoce {e}", e in P("qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.loadedEffects"))
P("kwriteconfig6 --file kwinrc --group Round-Corners --key Size 2; kwriteconfig6 --file kwinrc --group Round-Corners --key InactiveCornerRadius 2; qdbus6 org.kde.KWin /Effects org.kde.kwin.Effects.reconfigureEffect kwin4_effect_shapecorners"); time.sleep(2); m.foto("esquinas-2")
va("celular.py contesta", '"hay"' in P("python3 -I /usr/lib/onda/celular.py mira"))
va("KWin sigue vivo", m.sh("pgrep -c kwin_wayland", calla=True).strip() not in ("", "0"))
m.sh("journalctl -b --no-pager | grep -aE 'org.onda|onda-ajustes|baloo' | tail -20 | cut -c1-220; coredumpctl list --no-pager | tail -5; free -m"); m.apaga(True); fin()
