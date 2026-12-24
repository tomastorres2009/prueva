#!/usr/bin/python3
"""Los juegos de esta PC, vengan de donde vengan: Steam, Heroic, Lutris y los del cajon.

juegos.py lista            JSON, el ultimo jugado primero
juegos.py abre ID          solo abre algo que este en la lista
juegos.py capturas         JSON con las fotos y videos de juegos, lo mas nuevo primero
"""
import configparser, glob, json, os, re, sqlite3, subprocess, sys
C = os.path.expanduser("~")
NO = re.compile(r"^(Proton|Steam Linux Runtime|Steamworks|SteamVR)", re.I)
TIENDAS = {"steam", "com.heroicgameslauncher.hgl", "net.lutris.Lutris", "com.usebottles.bottles", "org.libretro.RetroArch"}


def texto(r):
    try:
        with open(r, encoding="utf-8", errors="replace") as f: return f.read()
    except OSError: return ""


def horas(raiz):
    """Minutos jugados por juego, de la libreta que Steam guarda de cada cuenta."""
    v = {}
    for f in glob.glob(f"{glob.escape(raiz)}/userdata/*/config/localconfig.vdf"):
        # Bloques "123" { ... } sin otro bloque dentro antes del dato: alcanza sin leer todo el formato.
        for i, d in re.findall(r'"(\d+)"\s*\{([^{}]*)', texto(f)):
            if m := re.search(r'"Playtime"\s+"(\d+)"', d): v[i] = max(v.get(i, 0), int(m[1]))
    return v


def steam():
    v = {}
    for raiz in (f"{C}/.local/share/Steam", f"{C}/.steam/steam", f"{C}/.steam/debian-installation", f"{C}/.var/app/com.valvesoftware.Steam/.local/share/Steam"):
        if not os.path.isdir(raiz): continue
        libs = {raiz, *re.findall(r'"path"\s+"([^"]+)"', texto(f"{raiz}/steamapps/libraryfolders.vdf"))}
        hs = horas(raiz)
        for f in (x for l in libs for x in glob.glob(f"{glob.escape(l)}/steamapps/appmanifest_*.acf")):
            d = dict(re.findall(r'^\s*"(\w+)"\s+"([^"]*)"', texto(f), re.M)); i = d.get("appid", "")
            if not i.isdigit() or NO.match(d.get("name", "")): continue
            k = f"{raiz}/appcache/librarycache"
            foto = next((x for p in (f"{k}/{i}/library_600x900.jpg", f"{k}/{i}_library_600x900.jpg", f"{k}/{i}/*/library_600x900.jpg", f"{k}/{i}/library_capsule.jpg", f"{k}/{i}/header.jpg", f"{k}/{i}_header.jpg") for x in glob.glob(p)), "")
            ancha = next((x for p in (f"{k}/{i}/library_hero.jpg", f"{k}/{i}_library_hero.jpg", f"{k}/{i}/*/library_hero.jpg") for x in glob.glob(p)), "")
            v["steam:" + i] = {"fondo": ancha, "minutos": hs.get(i, 0), "id": "steam:" + i, "nombre": d.get("name", i), "de": "Steam", "foto": foto, "cuando": int(d.get("LastPlayed") or 0), "peso": int(d.get("SizeOnDisk") or 0)}
    return list(v.values())


def heroic():
    v = []
    for b in (f"{C}/.var/app/com.heroicgameslauncher.hgl/config/heroic", f"{C}/.config/heroic"):
        for tienda, f in (("legendary", f"{b}/legendaryConfig/legendary/installed.json"), ("gog", f"{b}/gog_store/installed.json")):
            try: d = json.loads(texto(f) or "{}")
            except ValueError: continue
            for x in d.values() if tienda == "legendary" else d.get("installed", []):
                i = x.get("app_name") or x.get("appName") or ""
                if re.fullmatch(r"[\w-]+", i): v.append({"id": f"heroic:{tienda}/{i}", "nombre": x.get("title") or os.path.basename(x.get("install_path", i)), "de": "Heroic", "foto": "", "cuando": 0, "peso": int(x.get("install_size") or 0) if str(x.get("install_size") or 0).isdigit() else 0})
    return v


