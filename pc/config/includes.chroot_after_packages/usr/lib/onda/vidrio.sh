#!/bin/sh
# Prende o apaga el vidrio en todo a la vez: ventanas de KDE, las demas apps, la barra y los menus.
# vidrio.sh si|no      Un solo lugar, porque a medias queda una ventana transparente sin desenfoque y no se lee.
case "$1" in si) V=true E=loadEffect T=onda K=kvantum A=88 B=84;; no) V=false E=unloadEffect T=onda-solido K=kvantum-dark A=100 B=100;; *) exit 2;; esac
[ "$(kreadconfig6 --file kdeglobals --group General --key ColorScheme)" != OndaClaro ] || T=$T-claro
kwriteconfig6 --file kwinrc --group Plugins --key forceblurEnabled --type bool $V
# La regla que vuelve translucidas a las apps que no saben hacerlo solas. No se apaga: se pone en 100, asi tambien cambian las que ya estan abiertas.
kwriteconfig6 --file kwinrulesrc --group onda-vidrio --key opacityactive $A
kwriteconfig6 --file kwinrulesrc --group onda-vidrio --key opacityinactive $B
if [ "$1" = si ]; then
    N=$(kreadconfig6 --file ondarc --group Vidrio --key transparencia --default 50)
    [ "$N" = 50 ] || python3 -I -c 'import sys; sys.path.insert(0, "/usr/lib/onda"); import transparencia as t; t.reglas(t.cual())'
fi
dbus-send --session --type=method_call --dest=org.kde.KWin /Effects org.kde.kwin.Effects.$E string:forceblur
dbus-send --session --type=method_call --dest=org.kde.KWin /KWin org.kde.KWin.reconfigure
kwriteconfig6 --notify --file plasmarc --group Theme --key name $T
# Kvantum trae dos versiones del tema Onda: la de vidrio y, con «kvantum-dark», la solida (OndaDark). Cambiar el nombre hace que las apps abiertas se repinten.
kwriteconfig6 --notify --file kdeglobals --group KDE --key widgetStyle $K
dbus-send --session --type=signal /KGlobalSettings org.kde.KGlobalSettings.notifyChange int32:2 int32:0
# La isla dibuja su propio fondo: que se entere.
dbus-send --session --type=signal /org/onda/Ajustes org.onda.Ajustes.cambio
