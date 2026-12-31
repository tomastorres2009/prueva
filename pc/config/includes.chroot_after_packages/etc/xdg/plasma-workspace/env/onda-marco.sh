# Quien ya tenia Onda guarda el marco de ventanas de antes en los valores del tema: ahi se pone el de Onda. Uno elegido a mano (kwinrc) no se toca.
f="${XDG_CONFIG_HOME:-$HOME/.config}/kdedefaults/kwinrc"
[ ! -w "$f" ] || sed -i 's/^library=org\.kde\.breeze$/library=org.onda.marco/; s/^theme=Breeze$/theme=/' "$f"
