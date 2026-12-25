#!/usr/bin/python3 -I
"""Editor de video sencillo: recorta, junta, pone titulo y musica. Los originales no se tocan.

video.py mira RUTA...       JSON con lo que dura cada uno y una tira de cuadritos
video.py arma               por la entrada, JSON {partes: [{ruta, de, a, volumen, texto, donde}], musica: {ruta, volumen}, forma: ancho|alto|cuadro, calidad: 720|1080, paso: 0|1}
                            va diciendo {"va": 0..1} y termina con {"listo": RUTA}
"""
import hashlib, json, os, re, signal, subprocess, sys, tempfile, time
class Mal(Exception): pass
C = os.path.expanduser("~/.cache/onda/video"); FOTO = (".jpg", ".jpeg", ".png", ".webp")
def dice(**d): print(json.dumps(d, ensure_ascii=False), flush=True)
def ficha(r):
    if not os.path.isfile(r): raise Mal("Ese video ya no está")
    p = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height,duration:stream_side_data=rotation", "-of", "json", r], capture_output=True, text=True, timeout=30)
    try: d = json.loads(p.stdout)
    except ValueError: raise Mal("No pude abrir ese video") from None
    v = next((s for s in d.get("streams", []) if s["codec_type"] == "video"), None)
    if not v: raise Mal("Ese archivo no es un video")
    g = next((abs(int(x["rotation"])) for x in v.get("side_data_list", []) if "rotation" in x), 0); foto = r.lower().endswith(FOTO)
    return {"ruta": r, "nombre": os.path.basename(r), "dura": 4 if foto else float(d.get("format", {}).get("duration") or 0), "foto": foto, "suena": any(s["codec_type"] == "audio" for s in d["streams"]), "an": v["height"] if g in (90, 270) else v["width"], "al": v["width"] if g in (90, 270) else v["height"]}
def mira(l):
    r = []
    for x in l:
        f = ficha(x); os.makedirs(C, exist_ok=True); s = f"{C}/{hashlib.sha256(f'{x}{os.path.getmtime(x)}'.encode()).hexdigest()[:20]}.jpg"
        if not os.path.exists(s): subprocess.run(["ffmpeg", "-v", "error", "-y", *(["-loop", "1", "-t", "1"] if f["foto"] else []), "-i", x, "-vf", f"fps={8 / max(.5, f['dura']) if not f['foto'] else 8},scale=160:90:force_original_aspect_ratio=increase,crop=160:90,tile=8x1", "-frames:v", "1", "-q:v", "4", s], capture_output=True, timeout=180)
        r.append({**f, "tira": s if os.path.exists(s) else ""})
    return {"l": r}
def graficos():
    """La grafica codifica mucho mas rapido; se usa solo si de verdad funciona aqui."""
    for q in (["-c:v", "h264_nvenc", "-preset", "p5", "-cq", "21", "-b:v", "0"], ["-vaapi_device", "/dev/dri/renderD128", "-c:v", "h264_vaapi", "-qp", "21"]):
        va = "vaapi" in q[3 if len(q) > 5 else 1] or "vaapi" in " ".join(q)
        if va and not os.path.exists("/dev/dri/renderD128"): continue
        if subprocess.run(["ffmpeg", "-v", "error", *(q[:2] if va else []), "-f", "lavfi", "-i", "color=black:s=320x240:d=0.2", *(["-vf", "format=nv12,hwupload"] if va else []), *(q[2:] if va else q), "-f", "null", "-"], capture_output=True, timeout=20).returncode == 0: return q, va
    return ["-c:v", "libx264", "-preset", "veryfast", "-crf", "20"], False
