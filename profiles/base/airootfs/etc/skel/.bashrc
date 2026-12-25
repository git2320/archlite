# ArchLite interactive shell configuration

export EDITOR=nano
export BROWSER=firefox

# Add ~/Scripts to PATH safely
if [[ ":$PATH:" != *":$HOME/Scripts:"* ]]; then
    export PATH="$PATH:$HOME/Scripts"
fi

# Everything below is for interactive shells only
[[ $- != *i* ]] && return

alias ls='ls --color=auto'
alias ll='ls -lah --color=auto'
alias pkg_size="pacman -Qi | awk '/^Name/{n=\$3} /^Installed Size/{print \$4\$5\"\t\"n}' | sort -hr"
alias update='sudo pacman -Syu'
alias updates='checkupdates'

if command -v fzf >/dev/null 2>&1; then
    eval "$(fzf --bash)"
    export FZF_DEFAULT_OPTS="--height 40% --reverse --border"
    export FZF_CTRL_R_OPTS="--border"

    fh() {
      local cmd
      cmd=$(history | awk '{$1=""; print substr($0,2)}' | tac | sort -u | fzf \
        --height 40% \
        --reverse \
        --border \
        --prompt="History ❯ " \
        --preview 'echo {}' \
        --preview-window=up:1:wrap \
      )
      if [ -n "$cmd" ]; then
        echo -e "\n> $cmd"
        read -r -p "Run? [y/N] " ans
        if [[ "$ans" =~ ^[Yy]$ ]]; then
          history -s "$cmd"
          eval "$cmd"
        fi
      fi
    }
    bind -x '"\C-h": fh'
fi
