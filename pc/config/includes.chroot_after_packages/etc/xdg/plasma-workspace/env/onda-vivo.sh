# Solo al probar Onda desde la USB: sin bloqueo, sin apagar pantalla y sin suspender.
if [ -d /run/live/medium ]; then
    c="${XDG_CONFIG_HOME:-$HOME/.config}"; mkdir -p "$c"
    [ -e "$c/kscreenlockerrc" ] || printf '[Daemon]\nAutolock=false\nLockOnResume=false\nTimeout=0\n' > "$c/kscreenlockerrc"
    [ -e "$c/powerdevilrc" ] || printf '[AC][Display]\nTurnOffDisplayWhenIdle=false\nDimDisplayWhenIdle=false\n\n[AC][SuspendAndShutdown]\nAutoSuspendAction=0\n\n[Battery][SuspendAndShutdown]\nAutoSuspendAction=0\n' > "$c/powerdevilrc"
fi
