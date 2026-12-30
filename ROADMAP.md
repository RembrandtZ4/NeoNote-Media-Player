# Roadmap

🇬🇧 English | 🇩🇪 Deutsch weiter unten

Planned ideas for upcoming versions. The focus is on **Linux** (KDE Plasma). The order is rough, not binding. More ideas are welcome as an [issue](https://github.com/RembrandtZ4/NeoNote-Media-Player/issues/new/choose).

## Version 1.2 – released 2026-11-20
- [x] **Videos via mpv** – rendering on the GPU: smooth 4K, HDR on regular screens, image subtitles (PGS/VobSub) from Blu-rays and DVDs
- [x] **Resume where you left off** for audiobooks, podcasts and long videos, chapter navigation
- [x] **Sleep timer** (“after 30 minutes”, “after this album”)
- [x] **Smart playlists** with custom rules (e.g. “80s rock, at least 4 stars, not played for 3 months”) – like in Windows Media Player 12
- [x] **Lyrics**, synced in “Now playing” mode (e.g. via LRCLIB) and from the files themselves
- [x] **Transparent dialogs** (settings, equalizer …) with their own title bar and the same blur as the main window – one continuous surface on Windows and KDE
- [x] **Flatpak** – for Ubuntu, Fedora, Mint and other distributions (Flathub listing to follow)

## Version 1.3 – released 2026-11-23
- [x] **Crossfade** between tracks
- [x] **Playback speed** for audiobooks and videos
- [x] **Audio output selection** and bit-perfect playback (e.g. for external DACs)
- [x] **Folder view** – browse your music folders
- [x] **Rename and organize files** using patterns like “Artist/Album/No. Title”
- [x] **Scrobbling** to Last.fm and ListenBrainz
- [x] **Artist info** in “Now playing” – biography and similar artists
- [x] **Visualization** like in Windows Media Player
- [x] **Auto DJ** – endless matching music from your own collection
- [x] **Star ratings in the music files** (WMP-compatible)

## Version 1.3.2 – released 2026-11-26
- [x] **Faster start** – quick-start cache for the library, instant start screen and optional preloading at login (starts hidden in the tray, the window then appears instantly)
- [x] **Open music and videos with NeoNote** like VLC – pick the formats in the installer and in the settings
- [x] **Beta channel** – try test versions early, on Windows and as an Arch zip
- [x] **Safe mode and crash report** – if something goes wrong at start, NeoNote helps itself and shows a report to copy
- [x] **What's new after an update**, animated dialogs, and the uninstaller can remove personal data on request

## Version 1.3.3 – released 2026-11-27
- [x] **Casting** to DLNA/UPnP, Chromecast and AirPlay devices (TVs, speakers, AV receivers), with one-click firewall setup
- [x] **8 new languages:** French, Spanish, Italian, Dutch, Polish, Portuguese (Brazil), Russian, Turkish

## Version 1.3.4 – released 2026-12-02
- [x] **Flatpak with automatic updates** – its own update source for Discover, GNOME Software and `flatpak update`, plus a beta channel
- [x] **Undo tag changes** with Ctrl+Z, rename artists and genres, edit album info
- [x] **Jellyfin security:** the access token is stored in the system's password store (Windows Credential Manager, KWallet), with a warning before signing in over unencrypted `http://` outside the home network
- [x] Many fixes for Windows 11, KDE Plasma and GNOME

## Version 1.3.5 – released 2026-12-10
- [x] **Drag tracks, albums and artists onto the playlist panel** – at the exact spot, also from the file manager
- [x] **Output-device button** – switch speakers, headphones or digital output with one click
- [x] **Rearrange the buttons at the bottom right** by dragging, with animation
- [x] **Report bugs by email or on GitHub** – no account needed
- [x] Playlist, info and lyrics can be shown independently, faster settings, smoother maximizing on KDE

## Version 1.4 – released 2026-12-23
- [x] **New visualizations** – modern styles in the album colors (spectrum, ring around the cover, aurora, particles, wave ribbon) and spectacular GPU effects (light tunnel, liquid, kaleidoscope); MilkDrop presets via projectM may follow later
- [x] **Album cover as background** – the current cover, blurred behind the glass and fading into the next one on track change; alternatively your own photo
- [x] **Customizable “Now playing”** – cover size and shape, reflection, lyrics left or right, choice of visualization
- [x] **Info and lyrics at the same time**, one below the other
- [x] **Show or hide individual buttons** at the bottom right
- [x] **Calculate ReplayGain** – measure the loudness once and write it into the files, so everything plays equally loud (also in other players)
- [x] **Listening stats with an animated year in review** – top artists, tracks and albums, listening time, favourite month, your listening type
- [x] **Performance mode for videos on older computers** – switches on by itself when a video stutters
- [x] **Direct video output for very old graphics cards** – mpv draws straight into the window like VLC, without detours

## Version 1.4.1 – released 2026-12-28
- [x] **Update right from the settings** – an “Update now” button next to “Check for updates”, with progress
- [x] **Interface size** – scale all of NeoNote evenly (text, icons, spacing), 80–150 %
- [x] **Custom keyboard shortcuts** – every action with its own key, including new ones for volume, mute, shuffle and repeat

## Next (1.5)
- [x] **Settings inside the player** – a page in the main window instead of a separate one, with tabs at the top, one card per setting and switches instead of check boxes
- [x] **“Sound” tab** – equalizer, equal loudness (ReplayGain), output device and speed in one place; the small equalizer window stays for quick access
- [x] **Better equalizer** – 10 or 31 bands, a curve showing the overall sound, your own presets with names and finer steps
- [x] **Collapsible navigation** – optionally only a narrow bar with icons on the left
- [x] **Mini player variants** – besides today's slim bar: a large cover with lyrics next to it, in the colors of the cover, or just the cover
- [x] **Covers from Windows Media Player** – recognize its `AlbumArt_{…}.jpg` pictures by the album ID in the music files, so every track gets the right cover even in folders with many albums
- [ ] **Drop files onto the mini player** – music and folders start playing right away, like in the main window, without leaving the mini player
- [ ] **Save and share themes** – keep your own color combinations as presets with names and pass them on as a file
- [ ] **Back up and restore NeoNote** – save all settings, playlists, ratings and listening statistics to one file, for a new computer or a fresh installation; passwords and logins are left out
- [ ] **Accent color follows the cover** – sliders, buttons and selection softly take on the color of the playing album; optional, your own color stays the default
- [ ] **Play button on covers** – appears under the mouse in the album view and starts the album right away

## Easier to install (independent of the version)
- [ ] **Flathub** listing
- [ ] **AUR package** – install with `yay -S neonote`
- [ ] **winget** – install on Windows with `winget install NeoNote`, without the SmartScreen warning; new versions are added automatically
- [ ] **Microsoft Store** (under review) – install and update NeoNote straight from the Store, without a SmartScreen warning
- [x] **.deb and .rpm packages** – for Debian 13, Ubuntu 26.04 and current Fedora versions ([#3](https://github.com/RembrandtZ4/NeoNote-Media-Player/issues/3))

## Later
- [ ] **Large header for albums and artists** (planned for 1.6) – big cover in front of a blurred version of it, with title, year, playing time and a play button; shrinks while scrolling; optional, the classic view stays available
- [ ] **Light and dark automatically** (planned for 1.6) – follow the setting of KDE, GNOME or Windows, with a theme of your own for day and night if you like
- [ ] **Smooth transitions** between the views (planned for 1.6)
- [ ] **Online videos and music via yt-dlp**
- [ ] **Better support for professional video formats**
- [ ] **Native Wayland on KDE** as an experimental setting, with KDE's own blur (sharper with fractional scaling, correct cursor when dragging)
- [ ] **Casting extras:** AirPlay 2 pairing and format conversion for devices that can't play a file
- [ ] **Remote control** – control NeoNote on the PC from your phone via a simple web page on the home network (no app needed)

## Ideas
*Most of these will be optional and stay out of the way until you turn them on – NeoNote should keep its tidy WMP12 look.*

- [x] **Features page** in the settings – turn whole features on or off (Jellyfin, radio, casting, lyrics, artist info); what's off disappears completely
- [ ] **Podcasts** – subscribe, download new episodes automatically, resume where you left off
- [ ] **Rip CDs** like in WMP12, with track names from MusicBrainz
- [ ] **Compact or roomy view** – row height and spacing in lists
- [ ] **Adjustable corner rounding** – windows and controls from square to strongly rounded
- [ ] **Media streaming (server)** – share the library in the home network so TVs and receivers can browse and play it, like WMP12
- [ ] **Sync** music to phone, USB stick or MP3 player – optionally automatic by playlist
- [ ] **Convert files** – e.g. FLAC to MP3/Opus for phone or car, whole albums at once
- [ ] **Headphone correction (AutoEQ)** – pick your headphone model and the equalizer evens out its sound
- [ ] **Advanced search** – filters like genre, year range and rating right in the search box
- [ ] **Sound analysis** – BPM, mood and energy; similar-sounding tracks and an Auto DJ that mixes by sound
- [ ] **Audiobook mode** – bookmarks, chapters and progress per book

## Earlier
- [x] **Updater for Windows** – install new versions right from NeoNote *(since 1.1.8)*

---

# Roadmap (Deutsch)

Geplante Ideen für kommende Versionen. Der Schwerpunkt liegt auf **Linux** (KDE Plasma). Die Reihenfolge ist grob, nicht verbindlich. Weitere Wünsche gern als [Issue](https://github.com/RembrandtZ4/NeoNote-Media-Player/issues/new/choose).

## Version 1.2 – erschienen am 20.11.2026
- [x] **Videos über mpv** – Darstellung auf der Grafikkarte: flüssiges 4K, HDR auf normalen Bildschirmen, Bild-Untertitel (PGS/VobSub) von Blu-rays und DVDs
- [x] **Weiterhören an der letzten Stelle** bei Hörbüchern, Podcasts und langen Videos, Kapitelsprünge
- [x] **Einschlaf-Timer** („nach 30 Minuten“, „nach diesem Album“)
- [x] **Intelligente Wiedergabelisten** mit eigenen Regeln (z. B. „Rock aus den 80ern, mindestens 4 Sterne, seit 3 Monaten nicht gespielt“) – wie in Windows Media Player 12
- [x] **Songtexte**, zeitgesteuert im „Wird gespielt“-Modus (z. B. über LRCLIB) und aus den Dateien selbst
- [x] **Transparente Dialoge** (Einstellungen, Equalizer …) mit eigener Titelleiste und demselben Weichzeichner wie das Hauptfenster – eine durchgehende Fläche unter Windows und KDE
- [x] **Flatpak** – für Ubuntu, Fedora, Mint und andere Distributionen (Aufnahme in Flathub folgt später)

## Version 1.3 – erschienen am 23.11.2026
- [x] **Überblenden** zwischen Titeln
- [x] **Wiedergabegeschwindigkeit** für Hörbücher und Videos
- [x] **Eigene Audioausgabe** und bitgenaue Wiedergabe (z. B. für externe DACs)
- [x] **Ordneransicht** – durch die Musikordner stöbern
- [x] **Dateien umbenennen und einsortieren** nach Mustern wie „Interpret/Album/Nr. Titel“
- [x] **Scrobbeln** zu Last.fm und ListenBrainz
- [x] **Infos zum Interpreten** in „Wird gespielt“ – Biografie und ähnliche Künstler
- [x] **Visualisierung** wie im Windows Media Player
- [x] **Auto-DJ** – endlos passende Musik aus der eigenen Sammlung
- [x] **Sternbewertungen in den Musikdateien** (kompatibel mit WMP)

## Version 1.3.2 – erschienen am 26.11.2026
- [x] **Schnellerer Start** – Schnellstart-Speicher für die Bibliothek, sofortiges Startbild und auf Wunsch Vorladen beim Anmelden (startet unsichtbar im Infobereich, das Fenster erscheint dann sofort)
- [x] **Musik und Videos mit NeoNote öffnen** wie bei VLC – Formate im Installer und in den Einstellungen wählbar
- [x] **Beta-Kanal** – Testversionen früh ausprobieren, unter Windows und als Arch-Zip
- [x] **Sicherer Modus und Absturzbericht** – geht beim Start etwas schief, hilft sich NeoNote selbst und zeigt einen Bericht zum Kopieren
- [x] **Neuerungen nach einem Update**, animierte Dialoge, und der Deinstaller entfernt auf Wunsch die persönlichen Daten

## Version 1.3.3 – erschienen am 27.11.2026
- [x] **Streamen** zu DLNA/UPnP-, Chromecast- und AirPlay-Geräten (Fernseher, Lautsprecher, AV-Receiver), Firewall-Freigabe per Klick
- [x] **8 neue Sprachen:** Französisch, Spanisch, Italienisch, Niederländisch, Polnisch, Portugiesisch (Brasilien), Russisch, Türkisch

## Version 1.3.4 – erschienen am 02.12.2026
- [x] **Flatpak mit automatischen Updates** – eigene Update-Quelle für Discover, GNOME Software und `flatpak update`, dazu ein Beta-Kanal
- [x] **Tag-Änderungen rückgängig machen** mit Strg+Z, Interpreten und Genres umbenennen, Albuminfos bearbeiten
- [x] **Jellyfin-Sicherheit:** Der Zugangsschlüssel liegt im Passwortspeicher des Systems (Windows-Anmeldeinformationsverwaltung, KWallet), mit Warnung vor einer Anmeldung über unverschlüsseltes `http://` außerhalb des Heimnetzes
- [x] Viele Korrekturen für Windows 11, KDE Plasma und GNOME

## Version 1.3.5 – erschienen am 10.12.2026
- [x] **Titel, Alben und Interpreten auf die Wiedergabeliste rechts ziehen** – genau an die gewünschte Stelle, auch aus dem Dateimanager
- [x] **Button für das Ausgabegerät** – Lautsprecher, Kopfhörer oder Digitalausgang mit einem Klick wechseln
- [x] **Buttons unten rechts per Ziehen anordnen**, mit Animation
- [x] **Fehler per E-Mail oder auf GitHub melden** – ohne Konto
- [x] Wiedergabeliste, Infos und Songtexte unabhängig einblendbar, schnellere Einstellungen, flüssigeres Maximieren unter KDE

## Version 1.4 – erschienen am 23.12.2026
- [x] **Neue Visualisierungen** – moderne Stile in den Farben des Albumcovers (Spektrum, Ring ums Cover, Aurora, Partikel, Wellenband) und spektakuläre Effekte auf der Grafikkarte (Lichttunnel, Flüssigkeit, Kaleidoskop); MilkDrop-Effekte über projectM folgen eventuell später
- [x] **Albumcover als Hintergrund** – das aktuelle Cover weichgezeichnet hinter dem Glas, das beim Titelwechsel weich ins nächste überblendet; alternativ ein eigenes Foto
- [x] **„Wird gespielt“ gestalten** – Größe und Form des Covers, Spiegelung, Songtext links oder rechts, Visualisierung wählen
- [x] **Infos und Songtext gleichzeitig**, untereinander
- [x] **Einzelne Buttons unten rechts ein- und ausblenden**
- [x] **ReplayGain berechnen** – die Lautheit einmal messen und in die Dateien schreiben, damit alles gleich laut klingt (auch in anderen Playern)
- [x] **Hörstatistik mit animiertem Jahresrückblick** – Top-Interpreten, -Titel und -Alben, Hörzeit, Lieblingsmonat, dein Hörtyp
- [x] **Performance-Modus für Videos auf älteren Rechnern** – schaltet sich von selbst ein, wenn ein Video ruckelt
- [x] **Direkte Videoausgabe für sehr alte Grafikkarten** – mpv zeichnet wie VLC direkt ins Fenster, ohne Umwege

## Version 1.4.1 – erschienen am 28.12.2026
- [x] **Direkt aus den Einstellungen aktualisieren** – Button „Jetzt aktualisieren“ neben „Nach Updates suchen“, mit Fortschritt
- [x] **Größe der Oberfläche** – ganz NeoNote gleichmäßig skalieren (Schrift, Symbole, Abstände), 80–150 %
- [x] **Eigene Tastenkürzel** – jede Aktion mit eigener Taste, neu auch Lautstärke, Stumm, Zufall und Wiederholen

## Als Nächstes (1.5)
- [x] **Einstellungen im Player** – als Seite im Hauptfenster statt in einem eigenen Fenster, mit Reitern oben, einer Karte je Einstellung und Schaltern statt Häkchen
- [x] **Reiter „Klang“** – Equalizer, gleiche Lautstärke (ReplayGain), Ausgabegerät und Geschwindigkeit an einem Ort; das kleine Equalizer-Fenster bleibt für den schnellen Zugriff
- [x] **Besserer Equalizer** – 10 oder 31 Bänder, eine Kurve mit dem Gesamtklang, eigene Voreinstellungen mit Namen und feinere Schritte
- [x] **Einklappbare Navigation** – auf Wunsch links nur eine schmale Leiste mit Symbolen
- [x] **Mini-Player-Varianten** – neben der heutigen schmalen Leiste: großes Cover mit Songtext daneben in den Farben des Covers, oder nur das Cover
- [x] **Cover vom Windows Media Player** – dessen Bilder `AlbumArt_{…}.jpg` über die Albumkennung in den Musikdateien zuordnen, damit auch in Ordnern mit vielen Alben jeder Titel das richtige Cover bekommt
- [ ] **Dateien auf den Mini-Player ziehen** – Musik und Ordner spielen sofort los wie im Hauptfenster, ohne den Mini-Player zu verlassen
- [ ] **Designs speichern und teilen** – eigene Farb-Kombinationen unter einem Namen sichern und als Datei weitergeben
- [ ] **NeoNote sichern und wiederherstellen** – alle Einstellungen, Wiedergabelisten, Bewertungen und die Hörstatistik in einer Datei, für einen neuen Rechner oder eine Neuinstallation; Passwörter und Anmeldungen bleiben außen vor
- [ ] **Akzentfarbe folgt dem Cover** – Regler, Buttons und Auswahl nehmen weich die Farbe des laufenden Albums an; auf Wunsch, die eigene Farbe bleibt Standard
- [ ] **Play-Button auf den Covern** – erscheint in der Albumansicht unter der Maus und spielt das Album direkt ab

## Einfacher installieren (unabhängig von der Version)
- [ ] **Aufnahme in Flathub**
- [ ] **AUR-Paket** – Installation mit `yay -S neonote`
- [ ] **winget** – Installation unter Windows mit `winget install NeoNote`, ohne SmartScreen-Warnung; neue Versionen werden automatisch eingetragen
- [ ] **Microsoft Store** (in Prüfung) – NeoNote direkt aus dem Store installieren und aktualisieren, ohne SmartScreen-Warnung
- [x] **.deb- und .rpm-Pakete** – für Debian 13, Ubuntu 26.04 und aktuelle Fedora-Versionen ([#3](https://github.com/RembrandtZ4/NeoNote-Media-Player/issues/3))

## Später
- [ ] **Großer Kopfbereich bei Alben und Interpreten** (geplant für 1.6) – großes Cover vor seiner weichgezeichneten Fassung, mit Titel, Jahr, Spielzeit und „Abspielen“-Button; wird beim Scrollen schmal; abschaltbar, die klassische Ansicht bleibt erhalten
- [ ] **Hell und dunkel automatisch** (geplant für 1.6) – der Einstellung von KDE, GNOME oder Windows folgen, auf Wunsch mit je einem eigenen Design für Tag und Nacht
- [ ] **Weiche Übergänge** zwischen den Ansichten (geplant für 1.6)
- [ ] **Online-Videos und -Musik über yt-dlp**
- [ ] **Bessere Unterstützung für Profi-Videoformate**
- [ ] **Natives Wayland unter KDE** als experimentelle Einstellung, mit dem Weichzeichner von KDE (schärfer bei krummer Skalierung, richtiger Mauszeiger beim Ziehen)
- [ ] **Streamen, Ausbau:** AirPlay-2-Kopplung und Formatumwandlung für Geräte, die eine Datei nicht abspielen können
- [ ] **Fernbedienung** – NeoNote am PC vom Handy aus steuern, über eine einfache Webseite im Heimnetz (ohne App)

## Ideen
*Das meiste davon wird optional und bleibt unauffällig, bis man es einschaltet – NeoNote soll aufgeräumt bleiben wie der WMP12.*

- [x] **Seite „Funktionen“** in den Einstellungen – ganze Funktionen ein- und ausschalten (Jellyfin, Radio, Streamen, Songtexte, Infos zum Interpreten); was aus ist, verschwindet komplett
- [ ] **Podcasts** – abonnieren, neue Folgen automatisch laden, an der letzten Stelle weiterhören
- [ ] **CDs rippen** wie im WMP12, mit Titeln von MusicBrainz
- [ ] **Kompakte oder großzügige Ansicht** – Zeilenhöhe und Abstände in den Listen
- [ ] **Eckenrundung einstellbar** – Fenster und Bedienelemente von eckig bis stark gerundet
- [ ] **Medienstreaming (Server)** – die Bibliothek im Heimnetz freigeben, damit Fernseher und Receiver darin stöbern und abspielen können, wie beim WMP12
- [ ] **Synchronisieren** – Musik auf Handy, USB-Stick oder MP3-Player kopieren, auf Wunsch automatisch nach Wiedergabeliste
- [ ] **Dateien umwandeln** – z. B. FLAC in MP3/Opus fürs Handy oder Auto, ganze Alben auf einmal
- [ ] **Kopfhörer-Korrektur (AutoEQ)** – Kopfhörermodell wählen, der Equalizer gleicht dessen Klang aus
- [ ] **Erweiterte Suche** – Filter wie Genre, Jahresbereich und Bewertung direkt im Suchfeld
- [ ] **Klang-Analyse** – BPM, Stimmung und Energie; ähnlich klingende Titel und ein Auto-DJ, der nach Klang mischt
- [ ] **Hörbuch-Modus** – Lesezeichen, Kapitel und Fortschritt pro Buch

## Früher
- [x] **Updater für Windows** – neue Versionen direkt aus NeoNote installieren *(seit 1.1.8)*
