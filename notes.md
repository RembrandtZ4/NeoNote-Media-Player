**Beta / test version** · Deutsch unten

This is the **second test version of NeoNote 1.4**. It contains everything from the first beta plus the changes below. It may still contain bugs. The regular version is still [1.3.5](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/latest).

**Download:**
- **Windows 10/11:** `NeoNote-Setup-1.3.5.91.exe` – install over your existing NeoNote, settings and library are kept.
- **Linux (all distributions):** `NeoNote-1.3.5.91-x86_64.flatpak` (attached a few minutes after publishing), or install the beta channel with automatic beta updates: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote-beta.flatpakref`
- **Arch Linux / CachyOS:** `neonote-1.3.5.91-linux-arch.zip` – unpack and run `makepkg -si` in the folder.

**Get test versions automatically (Windows, Arch):** Settings ▸ System (or ▸ About) ▸ “Also offer test versions (beta)”.

### New in Beta 2
- **Direct video output for very old graphics cards:** Settings ▸ Video ▸ Video output ▸ “Direct”. mpv then draws the video itself on the graphics card like VLC, without the detour through NeoNote. On a GeForce GT 610, Full HD now plays at a full 25 of 25 frames per second instead of stuttering. The control bar sits below the picture; in full screen it hides as usual. If it doesn't work on a computer, NeoNote switches back by itself, and when the performance mode isn't enough, it points to the option once.
- **Deezer as a fallback source for tags and covers:** if MusicBrainz is busy, unreachable or finds nothing, the search for missing tags and covers asks Deezer for covers, titles, year and genre. Only albums whose name, artist and number of tracks match are taken. In the search for a single album, Deezer matches are listed below those from MusicBrainz, with a “Source” column. Can be switched off under Settings ▸ Online information.
- **Result of the online search at a glance:** after searching several albums, a window lists every album with what was found and from which source, or “Nothing found”. Double-click opens the search for that album. “Library check” updates itself afterwards.
- **Rename right after the online search:** the album search has a new option “Then rename and organize the files”. It opens the rename window with the freshly completed tags – with a preview, nothing is moved without your confirmation.
- **New placeholder {trackartist} for renaming:** adds “Artist - ” only where it helps – on compilations, guest appearances and loose tracks – and leaves it out on normal albums.
- **Titles with download clutter get cleaned up:** titles like “Artist - Title (site.com)” or “03 - Title” are recognized during the online search and replaced with the clean title and track number.
- **Library check finds inconsistent disc numbers:** single tracks whose disc number differs from the rest of their album end up in the wrong place. “Align disc number” fixes them; Ctrl+Z undoes it.
- **Log from “Now playing”:** right-clicking in “Now playing” (also on a video) offers “Show log…”. The log can now stay always on top.
- **Settings window** can be minimized and maximized.

### Faster
- **Start:** NeoNote starts noticeably faster – on Linux in about a third of the time (around 1.3 instead of 3.5 seconds), on Windows in about half (around 2.2 instead of 4 seconds).
- **Close:** the window disappears immediately; saving and shutting down continue invisibly.
- **Linux: “Open file location”** no longer freezes NeoNote while the file manager is starting.

### Bug fixes
- **Online search shows the reason:** when the search stopped, it always said “no connection”. Now it says why, e.g. “MusicBrainz is busy right now”.
- **Renaming the track that is playing:** it was skipped silently. Now NeoNote says so and renames it as soon as another track plays.
- **No false safe mode after a quick restart:** starting NeoNote again while the previous instance was still closing looked like a crash.
- **Performance mode on Windows:** reading video frames back in the background failed because of a wrong timer call.
- **Two close buttons** were visible when using the system title bar.
- **Settings stay in front** when switching the custom title bar on or off.

### Known limitations
- **Direct video output** is not available under pure Wayland (NeoNote normally runs via XWayland, where it works).
- **Windows:** while maximizing or restoring the window, the blur briefly disappears – Windows doesn't draw it during its own animation.

---

**Beta / Testversion**

Das ist die **zweite Testversion von NeoNote 1.4**. Sie enthält alles aus der ersten Beta und dazu die Änderungen unten. Sie kann noch Fehler enthalten. Die reguläre Version bleibt vorerst [1.3.5](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/latest).

**Download:**
- **Windows 10/11:** `NeoNote-Setup-1.3.5.91.exe` – einfach über das vorhandene NeoNote installieren, Einstellungen und Bibliothek bleiben erhalten.
- **Linux (alle Distributionen):** `NeoNote-1.3.5.91-x86_64.flatpak` (wird wenige Minuten nach der Veröffentlichung angehängt) oder den Beta-Kanal mit automatischen Beta-Updates installieren: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote-beta.flatpakref`
- **Arch Linux / CachyOS:** `neonote-1.3.5.91-linux-arch.zip` – entpacken und im Ordner `makepkg -si` ausführen.

