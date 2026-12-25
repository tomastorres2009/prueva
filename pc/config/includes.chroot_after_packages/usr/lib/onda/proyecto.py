#!/usr/bin/python3 -I
"""Proyectos listos para programar: crea la carpeta con lo minimo andando y la abre en VS Code. proyecto.py tipos | nuevo TIPO NOMBRE"""
import json, os, re, shutil, subprocess, sys, unicodedata
class Mal(Exception): pass
PAG = '''<!doctype html>
<html lang="es">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{n}</title>
  <link rel="stylesheet" href="estilo.css">
</head>
<body>
  <main>
    <h1>{n}</h1>
    <button id="toca">Tócame</button>
    <p id="cuenta">Aún nada</p>
  </main>
  <script src="app.js"></script>
</body>
</html>
'''
CSS = "body { margin: 0; min-height: 100vh; display: grid; place-items: center; font-family: system-ui, sans-serif; background: #1c1326; color: #fdf0ea; }\nmain { text-align: center; }\nbutton { font: inherit; padding: 12px 22px; border: 0; border-radius: 14px; background: #e2503a; color: white; cursor: pointer; }\n"
JS = "let veces = 0;\ndocument.getElementById('toca').addEventListener('click', () => {\n  veces++;\n  document.getElementById('cuenta').textContent = `Van ${veces}`;\n});\n"
SUPA = "// Pon aquí los datos de tu proyecto: Supabase, Project Settings, API.\n// La clave «anon» se puede publicar; la «service_role» nunca va en una página.\nconst URL_SUPABASE = '';\nconst CLAVE_ANON = '';\n\nconst estado = document.getElementById('cuenta');\ndocument.getElementById('toca').addEventListener('click', async () => {\n  if (!URL_SUPABASE || !CLAVE_ANON) { estado.textContent = 'Falta poner la dirección y la clave en app.js'; return; }\n  const { createClient } = await import('https://esm.sh/@supabase/supabase-js@2');\n  const { data, error } = await createClient(URL_SUPABASE, CLAVE_ANON).auth.getSession();\n  estado.textContent = error ? error.message : data.session ? 'Con sesión' : 'Conectado, sin sesión';\n});\n"
T = {
 "web": ("Página web", "HTML, estilo y JavaScript", "globo", "#2f73c4", {"index.html": PAG, "estilo.css": CSS, "app.js": JS}, []),
 "supabase": ("Web con Supabase", "Página lista para conectar tu base", "chat", "#1f8a66", {"index.html": PAG, "estilo.css": CSS, "app.js": SUPA}, []),
 "python": ("Python", "Con su propio entorno, sin dañar el sistema", "term", "#c98414", {"main.py": 'def main():\n    print("Hola desde {n}")\n\n\nif __name__ == "__main__":\n    main()\n', "requirements.txt": "", ".vscode/settings.json": '{{"python.defaultInterpreterPath": "${{workspaceFolder}}/.venv/bin/python"}}\n'}, [["python3", "-m", "venv", ".venv"]]),
 "node": ("Node", "Un servidor web chiquito", "rayo", "#4b8f2f", {"package.json": '{{\n  "name": "{s}",\n  "version": "0.1.0",\n  "private": true,\n  "type": "module",\n  "scripts": {{ "start": "node servidor.js", "dev": "node --watch servidor.js" }}\n}}\n', "servidor.js": "import {{ createServer }} from 'node:http';\n\nconst puerto = 3000;\ncreateServer((pide, responde) => {{\n  responde.writeHead(200, {{ 'content-type': 'text/plain; charset=utf-8' }});\n  responde.end('Hola desde {n}');\n}}).listen(puerto, '127.0.0.1', () => console.log(`Abre http://localhost:${{puerto}}`));\n"}, []),
 "cpp": ("C++", "Con CMake para compilar", "caja", "#6b45a8", {"CMakeLists.txt": "cmake_minimum_required(VERSION 3.25)\nproject({s} CXX)\nset(CMAKE_CXX_STANDARD 20)\nadd_executable({s} main.cpp)\n", "main.cpp": '#include <iostream>\n\nint main()\n{{\n    std::cout << "Hola desde {n}\\n";\n}}\n'}, []),
 "java": ("Java", "Un programa de consola", "caja", "#b0394f", {"Principal.java": 'public class Principal {{\n    public static void main(String[] args) {{\n        System.out.println("Hola desde {n}");\n    }}\n}}\n'}, []),
}
CORRE = {"web": "Abre index.html en el navegador", "supabase": "Abre index.html en el navegador", "python": ".venv/bin/python main.py", "node": "npm start", "cpp": "cmake -B build && cmake --build build && ./build/{s}", "java": "java Principal.java"}
def nuevo(t, n):
    n = " ".join(n.split())[:60]; s = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", n.lower()).encode("ascii", "ignore").decode()).strip("-")[:40]
    if t not in T: raise Mal("Ese tipo no lo tengo")
    if not s or not s[0].isalpha(): raise Mal("Ponle un nombre que empiece por una letra")
    d = os.path.expanduser(f"~/Proyectos/{s}")
    if os.path.exists(d): raise Mal("Ya tienes un proyecto con ese nombre")
    os.makedirs(d); limpio = re.sub(r"[\"'\\<>&{}`$]", "", n)
    for f, x in T[t][4].items():
        os.makedirs(os.path.dirname(f"{d}/{f}") or d, exist_ok=True)
        with open(f"{d}/{f}", "w", encoding="utf-8") as g: g.write(x.replace("{n}", limpio) if t in ("web", "supabase") else x.format(n=limpio, s=s))
    c = CORRE[t].replace("{s}", s)
    with open(d + "/LEEME.md", "w", encoding="utf-8") as g: g.write(f"# {limpio}\n\nPara probarlo: `{c}`\n")
    with open(d + "/.gitignore", "w") as g: g.write(".venv/\nnode_modules/\nbuild/\n__pycache__/\n*.class\n.env\n")
    for o in T[t][5]:
        if subprocess.run(o, cwd=d, capture_output=True, timeout=120).returncode: raise Mal("La carpeta quedó, pero no pude armar el entorno")
    subprocess.run(["git", "init", "-q", "-b", "main"], cwd=d, capture_output=True)
    e = next((x for x in ("code", "kate") if shutil.which(x)), "")
    if e: subprocess.Popen([e, d], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return {"carpeta": d, "corre": c}
def main(a):
    if a == ["tipos"]:
        p = os.path.expanduser("~/Proyectos"); l = sorted((x for x in os.scandir(p) if x.is_dir() and not x.name.startswith(".")), key=lambda x: -x.stat().st_mtime)[:12] if os.path.isdir(p) else []
        return {"tipos": [{"id": k, "dice": v[0], "sub": v[1], "glifo": v[2], "tono": v[3]} for k, v in T.items()], "mios": [{"nombre": x.name, "ruta": x.path} for x in l]}
    if len(a) == 3 and a[0] == "nuevo": return nuevo(a[1], a[2])
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: print(json.dumps(main(sys.argv[1:]), ensure_ascii=False))
    except (Mal, subprocess.TimeoutExpired) as e: print(json.dumps({"error": str(e) if isinstance(e, Mal) else "Tardó demasiado"}, ensure_ascii=False)); sys.exit(1)
