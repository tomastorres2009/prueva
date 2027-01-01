#!/usr/bin/python3 -I
"""Entre la pantalla de carga y la de la clave el escritorio tarda unos segundos en nacer, y la pantalla quedaba en negro.
Esto deja pintado el mismo logo, quieto, en la consola vacia, y se aparta apenas el escritorio toma la pantalla. Si algo no sale, no estorba: queda como antes."""
import fcntl, os, struct, subprocess, sys, time
FOTO = "/usr/share/grub/themes/onda/carga.png"; FB = "/dev/fb0"
def medida(f):
    b = fcntl.ioctl(f, 0x4600, bytes(160)); w, h, vw, vh, dx, dy, bits = struct.unpack_from("7I", b); return w, h, dx, dy, bits, struct.unpack_from("I", b, 32)[0]
def prende(f):
    """Con el arranque callado la consola nunca llego a pintar y, al irse la pantalla de carga, no queda nadie mandando imagen: se la pide de nuevo."""
    v = bytearray(fcntl.ioctl(f, 0x4600, bytes(160))); struct.pack_into("I", v, 84, 128)
    for orden, dato in ((0x4601, bytes(v)), (0x4611, 0)):
        try: fcntl.ioctl(f, orden, dato)
        except OSError as e: dice("prende", hex(orden), e)
def paso(f): return struct.unpack_from("I", fcntl.ioctl(f, 0x4602, bytes(80)), 48)[0]      # cuantos bytes ocupa cada renglon de verdad
def prepara(w, h, rojo):
    from PIL import Image
    i = Image.open(FOTO).convert("RGB"); k = max(w / i.width, h / i.height)      # llena la pantalla sin deformar el logo
    i = i.resize((round(i.width * k), round(i.height * k)), Image.LANCZOS) if k != 1 else i; x, y = (i.width - w) // 2, (i.height - h) // 2; i = i.crop((x, y, x + w, y + h)).convert("RGBA")
    return i.tobytes("raw", "BGRA" if rojo == 16 else "RGBA")
def corre(*n):
    for p in os.listdir("/proc"):
        try:
            if p.isdigit() and open(f"/proc/{p}/comm").read().strip() in n: return True
        except OSError: pass
    return False
def dice(*a): print(f"{time.clock_gettime(time.CLOCK_BOOTTIME):.1f}", *a, file=sys.stderr, flush=True)
def main():
    fin = time.monotonic() + 45; hecho = None; visto = None; otra = 0; queja = ""
    while time.monotonic() < fin:
        try:
            with open(FB, "r+b", buffering=0) as f:
                m = medida(f)
                if m[4] != 32 or not m[0]: return
                if hecho is None or hecho[0] != m: hecho = (m, prepara(m[0], m[1], m[5]))
                if visto is None and corre("plymouthd"): time.sleep(.06); continue      # todavia esta la de carga
                if visto is None and subprocess.run(["systemctl", "-q", "is-active", "emergency.target", "rescue.target"]).returncode == 0: return      # hay algo que leer en la consola
                with open("/sys/class/tty/tty0/active") as t: vt = t.read().strip()
                with open("/dev/" + vt, "wb", buffering=0) as t:
                    modo = struct.unpack("i", fcntl.ioctl(t, 0x4B3B, bytes(4)))[0]
                    if modo == 1 and corre("kwin_wayland", "Xorg", "X"): dice("el escritorio tomo", vt); return
                    if vt != visto: dice(vt, "modo", modo, "pantalla", m); t.write(b"\033[?25l\033[2J"); visto = vt; otra = 3
                if otra:
                    if otra > 1: prende(f)
                    l = paso(f); n = m[0] * 4
                    for y in range(m[1]): f.seek((y + m[3]) * l + m[2] * 4); f.write(hecho[1][y * n:(y + 1) * n])
                    otra -= 1
        except OSError as e:
            if str(e) != queja: queja = str(e); dice(e)
        time.sleep(.05)
if __name__ == "__main__":
    try: main()
    except Exception as e: print("quieta:", repr(e), file=sys.stderr)
