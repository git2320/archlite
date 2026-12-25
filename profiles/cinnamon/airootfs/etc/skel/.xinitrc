#!/bin/sh
if [ -d /etc/X11/xinit/xinitrc.d ]; then
    for f in /etc/X11/xinit/xinitrc.d/?*.sh; do
        [ -x "$f" ] && . "$f"
    done
    unset f
fi

export XDG_SESSION_TYPE=x11
export XDG_CURRENT_DESKTOP=X-Cinnamon
exec dbus-run-session sh -c '[ -x /usr/local/bin/archlite-trust-desktop ] && /usr/local/bin/archlite-trust-desktop; exec cinnamon-session'
