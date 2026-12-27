# Al dar Enter, si es un comando de Windows: DIR es dir, notepad.exe es notepad, cd\ es cd / y C:\Users\yo es C:/Users/yo
_onda_enter() {
  emulate -L zsh; setopt extendedglob
  local n r; local -a match mbegin mend
  if [[ $BUFFER == [A-Za-z]: ]]; then BUFFER="cd $BUFFER/"
  elif [[ $BUFFER != *$'\n'* && $BUFFER == (#b)([[:space:]]#)([A-Za-z]##)(.[eE][xX][eE]|)([[:space:]\\/.\|\>]*|) ]]; then
    local a=$match[1] w=$match[2] e=$match[3]; r=$match[4]; n=${(L)w}
    if [[ $n == (cd|cls|type|help) || ${aliases[$n]} == *onda/dos.py* ]] && { [[ $n == $w && -z $e ]] || (( ! $+commands[$w$e] )) } && [[ $r != .* || $n == cd ]]; then
      [[ $n == findstr ]] || r=${r//(#b)\\([^[:space:]]|(#e))/\/$match[1]}
      [[ $r == /* ]] && r=" $r"
      BUFFER=$a$n$r; CURSOR=$#BUFFER
    fi
  fi
  zle .accept-line
}
zle -N accept-line _onda_enter
