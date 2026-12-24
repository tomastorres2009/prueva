# El teclado que se eligio al instalar (o el de la USB) vale tambien en el escritorio: KWin no mira /etc/default/keyboard.
c="${XDG_CONFIG_HOME:-$HOME/.config}"
if [ ! -e "$c/kxkbrc" ] && [ -r /etc/default/keyboard ]; then
    ( . /etc/default/keyboard; case "$XKBLAYOUT" in ''|*[!a-z,_0-9]*) exit 0;; esac
      mkdir -p "$c"; printf '[Layout]\nLayoutList=%s\nVariantList=%s\nModel=%s\nUse=true\n' "$XKBLAYOUT" "$XKBVARIANT" "${XKBMODEL:-pc105}" > "$c/kxkbrc" )
fi
