#!/usr/bin/env python3
"""Los sonidos de Onda, sintetizados aca (campanitas suaves de la misma familia). Uso: sonidos.py RAIZ_INCLUDES"""
import numpy as np, os, subprocess, sys
S = 48000; D = sys.argv[1] + "/usr/share/sounds/Onda"; os.makedirs(D + "/stereo", exist_ok=True)
N = {n: 440 * 2 ** ((i - 9) / 12) for i, n in enumerate("C C# D D# E F F# G G# A A# B".split())}
def f(n): return N[n[:-1]] * 2 ** (int(n[-1]) - 4)
def nota(n, t0, dur, vol=1.0, pan=0.0, suave=.004, total=2.0):
    t = np.arange(int(S * total)) / S; u = t - t0; w = np.zeros_like(t); m = u >= 0; u = u[m]; h = f(n) if isinstance(n, str) else n
    # Marimba de vidrio: fundamental, cuarto armonico corto y un velo una octava arriba
    a = np.minimum(1, u / suave); w[m] = a * (np.exp(-u / (dur * .42)) * np.sin(2 * np.pi * h * u) + .28 * np.exp(-u / (dur * .11)) * np.sin(2 * np.pi * h * 3.98 * u) + .16 * np.exp(-u / (dur * .5)) * np.sin(2 * np.pi * h * 2.003 * u + .4))
    return np.stack([w * (1 - max(0, pan)), w * (1 + min(0, pan))], 1) * vol
def barre(a, b, dur, vol=.5, ruido=0.0):
    t = np.arange(int(S * dur)) / S; h = a * (b / a) ** (t / dur); w = np.sin(2 * np.pi * np.cumsum(h) / S) * np.sin(np.pi * t / dur) ** 1.5
    if ruido: r = np.random.default_rng(3).normal(size=len(t)); r = np.convolve(r, np.ones(24) / 24, "same"); w = w * (1 - ruido) + r * 2.2 * ruido * np.sin(np.pi * t / dur) ** 2
    return np.stack([w, w], 1) * vol
def eco(x, g=.22, d=.071):
    y = x.copy()
    for i, k in enumerate((1, 1.62, 2.51, 3.7)): n = int(S * d * k); y[n:] += x[:-n, ::(-1 if i % 2 else 1)] * g * .62 ** i
    return y
def suma(*l): n = max(map(len, l)); r = np.zeros((n, 2)); [r.__setitem__(slice(0, len(x)), r[:len(x)] + x) for x in l]; return r
X = {
 "message-new-instant": suma(nota("E5", 0, .5, .8, -.15), nota("B5", .085, .7, .75, .15)), "message": suma(nota("G5", 0, .5, .7)), "bell": nota("A5", 0, .35, .6, total=.8),
 "dialog-information": suma(nota("D5", 0, .5, .7), nota("A5", .09, .6, .6)), "dialog-warning": suma(nota("F5", 0, .4, .8), nota("D5", .14, .6, .8)), "dialog-error": suma(nota("D4", 0, .5, 1), nota("G#3", .12, .7, 1)), "dialog-question": suma(nota("C5", 0, .4, .7), nota("F5", .1, .6, .7)),
 "complete": suma(nota("C5", 0, .5, .6, -.2), nota("E5", .09, .5, .6), nota("G5", .18, .5, .6, .2), nota("C6", .27, 1.0, .7)), "completion-success": suma(nota("G4", 0, .5, .6, -.2), nota("D5", .09, .5, .6), nota("G5", .18, .9, .7)), "completion-partial": suma(nota("G4", 0, .5, .6), nota("A4", .1, .8, .6)), "completion-fail": suma(nota("E4", 0, .5, .8), nota("C4", .13, .8, .8)),
 "device-added": suma(nota("C5", 0, .3, .7, -.2), nota("G5", .1, .6, .7, .2)), "device-removed": suma(nota("G5", 0, .3, .7, .2), nota("C5", .1, .6, .7, -.2)), "power-plug": suma(nota("D4", 0, .5, .8), nota("A4", .08, .5, .7), nota("D5", .16, .8, .7)), "power-unplug": suma(nota("D5", 0, .4, .7), nota("D4", .12, .7, .8)),
 "battery-low": suma(nota("A4", 0, .4, .8), nota("A4", .22, .4, .8), nota("E4", .44, .9, .8)), "battery-caution": suma(nota("B4", 0, .4, .8), nota("E4", .2, .8, .8)), "battery-full": suma(nota("E5", 0, .4, .6), nota("G#5", .1, .8, .6)),
 "service-login": suma(nota("E4", 0, 1.4, .5, -.3), nota("B4", .13, 1.4, .5, .1), nota("E5", .26, 1.5, .5, .3), nota("G#5", .39, 1.8, .5, 0), total := np.zeros((int(S * 2.6), 2))), "service-logout": suma(nota("G#5", 0, .9, .5), nota("E5", .13, .9, .5), nota("B4", .26, 1.4, .5), np.zeros((int(S * 2.2), 2))),
 "audio-volume-change": nota("C6", 0, .12, .45, total=.35), "trash-empty": barre(900, 180, .42, .5, .75), "screen-capture": suma(barre(2400, 1500, .06, .4, .8), np.concatenate([np.zeros((int(S * .07), 2)), barre(1700, 900, .09, .5, .8)])), "outcome-success": suma(nota("G5", 0, .4, .6), nota("C6", .1, .7, .6)), "outcome-failure": suma(nota("E4", 0, .5, .8), nota("D#4", .13, .8, .8)),
 "phone-incoming-call": suma(*(nota(n, .19 * i + (.0 if i < 4 else .5), .7, .7, (-.2, .2)[i % 2], total=3.0) for i, n in enumerate("E5 G#5 B5 E6 E5 G#5 B5 E6".split()))), "alarm-clock-elapsed": suma(*(nota(n, .16 * i + (i // 3) * .3, .6, .8, total=2.6) for i, n in enumerate("A5 C#6 E6 A5 C#6 E6".split()))),
}
A = {"window-attention": "bell", "theme-demo": "service-login", "desktop-login": "service-login", "desktop-logout": "service-logout", "message-contact-in": "device-added", "message-contact-out": "device-removed", "camera-shutter": "screen-capture", "message-attention": "message-new-instant", "message-highlight": "message-new-instant"}
for n, x in X.items():
    x = eco(np.concatenate([x, np.zeros((int(S * .25), 2))])); x = x / max(1e-6, np.abs(x).max()) * (.30 if n in ("audio-volume-change", "bell") else .42); k = np.flatnonzero(np.abs(x).max(1) > .0012); x = x[:min(len(x), k[-1] + 200)]; g = min(len(x), 900); x[-g:] *= np.linspace(1, 0, g)[:, None]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "f32le", "-ar", str(S), "-ac", "2", "-i", "-", "-c:a", "libvorbis", "-q:a", "5", f"{D}/stereo/{n}.oga"], input=x.astype("<f4").tobytes(), check=True)
for a, b in A.items():
    if not os.path.lexists(f"{D}/stereo/{a}.oga"): os.symlink(b + ".oga", f"{D}/stereo/{a}.oga")
open(D + "/index.theme", "w").write("[Sound Theme]\nName=Onda\nComment=Campanitas de vidrio\nInherits=ocean,freedesktop\nDirectories=stereo\nExample=theme-demo\n\n[stereo]\nOutputProfile=stereo\n")
