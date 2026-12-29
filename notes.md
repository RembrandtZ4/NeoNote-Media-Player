**Beta / test version** · Deutsch unten

This is the **first test version of NeoNote 1.5** for everyone who wants to try the new features early. It may still contain bugs. The regular version is still [1.4.1](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/latest).

**Download:**
- **Windows 10/11:** `NeoNote-Setup-1.4.1.93.exe` – install over your existing NeoNote, settings and library are kept.
- **Linux (all distributions):** `NeoNote-1.4.1.93-x86_64.flatpak` (attached a few minutes after publishing), or install the beta channel with automatic beta updates: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote-beta.flatpakref`
- **Arch Linux / CachyOS:** `neonote-1.4.1.93-linux-arch.zip` – unpack and run `makepkg -si` in the folder.
- **Debian 13, Ubuntu 26.04 or newer:** `sudo apt install ./neonote_1.4.1.93_all.deb`
- **Fedora 43 or newer:** `sudo dnf install ./neonote-1.4.1.93-1.noarch.rpm`

**Get test versions automatically (Windows, Arch, .deb, .rpm):** Settings ▸ System (or ▸ About) ▸ “Also offer test versions (beta)”.

**Please try in particular:** the new settings page (is everything still set correctly after a restart?), the equalizer while music is playing, and the mini player on several monitors or with display scaling. Reports are welcome as an [issue](https://github.com/RembrandtZ4/NeoNote-Media-Player/issues) or by email to bugs@neonote.freemansfreedomfiles.de.

### New in 1.5
- **Settings inside the player:** they now open as a page in the main window, with tabs at the top, one card per setting and switches instead of check boxes. Every change is saved right away, and the player stays usable meanwhile. In “Now playing” they still open in a separate window.
- **New “Sound” tab:** equalizer, equal loudness (ReplayGain), transitions, output device and speed in one place. The small equalizer window stays and always shows the same state.
- **Better equalizer:** 10 or 31 bands, plus a curve showing the overall sound. You can save your own presets under a name. The sliders move in steps of 0.5 dB, and a double-click sets them to 0. Neighboring bands no longer boost each other, so the built-in presets sound a little more subtle.
- **Collapsible navigation:** the button at the top left (or Ctrl+B) reduces the navigation to a narrow bar with icons, which grow smoothly. Names appear as tooltips; playlists, automatic lists and Jellyfin open as a small menu. The width is remembered, and the default stays wide.
- **Mini player with three views:** besides the slim bar there is now a large cover with synced lyrics and a view with just the cover, both in the colors of the cover. The controls appear when the mouse is over it, and you resize it by dragging the edges. Switch with a right-click or under Settings ▸ Appearance. NeoNote remembers the view, size and position.
- **Covers from Windows Media Player:** its `AlbumArt_{…}.jpg` pictures are matched by the album ID in the music files. Even in folders with many albums, every track gets the right cover. Covers mixed up by earlier versions are corrected once in the background.
- **Rename after searching several albums:** the result window now offers to rename and organize the files right away, with a preview.
- **New pattern for renaming:** folder “Artist - Album”, files “No. - Artist - Title”.
- **More synced lyrics:** when LRCLIB first returns plain lyrics, NeoNote now also looks for a version with timestamps. If there is none, the mini player highlights the approximate position.
- **Update check right after installation:** if you happened to install an older setup file, NeoNote offers the latest version right after the first start instead of the next day.

### Bug fixes
- **MP4 videos without tags** no longer show “Unknown artist”.
- **Renaming files without a title tag** also removes additions such as “(site.com)”.
- **Countries in the artist info** appear in the interface language.
- **Quitting from the system tray** also closes NeoNote completely when the main window is hidden.
- **No more crackling when adjusting the equalizer:** the sliders now act smoothly on the playing music.
- **“Now playing” stays in front,** even when the library finishes updating in the background.

---

**Beta / Testversion**

Das ist die **erste Testversion von NeoNote 1.5** für alle, die die Neuerungen früh ausprobieren möchten. Sie kann noch Fehler enthalten. Die reguläre Version bleibt vorerst [1.4.1](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/latest).

**Download:**
- **Windows 10/11:** `NeoNote-Setup-1.4.1.93.exe` – einfach über das vorhandene NeoNote installieren, Einstellungen und Bibliothek bleiben erhalten.
- **Linux (alle Distributionen):** `NeoNote-1.4.1.93-x86_64.flatpak` (wird wenige Minuten nach der Veröffentlichung angehängt) oder den Beta-Kanal mit automatischen Beta-Updates installieren: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote-beta.flatpakref`
- **Arch Linux / CachyOS:** `neonote-1.4.1.93-linux-arch.zip` – entpacken und im Ordner `makepkg -si` ausführen.
- **Debian 13, Ubuntu ab 26.04:** `sudo apt install ./neonote_1.4.1.93_all.deb`
- **Fedora ab 43:** `sudo dnf install ./neonote-1.4.1.93-1.noarch.rpm`

