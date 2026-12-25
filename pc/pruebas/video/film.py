import os, subprocess as P, sys, time, math, random, threading
K = 0.15; E = dict(os.environ); S = {k: v for k, v in E.items() if k not in ("LD_PRELOAD", "FAKETIME", "FAKETIME_SHARED")}
E["LD_PRELOAD"] = E.pop("RELOJ", ""); X = P.Popen(["xdotool", "-"], stdin=P.PIPE, env=S, text=True); D = [800, 520]; REC = None; os.makedirs("/tmp/v", exist_ok=True)
def x(o): X.stdin.write(o + "\n"); X.stdin.flush()
def espera(s): time.sleep(s / K)
def graba(n):
    global REC
    REC = (n, P.Popen(["ffmpeg", "-v", "error", "-y", "-f", "x11grab", "-framerate", "4.5", "-video_size", "1600x900", "-draw_mouse", "1", "-i", ":7", "-vf", "setpts=N/30/TB", "-r", "30", "-c:v", "libx264", "-preset", "veryfast", "-crf", "15", "-pix_fmt", "yuv420p", f"/tmp/v/{n}.tmp.mp4"], stdin=P.PIPE, env=S)); time.sleep(1.2)
def corta():
    global REC
    n, p = REC; p.stdin.write(b"q"); p.stdin.close(); p.wait(); os.replace(f"/tmp/v/{n}.tmp.mp4", f"/tmp/v/{n}.mp4"); REC = None
def raton(a, b, d=None, jala=False):
    a0, b0 = D; L = math.hypot(a - a0, b - b0); d = d or min(0.95, 0.28 + L / 1500); n = max(3, int(d * 30)); t0 = time.monotonic()
    for i in range(1, n + 1):
        u = i / n; e = u * u * (3 - 2 * u); arco = math.sin(math.pi * u) * L * 0.03 * (0 if jala else 1); x(f"mousemove {round(a0 + (a - a0) * e)} {round(b0 + (b - b0) * e - arco)}")
        q = t0 + i / 30 / K - time.monotonic(); time.sleep(q) if q > 0 else None
    D[:] = [a, b]
def clic(a=None, b=None, boton=1, luego=0.7):
    if a is not None: raton(a, b); espera(.12)
    x(f"mousedown {boton}"); espera(.09); x(f"mouseup {boton}"); espera(luego)
def doble(a, b, luego=0.8): raton(a, b); espera(.12); x("click --repeat 2 --delay 90 1"); espera(luego)
def lleva(a, b, c, d, dur=.9, luego=.8):
    raton(a, b); espera(.15); x("mousedown 1"); espera(.12); raton(a + (c - a) * .06, b + (d - b) * .06, .15, True); raton(c, d, dur, True); espera(.25); x("mouseup 1"); espera(luego)
def tecla(t, luego=.6): x(f"key {t}"); espera(luego)
def escribe(t, luego=.6):
    for c in t: x("type --delay 0 " + repr(c).replace('"', '\\"') if c not in " '" else "key space"); espera(.055)
    espera(luego)
def abre(*a, luego=1.6): P.Popen(a, env=E, stdin=P.DEVNULL, stdout=P.DEVNULL, stderr=P.DEVNULL, start_new_session=True); espera(luego)
def corre(*a): return P.run(a, env=S, capture_output=True, text=True).stdout
def cierra(*n):
    for q in n: P.run(["pkill", "-x", q], env=S)
    time.sleep(2)
