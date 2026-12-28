"""Prüft ein installiertes NeoNote-Paket (.deb/.rpm): Bibliothek, Musik, Video, Updater.  Aufruf: test-package.py <Medienordner>
Braucht einen Bildschirm (xvfb-run genügt). Endet mit 1, wenn etwas nicht geht."""
import os
import sys
import traceback
from pathlib import Path

sys.path.insert(0, "/usr/share/neonote")
os.environ["NEONOTE_NOSPLASH"] = "1"
media = Path(sys.argv[1])
from PySide6.QtCore import QEventLoop, QSettings, QTimer, qVersion  # noqa: E402

s = QSettings("NeoNote", "NeoNote")
for k, v in {"folders": [str(media / "music")], "ui/whats_new": False, "update/mode": "off", "ui/lang": "en"}.items():
    s.setValue(k, v)
s.sync()
import neonote as N  # noqa: E402
from PySide6.QtWidgets import QApplication  # noqa: E402

bad = []
sys.excepthook = lambda *a: (bad.append("exception"), traceback.print_exception(*a))
app = QApplication(["neonote"])
app.setApplicationName("NeoNote")
app.setStyle(N.NeoStyle())


def wait(ms):
    loop = QEventLoop(); QTimer.singleShot(ms, loop.quit); loop.exec()


def check(name, ok, info=""):
    print(("OK     " if ok else "FEHLER ") + name, info, flush=True)
    if not ok:
        bad.append(name)


print("Python", sys.version.split()[0], "| Qt", qVersion(), "| NeoNote", N.APP_VERSION, "| Paket", N.native_package())
import mpv  # noqa: E402
check("mpv", N.mpv_available(), mpv.__file__)
w = N.MainWindow(); w.resize(1200, 720); w.show()
for _ in range(60):
    wait(300)
    if w.local_lib.tracks and not w.scanner:
        break
files = sorted((media / "music").glob("*"))
check("Bibliothek", len(w.local_lib.tracks) == len(files), f"{len(w.local_lib.tracks)} von {len(files)}")
for f in files + sorted((media / "video").glob("*")):
    w.open_files([str(f)]); wait(3500)
    pos, vid = w.player.position(), w.video.has_video
    check(f.name, pos > 800 and vid == (f.parent.name == "video"), f"Position {pos} ms, Video {vid}")
    w.grab().save(f"/tmp/shot-{f.stem}-{f.suffix[1:]}.png")
w.navigate("albums"); wait(500); w.grab().save("/tmp/shot-library.png")
kind = N.native_package()
check("Updater", kind in ("deb", "rpm"))
name = f"neonote_9.9_all.deb" if kind == "deb" else "neonote-9.9-1.noarch.rpm"
info = {"version": "9.9", "url": "", "notes": "", "assets": {name: {"url": "", "size": 1, "digest": ""}}}
check("Update angeboten", w._update_can_install(info))
print("Fehlgeschlagen: " + ", ".join(bad) if bad else "Alles in Ordnung", flush=True)
sys.stdout.flush()
os._exit(1 if bad else 0)
