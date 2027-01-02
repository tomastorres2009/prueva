# 0.21: TODO HECHO Y PROBADO (31 dic 2026). Lo de abajo queda como historia; lo abierto está al final.

No está publicada. Onda 0.20 ya arrancó en la ASUS de Tomás (gráfica NVIDIA, wifi, Bluetooth e internet bien). Falta que Windows suelte espacio para instalarla.

## Hecho en el código, sin prueba completa
- Marco de ventanas propio con ─ ☐ ✕ (`pc/fuentes/marco`, probado en el banco). FALTA agregarlo a `pc/herramientas/paquetes.sh` (deb onda-vidrio) y cambiar `kdedefaults/kwinrc` de org.kde.breeze a org.onda.marco en quien ya tenga Onda.
- Mismos botones en las apps (`Mandos.qml`, `Ventana.qml`, `Visor.qml`).
- Bandeja en una fila y cuadrito solo con íconos (`dock.py`, `usr/share/onda/bandeja`). Revisar que `hacen-falta` y la actualización lleven esa carpeta.
- Ícono de red que dice la verdad, dock que respira, versión del driver (salía 86), modelo repetido, tamaño de la captura.
- PrepararOnda con «Hacer lugar» (corrida 52079240532). La que está en el repo Onda es la anterior, que sirve.

## Falta
1. Selector de archivos de Onda para todas las apps: ventana propia, portal `org.freedesktop.impl.portal.FileChooser` y quitar los FileDialog/FolderDialog de QML (16 usos).
2. Comandos de Windows: HECHOS (`dos.py`, `share/onda/terminal`, prueba `pc/pruebas/dos.py zsh|bash`, 0 fallas). Falta verlos en un Onda armado (start, notepad, shutdown y netsh abren cosas que aquí no hay) y Alt con números (Alt + 64).
3. Cuatro dedos arriba o abajo abren también la vista de escritorios de KWin y después Enter no llega a la captura: atajar los gestos de 4 dedos en `pc/fuentes/dedos` con un InputEventFilter antes de GlobalShortcut.
4. La grabación usa `qGuiApp->devicePixelRatio()` (da 2 con escala de 105 %): usar la escala de verdad.
5. «Oye, Esparki» no le contestó: ver si es el micrófono o el reconocimiento.
6. El instalador dice «Onda 0.19» (`branding.desc` y hook 6000) y deja llegar a Particiones sin espacio libre: avisar antes.
7. Buscar otras ventanas ajenas (kdialog en `onda-instalar`, diálogos de KDE).
8. Volver a compilar los paquetes, armar, correr captura, reinstala, actualiza, cifrado (dio tiempo agotado, no error) y solo entonces publicar con `publicar.yml`.

## PrepararOnda: lo aprendido en la PC de Tomás (27 dic, 10:06 a. m.)
- NO publicar todavía el exe con «Hacer lugar» (la corrida 52079240532 salió bien, pero): quitar toda la memoria virtual en 8 GB de RAM deja a Windows sin memoria (0xc000012d, Edge 0xe0000008) y GetSupportedSize responde 40002. `Memoria()` debe dejar una fija pequeña, no ninguna.
- El aviso «hay que vaciar unos 60 GB más» engaña: con Tope 0 dice eso aunque haya 400 GB libres. Debe decir que Windows no los suelta y nombrar el archivo que estorba (`Estorba()`, evento 259 de Aplicación).
- Restableció Windows conservando archivos; con casi 400 GB libres sigue sin soltar. Falta ver el evento 259. Sospechosos: hiberfil.sys (vuelve al restablecer), pagefile.sys, datos fijos de BitLocker (FVE2).

## Pedido por Tomás usando Onda 0.20 en su ASUS (27 dic, 10:45 a. m.)
9. Deslizar con dos dedos en el panel táctil no baja la página. Lo vio en Ajustes > Modos (foto). Falta saber si pasa en todas las apps o solo en las de Onda. Mirar: el complemento de KWin `pc/fuentes/dedos` (que no se coma los dos dedos), los Flickable/ScrollView de las apps y los ajustes de libinput del panel (ScrollMethod).
- Resuelto lo del espacio: estorbaba un punto de restauración (VSS, {3808876b-...}). Apagar la protección del sistema en C: y eliminar los puntos hizo salir la barra.
- (11:14 a. m.) Tomás dice que ya instaló Onda 0.20 en el espacio libre de 105 GB, al lado de Windows (BitLocker, 333 GB). Sin foto del final: confirmar que arranca sola y que Windows también. Retoma el jueves.
- Punto 9, más claro: lo arregló él activando en Ajustes la opción de mover como en el celular (desplazamiento natural). Pidió que venga ENCENDIDA de fábrica. No pasa por el complemento de dedos.
- Falta: quitar la copia de instalación (p4 y p5, 8,5 GB) y cambiar la clave de BitLocker, que quedó en el chat.
10. VS Code en Onda 0.20 instalada (ASUS, solo NVIDIA): "lo único que hace es mandar errores como loco". Sin foto ni texto del error todavía. Le sugerí `code --disable-gpu`; falta su resultado. No suponer la causa: pedir el texto o reproducirlo.
11. Apagar: hoy las opciones (apagar, reiniciar, cerrar sesión...) tardan en aparecer. Lo quiere como en Windows: al tocar el botón de apagar, un menú pequeño sale ahí mismo, pegado al botón, al instante. Nada de pantalla completa. Usar el mismo menú desde Inicio y el centro de control (sin duplicar). Medir qué demora hoy.

