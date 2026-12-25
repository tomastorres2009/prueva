# Mi Doble para computadora (Windows y Linux)

El mismo motor que la APK, corriendo con el Node de Electron, y una ventana con el panel. El motor no está en este repo: `preparar-motor.py` lo saca de la APK publicada (verificada con `motor.sha256`) al armar. Se arma y se prueba con el flujo «Mi Doble para PC» (`.github/workflows/mi-doble-pc.yml` en `main`).

- `src/main.js`: arranca el motor en 127.0.0.1 con una clave al azar, muestra el panel, avisos como notificaciones, bandeja y arranque con la computadora.
- `prueba/prueba.js`: abre el programa instalado y lo prueba.
