English · Deutsch unten

## Download

| System | File |
|---|---|
| **Windows 10/11** | `NeoNote-Setup-1.4.exe` – run it and click through the installer. NeoNote 1.1.8 and newer offer this update by itself. |
| **Linux (all distributions)** | `NeoNote-1.4-x86_64.flatpak` – open it with a double-click (Discover, GNOME Software) or run `flatpak install --user NeoNote-1.4-x86_64.flatpak`. If you installed NeoNote 1.3.4 or newer as a Flatpak, it updates itself (Discover, GNOME Software or `flatpak update`). |
| **Linux (Arch, CachyOS, Manjaro …)** | `neonote-1.4-linux-arch.zip` – unpack it and run `./install.sh` in the folder. NeoNote 1.3.2 and newer installed from the Arch zip offer this update by itself. |

> The Flatpak is attached a few minutes after the release is published (it is built automatically). On first launch Windows may show “Windows protected your PC” because the installer isn't signed. Click “More info ▸ Run anyway” to continue.
>
> **Using the Flatpak beta channel?** It only receives test versions. To switch to 1.4: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote.flatpakref` – settings and library are kept.

Found a bug? ☰ ▸ “Report a bug…” – by email (no account needed) or on GitHub. The complete list is in the [changelog](https://github.com/RembrandtZ4/NeoNote-Media-Player/blob/main/CHANGELOG.md).

<details><summary>Known limitations</summary>

- **Direct video output** is not available under pure Wayland (NeoNote normally runs via XWayland, where it works).
- **Windows:** while maximizing or restoring the window, the blur briefly disappears – Windows doesn't draw it during its own animation.

</details>

### New features
- **Listening statistics and an animated year in review:** a new “Statistics” entry in the library shows listening time, top artists, tracks and albums with covers, and charts by month and time of day. “Year in review” turns it into animated cards to click through. The listening history stays on your computer and can be turned off under Settings ▸ Features.
- **Visualizations in “Now playing”:** ring around the cover, aurora, particles and wave ribbon, plus three effects on the graphics card – light tunnel, liquid and kaleidoscope – in addition to bars and waves. They take their colours from the album cover and react to bass and beat.
- **Album cover as background:** the current cover, blurred, behind the glass – or your own picture, with adjustable blur and darkening (Settings ▸ Appearance ▸ Background image).
- **Customise “Now playing”:** cover size and shape, reflection, lyrics and info left or right of the cover. Info and lyrics can now be shown at the same time.
- **Calculate ReplayGain:** NeoNote measures the loudness of your music and writes the values into the files, so everything plays equally loud – also in other players. Existing values stay untouched, and files are written safely via a copy.
- **Deezer as a fallback for tags and covers:** if MusicBrainz is busy, unreachable or finds nothing, NeoNote asks Deezer. After searching several albums, a window shows what was found for each one and from which source. Can be switched off under Settings ▸ Online information.
- **Tidy up your files:** the album search can rename and organize the files right afterwards (with a preview), the new placeholder {trackartist} adds the artist only where it helps, and titles like “Artist - Title (site.com)” are cleaned up.
- **“Library check” finds inconsistent disc numbers** and aligns them with one click.
- **Smoother video on older computers:** a performance mode that switches on by itself when a video stutters, and a direct video output for very old graphics cards (Settings ▸ Video). On a GeForce GT 610, Full HD now plays without dropped frames.
- **Show or hide the buttons at the bottom right** individually, and spectrum bars at the bottom left with a click on the small picture next to the title.

### Faster
- **Start:** noticeably faster – on the test computers around 1.3 instead of 3.5 seconds on Linux and around 2.2 instead of 4 seconds on Windows.
- **Close:** the window disappears immediately.
- **“Open file location”** no longer freezes NeoNote on Linux while the file manager is starting.

### Bug fixes
- **Linux: videos could be upside down with Mesa graphics drivers** (virtual machines, possibly also AMD and Intel graphics).
- **Windows: “Open with NeoNote” brings the window to the front** – it often stayed behind Explorer.
- **Sharper covers:** stored at up to 800 pixels instead of 400 and loaded at the real pixel size with display scaling. Existing covers are re-read once in the background.
- **No video after a restart:** if a video was playing when you closed NeoNote, pressing play no longer drops you into the middle of the film.
- **Renaming the track that is playing:** it was skipped silently. Now it is renamed as soon as another track plays.
- **Online search shows the reason** when it stops, instead of always saying “no connection”.
- **No false safe mode** when NeoNote is restarted quickly.
- **Sliders** can be clicked anywhere, the **settings and log windows** can be minimized and maximized, and the second close button next to the system title bar is gone.

---

## Download

| System | Datei |
|---|---|
| **Windows 10/11** | `NeoNote-Setup-1.4.exe` – ausführen und durch den Installer klicken. NeoNote ab 1.1.8 bietet dieses Update selbst an. |
| **Linux (alle Distributionen)** | `NeoNote-1.4-x86_64.flatpak` – per Doppelklick öffnen (Discover, GNOME Software) oder `flatpak install --user NeoNote-1.4-x86_64.flatpak` ausführen. Wer NeoNote ab 1.3.4 als Flatpak installiert hat, bekommt das Update von selbst (Discover, GNOME Software oder `flatpak update`). |
| **Linux (Arch, CachyOS, Manjaro …)** | `neonote-1.4-linux-arch.zip` – entpacken und im Ordner `./install.sh` ausführen. NeoNote ab 1.3.2 aus dem Arch-Zip bietet dieses Update selbst an. |

> Das Flatpak wird ein paar Minuten nach der Veröffentlichung angehängt (es wird automatisch gebaut). Beim ersten Start zeigt Windows eventuell „Der Computer wurde durch Windows geschützt“, weil der Installer nicht signiert ist. Auf „Weitere Informationen ▸ Trotzdem ausführen“ klicken.
>
> **Flatpak aus dem Beta-Kanal?** Der bekommt nur Testversionen. So wechselst du auf 1.4: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote.flatpakref` – Einstellungen und Bibliothek bleiben erhalten.

