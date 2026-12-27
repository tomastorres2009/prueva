"""Corre DENTRO de la maquina: un panel tactil de mentira en el kernel. panelvirtual.py "3 arriba" "4 junta" "4 quietos" ..."""
import fcntl, os, struct, sys, time
os.system("modprobe uinput"); f = os.open("/dev/uinput", os.O_WRONLY)
def io(n, v): fcntl.ioctl(f, 0x40045500 | n, v)
for t in (0, 1, 3): io(100, t)
for k in (0x110, 0x14a, 0x145, 0x14d, 0x14e, 0x14f, 0x148): io(101, k)     # clic, toque y 1, 2, 3, 4 y 5 dedos
io(110, 0); io(110, 2)                                                       # señala, y es de los que se aprietan enteros
for c, a, r in ((0, 4000, 40), (1, 2400, 40), (0x2f, 4, 0), (0x35, 4000, 40), (0x36, 2400, 40), (0x39, 65535, 0)):
    io(103, c); fcntl.ioctl(f, 0x401c5504, struct.pack("HH6i", c, 0, 0, 0, a, 0, 0, r))
fcntl.ioctl(f, 0x405c5503, struct.pack("HHHH80sI", 3, 0x0b05, 0x1234, 1, b"Panel de prueba Touchpad", 0)); fcntl.ioctl(f, 0x5501); time.sleep(4); n = [1]
def ev(*l):
    for t, c, v in (*l, (0, 0, 0)): os.write(f, struct.pack("llHHi", 0, 0, t, c, v))
def gesto(d, que):
    base = [(1100 + 550 * i, 1200) for i in range(d)] if que not in ("junta", "abre") else [(1000, 500), (3000, 500), (1000, 1900), (3000, 1900)][:d]
    mx, my = {"arriba": (0, -900), "abajo": (0, 900), "derecha": (1100, 0), "izquierda": (-1100, 0)}.get(que, (0, 0))
    def en(i, k):
        x, y = base[i]
        if que in ("junta", "abre"): z = 1 - .75 * k if que == "junta" else .25 + .75 * k; return int(2000 + (x - 2000) * z), int(1200 + (y - 1200) * z)
        return int(x + mx * k), int(y + my * k)
    l = []
    for i in range(d): x, y = en(i, 0); l += [(3, 0x2f, i), (3, 0x39, n[0]), (3, 0x35, x), (3, 0x36, y)]; n[0] += 1
    ev(*l, (1, 0x14a, 1), (1, {1: 0x145, 2: 0x14d, 3: 0x14e, 4: 0x14f}[d], 1), (3, 0, en(0, 0)[0]), (3, 1, en(0, 0)[1])); time.sleep(.06)
    for s in range(1, 31 if que != "quietos" else 1): ev(*[e for i in range(d) for e in ((3, 0x2f, i), (3, 0x35, en(i, s / 30)[0]), (3, 0x36, en(i, s / 30)[1]))]); time.sleep(.012)
    if que == "quietos": time.sleep(1.6)
    time.sleep(.05); ev(*[e for i in range(d) for e in ((3, 0x2f, i), (3, 0x39, -1))], (1, 0x14a, 0), (1, {1: 0x145, 2: 0x14d, 3: 0x14e, 4: 0x14f}[d], 0))
for a in sys.argv[1:]: d, q = a.split(); gesto(int(d), q); print(a, flush=True); time.sleep(3)
