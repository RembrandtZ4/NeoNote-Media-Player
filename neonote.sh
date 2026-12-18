#!/bin/sh
# Startbefehl für NeoNote. Als Modul laden statt als Skript: dann speichert Python den übersetzten Code zwischen
# (~/.cache/neonote) – sonst übersetzt es die 24 000 Zeilen bei jedem Start neu.
export PYTHONPYCACHEPREFIX="${XDG_CACHE_HOME:-$HOME/.cache}/neonote/pycache"
exec python3 -c 'import sys; sys.path.insert(0, "/usr/share/neonote"); sys.argv[0] = "/usr/share/neonote/neonote.py"; import neonote; neonote.main()' "$@"
