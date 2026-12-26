"""Trae el motor de Mi Doble de la APK publicada (la misma versión, verificada
por su huella) y lo deja en motor/, con un agregado para la computadora: se
apaga bien cuando la ventana se lo pide, y si la ventana se cae, él también.

Así la versión de computadora es exactamente la de Android, y este repo no
guarda nada de la configuración del motor.

Uso: python3 preparar-motor.py [apk-local]
"""
import hashlib, io, os, shutil, sys, urllib.request, zipfile

URL = 'https://github.com/tomastorres2009/Mi-doble/raw/main/mi-doble.apk'
aqui = os.path.dirname(os.path.abspath(__file__))
destino = os.path.join(aqui, 'motor')
esperada = open(os.path.join(aqui, 'motor.sha256'), encoding='utf-8').read().split()[0].lower()

if len(sys.argv) > 1:
    datos = open(sys.argv[1], 'rb').read()
else:
    # GitHub a veces contesta 503 un rato: se reintenta antes de rendirse.
    import time
    for intento in range(6):
        try:
            with urllib.request.urlopen(URL, timeout=120) as r:
                datos = r.read()
            break
        except Exception as err:
            if intento == 5:
                raise
            print(f'No se pudo bajar la APK ({err}); reintento en {10 * (intento + 1)} s')
            time.sleep(10 * (intento + 1))
huella = hashlib.sha256(datos).hexdigest()
if huella != esperada:
    sys.exit(f'La APK no es la esperada (huella {huella}). Actualizá motor.sha256 si salió una versión nueva.')

apk = zipfile.ZipFile(io.BytesIO(datos))
proyecto = zipfile.ZipFile(io.BytesIO(apk.read('assets/proyecto.zip')))
shutil.rmtree(destino, ignore_errors=True)
os.makedirs(destino)
raiz = os.path.realpath(destino)
for info in proyecto.infolist():
    ruta = os.path.realpath(os.path.join(destino, info.filename))
    if not ruta.startswith(raiz + os.sep):
        sys.exit(f'Ruta rara dentro del proyecto: {info.filename}')
    if info.is_dir():
        os.makedirs(ruta, exist_ok=True)
        continue
    os.makedirs(os.path.dirname(ruta), exist_ok=True)
    with open(ruta, 'wb') as f:
        f.write(proyecto.read(info))

movil = os.path.join(destino, 'src', 'movil.js')
s = open(movil, encoding='utf-8').read()
viejo = '    process.on("SIGTERM", apagar);\n'
assert s.count(viejo) == 1, 'no encontré dónde agregar el apagado'
s = s.replace(viejo, viejo + '    // Computadora: la ventana pide apagar por el canal interno; si la ventana se cae, el motor también.\n'
              '    if (process.send) {\n      process.on("message", (m) => { if (m === "apagar") apagar(); });\n      process.on("disconnect", apagar);\n    }\n')
open(movil, 'w', encoding='utf-8').write(s)
print(f'Motor listo en {destino} ({len(proyecto.infolist())} archivos, APK {huella[:12]}…)')
