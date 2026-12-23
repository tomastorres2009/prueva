HISTFILE=~/.zsh_history; HISTSIZE=10000; SAVEHIST=10000
setopt hist_ignore_dups share_history autocd
autoload -Uz compinit && compinit
zstyle ':completion:*' menu select matcher-list 'm:{a-z}={A-Z}'
PROMPT='%F{209}%n%f %F{111}%~%f %# '
export PATH="$HOME/.local/bin:$HOME/.npm-global/bin:$PATH" NPM_CONFIG_PREFIX="$HOME/.npm-global" ANDROID_HOME="$HOME/Android/Sdk"
alias ls='ls --color=auto' ll='ls -lh' la='ls -lah' ..='cd ..'
alias actualizar='sudo apt update && sudo apt full-upgrade && flatpak update'
alias g='git status -sb' codigo='code .'
source /usr/share/zsh-autosuggestions/zsh-autosuggestions.zsh 2>/dev/null
source /usr/share/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh 2>/dev/null
