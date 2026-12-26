# ArchLite PRoot interactive shell configuration

export EDITOR=nano
export LANG=en_US.UTF-8
export NO_AT_BRIDGE=1
export GSK_RENDERER=cairo
export PULSE_SERVER="${PULSE_SERVER:-127.0.0.1}"

if [[ ":$PATH:" != *":$HOME/Scripts:"* && -d "$HOME/Scripts" ]]; then
    export PATH="$PATH:$HOME/Scripts"
fi

# Interactive-only settings
[[ $- != *i* ]] && return

if command -v eza >/dev/null 2>&1; then
    alias ls='eza --icons --group-directories-first'
    alias ll='eza -la --icons --group-directories-first'
    alias tree='eza --tree --icons'
else
    alias ls='ls --color=auto'
    alias ll='ls -lah --color=auto'
fi
command -v bat >/dev/null 2>&1 && alias cat='bat --paging=never'

alias update='sudo pacman -Syu'
alias cleanup='sudo pacman -Rns $(pacman -Qtdq)'
alias start-x11='archlite-x11'
alias start-vnc='archlite-vnc start'
alias stop-vnc='archlite-vnc stop'
alias apps-update='sudo archlite-update-apps'

command -v zoxide >/dev/null 2>&1 && eval "$(zoxide init bash)"
command -v fzf >/dev/null 2>&1 && eval "$(fzf --bash)"
command -v starship >/dev/null 2>&1 && eval "$(starship init bash)"