## Hecho y probado en la 0.22 (31 dic 2026)
Barras de Ajustes (faltaba `reconfigureEffect`), Transparencia, menú con celular, Buscar y tiempo en la barra, resultados en dos partes, índice de documentos.

## Abierto para la 0.23
- VS Code: el asistente de carteras ya no sale (llavero propio, `cartera.py`). Tomás no mandó la foto de sus errores: confirmar con él que era eso.
- PrepararOnda: los dos puntos de arriba (memoria virtual mínima en vez de ninguna; el aviso de los 60 GB; quitar los puntos de restauración, que fue el estorbo real).
- Kate, Okular, Spectacle, Discover y el instalador (Calamares) siguen siendo ventanas ajenas: pidió que no haya ninguna.
- La isla tapa el centro de las ventanas que llegan arriba (se vio en VS Code).
- **Lo primero de la 0.23: Android como un celular (lo pidió el 31 dic, «como BlueStacks»).** BlueStacks no existe para Linux y Waydroid no acelera con NVIDIA sola. Plan: el emulador oficial de Google (KVM, `-gpu host`, imagen con Play Store) dentro de la app Android de Onda, con marco de teléfono, girar, volumen, captura, arrastrar APK, íconos en Todas las apps y teclas para juegos. Se baja de Google en su PC, con sus condiciones a la vista: no va dentro de la ISO ni de la actualización. Un solo Android por equipo: Waydroid queda para AMD e Intel. Cuidar los 8 GB de memoria y el disco. Medirlo en su NVIDIA antes de prometer juegos.
- Quitar la copia de instalación (p4 y p5, 8,5 GB) y cambiar su clave de BitLocker.

## 31 dic 2026, tarde
- 0.23 publicada (PIN y patrón, menú de encendido nítido, logo al cargar, bienvenida). `plymouth quit --retain-splash` cuelga a SDDM en X11: no volver a ponerlo.
- 0.24 publicada a las 18:18 (53054404032), firma y archivos verificados. Viene de `onda24` (probar.yml tiene el campo `rama`): celular Android (`Celular.qml`, `dedos.cpp` clase Telefono, `android.py celular`), Encendido (`encendido.py`), Puntero y ratón (`puntero.py`), atajos de Windows 11 (`atajos.py`, versión 3).
- El emulador de Google queda descartado: su licencia (3.1) solo permite usarlo para desarrollar apps.
- Android con NVIDIA: waydroid-nvidia v0.3.0 (MIT, sirve con controlador 595 y módulo abierto; la RTX 2050 es Ampere). Tomás dijo que sí a un botón («Si agrega el boton»): lo prende él con su clave, viene apagado, piezas fijadas por huella, prueba la gráfica y vuelve atrás solo. Nada automático. `android_raiz.py nvidia si|no|otra`. Probado en la nube el caso sin NVIDIA, el rechazo y la vuelta atrás (53048520501); que ande en una NVIDIA de verdad solo se puede ver en su PC.
- Entrar con PIN también al encender: hace falta una pantalla de entrada propia de Onda (hoy es la de KDE).

## 31 dic 2026, noche: 0.25 en la rama `onda25`
- Control de Claude (lo pidió a las 18:48: «que tú puedas controlar mi PC por completo»). La app oficial de Claude para Linux no trae control de pantalla; Onda se le conecta como herramienta MCP. `claude.py` (mcp, sirve, prende, apaga), `claude_raiz.py` (administrador), `org.onda.claude.policy`, `PClaude.qml`, estado «claude» de la isla, Ctrl + Alt + Esc, `onda claude`, voz. Prueba: `claude.py`.
- Reglas que no se aflojan: apagado de fábrica; prenderlo pide la clave y deja una marca del administrador en /run; cada orden de administrador se pregunta con la orden a la vista y la clave (sin «keep»); con la clave a medio escribir o la pantalla bloqueada no mira ni toca; apagarlo mata lo que esté en marcha.
- Falta ver con la cuenta de Tomás: que la app de Claude cargue la herramienta, y usarlo desde el celular (tareas en la nube enlazadas a la PC, con Claude abierto ahí; planes de pago).

