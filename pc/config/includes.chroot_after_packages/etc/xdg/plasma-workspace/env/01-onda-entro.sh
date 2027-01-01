# Quien ya escribio su clave en la pantalla de entrada (o pidio entrar sin ella) no la escribe otra vez: su sesion nace abierta y con el logo mientras carga.
# Lo dice PAM (/etc/pam.d/sddm), no la persona. Sin ese dato la sesion nace bloqueada: ante la duda, cerrada.
if [ "$ONDA_ENTRO" = 1 ] || [ -d /run/live/medium ]; then export XDG_CONFIG_DIRS="/etc/onda/entro:${XDG_CONFIG_DIRS:-/etc/xdg}"; fi
