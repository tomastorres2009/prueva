# Las carpetas con tilde se crean al entrar la primera vez: si van en /etc/skel, la herramienta que
# crea al usuario de la USB (adduser, sin idioma puesto) les daña el nombre.
if [ ! -e "$HOME/.config/onda-carpetas" ]; then
    for p in "MUSIC=Música" "PICTURES=Imágenes" "VIDEOS=Vídeos" "PUBLICSHARE=Público"; do
        mkdir -p "$HOME/${p#*=}" && xdg-user-dirs-update --set "${p%%=*}" "$HOME/${p#*=}"
    done
    mkdir -p "$HOME/.config" && : > "$HOME/.config/onda-carpetas"
fi
