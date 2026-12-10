English · Deutsch unten

## Download

| System | File |
|---|---|
| **Windows 10/11** | `NeoNote-Setup-1.3.5.exe` – run it and click through the installer. NeoNote 1.1.8 and newer offer this update by itself. |
| **Linux (all distributions)** | `NeoNote-1.3.5-x86_64.flatpak` – open it with a double-click (Discover, GNOME Software) or run `flatpak install --user NeoNote-1.3.5-x86_64.flatpak`. If you installed NeoNote 1.3.4 or newer as a Flatpak, it updates itself (Discover, GNOME Software or `flatpak update`). |
| **Linux (Arch, CachyOS, Manjaro …)** | `neonote-1.3.5-linux-arch.zip` – unpack it and run `./install.sh` in the folder. NeoNote 1.3.2 and newer installed from the Arch zip offer this update by itself. |

> The Flatpak is attached a few minutes after the release is published (it is built automatically). On first launch Windows may show “Windows protected your PC” because the installer isn't signed. Click “More info ▸ Run anyway” to continue.

This release contains everything from the 1.3.4.92 beta plus a few new things – many of them suggested by users. Found a bug? ☰ ▸ “Report a bug…” – by email (no account needed) or on GitHub.

### Improvements
- **Report bugs by email or on GitHub:** after an unexpected exit the crash window now also offers “Send by email” – no GitHub account needed – with version, system and log already filled in. The same window is available anytime under ☰ ▸ “Report a bug…”.
- **Quickly switch the output device:** a round button at the bottom right (next to equalizer and mini player) opens a menu with the system default and your devices (speakers, headphones, digital output …) and switches instantly while playing. Only the devices from the system sound settings are offered – on Windows those of the Windows sound settings, on Linux those of the sound server (PipeWire/PulseAudio) instead of every ALSA variant. Turn it off or choose which devices appear under Settings ▸ System ▸ Audio output. If the chosen device is unplugged, NeoNote plays through the system default and switches back when it returns.
- **Arrange the buttons at the bottom right:** press an icon (info, lyrics, output device, equalizer, mini player) and drag it sideways – it follows the mouse and the others glide out of the way. A normal click works as before; the order is remembered.
- **“Recently played” can be cleared:** a “Clear list” button in the view – in the command bar or, when it is hidden, in the title bar – and in the right-click menu of the navigation entry. Play counts and ratings are kept.
- **Continuing long tracks can be set separately for videos and music:** Settings ▸ Video for videos, Settings ▸ System ▸ Playback for music and audiobooks – so a 50-minute mix can start from the beginning while films still continue.
- **Drag tracks, albums and artists onto the playlist panel:** drop them from the track list, the album or artist view at the exact spot you want – a line shows where they'll land. Files and folders from the file manager work too. Reordering inside the list works as before. *(Idea by Waldi2005 from the Deskmodder forum – thanks!)*
- **Playlist, info and lyrics can be shown independently:** hiding the playlist on the right no longer hides the info and lyrics below it, and the buttons always show what's actually visible.
- **Settings open faster:** the tabs are only laid out when you first click them.
- **Smoother maximizing on KDE:** the album view no longer rearranges itself at every intermediate step, and the blurred background follows immediately.

### Bug fixes
- **Opening a video from the file manager while another one was playing** left the artist-info box (“Unknown artist”) over the picture, and double-clicking for full screen didn't work.
- **WMA files: undoing a tag change or clearing a field no longer fails.**
- **Closing the settings right after opening them no longer causes an error** in the background checks (firewall, audio devices).
- **The playlist panel and the radio list scroll smoothly** – they jumped item by item, and fine mouse wheels or touchpads sometimes didn't scroll at all.
- **The colour circles in Settings ▸ Appearance have smooth edges** – they were drawn jagged.
- **Opening a file from the file manager started it in the middle:** when NeoNote was started that way, the position of the last session's track was applied to the newly opened file. It now starts from the beginning (long videos and audiobooks from 20 minutes still continue where you left off, if continuing is turned on – see above).

---

## Download

| System | Datei |
|---|---|
| **Windows 10/11** | `NeoNote-Setup-1.3.5.exe` – ausführen und durch den Installer klicken. NeoNote ab 1.1.8 bietet dieses Update selbst an. |
| **Linux (alle Distributionen)** | `NeoNote-1.3.5-x86_64.flatpak` – per Doppelklick öffnen (Discover, GNOME Software) oder `flatpak install --user NeoNote-1.3.5-x86_64.flatpak` ausführen. Wer NeoNote ab 1.3.4 als Flatpak installiert hat, bekommt das Update von selbst (Discover, GNOME Software oder `flatpak update`). |
| **Linux (Arch, CachyOS, Manjaro …)** | `neonote-1.3.5-linux-arch.zip` – entpacken und im Ordner `./install.sh` ausführen. NeoNote ab 1.3.2 aus dem Arch-Zip bietet dieses Update selbst an. |

