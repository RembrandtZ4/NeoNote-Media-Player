**Beta / test version** · Deutsch unten

This is a **test version** for everyone who wants to try new features early. It may still contain bugs. The regular version is still [1.3.4](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/latest).

**Download:**
- **Windows 10/11:** `NeoNote-Setup-1.3.4.92.exe` – install over your existing NeoNote, settings and library are kept.
- **Linux (all distributions):** `NeoNote-1.3.4.92-x86_64.flatpak` (attached a few minutes after publishing), or install the beta channel with automatic beta updates: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote-beta.flatpakref`
- **Arch Linux / CachyOS:** `neonote-1.3.4.92-linux-arch.zip` – unpack and run `./install.sh` (or `makepkg -si`).

**Get test versions automatically (Windows, Arch):** Settings ▸ System (or ▸ About) ▸ “Also offer test versions (beta)”.

### Improvements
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

**Beta / Testversion**

Das ist eine **Testversion** für alle, die neue Funktionen früh ausprobieren möchten. Sie kann noch Fehler enthalten. Die reguläre Version ist weiterhin [1.3.4](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/latest).

**Download:**
- **Windows 10/11:** `NeoNote-Setup-1.3.4.92.exe` – einfach über das vorhandene NeoNote installieren, Einstellungen und Bibliothek bleiben erhalten.
- **Linux (alle Distributionen):** `NeoNote-1.3.4.92-x86_64.flatpak` (wird ein paar Minuten nach der Veröffentlichung angehängt), oder den Beta-Kanal mit automatischen Beta-Updates installieren: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote-beta.flatpakref`
- **Arch Linux / CachyOS:** `neonote-1.3.4.92-linux-arch.zip` – entpacken und `./install.sh` (oder `makepkg -si`) ausführen.

**Testversionen automatisch erhalten (Windows, Arch):** Einstellungen ▸ System (oder ▸ Über) ▸ „Auch Testversionen (Beta) anbieten“.

### Verbesserungen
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
