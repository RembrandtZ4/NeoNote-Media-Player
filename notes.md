**Beta / test version** · Deutsch unten

This is the **first test version of NeoNote 1.4** for everyone who wants to try the new features early. It may still contain bugs. The regular version is still [1.3.5](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/latest).

**Download:**
- **Windows 10/11:** `NeoNote-Setup-1.3.5.90.exe` – install over your existing NeoNote, settings and library are kept.
- **Linux (all distributions):** `NeoNote-1.3.5.90-x86_64.flatpak` (attached a few minutes after publishing), or install the beta channel with automatic beta updates: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote-beta.flatpakref`
- **Arch Linux / CachyOS:** `neonote-1.3.5.90-linux-arch.zip` – unpack and run `makepkg -si` in the folder.

**Get test versions automatically (Windows, Arch):** Settings ▸ System (or ▸ About) ▸ “Also offer test versions (beta)”.

### New in 1.4
- **Listening statistics and an animated year in review:** a new “Statistics” entry in the library shows listening time, top artists, tracks and albums with covers, and charts by month and time of day – per year, for the last 30 days or all time (all time also works retroactively from your play counts). “Year in review” turns it into animated cards to click through: listening time, artist and song of the year, favourite month, your listening type and genres, over blurred covers. The listening history stays on your computer and can be turned off under Settings ▸ Features.
- **Visualizations in “Now playing”:** nine styles – spectrum bars, waves, ring around the cover, aurora, particles and wave ribbon, plus three effects on the graphics card: light tunnel, liquid and kaleidoscope. All of them take their colours from the album cover, react to bass and beat, and run at 60 frames per second. Choose them under Settings ▸ Appearance or by right-clicking in “Now playing”.
- **Album cover as background:** the current cover, blurred, behind the glass instead of the desktop, fading into the next one on track change – or your own picture, with adjustable blur and darkening (Settings ▸ Appearance ▸ Background image).
- **Customise “Now playing”:** cover size and shape (square, rounded, round), reflection, lyrics and info left or right of the cover. Info and lyrics can now also be shown at the same time.
- **Calculate ReplayGain:** NeoNote measures the loudness of your music and writes the ReplayGain values into the files, so everything plays equally loud – also in other players. Right-click an album or artist ▸ ReplayGain, or “Calculate missing” in the equalizer for the whole library. Existing values stay untouched, and files are written safely via a copy.
- **Show or hide the buttons at the bottom right** individually – right-click them or go to Settings ▸ Appearance.
- **Smoother video on older computers:** a new performance mode (Settings ▸ Video ▸ Picture quality) that switches on by itself when a video stutters.
- **Spectrum bars at the bottom left:** a click on the small picture next to the title switches between cover, waveform and spectrum.
- **No video after a restart:** if a video was playing when you closed NeoNote, just pressing play no longer drops you into the middle of the film. Double-clicking the video in the library still resumes it.

### Bug fixes
- **Windows: “Open with NeoNote” brings the window to the front** – it often only lit up in the taskbar and stayed behind Explorer.
- **Sharper covers:** covers are stored at up to 800 pixels instead of 400 and loaded at the real pixel size with display scaling. Existing covers are re-read once in the background.
- **Sliders:** a click anywhere on a slider moves the handle there, and you can keep dragging.
- **Log, “Report a bug” and equalizer** open centred over NeoNote and have minimize and maximize buttons.

### Known limitations
- On **very old graphics cards** (e.g. GeForce GT 610), Full HD videos can still stutter even in performance mode. A direct video output like VLC's is planned for the next beta.
- **Windows:** while maximizing or restoring the window, the blur briefly disappears – Windows doesn't draw it during its own animation.

---

**Beta / Testversion**

Das ist die **erste Testversion von NeoNote 1.4** für alle, die die Neuerungen früh ausprobieren möchten. Sie kann noch Fehler enthalten. Die reguläre Version bleibt vorerst [1.3.5](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/latest).

**Download:**
- **Windows 10/11:** `NeoNote-Setup-1.3.5.90.exe` – einfach über das vorhandene NeoNote installieren, Einstellungen und Bibliothek bleiben erhalten.
- **Linux (alle Distributionen):** `NeoNote-1.3.5.90-x86_64.flatpak` (wird wenige Minuten nach der Veröffentlichung angehängt) oder den Beta-Kanal mit automatischen Beta-Updates installieren: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote-beta.flatpakref`
- **Arch Linux / CachyOS:** `neonote-1.3.5.90-linux-arch.zip` – entpacken und im Ordner `makepkg -si` ausführen.

