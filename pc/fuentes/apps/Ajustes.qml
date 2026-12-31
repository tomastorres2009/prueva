import QtQuick
Ventana {
    nombre: "Ajustes"
    // Todo lo que cambia como se ve vive dentro de Apariencia; en la lista queda una sola entrada.
    secciones: [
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
        { id: "red", dice: "Red y Bluetooth", glifo: "wifi", tono: "#2f73c4", sub: "Wifi, dispositivos, datos", busca: "internet wifi clave vpn avion compartir celular bluetooth auriculares proxy" },
        { id: "celular", en: "red", dice: "Mi celular", glifo: "celular", tono: "#2f9a55", sub: "Pantalla, cámara y micrófono", busca: "celular telefono android camara microfono webcam cable scrcpy pantalla" },
        { id: "cuenta", dice: "Usuario y contraseña", glifo: "persona", tono: "#b0394f", sub: "Tú, tu clave y otras personas", busca: "cuenta usuario nombre foto contraseña clave cambiar persona agregar administrador invitado copia respaldo backup llavero" },
        { id: "familia", en: "cuenta", dice: "Invitado y niños", glifo: "persona", tono: "#1f8a66", sub: "Prestar la PC sin mostrar lo tuyo", busca: "invitado prestar niños control parental tiempo pantalla limite horario hijos" },
        { id: "frecuencia", dice: "Cuenta de Frecuencia", glifo: "chat", tono: "#e2503a", sub: "Tus ajustes en cada PC", busca: "sincronizar cuenta entrar sesion nube equipos dispositivos exportar importar respaldo ajustes" },
        { id: "bloqueo", dice: "Bloqueo y seguridad", glifo: "candado", tono: "#1f8a66", sub: "Clave, permisos, protección", busca: "clave contraseña bloquear cortafuegos firewall permisos camara microfono disco cifrado" },
        { id: "claude", en: "bloqueo", dice: "Control de Claude", glifo: "puntero", tono: "#c9661a", sub: "Que Claude maneje tu PC", busca: "claude ia inteligencia artificial control remoto manejar pantalla mouse teclado administrador permiso mcp asistente" },
        { id: "avisos", dice: "Avisos", glifo: "campana", tono: "#d9432f", sub: "No molestar, lugar, apps", busca: "notificaciones no molestar sonido lugar duracion" },
        { id: "pantalla", dice: "Pantalla y sonido", glifo: "pantalla", tono: "#6b45a8", sub: "Brillo, frecuencia, parlantes", busca: "brillo hz frecuencia resolucion escala luz nocturna monitor volumen microfono parlantes auriculares" },
        { id: "rendimiento", dice: "Rendimiento y juegos", glifo: "medidor", tono: "#c9661a", sub: "Modos, gráfica, teclado", busca: "turbo silencioso equilibrado fps nvidia grafica temperatura ram juegos steam luces teclado" },
        { id: "mando", en: "rendimiento", dice: "Control como teclado", glifo: "juego", tono: "#7a55c0", sub: "Botones a tu gusto", busca: "control mando joystick xbox play botones remapear teclas mouse" },
        { id: "bateria", dice: "Batería", glifo: "pila", tono: "#4b8f2f", sub: "Ahorro, límite de carga", busca: "energia carga limite suspender tapa ahorro" },
        { id: "apps", dice: "Apps", glifo: "apps", tono: "#1787a8", sub: "Predeterminadas, al encender", busca: "aplicaciones navegador predeterminado inicio espacio instalar" },
        { id: "teclado", dice: "Teclado y panel", glifo: "teclado", tono: "#6c6a7c", sub: "Atajos, gestos, idioma", busca: "una mano ventana flotante burbuja atajos distribucion español touchpad tocar mouse raton idioma" },
        { id: "gestos", en: "teclado", dice: "Gestos del panel táctil", glifo: "mano", tono: "#1787a8", sub: "Tres y cuatro dedos", busca: "touchpad deslizar pellizcar dedos trackpad" },
        { id: "acceso", dice: "Accesibilidad", glifo: "acceso", tono: "#2370a0", sub: "Letra, movimiento, puntero", busca: "letra tamaño zoom contraste movimiento daltonismo puntero animaciones teclas" },
        { id: "general", dice: "General", glifo: "ajustes", tono: "#6c6a7c", sub: "Esta PC, espacio, hora, idioma", busca: "general" },
        { id: "actualizar", en: "general", dice: "Actualizaciones", glifo: "vuelta", tono: "#d9432f", sub: "Versiones y seguridad", busca: "actualizar version nueva seguridad errores" },
        { id: "acerca", en: "general", dice: "Acerca de", glifo: "info", tono: "#50505e", sub: "Nombre de la PC, equipo y ayuda", busca: "nombre cambiar equipo modelo procesador memoria disco nucleo ayuda" },
        { id: "espacio", en: "general", dice: "Almacenamiento", glifo: "caja", tono: "#6b45a8", sub: "En qué se va el disco", busca: "espacio disco lleno papelera limpiar borrar almacenamiento" },
        { id: "windows", en: "general", dice: "Traer de Windows", glifo: "bajar", tono: "#2370a0", sub: "Tus archivos y favoritos", busca: "windows importar traer migrar archivos favoritos bitlocker copiar" },
        { id: "nube", en: "general", dice: "Nubes", glifo: "solnube", tono: "#2f86c4", sub: "Drive, OneDrive y Dropbox", busca: "nube drive onedrive dropbox google cuenta archivos" },
        { id: "solo", en: "espacio", dice: "Quedarme solo con Onda", glifo: "disco", tono: "#c9661a", sub: "Borrar Windows", busca: "windows borrar particion disco" },
        { id: "fecha", en: "general", dice: "Fecha, hora e idioma", glifo: "reloj", tono: "#2f73c4", sub: "Zona, 24 horas, región", busca: "fecha hora reloj zona horaria 24 idioma region lenguaje pais" },
        { id: "impresoras", en: "general", dice: "Impresoras", glifo: "impresora", tono: "#1787a8", sub: "Agregar y elegir", busca: "impresora imprimir escaner escanear" }
    ]
}
