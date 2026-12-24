# En los arranques de rescate, la sesion usa las mismas librerias que la pantalla de entrada (ver /usr/lib/onda/basico.sh)
if [ -r /run/onda/basico.env ]; then set -a; . /run/onda/basico.env; set +a; fi
