#!/usr/bin/env python3
"""Pone nombres claros a las apps de fabrica y saca del cajon las que solo estorban."""
import os, re
DE, A = "/usr/share/applications", "/usr/local/share/applications"
NOMBRES = {
    "org.kde.discover": "Tienda", "org.kde.dolphin": "Archivos", "org.kde.konsole": "Terminal", "org.kde.spectacle": "Capturas",
    "org.kde.elisa": "Música", "org.kde.haruna": "Video", "org.kde.gwenview": "Fotos",
    "org.kde.okular": "Lector PDF", "org.kde.plasma-systemmonitor": "Rendimiento", "org.kde.kate": "Notas", 
    "org.kde.kcalc": "Calculadora", "org.kde.ark": "Comprimidos", "org.kde.kdeconnect.app": "Mi celular", "org.kde.partitionmanager": "Discos",
    "com.microsoft.VSCode": "VS Code", "steam": "Steam", "libreoffice-writer": "Writer", "libreoffice-calc": "Calc", "libreoffice-impress": "Impress",
    "google-chrome": "Chrome", "nvidia-settings": "NVIDIA", "system-config-printer": "Impresoras", "firefox-esr": "Firefox", "org.kde.plasma.emojier": "Emojis",
}
# Repetidas: la misma tarea ya tiene su lugar en Onda. Siguen instaladas y abren desde alli.
OCULTAS = ["systemsettings", "org.kde.kinfocenter", "btop", "htop", "org.kde.kwrite", "org.kde.khelpcenter", "konqbrowser", "org.kde.konqueror", "org.kde.kfind", "kvantummanager", "org.kde.kwalletmanager", "org.kde.filelight",
    "libreoffice-startcenter", "libreoffice-draw", "libreoffice-math", "org.kde.drkonqi.coredump.gui", "org.rncbc.qsynth", "winetricks", "org.kde.kdeconnect.sms", "org.kde.kdeconnect.nonplasma", "onda-revisar",
    "debian-reference-common", "debian-uxterm", "debian-xterm", "vim", "org.kde.plasma-welcome", "org.kde.kmenuedit"]
os.makedirs(A, exist_ok=True)
for app in list(NOMBRES) + OCULTAS:
    f = f"{DE}/{app}.desktop"
    if not os.path.exists(f):
        print("no está:", app); continue
    antes, resto = re.split(r"(?=^\[Desktop Entry\])", open(f, encoding="utf-8").read(), maxsplit=1, flags=re.M)
    m = re.search(r"\n(?=\[(?!Desktop Entry\]))", resto)
    cab, cola = (resto[:m.start()], resto[m.start():]) if m else (resto, "")
    if app in NOMBRES:
        viejo = re.search(r"^Name=(.*)$", cab, re.M).group(1)
        cab = re.sub(r"^Name(\[[^\]]*\])?=.*\n?", "", cab, flags=re.M)
        cab = re.sub(r"^Keywords(\[[^\]]*\])?=(.*)$", lambda k: f"Keywords{k.group(1) or ''}={viejo};{k.group(2)}", cab, flags=re.M)
        if "Keywords=" not in cab: cab = cab.rstrip("\n") + f"\nKeywords={viejo};\n"
        cab = cab.replace("[Desktop Entry]", "[Desktop Entry]\nName=" + NOMBRES[app], 1)
    else:
        cab = re.sub(r"^NoDisplay=.*\n?", "", cab, flags=re.M).replace("[Desktop Entry]", "[Desktop Entry]\nNoDisplay=true", 1)
    open(f"{A}/{app}.desktop", "w", encoding="utf-8").write(antes + cab + cola)