def lutris():
    v = []
    for b in (f"{C}/.local/share/lutris", f"{C}/.var/app/net.lutris.Lutris/data/lutris"):
        if not os.path.exists(f"{b}/pga.db"): continue
        try:
            with sqlite3.connect(f"file:{b}/pga.db?mode=ro", uri=True, timeout=2) as d:
                for i, n, s, u in d.execute("select id, name, slug, coalesce(lastplayed, 0) from games where installed = 1"):
                    f = next((x for x in (f"{b}/coverart/{s}.jpg", f"{C}/.cache/lutris/coverart/{s}.jpg") if os.path.exists(x)), ""); v.append({"id": f"lutris:{int(i)}", "nombre": n, "de": "Lutris", "foto": f, "cuando": int(u), "peso": 0})
        except sqlite3.Error: pass
    return v


def cajon():
    v = {}
    for b in (f"{C}/.local/share", f"{C}/.local/share/flatpak/exports/share", "/var/lib/flatpak/exports/share", "/usr/share"):
        for f in glob.glob(f"{b}/applications/*.desktop"):
            i = os.path.basename(f)[:-8]; c = configparser.RawConfigParser(strict=False, interpolation=None, delimiters=("=",)); c.optionxform = str
            try: c.read(f, encoding="utf-8"); d = c["Desktop Entry"]
            except (configparser.Error, KeyError, UnicodeDecodeError): continue
            # Los accesos que crea Steam ya salen por Steam.
            if i in v or i in TIENDAS or "Game" not in d.get("Categories", "").split(";") or d.get("NoDisplay") == "true" or "steam://" in d.get("Exec", ""): continue
            v[i] = {"id": "app:" + i, "nombre": d.get("Name[es]", d.get("Name", i)), "de": "Instalado", "foto": "", "icono": d.get("Icon", ""), "cuando": 0, "peso": 0}
    return list(v.values())


def lista():
    try: jugado = json.loads(texto(f"{C}/.config/onda-juegos.json") or "{}")
    except ValueError: jugado = {}
    v = steam() + heroic() + lutris() + cajon()
    for x in v: x["cuando"] = max(x["cuando"], int(jugado.get(x["id"], 0)))
    return sorted(v, key=lambda x: (-x["cuando"], x["nombre"].lower()))


def capturas():
    v = []
    for t, q in (("PICTURES", "foto"), ("VIDEOS", "video")):
        try: b = subprocess.run(["xdg-user-dir", t], capture_output=True, text=True, timeout=5).stdout.strip()
        except (OSError, subprocess.TimeoutExpired): b = ""
        for f in glob.glob(glob.escape(b or C) + "/Capturas/*"):
            if f.lower().endswith((".png", ".jpg", ".webp") if q == "foto" else (".mp4", ".mkv", ".webm")): v.append({"ruta": f, "que": q, "cuando": int(os.path.getmtime(f))})
    return sorted(v, key=lambda x: -x["cuando"])[:60]


def abre(i):
    if not any(x["id"] == i for x in lista()): return 1
    t, _, r = i.partition(":")
    o = {"steam": ["steam", f"steam://rungameid/{r}"], "heroic": ["xdg-open", f"heroic://launch/{r}"], "lutris": ["xdg-open", f"lutris:rungameid/{r}"], "app": ["gtk-launch", r]}[t]
    subprocess.Popen(o, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    import time
    f = f"{C}/.config/onda-juegos.json"
    try: d = json.loads(texto(f) or "{}")
    except ValueError: d = {}
    d[i] = int(time.time())
    with open(f + ".n", "w") as h: json.dump(d, h)
    os.replace(f + ".n", f); return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if a == ["lista"]: print(json.dumps(lista(), ensure_ascii=False))
    elif a == ["capturas"]: print(json.dumps(capturas(), ensure_ascii=False))
    elif len(a) == 2 and a[0] == "abre": sys.exit(abre(a[1]))
    else: sys.exit(2)
