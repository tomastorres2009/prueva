#!/usr/bin/python3 -I
"""La parte de administrador del control de Claude. La llama pkexec, que pide la clave de la persona (org.onda.claude.policy).

claude_raiz.py permite MINUTOS   deja la marca de que Claude puede manejar esta PC (0: hasta apagarla). Vive en /run: al apagar se borra
claude_raiz.py quita             la borra; quitar un permiso no pide clave
claude_raiz.py hace ORDEN        una sola orden. La pregunta del sistema la muestra completa: por eso va corta y sin nada que engañe a la vista
"""
import os, re, subprocess, sys, time
D = "/run/onda-claude"; AMB = {"PATH": "/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin", "LANG": "es_CO.UTF-8", "HOME": "/root", "DEBIAN_FRONTEND": "noninteractive", "TERM": "dumb"}


def rara(o):
    """Por que no se acepta una orden, o vacio. Lo que la persona lee tiene que ser justo lo que corre."""
    if not o or len(o) > 400: return "La orden de administrador va de 1 a 400 letras. Hazlo por partes"
    if not all(c.isprintable() for c in o): return "La orden va en un solo renglón, sin letras invisibles"     # saltos, y marcas que voltean o esconden el texto
    if "$(" in o and re.search(r"\$\((?:user|program|command_line|message|action)", o) or re.search(r"<\s*[A-Za-z!/]|&#?\w+;", o): return "La orden tiene algo que se vería distinto en la pregunta. Escríbela de otra forma"
    if re.search(r"   ", o): return "Quita los espacios de más: esconden el final de la orden"
    return ""


def main(a):
    u = os.environ.get("PKEXEC_UID", "")
    if os.geteuid() or not u.isdigit() or int(u) < 1000: return 2
    f = f"{D}/{u}"
    if len(a) == 2 and a[0] == "permite" and re.fullmatch(r"\d{1,4}", a[1]) and int(a[1]) <= 1440:
        os.makedirs(D, mode=0o755, exist_ok=True)
        with open(f + ".n", "w", opener=lambda p, b: os.open(p, b, 0o644)) as x: x.write(str(time.time() + int(a[1]) * 60 if int(a[1]) else -1))
        os.chmod(f + ".n", 0o644); os.replace(f + ".n", f); return 0
    if a == ["quita"]:
        if os.path.exists(f): os.unlink(f)
        return 0
    if len(a) == 2 and a[0] == "hace":
        if rara(a[1]): return 2
        try:
            with open(f) as x: t = float(x.read())
        except (OSError, ValueError): return 3
        if 0 <= t < time.time(): return 3       # el control ya se apago
        print("onda-claude-si", flush=True)
        try: return subprocess.run(["/bin/bash", "-c", a[1]], cwd="/", env=AMB, stdin=subprocess.DEVNULL, stderr=subprocess.STDOUT, timeout=1800).returncode
        except subprocess.TimeoutExpired: print("Tardó más de media hora y se cortó"); return 124
    return 2


if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