> Das Flatpak wird ein paar Minuten nach der Veröffentlichung angehängt (es wird automatisch gebaut). Beim ersten Start zeigt Windows eventuell „Der Computer wurde durch Windows geschützt“, weil der Installer nicht signiert ist. Auf „Weitere Informationen ▸ Trotzdem ausführen“ klicken.

Diese Version enthält alles aus der Beta 1.3.4.92 und dazu ein paar Neuerungen – viele davon von Nutzern vorgeschlagen. Einen Fehler gefunden? ☰ ▸ „Fehler melden…“ – per E-Mail (ohne Konto) oder auf GitHub.

### Verbesserungen
- **Fehler per E-Mail oder auf GitHub melden:** Nach einem unerwarteten Ende bietet das Absturzfenster jetzt auch „Per E-Mail senden“ an – ohne GitHub-Konto –, mit Version, System und Protokoll schon ausgefüllt. Dasselbe Fenster gibt es jederzeit unter ☰ ▸ „Fehler melden…“.
- **Ausgabegerät schnell wechseln:** Ein runder Button unten rechts (neben Equalizer und Mini-Player) öffnet ein Menü mit dem Systemstandard und deinen Geräten (Lautsprecher, Kopfhörer, Digitalausgang …) und wechselt sofort, auch während der Wiedergabe. Angeboten werden nur die Geräte aus den Soundeinstellungen des Systems – unter Windows die aus den Windows-Soundeinstellungen, unter Linux die des Sound-Servers (PipeWire/PulseAudio) statt jeder ALSA-Variante. Abschalten oder festlegen, welche Geräte erscheinen, unter Einstellungen ▸ System ▸ Audioausgabe. Wird das gewählte Gerät abgesteckt, spielt NeoNote über den Systemstandard und wechselt zurück, sobald es wieder da ist.
- **Buttons unten rechts anordnen:** Ein Symbol (Infos, Songtext, Ausgabegerät, Equalizer, Mini-Player) gedrückt halten und seitlich ziehen – es folgt der Maus, die anderen gleiten zur Seite. Ein normaler Klick funktioniert wie bisher; die Reihenfolge bleibt gespeichert.
- **„Zuletzt gespielt“ lässt sich leeren:** Button „Liste leeren“ in der Ansicht – in der Befehlsleiste oder, wenn sie ausgeblendet ist, oben in der Titelleiste – und im Rechtsklick-Menü des Eintrags in der Navigation. Wiedergabezahlen und Bewertungen bleiben erhalten.
- **Fortsetzen langer Titel getrennt für Videos und Musik:** Einstellungen ▸ Video für Videos, Einstellungen ▸ System ▸ Wiedergabe für Musik und Hörbücher – so beginnt ein 50-Minuten-Mix von vorn, während Filme weiter fortsetzen.
- **Titel, Alben und Interpreten auf die Wiedergabeliste rechts ziehen:** aus der Titelliste, der Alben- oder Interpretenansicht genau an die gewünschte Stelle – eine Linie zeigt, wo sie landen. Dateien und Ordner aus dem Dateimanager gehen auch. Umsortieren innerhalb der Liste funktioniert wie bisher. *(Idee von Waldi2005 aus dem Deskmodder-Forum – danke!)*
- **Wiedergabeliste, Infos und Songtexte lassen sich unabhängig einblenden:** Wer die Liste rechts ausblendet, behält Infos und Songtexte darunter, und die Buttons zeigen immer an, was wirklich sichtbar ist.
- **Einstellungen öffnen schneller:** Die Reiter werden erst beim ersten Anklicken aufgebaut.
- **Flüssigeres Maximieren unter KDE:** Die Albenansicht ordnet sich nicht mehr bei jedem Zwischenschritt neu an, und der unscharfe Hintergrund zieht sofort mit.

### Behobene Fehler
- **Video aus dem Dateimanager öffnen, während schon eines lief:** Das Infofeld („Unbekannter Interpret“) blieb über dem Bild liegen, und Doppelklick für Vollbild ging nicht.
- **WMA-Dateien: Rückgängigmachen einer Tag-Änderung oder Leeren eines Felds schlägt nicht mehr fehl.**
- **Einstellungen gleich nach dem Öffnen wieder schließen löst keinen Fehler mehr aus** bei den Abfragen im Hintergrund (Firewall, Audiogeräte).
- **Wiedergabeliste und Senderliste scrollen weich** – sie sprangen eintragsweise, und feine Mausräder oder Touchpads scrollten teils gar nicht.
- **Die Farbkreise unter Einstellungen ▸ Darstellung haben glatte Ränder** – sie waren stufig gezeichnet.
- **Aus dem Dateimanager geöffnete Titel begannen mittendrin:** Startete NeoNote auf diesem Weg, wurde die Stelle des Titels aus der letzten Sitzung auf die neu geöffnete Datei übertragen. Jetzt beginnt sie von vorn (lange Videos und Hörbücher ab 20 Minuten setzen weiterhin an der letzten Stelle fort, wenn Fortsetzen eingeschaltet ist – siehe oben).
