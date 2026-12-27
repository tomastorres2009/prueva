# Los comandos de Windows en la terminal. Lo cargan /etc/zsh/zshrc y /etc/bash.bashrc (lo pone asienta.sh); solo donde escribe una persona, nunca en un programa.
case $- in *i*) ;; *) return 0 ;; esac
_onda_d="/usr/bin/python3 -I /usr/lib/onda/dos.py"; _onda_n=""; [ -z "$ZSH_VERSION" ] || _onda_n="noglob "
_onda_pon() {   # si ya hay un programa con ese nombre, manda el programa
  case " dir ping shutdown type " in *" $1 "*) ;; *) [ -z "$(command -v "$1" 2>/dev/null)" ] || return 0 ;; esac
  case $1 in type|where.exe) ;; *) alias "$1=${_onda_n}${_onda_d} $1" ;; esac
}
for _onda_c in dir copy xcopy robocopy move del erase rd md ren rename tree attrib mklink findstr clip ipconfig ping tracert netstat nslookup arp getmac route netsh tasklist taskkill systeminfo ver vol shutdown logoff start explorer notepad sfc dism chkdsk winget format regedit gpedit.msc msconfig calc taskmgr control mspaint cleanmgr devmgmt.msc ncpa.cpl appwiz.cpl desk.cpl diskmgmt.msc diskpart winver wt cmd powershell; do _onda_pon $_onda_c; done
alias cls=clear cd..='cd ..' cd...='cd ../..'
[ -n "$BASH_VERSION" ] || alias help="$_onda_d help"
unset _onda_c _onda_n; unset -f _onda_pon
# type notas.txt lo muestra; type ls sigue diciendo que es ls
_onda_type() { if [ $# -gt 0 ] && [ -f "$1" ] || case "$1" in *[*?:\\]*|*.*) true ;; *) false ;; esac; then /usr/bin/python3 -I /usr/lib/onda/dos.py type "$@"; else builtin type "$@"; fi; }
[ -z "$ZSH_VERSION" ] && alias type=_onda_type || alias type='noglob _onda_type'
# cd C:\Users, cd /d D:\, cd Downloads y cd Mis cosas
cd() {
  case $1 in /d|/D) shift ;; esac
  if [ $# -gt 0 ] && [ ! -d "$1" ] && case $1 in -*|+*) false ;; *) true ;; esac; then
    if [ -d "$*" ]; then builtin cd "$*"; return; fi
    local r; r=$(/usr/bin/python3 -I /usr/lib/onda/dos.py ruta "$*" 2>/dev/null) && [ -d "$r" ] && { builtin cd "$r"; return; }
  fi
  builtin cd "$@"
}
[ -z "$ZSH_VERSION" ] || . /usr/share/onda/terminal/dos.zsh
