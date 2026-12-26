#!/usr/bin/python3 -I
"""Convierte archivos dentro de la PC. convertir.py puede ARCHIVO... | a FORMATO ARCHIVO... | mide LADO|mitad FOTO...     (una linea JSON por paso)
El original no se toca: lo convertido queda al lado."""
import json, os, re, shutil, subprocess, sys, tempfile
F = {"foto": "jpg jpeg png webp avif heic heif bmp tif tiff gif ico jfif".split(), "video": "mp4 mkv webm mov avi m4v mpg mpeg wmv flv 3gp ts".split(), "audio": "mp3 m4a aac ogg opus flac wav wma aiff amr".split(),
     "hoja": "doc docx odt rtf txt html htm md".split(), "tabla": "xls xlsx ods csv".split(), "muestra": "ppt pptx odp".split(), "pdf": ["pdf"]}
A = {"foto": [("jpg", "JPG, para todo"), ("png", "PNG, sin perder calidad"), ("webp", "WebP, ocupa menos"), ("pdf", "PDF")], "video": [("mp4", "MP4, abre en todo"), ("webm", "WebM"), ("gif", "GIF animado"), ("mp3", "Solo el sonido, MP3"), ("chico", "MP4 más liviano, para enviar")],
     "audio": [("mp3", "MP3, suena en todo"), ("m4a", "M4A"), ("ogg", "OGG"), ("flac", "FLAC, sin perder calidad"), ("wav", "WAV")], "hoja": [("pdf", "PDF"), ("docx", "Word"), ("odt", "Documento libre, ODT"), ("txt", "Solo el texto")],
     "tabla": [("pdf", "PDF"), ("xlsx", "Excel"), ("ods", "Hoja libre, ODS"), ("csv", "CSV")], "muestra": [("pdf", "PDF"), ("pptx", "PowerPoint"), ("odp", "Presentación libre, ODP")], "pdf": [("jpg", "Una foto por página"), ("txt", "Solo el texto"), ("docx", "Word")]}
class Mal(Exception): pass
def dice(**d): print(json.dumps(d, ensure_ascii=False), flush=True)
def ext(r): return os.path.splitext(r)[1][1:].lower()
def clase(r): return next((k for k, v in F.items() if ext(r) in v), None)
def puede(l):
    c = {clase(x) for x in l}
    if len(c) != 1 or None in c: return []
    k = c.pop(); e = {ext(x) for x in l}; return [{"id": i, "dice": t} for i, t in A[k] if e != {i}] + ([{"id": "unido", "dice": "Un solo PDF con todas"}] if k == "foto" and len(l) > 1 else [])
def libre(r, x, extra=""):
    b = os.path.splitext(r)[0] + extra; k = 1
    while os.path.exists(f := f"{b}{'' if k == 1 else f' {k}'}{'.' + x if x else ''}"): k += 1
    return f
def corre(*o, espera=3600):
    p = subprocess.run(o, capture_output=True, text=True, timeout=espera, stdin=subprocess.DEVNULL)
    if p.returncode: raise Mal("No se pudo convertir")
    return p
def ff(ent, sal, *o): corre("ffmpeg", "-y", "-loglevel", "error", "-i", ent, *o, sal)
def oficina(r, x, d):
    con = {"docx": "docx", "txt": "txt:Text (encoded):UTF8", "csv": "csv:Text - txt - csv (StarCalc):44,34,76,1"}.get(x, x)
    corre("soffice", f"-env:UserInstallation=file://{d}/perfil", "--headless", *(["--infilter=writer_pdf_import"] if ext(r) == "pdf" else []), "--convert-to", con, "--outdir", d, r, espera=300)
    s = os.path.join(d, os.path.splitext(os.path.basename(r))[0] + "." + x)
    if not os.path.exists(s): raise Mal("No se pudo convertir")
    return s