**Testversionen automatisch bekommen (Windows, Arch):** Einstellungen ▸ System (bzw. ▸ Über) ▸ „Auch Testversionen (Beta) anbieten“.

### Neu in Beta 2
- **Direkte Videoausgabe für sehr alte Grafikkarten:** Einstellungen ▸ Video ▸ Videoausgabe ▸ „Direkt“. mpv zeichnet das Video dann wie VLC selbst auf der Grafikkarte, ohne Umweg über NeoNote. Auf einer GeForce GT 610 läuft Full HD jetzt mit vollen 25 von 25 Bildern pro Sekunde statt zu ruckeln. Die Steuerleiste liegt unter dem Bild; im Vollbild blendet sie wie gewohnt aus. Klappt es auf einem Rechner nicht, schaltet NeoNote von selbst zurück, und reicht der Performance-Modus nicht, weist NeoNote einmal auf die Option hin.
- **Deezer als Ausweichquelle für Tags und Cover:** Ist MusicBrainz ausgelastet, nicht erreichbar oder findet nichts, fragt die Suche nach fehlenden Tags und Covern Deezer nach Cover, Titeln, Jahr und Genre. Übernommen werden nur Alben, deren Name, Interpret und Titelanzahl passen. In der Suche für ein einzelnes Album stehen die Deezer-Treffer unter denen von MusicBrainz, mit Spalte „Quelle“. Abschaltbar unter Einstellungen ▸ Online-Informationen.
- **Ergebnis der Online-Suche auf einen Blick:** Nach der Suche für mehrere Alben zeigt ein Fenster jedes Album mit dem, was gefunden wurde, und aus welcher Quelle – oder „Nichts gefunden“. Ein Doppelklick öffnet die Suche für dieses Album. „Bibliothek prüfen“ aktualisiert sich danach von selbst.
- **Gleich nach der Online-Suche umbenennen:** Die Albumsuche hat das neue Häkchen „Dateien danach umbenennen und einsortieren“. Es öffnet das Fenster zum Umbenennen schon mit den frisch ergänzten Tags – mit Vorschau, ohne deine Bestätigung wird nichts verschoben.
- **Neuer Platzhalter {trackartist} beim Umbenennen:** setzt „Interpret - “ nur dort ein, wo er hilft – bei Samplern, Gastauftritten und losen Titeln – und lässt ihn bei normalen Alben weg.
- **Titel mit Download-Ballast werden bereinigt:** Titel wie „Interpret - Titel (seite.com)“ oder „03 - Titel“ erkennt die Online-Suche und ersetzt sie durch den sauberen Titel samt Titelnummer.
- **„Bibliothek prüfen“ findet uneinheitliche CD-Nummern:** Einzelne Titel, deren CD-Nummer vom Rest ihres Albums abweicht, stehen an der falschen Stelle. „CD-Nummer angleichen“ korrigiert sie; Strg+Z macht es rückgängig.
- **Protokoll aus „Wird gespielt“:** Ein Rechtsklick in „Wird gespielt“ (auch auf ein Video) bietet „Protokoll anzeigen…“. Das Protokoll kann jetzt immer im Vordergrund bleiben.
- **Das Einstellungsfenster** lässt sich minimieren und maximieren.

### Schneller
- **Start:** NeoNote startet spürbar schneller – unter Linux in etwa einem Drittel der Zeit (rund 1,3 statt 3,5 Sekunden), unter Windows in etwa der Hälfte (rund 2,2 statt 4 Sekunden).
- **Beenden:** Das Fenster verschwindet sofort; Speichern und Herunterfahren laufen unsichtbar weiter.
- **Linux: „Dateispeicherort öffnen“** friert NeoNote nicht mehr ein, während der Dateimanager startet.

### Behobene Fehler
- **Online-Suche nennt den Grund:** Brach die Suche ab, hieß es immer „keine Verbindung“. Jetzt steht da, warum, z. B. „MusicBrainz ist gerade ausgelastet“.
- **Umbenennen des laufenden Titels:** Er wurde stillschweigend ausgelassen. Jetzt sagt NeoNote Bescheid und benennt ihn um, sobald ein anderer Titel spielt.
- **Kein falscher sicherer Modus nach schnellem Neustart:** Wurde NeoNote wieder gestartet, während die vorige Instanz noch beim Beenden war, sah das wie ein Absturz aus.
- **Performance-Modus unter Windows:** Das Auslesen der Videobilder im Hintergrund scheiterte an einem falschen Timer-Aufruf.
- **Zwei Schließen-Buttons** waren bei der Titelleiste des Systems zu sehen.
- **Die Einstellungen bleiben vorn,** wenn man die eigene Titelleiste ein- oder ausschaltet.

### Bekannte Einschränkungen
- Die **direkte Videoausgabe** gibt es unter reinem Wayland nicht (NeoNote läuft normalerweise über XWayland, dort geht sie).
- **Windows:** Beim Maximieren und Wiederherstellen verschwindet die Unschärfe kurz – Windows zeichnet sie während seiner eigenen Animation nicht.