def arma(d):
    P = d.get("partes") or []
    if not P: raise Mal("Pon al menos un video")
    al = 1080 if d.get("calidad") == 1080 else 720; an = {"ancho": al * 16 // 9, "alto": al, "cuadro": al}[d.get("forma", "ancho")]; alt = al * 16 // 9 if d.get("forma") == "alto" else al; paso = 0.5 if d.get("paso") else 0
    en = []; fil = []; t = 0; n = 0; v = ""; s = ""; tmp = tempfile.TemporaryDirectory()
    for i, p in enumerate(P):
        f = ficha(p["ruta"]); de = max(0, float(p.get("de") or 0)); a = float(p.get("a") or f["dura"]); a = a if f["foto"] else min(f["dura"], a); m = a - de
        if m < .2: raise Mal(f"«{f['nombre']}» quedó sin nada")
        if paso and m < 1.2: raise Mal("Con transición, cada parte necesita más de un segundo")
        en += ["-loop", "1", "-t", f"{m:.3f}", "-i", p["ruta"]] if f["foto"] else ["-ss", f"{de:.3f}", "-t", f"{m:.3f}", "-i", p["ruta"]]; k = n; n += 1
        # Lo que no llena el cuadro va sobre su propia imagen desenfocada, en vez de franjas negras
        x = f"[{k}:v]fps=30,split[a{i}][b{i}];[a{i}]scale={an // 4}:{alt // 4}:force_original_aspect_ratio=increase,crop={an // 4}:{alt // 4},gblur=8,eq=brightness=-0.12,scale={an}:{alt}[f{i}];[b{i}]scale={an}:{alt}:force_original_aspect_ratio=decrease[g{i}];[f{i}][g{i}]overlay=(W-w)/2:(H-h)/2,setsar=1,format=yuv420p"
        if (q := str(p.get("texto") or "").strip()):
            with open(f"{tmp.name}/{i}.txt", "w", encoding="utf-8") as g: g.write(q[:200])
            y = {"arriba": "h*0.08", "centro": "(h-text_h)/2", "abajo": "h*0.92-text_h"}.get(p.get("donde"), "h*0.92-text_h")
            x += f",drawtext=textfile={tmp.name}/{i}.txt:expansion=none:font=Onest\\\\:bold:fontsize={round(min(an, alt) * .062)}:fontcolor=white:borderw={max(2, al // 360)}:bordercolor=black@0.55:shadowx=0:shadowy=2:shadowcolor=black@0.4:x=(w-text_w)/2:y={y}:alpha='min(1,t/0.4)*min(1,({m:.3f}-t)/0.4)'"
        fil.append(x + f"[v{i}]")
        vol = max(0, min(2, float(p.get("volumen", 1))))
        if f["suena"] and vol: fil.append(f"[{k}:a]aresample=48000,aformat=channel_layouts=stereo,volume={vol},apad,atrim=0:{m:.3f},asetpts=PTS-STARTPTS[s{i}]")
        else: fil.append(f"anullsrc=r=48000:cl=stereo,atrim=0:{m:.3f}[s{i}]")
        if not i: v, s, t = "[v0]", "[s0]", m
        elif paso: fil.append(f"{v}[v{i}]xfade=duration={paso}:offset={t - paso:.3f}[w{i}];{s}[s{i}]acrossfade=d={paso}[u{i}]"); v, s = f"[w{i}]", f"[u{i}]"; t += m - paso
        else: t += m
    if len(P) > 1 and not paso: fil.append("".join(f"[v{i}][s{i}]" for i in range(len(P))) + f"concat=n={len(P)}:v=1:a=1[wv][ws]"); v, s = "[wv]", "[ws]"
    mu = d.get("musica") or {}
    if mu.get("ruta"):
        if not os.path.isfile(mu["ruta"]): raise Mal("Esa música ya no está")
        en += ["-stream_loop", "-1", "-i", mu["ruta"]]; fil.append(f"[{n}:a]aresample=48000,aformat=channel_layouts=stereo,volume={max(0, min(2, float(mu.get('volumen', .5))))},atrim=0:{t:.3f},afade=t=out:st={max(0, t - 2):.3f}:d=2[mu];{s}[mu]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[fs]"); s = "[fs]"
    cod, va = graficos()
    if va: fil.append(f"{v}format=nv12,hwupload[fv]"); v = "[fv]"; en = cod[:2] + en; cod = cod[2:]
    D = subprocess.run(["xdg-user-dir", "VIDEOS"], capture_output=True, text=True).stdout.strip() or os.path.expanduser("~"); D = os.path.join(D, "Editados"); os.makedirs(D, exist_ok=True); sale = f"{D}/Video {time.strftime('%Y-%m-%d %H.%M.%S')}.mp4"; parte = sale[:-4] + ".parte.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-progress", "pipe:1", *en, "-filter_complex", ";".join(fil), "-map", v, "-map", s, *cod, "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", "-t", f"{t:.3f}", parte], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    signal.signal(signal.SIGTERM, lambda *_: (pr.kill(), os.path.exists(parte) and os.unlink(parte), os._exit(1)))
    for l in pr.stdout:
        if m := re.match(r"out_time_us=(\d+)", l): dice(va=round(min(1, int(m[1]) / 1e6 / t), 3))
    e = pr.stderr.read()
    if pr.wait():
        os.path.exists(parte) and os.unlink(parte); print(e[-1500:], file=sys.stderr); raise Mal("No hay espacio en el disco" if "No space" in e else "No pude armar el video")
    os.replace(parte, sale); dice(listo=sale, dura=round(t, 1))
def main(a):
    if len(a) > 1 and a[0] == "mira": return dice(**mira(a[1:]))
    if a == ["arma"]: return arma(json.loads(sys.stdin.read()))
    print(__doc__); sys.exit(2)
if __name__ == "__main__":
    try: main(sys.argv[1:])
    except Mal as e: dice(error=str(e)); sys.exit(1)