## 0.27 (1 ene 2027): hecha y probada
Ajustes completo sin ventanas de KDE (y `puente.py` para lo que pidan otros programas), instalar con avance, Android que se explica, app Códigos, Esparki (oído propio, dictado en vivo, chat escrito, Frecuencia), logo hasta la entrada.
Pruebas: esparki, codigos, entrada, actualiza, barrita y ajustes (cuatro partes).
- Poner una carpeta en la barra reinicia el escritorio: systemd se rendía a la tercera y quedaba la pantalla vacía. Ahora lo hace una unidad aparte y `cuida.py` lo vuelve a prender.
- Falta: ver Android en la ASUS, la app de Claude en su PC, quitar las particiones de la copia, otras ventanas ajenas (Kate, Okular, Discover, Calamares) y teclas de juegos del celular.

## 0.28 (1 ene 2027): en la rama `onda28`
Textos, PDF, Tienda y Reproductor propios (Kate, Okular, Discover y Haruna quedan tapados: sus accesos abren los nuestros). Memoria al encender 3742 → 2007 MB. Entrada como la de Windows: sin teclado de números, fondo borroso, «Olvidé mi PIN», «Bienvenido, nombre». Suspender contesta siempre (`duerme.py ya`): en los modelos que no despiertan (el FA506NFR de Tomás) pregunta si reposo o probar.
Falta: saber si su ASUS despierta de verdad (lo dice la prueba de 20 segundos).

## 0.29 (2 ene 2027): en la rama `onda29`
Instalador propio (`instalador.py` + `Instalador.qml`) en lugar de Calamares; la isla se recoge en una raya sobre las ventanas y baja al acercar el puntero; la ventana de elegir archivos (ya existía desde la 0.21, `portal.py`) probada con Firefox, Chrome, LibreOffice, Kate y GTK (`pruebas/elige.py`).
Lo viejo de esta lista que ya está hecho: ventanas ajenas (Kate, Okular, Discover, Haruna, Calamares) y la isla tapando ventanas.
- Cifrado: `keyscript=/bin/cat` en crypttab impedía que la llave entrara al arranque (con Calamares la metía otra pieza). Ahora `luks,initramfs` y se comprueba con `lsinitramfs` antes de decir «Listo»; `reinstala.sh` arregla los de antes.
- LibreOffice: el puente de KDE 6.3 no devuelve el tipo elegido (`selectedNameFilter` sin hacer) y reabría la ventana sin guardar. `/usr/local/bin/libreoffice` usa el puente de Qt 6.8.2 (`/usr/lib/onda/qt`); si cambia el Qt, se queda la ventana de KDE, que sí guarda. Revisarlo al pasar a otra Plasma.
- `onda-pin.service` no arrancaba recién instalada (faltaba `/var/lib/onda`): StateDirectory.

## 0.30 (2 ene 2027)
La 0.29 la publicó Tomás el 2 ene a las 6:00 (53287983175). «Traer de Windows» rechazaba claves buenas de BitLocker (udisksctl con `--key-file`): ahora lo abre `windows_raiz.py` con cryptsetup, solo lectura. Prueba: `pruebas/bitlocker.py`, con discos de BitLocker de verdad.

## 0.31 (2 ene 2027): en la rama `onda31`
- Chrome, VS Code y Claude fuera de la imagen: `instala.py oficial X` (revisa la huella de la llave), fila en Bienvenida, Tienda y página de Claude. Sin Chrome, `/usr/local/bin/google-chrome-stable` abre Firefox.
- Gráficas: `grafica.py` (familia, enciende) y `cambia.sh nvidia-anterior` (550 de Debian para GTX 900, 10 y MX). Prueba: `graficas.py`; sin tarjetas de verdad solo se prueba el camino.
- PrepararOnda: la memoria virtual se quita solo si ella estorba, el programa vuelve a abrirse solo y la devuelve sin reiniciar; las copias de Restaurar sistema se borran desde la ventana de Windows (borrarlas por código parece un virus). Falta reemplazar `descargas/PrepararOnda.exe`.
- Los 2,6 GB al encender eran de la sesión USB: ahí Esparki deja puesto su oído (800 MB).
- Compartir: `compartir.yml` (lo prende él; por defecto queda en borrador). Falta licencia y enlace de donaciones (`/etc/xdg/ondarc`, `[Apoyo] enlace=`).
