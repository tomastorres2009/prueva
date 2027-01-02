"""Entrar a Google desde Chrome y Firefox: poner un correo inventado y ver que la pagina conteste y no vuelva al principio. Nunca se entra con una cuenta."""
from pasos import *
va, fin = cuenta(); m = Maquina(disco("google"), f"{AQUI}/onda.iso", "google"); m.prende(vivo=True); m.hasta("pgrep -x plasmashell", "escritorio", 300); time.sleep(40); m.sh("pkill onda-bienvenida"); al_dia(m); m.sh("sh /usr/lib/onda/asienta.sh 2>&1 | tail -2", 300)
P = mano(m); CO = "nadie.onda.prueba.77421x@gmail.com"
GALLETAS = """python3 -c "import sqlite3,glob,os,shutil; [print('GALLETAS', f.split('/.config/')[-1], sqlite3.connect(shutil.copy(f,'/tmp/g.db')).execute('select count(*), sum(length(encrypted_value)>0) from cookies where host_key like \\'%google%\\'').fetchall()) for f in glob.glob(os.path.expanduser('~/.config/google-chrome/*/Cookies'))]" """
P("timedatectl; google-chrome-stable --version; firefox-esr --version; qdbus6 org.kde.kwalletd6 /modules/kwalletd6 org.kde.KWallet.isOpen kdewallet; ls -la ~/.local/share/kwalletd; curl -sI https://accounts.google.com | grep -iE '^(date|HTTP)'", 60)
def prueba(nombre, *orden):
    m.abre(*orden); time.sleep(22); m.foto(f"{nombre}-abre"); m.escribe(CO); time.sleep(2); m.foto(f"{nombre}-escrito"); m.tecla("ret"); time.sleep(3); m.foto(f"{nombre}-3s"); time.sleep(6); m.foto(f"{nombre}-9s")
U = "'https://accounts.google.com/signin/v2/identifier?hl=es'"
prueba("chrome", "sh", "-c", f"\"google-chrome-stable --no-first-run --no-default-browser-check {U} 2>/tmp/chrome.err\""); time.sleep(35); P(GALLETAS); m.sh("grep -viE 'vaapi|gpu|gcm' /tmp/chrome.err | tail -15"); m.sh("pkill -f /opt/google/chrome"); time.sleep(4)
# el llavero cerrado con una contraseña que nadie sabe: lo que pasa si se cambio la de la PC
P("mv ~/.config/google-chrome /tmp/gc1; pkill kwalletd6; sleep 1; rm -rf ~/.local/share/kwalletd; mkdir -p ~/.local/share/kwalletd; head -c 600 /dev/urandom > ~/.local/share/kwalletd/kdewallet.kwl; printf 'KWALLET\\n\\r\\0\\r\\n\\0\\1\\2\\0' | dd of=$HOME/.local/share/kwalletd/kdewallet.kwl conv=notrunc 2>/dev/null")
prueba("sinllavero", "sh", "-c", f"\"google-chrome-stable --no-first-run --no-default-browser-check {U} 2>/tmp/chrome2.err\""); time.sleep(35); P(GALLETAS); m.sh("grep -viE 'vaapi|gpu|gcm' /tmp/chrome2.err | tail -15"); m.sh("pkill -f /opt/google/chrome"); time.sleep(4)
# como ventana propia, igual que Gmail en Onda
prueba("gmail", "gtk-launch", "onda-gmail"); m.sh("pkill -f /opt/google/chrome"); time.sleep(4)
prueba("firefox", "sh", "-c", f"\"firefox-esr {U}\"")
va("corrio entera", True); m.apaga(); fin()
