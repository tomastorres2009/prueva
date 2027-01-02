# Solo al probar Onda desde la USB: sin bloqueo, sin apagar pantalla y sin suspender.
if [ -d /run/live/medium ]; then
    c="${XDG_CONFIG_HOME:-$HOME/.config}"; mkdir -p "$c"
    [ -e "$c/kscreenlockerrc" ] || printf '[Daemon]\nAutolock=false\nLockOnResume=false\nTimeout=0\n' > "$c/kscreenlockerrc"
    [ -e "$c/powerdevilrc" ] || printf '[AC][Display]\nTurnOffDisplayWhenIdle=false\nDimDisplayWhenIdle=false\n\n[AC][SuspendAndShutdown]\nAutoSuspendAction=0\n\n[Battery][SuspendAndShutdown]\nAutoSuspendAction=0\n' > "$c/powerdevilrc"
    # Sin clave de usuario, la cartera de KDE pediría crear una al abrir Chrome.
    [ -e "$c/kwalletrc" ] || printf '[Wallet]\nEnabled=false\nFirst Use=false\n' > "$c/kwalletrc"
    d="$(xdg-user-dir DESKTOP 2>/dev/null)"; [ -n "$d" ] && [ "$d" != "$HOME" ] || d="$HOME/Escritorio"
    mkdir -p "$d"; install -m 755 /usr/share/onda/onda-instalador.desktop "$d/onda-instalar.desktop"; install -Dm 644 /usr/share/onda/onda-instalador.desktop "$HOME/.local/share/applications/onda-instalador.desktop"
fi
