"""Los comandos de Windows, escritos en una terminal de verdad (zsh con lo que trae Onda, y bash). dos.py [zsh|bash]"""
import os, pty, re, select, shutil, subprocess, sys, time
A = os.path.abspath(os.path.dirname(__file__) + "/../config/includes.chroot_after_packages"); T = "/tmp/casa-dos"; S = sys.argv[1] if len(sys.argv) > 1 else "zsh"
shutil.rmtree(T, ignore_errors=True); os.makedirs(T + "/.config")
for d in ("Descargas", "Documentos", "Imágenes", "Mis cosas", "lleno/adentro"): os.makedirs(f"{T}/{d}")
open(T + "/.config/user-dirs.dirs", "w").write('XDG_DOWNLOAD_DIR="$HOME/Descargas"\nXDG_DOCUMENTS_DIR="$HOME/Documentos"\nXDG_PICTURES_DIR="$HOME/Imágenes"\n')
for n, t in (("notas.txt", "hola\nadiós\n"), ("viejo.txt", "x"), ("foto uno.jpg", "y"), ("lleno/a.txt", "a"), ("lleno/adentro/b.txt", "Hola b")): open(f"{T}/{n}", "w").write(t)
open(T + "/win.txt", "wb").write("año".encode("cp1252"))
if S == "zsh": open(T + "/.zshrc", "w").write(f"source {A}/usr/share/onda/terminal/dos.sh\n" + open(A + "/etc/skel/.zshrc").read() + "\nPROMPT='LISTO> '\n")
else: open(T + "/.bashrc", "w").write(f"PS1='LISTO> '\n. {A}/usr/share/onda/terminal/dos.sh\n")
p, fd = pty.fork()
if not p: os.chdir(T); os.environ.update(HOME=T, TERM="xterm", COLUMNS="150", LANG="C.UTF-8", NO_COLOR="1"); os.execvp(S, [S, "-i"])
import fcntl, struct, termios
fcntl.ioctl(fd, termios.TIOCSWINSZ, struct.pack("HHHH", 50, 200, 0, 0))
def oye(s=12):
    b = b""; f = time.time() + s
    while time.time() < f:
        if select.select([fd], [], [], .35)[0]:
            try: b += os.read(fd, 65536)
            except OSError: break
        elif re.search(rb"LISTO> (\x1b\[[?\d;]*[a-zA-Z])*\s*$", re.sub(rb"\x1b\[\?\d+[hl]|\x1b\[K|\x1b\[J", b"", b)): break
    return re.sub(r"\x1b\[[?\d;]*[a-zA-Z]|\x1b[=>]|\r", "", b.decode(errors="replace"))
oye(20); mal = 0
def di(c, s=12): os.write(fd, c.encode() + b"\r"); return oye(s)
def va(c, quiere, no=None, mira=None, s=12):
    global mal; r = di(c, s); b = bool(re.search(quiere, r)) and not (no and re.search(no, r)) and (mira is None or mira()); mal += not b
    print("OK " if b else "MAL", c, "" if b else "\n" + r)
E = lambda x: os.path.exists(f"{T}/{x}")
Z = S == "zsh"
va("dir", r"<DIR> +Documentos[\s\S]*notas.txt[\s\S]*bytes libres"); va("dir *.txt", "notas.txt", "foto"); va("dir /b", "Mis cosas", "<DIR>"); va("dir/s /b" if Z else "dir /s /b", "adentro/b.txt"); va("dir nohay.txt", "No se encuentra")
va("dir /tmp", "Directorio de /tmp"); va("dir /?", "Lo que hay")
if Z: va("DIR C:\\Users", "Directorio de /home"); va("NOTEPAD.EXE nada.txt", "¿Lo creo", mira=lambda: True); di("n")
va("copy notas.txt Documentos", "1 archivo", mira=lambda: E("Documentos/notas.txt")); os.write(fd, b"copy notas.txt documents\r"); time.sleep(1.5); va("n", "0 archivo"); va("copy notas.txt Documentos /y", "1 archivo"); va("copy notas.txt notas.txt", "sí mismo"); va("copy *.txt Descargas", "3 archivo", mira=lambda: E("Descargas/win.txt"))
va('copy "foto uno.jpg" Pictures', "1 archivo", mira=lambda: E("Imágenes/foto uno.jpg"))
va("ren viejo.txt nuevo.txt", "", "sintaxis", lambda: E("nuevo.txt") and not E("viejo.txt")); va("ren notas.txt nuevo.txt", "Ya existe", mira=lambda: E("notas.txt")); va("move nuevo.txt lleno", "1 movido", mira=lambda: E("lleno/nuevo.txt"))
va("md Uno", "", "Error", lambda: E("Uno")); va("md Uno", "Ya existe"); va("rd Uno", "", "vac", lambda: not E("Uno")); va("rd lleno", "no está vacío", mira=lambda: E("lleno")); va("tree /f", "adentro\n.*└───b.txt|b.txt")
va("type notas.txt", "adiós"); va("type win.txt", "año"); va("type ls", "ls is|alias|aliased"); va("findstr /i HOLA notas.txt", "\nhola"); Z and va("findstr /s /m Hola *.txt", "b.txt"); va("dir /b | findstr nota", "notas.txt", "Mis")
va("del /q nohay.txt", "No se pudo encontrar"); va("del notas.txt", "1 a la papelera", mira=lambda: not E("notas.txt") and E(".local/share/Trash/files/notas.txt")); va("del *.txt", "1 a la papelera")
os.write(fd, b"rd /s lleno\r"); time.sleep(1); va("s", "papelera", mira=lambda: not E("lleno")); va("rd /s /q " + ("C:\\Users\\Pepe" if Z else "C:/Users/Pepe"), "Ahí está todo", mira=lambda: E("Documentos")); va("rd /s /q ..", "no se borra", mira=lambda: E("Documentos"))
va("cd Mis cosas", ""); va("pwd", "/Mis cosas"); va("cd..", ""); va("pwd", "casa-dos\n"); va("cd downloads", ""); va("pwd", "/Descargas"); va("cd /d " + ("C:\\Users\\Yo\\Documents" if Z else "C:/Users/Yo/Documents"), ""); va("pwd", "casa-dos/Documentos")
if Z: va("cd\\", ""); va("pwd", "\n/\n")
va("cd /noexiste", "no such|No such"); va("cd", ""); va("pwd", "casa-dos\n"); va("cd -", "Doc|/")
di("cd"); va("ipconfig", "Dirección IPv4"); va("ipconfig /all", "Dirección física"); va("netstat -ano", "Conexiones activas"); va("arp -a", "Dirección"); va("getmac", "-"); va("nslookup localhost", "127.0.0.1"); va("tasklist", "python3? .*KB"); va("systeminfo", "Memoria total"); va("ver", "Versión 0"); va("vol", "libres de")
q = subprocess.Popen(["/bin/sleep", "333"]); va("taskkill /pid %d" % q.pid, "CORRECTO"); q.wait(); va("taskkill /im nohay.exe", "no se encontró"); va("start nohay", "onda instala"); va("format c:", "no se borre un disco"); va("shutdown /a", "No había"); va("winget", "winget install"); Z and va("help", "TASKLIST")
va("ls", "Documentos"); va("echo a\\b" if not Z else "echo 'a\\b'", "a"); va("date", "202"); va("find . -name Desc*" if not Z else "find . -name 'Desc*'", "Descargas"); va("cls", "")
print("fallas:", mal); sys.exit(bool(mal))