def uno(r, x):
    k = clase(r)
    if not k or x not in [i for i, _ in A[k]]: raise Mal(f"«{os.path.basename(r)}» no se puede pasar a eso")
    with tempfile.TemporaryDirectory(prefix="onda-", dir=os.path.expanduser("~/.cache") if os.path.isdir(os.path.expanduser("~/.cache")) else None) as d:
        if k == "foto":
            from PIL import Image, ImageOps
            try: i = Image.open(r); i.load()
            except OSError: ff(r, d + "/i.png", "-frames:v", "1"); i = Image.open(d + "/i.png"); i.load()
            e = i.info.get("icc_profile"); i = ImageOps.exif_transpose(i); t = f"{d}/s.{x}"
            if x in ("jpg", "pdf") and i.mode != "RGB": i = i.convert("RGBA"); f = Image.new("RGB", i.size, "white"); f.paste(i, mask=i.getchannel("A")); i = f
            i.save(t, **({"quality": 92} if x in ("jpg", "webp") else {}), **({"icc_profile": e} if e and x != "pdf" else {}), **({"resolution": 150} if x == "pdf" else {}))
        elif k == "video":
            t = f"{d}/s.{'mp4' if x == 'chico' else x}"
            if x == "gif": ff(r, t, "-t", "20", "-vf", "fps=12,scale='min(480,iw)':-2:flags=lanczos,split[a][b];[a]palettegen[p];[b][p]paletteuse")
            elif x == "mp3": ff(r, t, "-vn", "-q:a", "2")
            elif x == "webm": ff(r, t, "-c:v", "libvpx-vp9", "-crf", "33", "-b:v", "0", "-row-mt", "1", "-cpu-used", "4", "-c:a", "libopus")
            elif x == "chico": ff(r, t, "-c:v", "libx264", "-crf", "29", "-preset", "veryfast", "-vf", "scale='if(gt(iw,ih),min(1280,iw),-2)':'if(gt(iw,ih),-2,min(1280,ih))'", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "96k", "-movflags", "+faststart")
            else: ff(r, t, "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2", "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart")
        elif k == "audio": t = f"{d}/s.{x}"; ff(r, t, "-vn", *{"mp3": ("-q:a", "2"), "m4a": ("-c:a", "aac", "-b:a", "192k"), "ogg": ("-c:a", "libvorbis", "-q:a", "6")}.get(x, ()))
        elif k == "pdf" and x == "jpg":
            t = libre(r, "", " en fotos"); os.makedirs(t); corre("pdftoppm", "-jpeg", "-r", "170", r, t + "/Página"); return t
        elif k == "pdf" and x == "txt": t = d + "/s.txt"; corre("pdftotext", "-layout", r, t)
        else: t = oficina(r, x, d)
        f = libre(r, "mp4" if x == "chico" else x, " liviano" if x == "chico" else ""); shutil.move(t, f); return f
def main(a):
    if len(a) > 1 and a[0] == "puede": return dice(l=puede(a[1:]))
    if len(a) > 2 and a[0] == "mide" and (a[1] == "mitad" or a[1].isdigit() and 16 <= int(a[1]) <= 20000):
        from PIL import Image, ImageOps
        v = []; mal = None
        for x in map(os.path.abspath, a[2:]):
            try:
                i = Image.open(x); p = i.info.get("icc_profile"); fmt = i.format; i = ImageOps.exif_transpose(i); t = max(i.size) // 2 if a[1] == "mitad" else int(a[1])
                if max(i.size) <= t: mal = mal or "Ya son de ese tamaño o más pequeñas"; continue
                if i.mode == "P": i = i.convert("RGBA")
                i.thumbnail((t, t), Image.LANCZOS); f = libre(x, ext(x), f" {i.size[0]}x{i.size[1]}"); i.save(f, format=fmt, **({"quality": 90} if fmt in ("JPEG", "WEBP") else {}), **({"icc_profile": p} if p else {})); v.append(f)
            except (OSError, ValueError): mal = "No pude abrir esa foto"
        dice(hecho=v, error=None if v else mal); return 0 if v else 1
    if len(a) > 2 and a[0] == "a":
        l = [os.path.abspath(x) for x in a[2:]]; v = []; mal = None
        for x in l:
            if not os.path.isfile(x): raise Mal(f"No encontré «{os.path.basename(x)}»")
        if a[1] == "unido":
            from PIL import Image, ImageOps
            p = [ImageOps.exif_transpose(Image.open(x)).convert("RGB") for x in l]; f = libre(l[0], "pdf"); p[0].save(f, save_all=True, append_images=p[1:], resolution=150); return dice(hecho=[f], error=None)
        for n, x in enumerate(l):
            dice(paso=os.path.basename(x), va=n / len(l))
            try: v.append(uno(x, a[1]))
            except (Mal, OSError, subprocess.TimeoutExpired) as e: mal = str(e) if isinstance(e, Mal) else "No se pudo convertir"
        dice(hecho=v, error=mal); return 1 if mal and not v else 0
    print(__doc__); return 2
if __name__ == "__main__":
    try: sys.exit(main(sys.argv[1:]))
    except Mal as e: dice(error=str(e), hecho=[]); sys.exit(1)
