English · Deutsch unten

## Download

| System | File |
|---|---|
| **Windows 10/11** | `NeoNote-Setup-1.4.1.exe` – run it and click through the installer. NeoNote 1.1.8 and newer offer this update by itself. |
| **Linux (all distributions)** | `NeoNote-1.4.1-x86_64.flatpak` – open it with a double-click (Discover, GNOME Software) or run `flatpak install --user NeoNote-1.4.1-x86_64.flatpak`. If you installed NeoNote 1.3.4 or newer as a Flatpak, it updates itself (Discover, GNOME Software or `flatpak update`). |
| **Linux (Arch, CachyOS, Manjaro …)** | `neonote-1.4.1-linux-arch.zip` – unpack it and run `./install.sh` in the folder. NeoNote 1.3.2 and newer installed from the Arch zip offer this update by itself. |
| **Debian 13, Ubuntu 26.04 or newer** | `neonote_1.4.1_all.deb` – run `sudo apt install ./neonote_1.4.1_all.deb` in the download folder. |
| **Fedora 43 or newer** | `neonote-1.4.1-1.noarch.rpm` – run `sudo dnf install ./neonote-1.4.1-1.noarch.rpm` in the download folder. |

> The Flatpak is attached a few minutes after the release is published (it is built automatically). On first launch Windows may show “Windows protected your PC” because the installer isn't signed. Click “More info ▸ Run anyway” to continue.
>
> **Using the Flatpak beta channel?** It only receives test versions. To switch to 1.4.1: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote.flatpakref` – settings and library are kept.

Found a bug? ☰ ▸ “Report a bug…” – by email (no account needed) or on GitHub. The complete list is in the [changelog](https://github.com/RembrandtZ4/NeoNote-Media-Player/blob/main/CHANGELOG.md).

<details><summary>Known limitations</summary>

- **Direct video output** is not available under pure Wayland (NeoNote normally runs via XWayland, where it works).
- **Windows:** while maximizing or restoring the window, the blur briefly disappears – Windows doesn't draw it during its own animation.

</details>

### New features
- **.deb and .rpm packages** for Debian, Ubuntu and Fedora. Installed this way, NeoNote downloads new versions itself and installs them on request.
- **Update right from the settings:** when a new version is found, “Update now” and “What's new?” appear right below “Check for updates” (Settings ▸ System and About), with progress. Until now they were only in the bar at the top of the main window.
- **Interface size:** Settings ▸ Appearance ▸ Interface size scales all of NeoNote evenly, from 80 to 150 %, on top of the system's scaling. It applies after a restart. Safe mode always starts at 100 %.
- **Custom keyboard shortcuts:** ☰ ▸ Keyboard shortcuts… lists all shortcuts and lets you change, remove or reset them. New actions you can assign: stop, volume up and down, mute, shuffle, repeat and settings. Tooltips and menus show your own shortcuts.
- **Read long file paths in full:** “Check library” and the rename preview no longer cut them off. If one doesn't fit, a scroll bar appears at the bottom.

### Bug fixes
- **Mini player:** the play button is no longer cut off at the bottom and previous/next keep their size. This was most visible with a larger system font, e.g. on GNOME.
- **Covers in mixed folders:** if several albums share a folder, an album without its own cover no longer gets a picture that belongs to another one. Pictures named after the album are still used.
- **Artist info:** when MusicBrainz is overloaded, it no longer loads for minutes – NeoNote shows the Wikipedia article instead. Artists with similar names are no longer mixed up, and if several share the same name, the albums in your collection decide.
- **Check library, duplicates:** tracks with the same name on different CDs of one album (e.g. “Intro” on CD 1 and CD 2) are no longer reported as duplicates. The check boxes in the lists no longer touch each other.
- **Small windows:** the path at the top is shortened to “… › Album” instead of being cut off, the internet radio buttons move below each other, and messages in “Now playing” wrap.
- **Long names** in headings, the playlist header, dialog titles and at the bottom left now end in “…” instead of being cut off.
- **Videos** no longer show “Unknown artist”.
- **Light theme:** the icon for clearing the search is visible.
- **Lyrics with the light tunnel, liquid and kaleidoscope:** these visualizations covered the lyrics completely. The text now sits on top, on a softly darkened background.
- **Aurora with lyrics or artist info:** the veils now fade out softly instead of ending in a hard edge.
- **Window corners at fractional scaling such as 125 %:** fine lines in the rounded corners are gone (Linux).
- **Year in review:** rounded corners like the rest of the window (Linux).
- **“What's new” window:** sections titled “New in 1.x” are now recognized, so no new features are left out.
- **Restarting from the settings:** the new instance now waits until the old one has saved everything.

---

## Download

| System | Datei |
|---|---|
| **Windows 10/11** | `NeoNote-Setup-1.4.1.exe` – ausführen und durch den Installer klicken. NeoNote ab 1.1.8 bietet dieses Update selbst an. |
| **Linux (alle Distributionen)** | `NeoNote-1.4.1-x86_64.flatpak` – per Doppelklick öffnen (Discover, GNOME Software) oder `flatpak install --user NeoNote-1.4.1-x86_64.flatpak` ausführen. Wer NeoNote ab 1.3.4 als Flatpak installiert hat, bekommt das Update von selbst (Discover, GNOME Software oder `flatpak update`). |
| **Linux (Arch, CachyOS, Manjaro …)** | `neonote-1.4.1-linux-arch.zip` – entpacken und im Ordner `./install.sh` ausführen. NeoNote ab 1.3.2 aus dem Arch-Zip bietet dieses Update selbst an. |
| **Debian 13, Ubuntu ab 26.04** | `neonote_1.4.1_all.deb` – im Download-Ordner `sudo apt install ./neonote_1.4.1_all.deb` ausführen. |
| **Fedora ab 43** | `neonote-1.4.1-1.noarch.rpm` – im Download-Ordner `sudo dnf install ./neonote-1.4.1-1.noarch.rpm` ausführen. |

> Das Flatpak wird ein paar Minuten nach der Veröffentlichung angehängt (es wird automatisch gebaut). Beim ersten Start zeigt Windows eventuell „Der Computer wurde durch Windows geschützt“, weil der Installer nicht signiert ist. Auf „Weitere Informationen ▸ Trotzdem ausführen“ klicken.
>
> **Flatpak aus dem Beta-Kanal?** Der bekommt nur Testversionen. So wechselst du auf 1.4.1: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote.flatpakref` – Einstellungen und Bibliothek bleiben erhalten.

