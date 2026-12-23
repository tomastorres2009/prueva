#!/bin/sh
# Que hay en esta PC, en JSON, para la Bienvenida. Solo lee.
s() { printf '%s' "$1" | tr -d '"\\' | tr '\n\t' '  '; }
gpu=$(lspci 2>/dev/null | grep -Ei 'vga|3d|display' | sed 's/.*: //; s/ (rev.*//' | paste -sd'|' -)
nv=$(sed -n 's/.*Kernel Module[^0-9]*\([0-9.]*\).*/\1/p' /proc/driver/nvidia/version 2>/dev/null | head -1)
hay_nv=false; printf '%s' "$gpu" | grep -qi nvidia && hay_nv=true
wifi=false; ls -d /sys/class/net/*/wireless >/dev/null 2>&1 && wifi=true
bt=false; ls -d /sys/class/bluetooth/hci* >/dev/null 2>&1 && bt=true
cod=false; ffmpeg -hide_banner -decoders 2>/dev/null | grep -q ' hevc ' && cod=true
s32=false; dpkg --print-foreign-architectures 2>/dev/null | grep -q i386 && s32=true
bpo=false; [ -e /etc/apt/sources.list.d/onda-nucleo.list ] && bpo=true
jue=false; dpkg -s linux-xanmod-lts-x64v3 >/dev/null 2>&1 && jue=true
mes=false; [ -s /etc/apt/sources.list.d/onda-mesa.list ] && mes=true
mver=$(dpkg-query -W -f '${Version}' libgl1-mesa-dri:amd64 2>/dev/null | sed 's/[-~+].*//')
q() { dpkg -s "$1" >/dev/null 2>&1 && echo true || echo false; }
voz=false; [ -d /usr/lib/onda/voz ] && voz=true
fp=$(flatpak list --app --columns=application 2>/dev/null | sed 's/.*/"&"/' | paste -sd, -)
printf '{"modelo":"%s","cpu":"%s","gpu":"%s","nvidia":%s,"driver":"%s","nucleo":"%s","reciente":%s,"juegos":%s,"mesaNueva":%s,"mesa":"%s","wifi":%s,"bt":%s,"codecs":%s,"juegos32":%s,"flathub":%s,"oficina":%s,"docker":%s,"firefox":%s,"voz":%s,"memoria":%s,"apps":[%s]}\n' \
 "$(s "$(cat /sys/class/dmi/id/product_name 2>/dev/null)")" "$(s "$(sed -n 's/^model name.*: //p' /proc/cpuinfo | head -1)")" "$(s "$gpu")" $hay_nv "$nv" "$(uname -r)" $bpo $jue $mes "$mver" $wifi $bt $cod $s32 "$(flatpak remotes --columns=name 2>/dev/null | grep -q flathub && echo true || echo false)" "$(q libreoffice-core)" "$(q docker.io)" "$(q firefox-esr)" $voz "$(free -m | awk '/^Mem/{print $3}')" "$fp"