**Testversionen automatisch bekommen (Windows, Arch):** Einstellungen ▸ System (bzw. ▸ Über) ▸ „Auch Testversionen (Beta) anbieten“.

### Neu in 1.4
- **Hörstatistik und animierter Jahresrückblick:** Der neue Eintrag „Statistik“ in der Bibliothek zeigt Hörzeit, Top-Interpreten, -Titel und -Alben mit Covern sowie Diagramme nach Monat und Tageszeit – pro Jahr, für die letzten 30 Tage oder gesamt (gesamt funktioniert dank der Wiedergabezahlen auch rückwirkend). „Jahresrückblick“ macht daraus animierte Karten zum Durchklicken: Hörzeit, Interpret und Song des Jahres, Lieblingsmonat, dein Hörtyp und deine Genres, über weichgezeichneten Covern. Der Hörverlauf bleibt auf deinem Rechner und lässt sich unter Einstellungen ▸ Funktionen abschalten.
- **Visualisierungen in „Wird gespielt“:** neun Stile – Spektrum-Balken, Wellen, Ring ums Cover, Aurora, Partikel und Wellenband, dazu drei Effekte auf der Grafikkarte: Lichttunnel, Flüssigkeit und Kaleidoskop. Alle nehmen ihre Farben aus dem Albumcover, reagieren auf Bass und Takt und laufen mit 60 Bildern pro Sekunde. Auswählen unter Einstellungen ▸ Darstellung oder per Rechtsklick in „Wird gespielt“.
- **Albumcover als Hintergrund:** das aktuelle Cover weichgezeichnet hinter dem Glas statt des Desktops, beim Titelwechsel weich überblendet – oder ein eigenes Bild, mit einstellbarer Unschärfe und Abdunklung (Einstellungen ▸ Darstellung ▸ Hintergrundbild).
- **„Wird gespielt“ gestalten:** Größe und Form des Covers (eckig, abgerundet, rund), Spiegelung, Songtext und Infos links oder rechts vom Cover. Infos und Songtext lassen sich jetzt auch gleichzeitig anzeigen.
- **ReplayGain berechnen:** NeoNote misst die Lautheit deiner Musik und schreibt die ReplayGain-Werte in die Dateien, damit alles gleich laut klingt – auch in anderen Playern. Rechtsklick auf ein Album oder einen Interpreten ▸ ReplayGain, oder im Equalizer „Fehlende berechnen“ für die ganze Bibliothek. Vorhandene Werte bleiben unangetastet, geschrieben wird sicher über eine Kopie.
- **Buttons unten rechts einzeln ein- und ausblenden** – per Rechtsklick auf die Buttons oder unter Einstellungen ▸ Darstellung.
- **Flüssigeres Video auf älteren Rechnern:** ein neuer Performance-Modus (Einstellungen ▸ Video ▸ Bildqualität), der sich von selbst einschaltet, wenn ein Video ruckelt.
- **Spektrum-Balken unten links:** Ein Klick auf das kleine Bild neben dem Titel wechselt zwischen Cover, Wellenform und Spektrum.
- **Kein Video mehr nach dem Neustart:** Lief beim Schließen ein Video, landet man mit „Abspielen“ nicht mehr mitten im Film. Ein Doppelklick auf das Video in der Bibliothek setzt es weiterhin fort.

### Behobene Fehler
- **Windows: „Öffnen mit NeoNote“ holt das Fenster nach vorn** – es ging oft nur in der Taskleiste auf und blieb hinter dem Explorer.
- **Schärfere Cover:** Cover werden mit bis zu 800 statt 400 Pixeln gespeichert und bei Bildschirmskalierung in echter Pixelgröße geladen. Vorhandene Cover werden einmal im Hintergrund neu eingelesen.
- **Regler:** Ein Klick irgendwo auf einen Regler setzt ihn dorthin, und man kann direkt weiterziehen.
- **Protokoll, „Fehler melden“ und Equalizer** öffnen mittig über NeoNote und haben Buttons zum Minimieren und Maximieren.

### Bekannte Einschränkungen
- Auf **sehr alten Grafikkarten** (z. B. GeForce GT 610) können Full-HD-Videos auch im Performance-Modus noch ruckeln. Eine direkte Videoausgabe wie bei VLC ist für die nächste Beta geplant.
- **Windows:** Beim Maximieren und Wiederherstellen verschwindet die Unschärfe kurz – Windows zeichnet sie während seiner eigenen Animation nicht.
