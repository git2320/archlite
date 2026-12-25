# ArchLite Linux (Cinnamon Edition) login shell configuration
[[ -f "$HOME/.bashrc" ]] && . "$HOME/.bashrc"

# ARCHLITE-LIVE-STARTX-BEGIN
# Auto-start Cinnamon on tty1 in the live ISO (removed by archlite-installer on installed systems)
if [[ -z $DISPLAY && $XDG_VTNR -eq 1 ]]; then
    export XDG_SESSION_TYPE=x11
    export XDG_CURRENT_DESKTOP=X-Cinnamon
    exec startx
fi
# ARCHLITE-LIVE-STARTX-END
