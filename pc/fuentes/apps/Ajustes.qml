import QtQuick
Ventana { id: aj
    nombre: "Ajustes"; inicio: "inicio"; readonly property var ventana: aj
    // Lo ultimo que se abrio, para ofrecerlo en Inicio
    property var usados: { try { return JSON.parse(sis.lee("ondarc", "Ajustes", "usados", "[]")) } catch (e) { return [] } }
    onPaginaChanged: if (pagina && pagina !== "inicio" && secciones.some(s => s.id === pagina)) { usados = [pagina].concat(usados.filter(x => x !== pagina)).slice(0, 8); sis.pon("ondarc", "Ajustes", "usados", JSON.stringify(usados)) }
    // Quien eres, siempre arriba a la izquierda
    property string persona: ""; property string foto: ""
    Component.onCompleted: { sis.corre("n=$(getent passwd $(id -un) | cut -d: -f5 | cut -d, -f1); echo \"${n:-$(id -un)}\"", t => aj.persona = t.charAt(0).toUpperCase() + t.slice(1)); sis.corre("f=/var/lib/AccountsService/icons/$(id -un); [ -r $f ] && echo $f", t => aj.foto = t) }
    topeLado: Component { Item { implicitHeight: 62; Accessible.role: Accessible.Button; Accessible.name: "Usuario y contraseña"; Accessible.onPressAction: aj.pagina = "cuenta"
        Rectangle { anchors.fill: parent; radius: 14; color: "#ffffff"; opacity: pz.pressed ? 0.2 : pz.containsMouse || aj.pagina === "cuenta" ? 0.11 : 0; Behavior on opacity { NumberAnimation { duration: 120 } } }
        Cara { id: ca; x: aj.angosta ? (parent.width - width) / 2 : 8; lado: aj.angosta ? 34 : 46; nombre: aj.persona; foto: aj.foto; anchors.verticalCenter: parent.verticalCenter }
        Column { visible: !aj.angosta; x: 66; width: parent.width - 72; anchors.verticalCenter: parent.verticalCenter; spacing: 1; Letra { width: parent.width; text: aj.persona; font.pixelSize: 16; font.weight: Font.DemiBold } Letra { width: parent.width; text: "Tu usuario"; font.pixelSize: 13; opacity: 0.94 } }
        MouseArea { id: pz; anchors.fill: parent; hoverEnabled: true; onClicked: aj.pagina = "cuenta" } } }
    // Todo en un solo lugar. «en» dice dentro de que parte vive; «mod», que parte guarda su estado (ModDefensa, ModCentro...).
    secciones: [
        { id: "inicio", fija: true, dice: "Inicio", glifo: "casa", tono: "#e2402c", sub: "Tu PC de un vistazo", busca: "inicio principal" },
        { id: "apariencia", dice: "Apariencia", glifo: "gota", tono: "#a8407f", sub: "Temas, fondos, dock, isla, widgets", busca: "tema fondo video wallpaper color vidrio desenfoque esquinas transparencia" },
        { id: "temas", en: "apariencia", dice: "Temas", glifo: "paleta", tono: "#7a55c0", sub: "Vidrio, clásico o minimalista", busca: "compartir exportar comunidad tema estilo aspecto clasico minimalista liquid glass vidrio liquido windows sencillo mezcla rendimiento" },
        { id: "dock", en: "apariencia", dice: "Barra de abajo", glifo: "barra", tono: "#2f6fc4", sub: "Tamaño, lugar y vista previa", busca: "barra tareas dock iconos agrandar zoom rebote esconder ocultar vista previa avisos progreso tamaño forma lugar arriba" },
        { id: "isla", en: "apariencia", dice: "Isla flotante", glifo: "isla", tono: "#33303f", sub: "Qué muestra y cuándo", busca: "isla musica bateria temporizador tamaño" },
        { id: "widgets", en: "apariencia", dice: "Widgets", glifo: "piezas", tono: "#c23a58", sub: "Música, clima, pendientes", busca: "escritorio agregar reloj clima notas calendario pendientes bateria fotos temporizador" },
        { id: "animaciones", en: "apariencia", dice: "Animaciones", glifo: "mueve", tono: "#c98414", sub: "Completas, ligeras o ninguna", busca: "movimiento rebote velocidad genio gelatina efectos lento rapido fluido rendimiento" },
        { id: "estilo", en: "apariencia", dice: "Iconos y sonidos", glifo: "pincel", tono: "#c23a78", sub: "Y la letra de cada programa", busca: "iconos sonidos letra fuente tipografia" },
        { id: "puntero", en: "apariencia", dice: "Puntero y ratón", glifo: "puntero", tono: "#2f73c4", sub: "Color, tamaño, velocidad", busca: "puntero cursor flecha mouse raton color tamaño borde velocidad aceleracion rueda doble clic zurdo izquierda agitar" },
        { id: "encendido", en: "apariencia", dice: "Encendido", glifo: "rayo", tono: "#d9432f", sub: "Color del logo y tu título", busca: "encendido arranque prender reiniciar apagar logo color titulo bienvenido texto letra tipografia inicio boot" },
        { id: "modos", dice: "Modos", glifo: "estrella", tono: "#d02a78", sub: "Gaming, programar, seguridad", busca: "gaming juegos gamer neon programar infraestructura seguridad perfil espacio escritorio aspecto" },
        { id: "k-pc", mod: "Centro", dice: "Tu PC", glifo: "equipo", tono: "#e2402c", sub: "Turbo, ventiladores, luces", busca: "turbo silencioso equilibrado modo potencia temperatura centro rendimiento rpm procesador" },
        { id: "k-ventiladores", en: "k-pc", mod: "Centro", dice: "Ventiladores", glifo: "vent", tono: "#1787a8", sub: "Curvas a tu gusto", busca: "ventilador ruido calor temperatura curva cooler" },
        { id: "k-potencia", en: "k-pc", mod: "Centro", dice: "Potencia y gráficas", glifo: "rayo", tono: "#c98414", sub: "NVIDIA, vatios, respuesta", busca: "nvidia grafica integrada vatios potencia watts mux armoury" },
        { id: "k-luces", en: "k-pc", mod: "Centro", dice: "Luces del teclado", glifo: "teclado", tono: "#b54a86", sub: "Color y efecto", busca: "luz luces rgb teclado color aura retroiluminacion" },
        { id: "bateria", en: "k-pc", dice: "Batería", glifo: "pila", tono: "#4b8f2f", sub: "Ahorro, límite de carga", busca: "energia carga limite suspender tapa ahorro" },
        { id: "rendimiento", dice: "Juegos", glifo: "medidor", tono: "#c9661a", sub: "Modo juego, FPS, controles", busca: "turbo silencioso equilibrado fps nvidia grafica temperatura ram juegos steam luces teclado" },
        { id: "mando", en: "rendimiento", dice: "Control de juego", glifo: "juego", tono: "#7a55c0", sub: "Probarlo y cambiar botones", busca: "probar control mando joystick xbox play botones remapear teclas mouse" },
        { id: "pantalla", dice: "Pantalla y sonido", glifo: "pantalla", tono: "#6b45a8", sub: "Brillo, frecuencia, parlantes", busca: "brillo hz frecuencia resolucion escala luz nocturna monitor volumen microfono parlantes auriculares" },
        { id: "k-sonido", en: "pantalla", mod: "Centro", dice: "Sonido envolvente", glifo: "bocina", tono: "#7a55c0", sub: "Ecualizador, bocinas, ruido", busca: "sonido ecualizador graves agudos envolvente microfono ruido bocinas audifonos" },
        { id: "red", dice: "Red y Bluetooth", glifo: "wifi", tono: "#2f73c4", sub: "Wifi, dispositivos, datos", busca: "internet wifi clave vpn avion compartir celular bluetooth auriculares proxy" },
        { id: "vpn", en: "red", dice: "VPN, DNS y proxy", glifo: "candado", tono: "#1f8a66", sub: "Redes guardadas y más", busca: "vpn wireguard openvpn dns cloudflare proxy ip fija direccion red oculta guardada olvidar medida" },
        { id: "n-inicio", en: "red", mod: "Internet", dice: "Velocidad y zona wifi", glifo: "bajar", tono: "#e2503a", sub: "Datos, medir, compartir", busca: "velocidad internet datos consumo medir zona hotspot compartir wifi limite" },
        { id: "celular", en: "red", dice: "Mi celular", glifo: "celular", tono: "#2f9a55", sub: "Pantalla, cámara y micrófono", busca: "celular telefono android camara microfono webcam cable scrcpy pantalla" },
        { id: "z-red", en: "red", mod: "Herramientas", dice: "Carpetas en la red", glifo: "carpeta", tono: "#d08a16", sub: "Para otras PC de la casa", busca: "compartir carpeta red samba otra pc windows" },
        { id: "cuenta", dice: "Usuario y contraseña", glifo: "persona", tono: "#b0394f", sub: "Tú, tu clave y otras personas", busca: "cuenta usuario nombre foto contraseña clave cambiar persona agregar administrador invitado copia respaldo backup llavero" },
        { id: "familia", en: "cuenta", dice: "Invitado y niños", glifo: "persona", tono: "#1f8a66", sub: "Prestar la PC sin mostrar lo tuyo", busca: "invitado prestar niños control parental tiempo pantalla limite horario hijos" },
        { id: "frecuencia", en: "cuenta", dice: "Cuenta de Frecuencia", glifo: "chat", tono: "#e2503a", sub: "Tus ajustes en cada PC", busca: "sincronizar cuenta entrar sesion nube equipos dispositivos exportar importar respaldo ajustes" },
        { id: "bloqueo", dice: "Bloqueo y entrada", glifo: "candado", tono: "#1f8a66", sub: "PIN, patrón, qué se ve", busca: "clave contraseña pin patron bloquear entrar camara microfono" },
        { id: "d-inicio", mod: "Defensa", dice: "Seguridad", glifo: "escudo", tono: "#1f8a66", sub: "Antivirus, cortafuegos, copias", busca: "defensa seguridad proteccion escudo" },
        { id: "d-antivirus", en: "d-inicio", mod: "Defensa", dice: "Antivirus", glifo: "virus", tono: "#1f8a66", sub: "Analizar y vigilar", busca: "virus analizar malware amenaza" },
        { id: "d-cuarentena", en: "d-inicio", mod: "Defensa", dice: "Cuarentena", glifo: "caja", tono: "#c9661a", sub: "Lo que se bloqueó", busca: "virus bloqueado apartado" },
        { id: "d-red", en: "d-inicio", mod: "Defensa", dice: "Cortafuegos", glifo: "fuego", tono: "#d9432f", sub: "Quién puede entrar", busca: "firewall puerto permitir bloquear juego" },
        { id: "d-conexiones", en: "d-inicio", mod: "Defensa", dice: "Conexiones", glifo: "wifi", tono: "#1f8fb5", sub: "Quién usa internet", busca: "conexiones internet apps" },
        { id: "d-permisos", en: "d-inicio", mod: "Defensa", dice: "Permisos", glifo: "mic", tono: "#b8457f", sub: "Qué toca cada app", busca: "permisos camara microfono archivos flatpak" },
        { id: "d-integridad", en: "d-inicio", mod: "Defensa", dice: "Integridad", glifo: "si", tono: "#4a7d2c", sub: "Programas sin cambios", busca: "integridad dañado revisar" },
        { id: "d-accesos", en: "d-inicio", mod: "Defensa", dice: "Accesos", glifo: "candado", tono: "#7a5cc0", sub: "Quién entró a la PC", busca: "entradas intentos sesion" },
        { id: "d-volver", en: "d-inicio", mod: "Defensa", dice: "Volver atrás", glifo: "vuelta", tono: "#2a7fa8", sub: "Puntos guardados", busca: "restaurar punto volver atras deshacer" },
        { id: "d-copias", en: "d-inicio", mod: "Defensa", dice: "Copias de tus archivos", glifo: "disco", tono: "#1f8a66", sub: "En otro disco", busca: "respaldo backup guardar copia" },
        { id: "d-privada", en: "d-inicio", mod: "Defensa", dice: "Carpeta privada", glifo: "candado", tono: "#7a5cc0", sub: "Con su propia clave", busca: "carpeta privada clave esconder cifrar" },
        { id: "d-apps", en: "d-inicio", mod: "Defensa", dice: "Apps y navegador", glifo: "globo", tono: "#2f73c4", sub: "Origen y descargas", busca: "navegador descargas origen" },
        { id: "d-equipo", en: "d-inicio", mod: "Defensa", dice: "Seguridad del equipo", glifo: "equipo", tono: "#6b45a8", sub: "Arranque, disco, clave", busca: "secure boot tpm cifrado arranque seguro" },
        { id: "d-historial", en: "d-inicio", mod: "Defensa", dice: "Historial", glifo: "reloj", tono: "#6c6a7c", sub: "Todo lo que pasó", busca: "historial" },
        { id: "d-motores", en: "d-inicio", mod: "Defensa", dice: "Protección de pago", glifo: "estrella", tono: "#c98414", sub: "Opciones y para quién", busca: "antivirus pago" },
        { id: "b-privacidad", en: "d-inicio", mod: "Bienvenida", dice: "Privacidad", glifo: "candado", tono: "#6b45a8", sub: "Qué sale de tu PC", busca: "privacidad datos rastreo" },
        { id: "claude", en: "d-inicio", dice: "Control de Claude", glifo: "puntero", tono: "#c9661a", sub: "Que Claude maneje tu PC", busca: "claude ia inteligencia artificial control remoto manejar pantalla mouse teclado administrador permiso mcp asistente" },
        { id: "avisos", dice: "Avisos", glifo: "campana", tono: "#d9432f", sub: "No molestar, lugar, apps", busca: "notificaciones no molestar sonido lugar duracion" },
        { id: "apps", dice: "Apps", glifo: "apps", tono: "#1787a8", sub: "Predeterminadas, al encender", busca: "aplicaciones navegador predeterminado inicio espacio instalar" },
        { id: "instaladas", en: "apps", dice: "Apps instaladas", glifo: "apps", tono: "#1787a8", sub: "Ver, y quitar las que no uses", busca: "desinstalar quitar borrar programa aplicacion instalada tamaño" },
        { id: "b-limpieza", en: "apps", mod: "Bienvenida", dice: "Limpieza", glifo: "hoja", tono: "#1f8a66", sub: "Quita lo que no uses", busca: "desinstalar quitar borrar programa limpiar" },
        { id: "teclado", dice: "Teclado y panel", glifo: "teclado", tono: "#6c6a7c", sub: "Atajos, gestos, idioma", busca: "una mano ventana flotante burbuja atajos distribucion español touchpad tocar mouse raton idioma" },
        { id: "atajos", en: "teclado", dice: "Atajos de teclado", glifo: "teclado", tono: "#6c6a7c", sub: "Cambiar los que hay o crear uno", busca: "atajo combinacion teclas windows cambiar crear abrir app" },
        { id: "gestos", en: "teclado", dice: "Gestos del panel táctil", glifo: "mano", tono: "#1787a8", sub: "Tres y cuatro dedos", busca: "touchpad deslizar pellizcar dedos trackpad" },
        { id: "acceso", dice: "Accesibilidad", glifo: "acceso", tono: "#2370a0", sub: "Letra, movimiento, puntero", busca: "letra tamaño zoom contraste movimiento daltonismo puntero animaciones teclas" },
        { id: "z-arregla", mod: "Herramientas", dice: "Arreglar y herramientas", glifo: "llave", tono: "#c9661a", sub: "Internet, sonido, USB, escáner", busca: "arreglar problema falla error no funciona internet sonido bluetooth impresora trabado herramientas" },
        { id: "z-usb", en: "z-arregla", mod: "Herramientas", dice: "Memorias USB", glifo: "usb", tono: "#3f77a6", sub: "Formatear o grabar un sistema", busca: "usb formatear grabar iso memoria booteable" },
        { id: "z-escaner", en: "z-arregla", mod: "Herramientas", dice: "Escanear", glifo: "hoja2", tono: "#1f8a66", sub: "Papel a PDF o foto", busca: "escaner escanear papel pdf" },
        { id: "z-color", en: "z-arregla", mod: "Herramientas", dice: "Sacar un color", glifo: "gota", tono: "#ad3f78", sub: "De cualquier parte de la pantalla", busca: "color cuentagotas" },
        { id: "z-luego", en: "z-arregla", mod: "Herramientas", dice: "Apagar luego", glifo: "apagar", tono: "#7a4bb0", sub: "O mantenerla despierta", busca: "apagar programar temporizador dormir despierta" },
        { id: "b-equipo", en: "z-arregla", mod: "Bienvenida", dice: "Revisar mi equipo", glifo: "equipo", tono: "#2370a0", sub: "Qué anda y qué falta", busca: "equipo revisar drivers reporte codigo" },
        { id: "general", dice: "General", glifo: "ajustes", tono: "#6c6a7c", sub: "Esta PC, espacio, hora, idioma", busca: "general" },
        { id: "actualizar", en: "general", dice: "Actualizaciones", glifo: "vuelta", tono: "#d9432f", sub: "Versiones y seguridad", busca: "actualizar version nueva seguridad errores" },
        { id: "b-nucleo", en: "general", mod: "Bienvenida", dice: "Drivers y núcleo", glifo: "rayo", tono: "#c98414", sub: "Gráfica al día", busca: "driver nvidia nucleo kernel mesa firmware" },
        { id: "espacio", en: "general", dice: "Almacenamiento", glifo: "caja", tono: "#6b45a8", sub: "En qué se va el disco", busca: "espacio disco lleno papelera limpiar borrar almacenamiento" },
        { id: "solo", en: "espacio", dice: "Quedarme solo con Onda", glifo: "disco", tono: "#c9661a", sub: "Borrar Windows", busca: "windows borrar particion disco" },
        { id: "windows", en: "general", dice: "Traer de Windows", glifo: "bajar", tono: "#2370a0", sub: "Tus archivos y favoritos", busca: "windows importar traer migrar archivos favoritos bitlocker copiar" },
        { id: "nube", en: "general", dice: "Nubes", glifo: "solnube", tono: "#2f86c4", sub: "Drive, OneDrive y Dropbox", busca: "nube drive onedrive dropbox google cuenta archivos" },
        { id: "fecha", en: "general", dice: "Fecha, hora e idioma", glifo: "reloj", tono: "#2f73c4", sub: "Zona, 24 horas, región", busca: "fecha hora reloj zona horaria 24 idioma region lenguaje pais" },
        { id: "impresoras", en: "general", dice: "Impresoras", glifo: "impresora", tono: "#1787a8", sub: "Agregar y elegir", busca: "impresora imprimir escaner escanear" },
        { id: "acerca", en: "general", dice: "Acerca de", glifo: "info", tono: "#50505e", sub: "Nombre de la PC, equipo y ayuda", busca: "nombre cambiar equipo modelo procesador memoria disco nucleo ayuda" },
        { id: "b-proyecto", en: "general", mod: "Bienvenida", dice: "Novedades y reportes", glifo: "info", tono: "#6c6a7c", sub: "Qué trae cada versión", busca: "novedades reportar error version cambios" }
    ]
}
