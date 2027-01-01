#!/bin/sh
# Como se entra al encender. La sesion de la ultima persona se arma sola, BLOQUEADA, detras de la pantalla de la clave: el logo sale una sola vez, antes,
# y al poner la clave el escritorio ya esta listo. Quien la bloquea es el propio KWin al nacer (LockOnStart), antes de que exista ninguna ventana.
# Corre en cada encendido, antes de SDDM. Si no escribe nada, sale la pantalla de entrada de siempre: es lo que pasa en los rescates.
R=/run/onda; mkdir -p $R; rm -f $R/entra.conf $R/solo.env
w=false; efibootmgr 2>/dev/null | grep -qi 'windows boot manager' && w=true; printf '[General]\nwindows=%s\n' $w > $R/equipo.ini
grep -q 'onda\.seguro=' /proc/cmdline && exit 0
[ ! -e $R/sddm.conf ] || exit 0
# La persona pidio entrar sin clave (Ajustes, Usuario): su sesion nace abierta
if grep -q '^User=.' /etc/sddm.conf.d/zz-onda-entrar.conf 2>/dev/null; then echo ONDA_ENTRO=1 > $R/solo.env; exit 0; fi
[ "$(cat /etc/onda/entra 2>/dev/null)" != clasica ] || exit 0
# Sin estas tres cosas la sesion naceria abierta: entonces no se arma sola
grep -q '^LockOnStart=true' /etc/xdg/kscreenlockerrc && [ -e /etc/xdg/plasma-workspace/env/01-onda-entro.sh ] && grep -q onda/entro.env /etc/pam.d/sddm || exit 0
gente=$(getent passwd | awk -F: '$3>=1000 && $3<60000 && $7 !~ /(nologin|false)$/ && $1!="invitado" {print $1}')
u=$(sed -n 's/^User=//p' /var/lib/sddm/state.conf 2>/dev/null | tail -1)
[ -n "$u" ] && printf '%s\n' "$gente" | grep -qxF "$u" || u=$(printf '%s\n' "$gente" | head -1)
[ -n "$u" ] || exit 0
printf '[Autologin]\nUser=%s\nSession=plasma\nRelogin=false\n' "$u" > $R/entra.conf
