# «Ajustes como recién instalados»: se hace acá, antes de que KDE abra sus archivos.
[ ! -e "$HOME/.config/onda/estreno" ] || timeout 60 /usr/bin/python3 -I /usr/lib/onda/estreno.py hace >/dev/null 2>&1
