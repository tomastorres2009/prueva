"""Corre un pedazo de codigo dentro de la pagina de Frecuencia (solo en la prueba, con el puerto de depuracion abierto)."""
import base64, json, os, socket, struct, sys, urllib.request
p = next(x for x in json.load(urllib.request.urlopen("http://127.0.0.1:9333/json")) if x["type"] == "page" and "frecuencia.org" in x["url"]); r = "/" + p["webSocketDebuggerUrl"].split("/", 3)[3]
s = socket.create_connection(("127.0.0.1", 9333)); s.sendall(f"GET {r} HTTP/1.1\r\nHost: 127.0.0.1:9333\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: {base64.b64encode(os.urandom(16)).decode()}\r\nSec-WebSocket-Version: 13\r\n\r\n".encode()); s.recv(4096)
b = json.dumps({"id": 1, "method": "Runtime.evaluate", "params": {"expression": base64.b64decode(sys.argv[1]).decode()}}).encode(); k = os.urandom(4)
s.sendall(b"\x81" + (bytes([0x80 | len(b)]) if len(b) < 126 else bytes([0xFE]) + struct.pack(">H", len(b))) + k + bytes(c ^ k[i % 4] for i, c in enumerate(b))); s.settimeout(5); print(s.recv(4096)[2:200])
