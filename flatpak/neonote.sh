#!/bin/sh
# Startbefehl im Flatpak. Als Modul laden, damit Python den übersetzten Code zwischenspeichert (schnellerer Start).
export PYTHONPYCACHEPREFIX="${XDG_CACHE_HOME:-$HOME/.cache}/neonote/pycache"
exec python3 -c 'import sys; sys.path.insert(0, "/app/share/neonote"); sys.argv[0] = "/app/share/neonote/neonote.py"; import neonote; neonote.main()' "$@"