Einen Fehler gefunden? ☰ ▸ „Fehler melden…“ – per E-Mail (ohne Konto) oder auf GitHub. Die vollständige Liste steht im [Changelog](https://github.com/RembrandtZ4/NeoNote-Media-Player/blob/main/CHANGELOG.de.md).

<details><summary>Bekannte Einschränkungen</summary>

- Die **direkte Videoausgabe** gibt es unter reinem Wayland nicht (NeoNote läuft normalerweise über XWayland, dort geht sie).
- **Windows:** Beim Maximieren und Wiederherstellen verschwindet die Unschärfe kurz – Windows zeichnet sie während seiner eigenen Animation nicht.

</details>

### Neue Funktionen
- **.deb- und .rpm-Paket** für Debian, Ubuntu und Fedora. So installiert, lädt NeoNote neue Versionen selbst und installiert sie auf Wunsch.
- **Direkt aus den Einstellungen aktualisieren:** Ist eine neue Version da, erscheinen „Jetzt aktualisieren“ und „Was ist neu?“ direkt unter „Nach Updates suchen“ (Einstellungen ▸ System und „Über“), mit Fortschritt. Bisher gab es sie nur in der Leiste oben im Hauptfenster.
- **Größe der Oberfläche:** Einstellungen ▸ Darstellung ▸ Größe der Oberfläche skaliert ganz NeoNote gleichmäßig von 80 bis 150 %, zusätzlich zur Skalierung des Systems. Gilt nach einem Neustart. Der sichere Modus startet immer mit 100 %.
- **Eigene Tastenkürzel:** ☰ ▸ Tastenkürzel… zeigt alle Kürzel und lässt dich sie ändern, entfernen oder zurücksetzen. Neu belegbar sind Stopp, Lauter, Leiser, Stumm, Zufall, Wiederholen und Einstellungen. Tooltips und Menüs zeigen deine eigenen Kürzel.
- **Lange Dateipfade ganz lesen:** „Bibliothek prüfen“ und die Vorschau beim Umbenennen schneiden sie nicht mehr ab. Passt einer nicht in die Breite, erscheint unten ein Scrollbalken.

### Behobene Fehler
- **Mini-Player:** Der Play-Button wird unten nicht mehr angeschnitten, und Vor/Zurück behalten ihre Größe. Am deutlichsten war das bei größerer Systemschrift, z. B. unter GNOME.
- **Cover in gemischten Ordnern:** Liegen mehrere Alben in einem Ordner, bekommt ein Album ohne eigenes Cover nicht mehr das Bild eines anderen. Nach dem Album benannte Bilder werden weiterhin genommen.
- **Infos zum Interpreten:** Ist MusicBrainz überlastet, laden sie nicht mehr minutenlang – NeoNote zeigt dann den Wikipedia-Artikel. Ähnlich heißende Interpreten werden nicht mehr verwechselt, und bei gleichem Namen entscheiden die Alben aus deiner Sammlung.
- **Bibliothek prüfen, doppelte Titel:** Gleichnamige Titel auf verschiedenen CDs eines Albums (z. B. „Intro“ auf CD 1 und CD 2) gelten nicht mehr als doppelt. Die Häkchen in den Listen stoßen nicht mehr aneinander.
- **Kleine Fenster:** Der Pfad oben wird zu „… › Album“ gekürzt statt abgeschnitten, die Buttons beim Internetradio rutschen untereinander, und Meldungen in „Wird gespielt“ brechen um.
- **Lange Namen** in Überschriften, über der Wiedergabeliste, in Dialogtiteln und unten links enden jetzt mit „…“ statt abgeschnitten zu sein.
- **Videos** zeigen nicht mehr „Unbekannter Interpret“.
- **Helles Design:** Das Symbol zum Leeren der Suche ist sichtbar.
- **Songtext bei Lichttunnel, Flüssigkeit und Kaleidoskop:** Diese Visualisierungen haben den Songtext komplett verdeckt. Er liegt jetzt darüber, auf weich abgedunkeltem Hintergrund.
- **Aurora mit Songtext oder Infos:** Die Schleier laufen jetzt weich aus, statt mit einer harten Kante zu enden.
- **Fensterecken bei krummer Skalierung wie 125 %:** Die feinen Linien in den runden Ecken sind weg (Linux).
- **Jahresrückblick:** runde Ecken wie beim restlichen Fenster (Linux).
- **Fenster „Was ist neu?“:** Abschnitte mit der Überschrift „Neu in 1.x“ werden jetzt erkannt, sodass keine Neuerung fehlt.
- **Neustart aus den Einstellungen:** Die neue Instanz wartet jetzt, bis die alte alles gespeichert hat.