**Testversionen automatisch bekommen (Windows, Arch, .deb, .rpm):** Einstellungen ▸ System (bzw. ▸ Über) ▸ „Auch Testversionen (Beta) anbieten“.

**Bitte vor allem ausprobieren:** die neue Einstellungsseite (stimmt nach einem Neustart noch alles?), den Equalizer bei laufender Musik und den Mini-Player auf mehreren Bildschirmen oder mit Bildschirmskalierung. Rückmeldungen gern als [Issue](https://github.com/RembrandtZ4/NeoNote-Media-Player/issues) oder per E-Mail an bugs@neonote.freemansfreedomfiles.de.

### Neu in 1.5
- **Einstellungen im Player:** Sie öffnen sich jetzt als Seite im Hauptfenster, mit Reitern oben, einer Karte je Einstellung und Schaltern statt Häkchen. Jede Änderung wird sofort gespeichert, der Player bleibt dabei bedienbar. In „Wird gespielt“ öffnen sie sich weiterhin in einem eigenen Fenster.
- **Neuer Reiter „Klang“:** Equalizer, gleiche Lautstärke (ReplayGain), Übergänge, Ausgabegerät und Geschwindigkeit an einem Ort. Das kleine Equalizer-Fenster bleibt und zeigt immer denselben Stand.
- **Besserer Equalizer:** 10 oder 31 Bänder, dazu eine Kurve, die den Gesamtklang zeigt. Eigene Voreinstellungen speicherst du unter einem Namen. Die Regler gehen in Schritten von 0,5 dB, ein Doppelklick setzt sie auf 0. Benachbarte Bänder verstärken sich nicht mehr gegenseitig, die eingebauten Voreinstellungen klingen dadurch etwas dezenter.
- **Einklappbare Navigation:** Der Button oben links (oder Strg+B) verkleinert die Navigation auf eine schmale Leiste mit Symbolen, die dabei weich größer werden. Die Namen erscheinen als Kurzinfo, Wiedergabelisten, automatische Listen und Jellyfin öffnen sich als kleines Menü. Die Breite wird gemerkt, Standard bleibt die breite Ansicht.
- **Mini-Player in drei Ansichten:** Neben der schmalen Leiste gibt es jetzt ein großes Cover mit mitlaufendem Songtext und eine Ansicht nur mit Cover, beide in den Farben des Covers. Die Steuerung erscheint, sobald die Maus darüber ist, die Größe ziehst du am Rand. Wechseln per Rechtsklick oder unter Einstellungen ▸ Darstellung. Ansicht, Größe und Platz merkt sich NeoNote.
- **Cover vom Windows Media Player:** Dessen Bilder `AlbumArt_{…}.jpg` werden über die Albumkennung in den Musikdateien zugeordnet. Auch in Ordnern mit vielen Alben bekommt jeder Titel das richtige Cover. Von früheren Versionen vertauschte Cover werden einmal im Hintergrund gerichtet.
- **Umbenennen nach der Suche über mehrere Alben:** Das Ergebnisfenster bietet jetzt an, die Dateien gleich umzubenennen und einzusortieren, mit Vorschau.
- **Neues Muster beim Umbenennen:** Ordner „Interpret - Album“, Dateien „Nummer - Interpret - Titel“.
- **Songtexte öfter mitlaufend:** Findet NeoNote bei LRCLIB nur einen einfachen Text, sucht es jetzt zusätzlich nach einer Fassung mit Zeitangaben. Gibt es keine, hebt der Mini-Player die ungefähre Stelle hervor.
- **Update-Suche direkt nach der Installation:** Wer eine ältere Setup-Datei erwischt hat, bekommt die neueste Version gleich nach dem ersten Start angeboten, nicht erst am nächsten Tag.

### Behobene Fehler
- **MP4-Videos ohne Angaben** zeigen nicht mehr „Unbekannter Interpret“.
- **Umbenennen von Dateien ohne Titel-Tag** entfernt jetzt auch Zusätze wie „(seite.com)“.
- **Länder in den Infos zum Interpreten** erscheinen in der Sprache der Oberfläche.
- **Beenden aus der Systemleiste** schließt NeoNote auch dann vollständig, wenn das Hauptfenster gerade versteckt ist.
- **Kein Knacken mehr beim Verstellen des Equalizers:** Die Regler wirken jetzt weich auf die laufende Musik.
- **„Wird gespielt“ bleibt vorn,** auch wenn im Hintergrund die Bibliothek fertig eingelesen wird.