Einen Fehler gefunden? ☰ ▸ „Fehler melden…“ – per E-Mail (ohne Konto) oder auf GitHub. Die vollständige Liste steht im [Changelog](https://github.com/RembrandtZ4/NeoNote-Media-Player/blob/main/CHANGELOG.de.md).

<details><summary>Bekannte Einschränkungen</summary>

- Die **direkte Videoausgabe** gibt es unter reinem Wayland nicht (NeoNote läuft normalerweise über XWayland, dort geht sie).
- **Windows:** Beim Maximieren und Wiederherstellen verschwindet die Unschärfe kurz – Windows zeichnet sie während seiner eigenen Animation nicht.

</details>

### Neue Funktionen
- **Hörstatistik und animierter Jahresrückblick:** Der neue Eintrag „Statistik“ in der Bibliothek zeigt Hörzeit, Top-Interpreten, -Titel und -Alben mit Covern sowie Diagramme nach Monat und Tageszeit. Der „Jahresrückblick“ macht daraus animierte Karten zum Durchklicken. Der Verlauf bleibt auf deinem Rechner und lässt sich unter Einstellungen ▸ Funktionen abschalten.
- **Visualisierungen in „Wird gespielt“:** Ring ums Cover, Aurora, Partikel und Wellenband, dazu drei Effekte auf der Grafikkarte – Lichttunnel, Flüssigkeit und Kaleidoskop – neben Balken und Wellen. Sie nehmen ihre Farben aus dem Albumcover und reagieren auf Bass und Takt.
- **Albumcover als Hintergrund:** das aktuelle Cover weichgezeichnet hinter dem Glas – oder ein eigenes Bild, mit einstellbarer Unschärfe und Abdunklung (Einstellungen ▸ Darstellung ▸ Hintergrundbild).
- **„Wird gespielt“ gestalten:** Größe und Form des Covers, Spiegelung, Songtext und Infos links oder rechts vom Cover. Infos und Songtext lassen sich jetzt gleichzeitig anzeigen.
- **ReplayGain berechnen:** NeoNote misst die Lautheit deiner Musik und schreibt die Werte in die Dateien, damit alles gleich laut klingt – auch in anderen Playern. Vorhandene Werte bleiben unangetastet, geschrieben wird sicher über eine Kopie.
- **Deezer als Ausweichquelle für Tags und Cover:** Ist MusicBrainz ausgelastet, nicht erreichbar oder findet nichts, fragt NeoNote bei Deezer nach. Nach der Suche für mehrere Alben zeigt ein Fenster, was je Album gefunden wurde und woher. Abschaltbar unter Einstellungen ▸ Online-Informationen.
- **Dateien aufräumen:** Die Albumsuche kann die Dateien gleich danach umbenennen und einsortieren (mit Vorschau), der neue Platzhalter {trackartist} setzt den Interpreten nur dort ein, wo er hilft, und Titel wie „Interpret - Titel (seite.com)“ werden bereinigt.
- **„Bibliothek prüfen“ findet uneinheitliche CD-Nummern** und gleicht sie mit einem Klick an.
- **Flüssigere Videos auf älteren Rechnern:** ein Performance-Modus, der sich von selbst einschaltet, wenn ein Video ruckelt, und eine direkte Videoausgabe für sehr alte Grafikkarten (Einstellungen ▸ Video). Auf einer GeForce GT 610 läuft Full HD jetzt ohne verworfene Bilder.
- **Buttons unten rechts einzeln ein- und ausblenden**, und Spektrumbalken unten links mit einem Klick auf das kleine Bild neben dem Titel.

### Schneller
- **Start:** spürbar schneller – auf den Testrechnern unter Linux rund 1,3 statt 3,5 Sekunden, unter Windows rund 2,2 statt 4 Sekunden.
- **Beenden:** Das Fenster verschwindet sofort.
- **„Dateispeicherort öffnen“** friert NeoNote unter Linux nicht mehr ein, während der Dateimanager startet.

### Behobene Fehler
- **Linux: Videos konnten mit Mesa-Grafiktreibern auf dem Kopf stehen** (virtuelle Maschinen, möglicherweise auch AMD- und Intel-Grafik).
- **Windows: „Öffnen mit NeoNote“ holt das Fenster nach vorn** – es blieb oft hinter dem Explorer.
- **Schärfere Cover:** gespeichert mit bis zu 800 statt 400 Pixeln und bei Bildschirmskalierung in echter Pixelgröße geladen. Vorhandene Cover werden einmal im Hintergrund neu eingelesen.
- **Kein Video nach dem Neustart:** Lief beim Schließen ein Video, landest du beim Drücken auf Play nicht mehr mitten im Film.
- **Umbenennen des laufenden Titels:** Er wurde stillschweigend ausgelassen. Jetzt wird er umbenannt, sobald ein anderer Titel spielt.
- **Die Online-Suche nennt den Grund,** wenn sie abbricht, statt immer nur „keine Verbindung“ zu melden.
- **Kein falscher sicherer Modus,** wenn NeoNote schnell neu gestartet wird.
- **Regler** lassen sich an jeder Stelle anklicken, **Einstellungen und Protokoll** minimieren und maximieren, und der zweite Schließen-Button neben der Titelleiste des Systems ist weg.
