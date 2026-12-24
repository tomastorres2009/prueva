"""Corre DENTRO de la maquina: crea un control de Xbox de mentira en el kernel y aprieta lo que diga /tmp/aprieta."""
import fcntl, os, struct, time
os.system("modprobe uinput joydev"); f = os.open("/dev/uinput", os.O_WRONLY)
def io(n, v): fcntl.ioctl(f, 0x40045500 | n, v)
io(100, 1); io(100, 3); K = {"a": 0x130, "b": 0x131, "x": 0x133, "y": 0x134, "lb": 0x136, "rb": 0x137, "menu": 0x13b, "casa": 0x13c}
[io(101, k) for k in (*K.values(), 0x13a)]; [io(103, e) for e in (0, 1, 16, 17)]
r = [[0] * 64 for _ in range(4)]
for e, m in ((0, 32767), (1, 32767), (16, 1), (17, 1)): r[0][e] = m; r[1][e] = -m
os.write(f, struct.pack("80sHHHHI", b"Control Xbox de prueba", 3, 0x045e, 0x02ea, 1, 0) + b"".join(struct.pack("64i", *x) for x in r)); fcntl.ioctl(f, 0x5501); time.sleep(1); print("listo", flush=True)
def ev(t, c, v): n = time.time(); os.write(f, struct.pack("llHHi", int(n), int(n % 1 * 1e6), t, c, v) + struct.pack("llHHi", 0, 0, 0, 0, 0))
E = {"derecha": (16, 1), "izquierda": (16, -1), "abajo": (17, 1), "arriba": (17, -1), "palanca": (0, 32000)}; n = 0
while True:
    l = open("/tmp/aprieta").read().split() if os.path.exists("/tmp/aprieta") else []
    if l[n:] == ["fuera"]: fcntl.ioctl(f, 0x5502); os.close(f); break
    for o in l[n:]:
        c = (3, *E[o]) if o in E else (1, K[o], 1); ev(*c); time.sleep(1.1 if o == "palanca" else .09); ev(c[0], c[1], 0); time.sleep(.2)
    n = len(l); time.sleep(.1)
