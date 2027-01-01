#!/bin/sh
# Defensa, Centro de tu PC, Herramientas e Internet viven en Ajustes. Quien las llame como antes llega a su pagina.
p=$1
case ${0##*/} in
  onda-defensa) case $p in "") p=d-inicio ;; analiza-*) p=d-antivirus:${p#analiza-} ;; *) p=d-$p ;; esac ;;
  onda-centro) p=k-${p:-pc} ;;
  onda-herramientas) p=z-${p:-arregla} ;;
  onda-internet) p=n-inicio ;;
esac
exec /usr/bin/onda-ajustes "$p"
