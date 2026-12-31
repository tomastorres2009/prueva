"""Hace de app de Claude: abre la herramienta con el ambiente pelado que da la app, le pide una cosa y dice que contesto. claude_dentro.py HERRAMIENTA '{json}' [foto.jpg]"""
import base64, json, os, subprocess, sys
p = subprocess.Popen(["/usr/bin/python3", "-I", "/usr/lib/onda/claude.py", "mcp"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env={"HOME": os.path.expanduser("~"), "PATH": "/usr/bin:/bin", "USER": os.environ.get("USER", "")})
def pide(i, q, d): p.stdin.write(json.dumps({"jsonrpc": "2.0", "id": i, "method": q, "params": d}) + "\n"); p.stdin.flush(); r = json.loads(p.stdout.readline()); assert r["id"] == i; return r["result"]
pide(1, "initialize", {"protocolVersion": "2025-06-18", "capabilities": {}, "clientInfo": {"name": "prueba", "version": "1"}}); n = [h["name"] for h in pide(2, "tools/list", {})["tools"]]
if sys.argv[1] == "lista": print("LISTA", *n); sys.exit()
r = pide(3, "tools/call", {"name": sys.argv[1], "arguments": json.loads(sys.argv[2])})
for c in r["content"]:
    if c["type"] == "text": print(("NO " if r.get("isError") else "SI ") + c["text"])
    else:
        d = base64.b64decode(c["data"]); print("IMAGEN", len(d), d[:2].hex())
        if len(sys.argv) > 3: open(sys.argv[3], "wb").write(d)
