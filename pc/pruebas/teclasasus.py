"""Corre DENTRO de la maquina: un teclado «Asus WMI hotkeys» de mentira que aprieta las teclas que se le pidan (codigos del nucleo)."""
import fcntl, os, struct, sys, time
os.system("modprobe uinput"); f = os.open("/dev/uinput", os.O_WRONLY)
fcntl.ioctl(f, 0x40045564, 1); [fcntl.ioctl(f, 0x40045565, k) for k in (30, 28, 148, 149, 202, 203)]
os.write(f, struct.pack("80sHHHHI", b"Asus WMI hotkeys", 0x19, 0, 0, 0, 0) + b"\0" * 1024); fcntl.ioctl(f, 0x5501); time.sleep(3)
def ev(t, c, v): n = time.time(); os.write(f, struct.pack("llHHi", int(n), int(n % 1 * 1e6), t, c, v) + struct.pack("llHHi", 0, 0, 0, 0, 0))
for k in map(int, sys.argv[1:]): ev(1, k, 1); time.sleep(.08); ev(1, k, 0); time.sleep(2.5)
time.sleep(1); fcntl.ioctl(f, 0x5502)
