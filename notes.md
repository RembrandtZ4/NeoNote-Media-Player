🇬🇧 English · 🇩🇪 Deutsch unten

## Download

| System | File |
|---|---|
| **Windows 10/11** | `NeoNote-Setup-1.3.4.exe` – run it and click through the installer. NeoNote 1.1.8 and newer offer this update by itself. |
| **Linux (all distributions)** | `NeoNote-1.3.4-x86_64.flatpak` – open it with a double-click (Discover, GNOME Software) or run `flatpak install --user NeoNote-1.3.4-x86_64.flatpak`. **New:** from this version on, the Flatpak brings its own update source – Discover, GNOME Software or `flatpak update` keep it up to date by themselves. |
| **Linux (Arch, CachyOS, Manjaro …)** | `neonote-1.3.4-linux-arch.zip` – unpack it and run `./install.sh` in the folder. NeoNote 1.3.2 and newer installed from the Arch zip offer this update by itself. |

> The Flatpak is attached a few minutes after the release is published (it is built automatically). On first launch Windows may show “Windows protected your PC” because the installer isn't signed. Click “More info ▸ Run anyway” to continue.

This release collects everything from the 1.3.3.9x betas plus a big round of testing on Windows 11, KDE Plasma and GNOME.

### ⚡ Improvements
- **Updating the library gives feedback:** Organize ▸ “Update library” (new: **F5**) shows “Checking library …” and ends with a short message – “3 new, 1 removed” or “Library is up to date”. If nothing changed, the covers are no longer reloaded. “Rescan everything…” (with tags and covers) is now in the menu too. The status in the settings no longer stays at “Scanning …”.
- **Windows: square tooltips instead of rounded ones** – the rounded ones showed small grey corners depending on the window.
- **Windows: tooltips also appear when the player is not the active window.** The playlist button in the title bar shows again whether the list is open. The setup window shows the right version.
- **Start screen and setup window always in NeoNote blue** – matching the first window before them, whatever theme is set. On Windows the start screen now sits exactly over the first one and uses the same font (Inter), so it no longer jumps.
- **Selected text readable with light accent colours** (e.g. silver): selections in text fields now use dark text.
- **Windows: hover and tooltips keep working after clicking the bars.** A click on an empty spot of the top or bottom bar (e.g. when switching from another program) already started moving the window – afterwards NeoNote stopped reacting to hovering until you clicked elsewhere. Moving now only starts when you actually drag.
- **Windows: “Start NeoNote” after installing brings NeoNote to the front** – it used to end up behind other windows.
- **Settings open smoothly:** the window is fully laid out before it appears – on Windows the fade-in otherwise stalled half-transparent for a moment.
- **“Close quits the player” can be chosen even with “start in the background”** – preloading is then switched off instead of the option being locked.
- **“Always on top” on GNOME (Wayland):** GNOME does not let programs do this themselves – the button now explains the way via Alt+Space instead of silently doing nothing.
- **Disabled settings are visibly greyed out** (checkboxes, sliders, labels) – e.g. opacity and blur on GNOME.
- **Rename an artist or genre by right-clicking** its tile – for all tracks at once, undoable with Ctrl+Z.
- **Undo tag changes with Ctrl+Z** (also in the Organize menu): the last 20 changes can be undone – the file gets exactly its old tag back. The first edit after starting shows a short hint.
- **Long messages in the title bar scroll back and forth** instead of being cut off.
- **Messages also with the command bar hidden:** errors, scanning and the online lookup then appear in the title bar next to the search field, with a progress bar – and disappear afterwards.
- **Windows: maximizing works again** – the content stayed at the old size and the player could not be used. The log window closes with the player, also when NeoNote goes to the tray.
- **Radio: a station error stays visible for its 10 seconds** and is no longer pushed away by other messages.
- **Finding missing album info shows its progress right away:** “Looking up info for 12 albums …” with a running bar, even while the first album is still being looked up, and the status stays visible when you switch views.
- **Music on network drives** (NAS, Samba, NFS): Linux doesn't report changes there, so NeoNote now checks those folders when you return to the window, open the library, after standby, at startup and with F5 – not on a timer, so a sleeping NAS isn't woken up needlessly. If the NAS is off, its tracks stay in the library instead of disappearing.
- **Edit album info:** right-click on album, artist, genre or year next to the cover ▸ a small window changes all four for every track of the album (clicking them still opens the view as before).
- **Internet radio:** Next/Previous switch to the next/previous station (like a car radio) instead of restarting the stream, and the station list highlights the station that's playing. The progress bar is disabled for live streams and the time shows “Live · 12:34”. NeoNote no longer waits forever on a station that doesn't answer, and without a working sound output it says so instead of skipping track after track.
- **Flatpak with automatic updates:** every version, betas included, now comes as a Flatpak – with its own update source, so Discover, GNOME Software or `flatpak update` keep it up to date (stable and beta channel). Automatic test builds now say so in “About” and no longer show update notices.
- **Hang watchdog:** if the window stops responding for more than 5 seconds, the log records where exactly NeoNote was stuck and for how long – so a report like “it hung while playing radio” can be tracked down.
- **Adding a radio station checks the address:** if it's a web page instead of a stream, unreachable or answers with an error, NeoNote says so right away and asks before saving.
- **Close button (✕)** (Settings ▸ System): choose between quitting, hiding to the system tray with the music playing on, or hiding to the tray and pausing the music – so the quick start in the background works without the music running on.
- “Recently played” and “Most played” update right away when a track is counted while you look at them.
- **Drop-down lists** (e.g. streaming quality) now show a small arrow, so it's clear they open a menu.
- **Volume icon** shows the level like in Windows: one, two or three sound waves, and crossed out when muted or at 0 %. Muting also moves the volume slider to 0 and back again; dragging the slider while muted unmutes.
- **Videos:** the window now adapts to the video's aspect ratio when it opens – no black bars. A right-click menu in the video offers aspect ratio (automatic, 16:9, 4:3, 21:9, 1:1), size (50 %, 100 %, 200 %, fit window to video) and full screen. Closing the window while NeoNote keeps running in the system tray now stops a video and returns to the library, instead of letting it play on unseen (music keeps playing).
- **Settings window:** the player can now be used while the settings are open, and the window can be made much smaller (the tabs scroll). “Online information” and “About” now have the same translucent background as the other tabs.
- **“Now playing” like in WMP12** (suggested by @Elicraftpvp in #1): the window can now be made much smaller – down to a compact, nearly square player – and the controls adapt step by step as it gets narrower. With music, the controls float translucently over the artwork and fade out together with the title bar when the mouse leaves the window. Library and “Now playing” remember separate window sizes, and the library window can now also be made smaller (down to 720 × 480). Both can be turned off under Settings ▸ Appearance. A gear button in the title bar and “Settings…” in the right-click menu open the settings directly from “Now playing”.
- **Drag tracks onto playlists:** drag tracks (or albums and artists from the tiles) onto a playlist on the left to add them, onto “Playlists” to create a new one, or onto “Playlist” at the bottom (the play queue) to queue them.
- **Features page** (Settings ▸ Features): turn off what you don't need – Jellyfin, internet radio, casting, lyrics, artist info. What's off disappears completely (buttons, navigation entries, settings tab); turning it back on restores everything, your settings stay.
- **Jellyfin: sign-in token in the system's password store** (KWallet, GNOME Keyring, Windows Credential Manager) instead of NeoNote's settings – an existing token moves there automatically. Without a password store it stays in the settings as before, and the Jellyfin tab says so. Signing in over unencrypted `http://` to an address outside your home network now shows a warning first.
- **Log viewer** (Organize ▸ Show log…): shows live what NeoNote records during playback and casting – with “Copy all” for bug reports. No terminal needed anymore.
- **Better search:** searching in the Artist, Album, Genre and Folder views now finds songs too (before, only artist and album names). Several words can be combined across fields (“queen bohemian”), accents and punctuation no longer matter (“beyonce” finds Beyoncé, “acdc” finds AC/DC, “sweet child o mine” finds “Sweet Child o' Mine”), and “No results” is shown instead of an empty view.
- **Picture quality** (Settings ▸ Video): “High” uses sharper scaling filters, smooths banding in color gradients and converts HDR more accurately – for videos played with mpv, takes effect immediately. Default stays “Default”, as it needs a stronger graphics card.

### 🐞 Bug fixes
- **GNOME, XFCE, Cinnamon & co.:** the window could be completely see-through (only text and buttons visible). Without background blur – which only KDE Plasma and Windows offer – NeoNote now stays opaque; opacity and blur are greyed out there with a short explanation.
- **Settings window** opens centered over the player again (it sometimes appeared in the top-left corner).
- **Radio:** an old “No connection” message from the artist info no longer stays when switching stations, and a station that can't be played now says so (“Station … couldn't be played”) instead of “File could not be played” – the message disappears as soon as the next station plays.
- **Renaming in the track list** (F2): the edit field had no background, so the old name showed through what you typed. Fixed.
- **Tooltips** now have the same spacing left and right (they could be a bit wider on the right), and on Linux they're always rounded and equally bright – before, they were randomly square or lighter now and then.
- **No system tray** (e.g. GNOME without the AppIndicator extension): the tray options are greyed out with a hint instead of doing nothing.
- **Flatpak:** keeping the computer awake during playback now works on every desktop (via the desktop portal); before, GNOME could put the computer to sleep while music was playing. Media controls report the correct app name, and the log notes whether they connected.
- **Settings closed too early:** closing the settings while Jellyfin or Last.fm was still signing in lost the sign-in (and an update check started there could get lost). It now completes in the background.
- **Sign-in fields:** pressing Enter in the Jellyfin or Last.fm sign-in fields now connects instead of closing the settings (and losing what you typed). Password fields have an eye button to show the password.
- **Casting, more robust:** AirPlay now always uses a buffer of at least 2 s (the Yamaha only reports 0.1 s, so small Wi-Fi hiccups made it hang), reconnects for up to ~35 s if the receiver restarts, and hangs up faster on a dead connection. DLNA retries Play when a device isn't ready yet right after loading (“501 Action Failed”), takes the track length from the file, and resumes after 10 s instead of a minute if the device stops mid-track. After such a restart NeoNote checks that the device really jumped back to the old position and repeats the jump if it didn't. A device that still fetches data but reports a frozen playing time (Yamaha after a Wi-Fi dropout) is no longer restarted needlessly.
- **Casting:** choosing a device while nothing was playing started the track on the device right away (DLNA devices miss the immediate pause). Now the track only starts when you press Play.
- **Windows: NeoNote sometimes started behind other windows.** It now comes to the front when started or reopened.
- **Accidental quit:** a click meant for a closing dialog's ✕ (e.g. Settings) could land on NeoNote's own ✕ underneath and quit the player. Such clicks right after a dialog closes are now ignored.
- **Log:** it now records why NeoNote was closed, and the log of the previous start is always kept as `crash-previous.log`.
- **Arch: `makepkg -si` directly in the unpacked folder failed** (“en.json not found”); only `./install.sh` worked. Both work now.
- **Windows: the installer sometimes opened behind other windows.** It now comes to the front.
- **Windows: NeoNote could crash when switching tracks while casting via AirPlay.** The decoder for the new track no longer starts before the old one has fully stopped. Also, the log of any unexpected exit is now kept as crash.log.
- Selected text in the log window and other text boxes was hard to read on Windows (light on light), and some buttons were labeled in English (“Close”, “Cancel”). Fixed.
- **Windows: DLNA devices were not found** (e.g. a Yamaha receiver showed up only via AirPlay): NeoNote now sends the search on every network adapter explicitly. The search result is noted in the log.
- **Casting: jumping within some M4A files restarted the track** (e.g. long mixes whose index sits at the end of the file): NeoNote now delivers such files to the device with the index in front. The file on your disk stays unchanged.
- **Waveform and visualization now also work while casting** (DLNA, AirPlay, Chromecast). Before, they stayed empty because the device plays the sound.
- **Casting stopped after a few minutes** (DLNA and AirPlay, e.g. with Yamaha receivers): over AirPlay, NeoNote now reports the track progress every few seconds like iTunes does – without it, the Yamaha hung up after about 7 minutes. If a device still hangs up, NeoNote reconnects within seconds and continues at the same spot. Over DLNA, NeoNote asks the device for its status half as often, and if it stops mid-track after playing for a while, NeoNote restarts it at the same spot. Streaming problems are now also noted in the log.
- Tooltips with longer text (e.g. on the info and casting buttons) were cut off at the right edge. Fixed.

🙏 Thanks to @Elicraftpvp for the detailed suggestion and the comparison video in #1, and to everyone who tested the betas!

---

## Download

| System | Datei |
|---|---|
| **Windows 10/11** | `NeoNote-Setup-1.3.4.exe` – ausführen und durch den Installer klicken. NeoNote ab 1.1.8 bietet dieses Update selbst an. |
| **Linux (alle Distributionen)** | `NeoNote-1.3.4-x86_64.flatpak` – per Doppelklick öffnen (Discover, GNOME Software) oder `flatpak install --user NeoNote-1.3.4-x86_64.flatpak` ausführen. **Neu:** Ab dieser Version bringt das Flatpak eine eigene Update-Quelle mit – Discover, GNOME Software oder `flatpak update` halten es von selbst aktuell. |
| **Linux (Arch, CachyOS, Manjaro …)** | `neonote-1.3.4-linux-arch.zip` – entpacken und im Ordner `./install.sh` ausführen. NeoNote ab 1.3.2 aus dem Arch-Zip bietet dieses Update selbst an. |

> Das Flatpak wird ein paar Minuten nach der Veröffentlichung angehängt (es wird automatisch gebaut). Beim ersten Start zeigt Windows eventuell „Der Computer wurde durch Windows geschützt“, weil der Installer nicht signiert ist. Auf „Weitere Informationen ▸ Trotzdem ausführen“ klicken.

Diese Version enthält alles aus den Betas 1.3.3.9x und dazu eine große Testrunde unter Windows 11, KDE Plasma und GNOME.

### ⚡ Verbesserungen
- **Bibliothek aktualisieren mit Rückmeldung:** Organisieren ▸ „Bibliothek aktualisieren“ (neu: **F5**) zeigt „Prüfe Bibliothek …“ und meldet am Ende kurz „3 neu, 1 entfernt“ oder „Bibliothek ist aktuell“. Hat sich nichts geändert, werden die Cover nicht mehr neu geladen. „Komplett neu einlesen…“ (mit Tags und Covern) gibt es jetzt auch im Menü. In den Einstellungen bleibt „Wird eingelesen …“ nicht mehr stehen.
- **Windows: Infofenster eckig statt rund** – die runden zeigten je nach Fenster kleine graue Ecken.
- **Windows: Infofenster erscheinen auch, wenn der Player nicht das aktive Fenster ist.** Der Button für die Wiedergabeliste oben in der Titelleiste zeigt wieder, ob sie offen ist. Das Setup-Fenster zeigt die richtige Version.
- **Startbild und Setup-Fenster immer im NeoNote-Blau** – passend zum ersten Fenster davor, egal welches Design eingestellt ist. Unter Windows liegt das Startbild jetzt genau über dem ersten und nutzt dieselbe Schrift (Inter), es springt nicht mehr.
- **Markierter Text bei hellen Akzentfarben lesbar** (z. B. Silber): Die Markierung in Eingabefeldern nimmt jetzt dunkle Schrift.
- **Windows: Hover und Infofenster bleiben nach einem Klick auf die Leisten.** Ein Klick auf eine freie Stelle oben oder unten (etwa beim Wechsel aus einem anderen Programm) startete schon das Fensterverschieben – danach reagierte NeoNote nicht mehr aufs Drüberfahren, bis man woanders hinklickte. Verschoben wird jetzt erst, wenn man die Maus wirklich zieht.
- **Windows: „NeoNote starten“ nach der Installation holt NeoNote nach vorn** – es landete hinter anderen Fenstern.
- **Einstellungen öffnen weich:** Das Fenster wird vor dem Anzeigen fertig aufgebaut – unter Windows hing das Einblenden sonst kurz halb durchsichtig.
- **„Schließen beendet den Player“ ist auch bei „Im Hintergrund starten“ wählbar** – das Vorladen wird dann abgeschaltet, statt die Auswahl zu sperren.
- **„Immer im Vordergrund“ unter GNOME (Wayland):** GNOME erlaubt das Programmen nicht selbst – der Button erklärt jetzt den Weg über Alt+Leertaste, statt still nichts zu tun.
- **Abgeschaltete Einstellungen sind sichtbar ausgegraut** (Häkchen, Regler, Beschriftungen) – z. B. Deckkraft und Weichzeichner unter GNOME.
- **Interpret oder Genre umbenennen per Rechtsklick** auf die Kachel – für alle Titel auf einmal, mit Strg+Z rückgängig zu machen.
- **Tag-Änderungen rückgängig machen mit Strg+Z** (auch im Menü „Organisieren“): Die letzten 20 Änderungen lassen sich zurücknehmen – in der Datei steht danach wieder genau der alte Tag. Beim ersten Bearbeiten nach dem Start weist NeoNote kurz darauf hin.
- **Lange Meldungen in der Titelleiste laufen als Lauftext** hin und her, statt abgeschnitten zu werden.
- **Meldungen auch bei ausgeblendeter Befehlsleiste:** Fehler, Einlesen und die Online-Suche erscheinen dann oben in der Titelleiste neben dem Suchfeld, mit Fortschrittsbalken – und verschwinden danach wieder.
- **Windows: Maximieren funktioniert wieder** – der Inhalt blieb in der alten Größe stehen und der Player ließ sich nicht bedienen. Das Protokollfenster schließt sich mit dem Player, auch wenn NeoNote in die Systemleiste geht.
- **Radio: Die Fehlermeldung eines Senders bleibt ihre 10 Sekunden stehen** und wird nicht mehr von anderen Meldungen verdrängt.
- **Fehlende Albuminfos suchen zeigt sofort den Fortschritt:** „Suche Infos für 12 Alben …“ mit laufendem Balken, auch solange das erste Album noch gesucht wird, und die Anzeige bleibt beim Wechseln der Ansicht stehen.
- **Musik auf Netzlaufwerken** (NAS, Samba, NFS): Dort meldet Linux Änderungen nicht von selbst. NeoNote prüft diese Ordner jetzt, wenn du zum Fenster zurückkommst, die Bibliothek öffnest, nach dem Standby, beim Start und mit F5 – ohne Zeitplan, damit ein schlafendes NAS nicht unnötig geweckt wird. Ist das NAS aus, bleiben seine Titel in der Bibliothek, statt zu verschwinden.
- **Album-Infos bearbeiten:** Rechtsklick auf Album, Interpret, Genre oder Jahr neben dem Cover ▸ ein kleines Fenster ändert alle vier für sämtliche Titel des Albums (ein Klick darauf öffnet weiterhin die Ansicht).
- **Internetradio:** Weiter/Zurück wechseln zum nächsten/vorherigen Sender (wie am Autoradio), statt den Stream neu zu starten, und die Senderliste markiert den spielenden Sender. Der Fortschrittsbalken ist bei Live-Sendern aus, die Zeit zeigt „Live · 12:34“. NeoNote wartet nicht mehr ewig auf einen Sender, der nicht antwortet, und ohne funktionierende Tonausgabe sagt es Bescheid, statt Titel um Titel zu überspringen.
- **Flatpak mit automatischen Updates:** Jede Version, auch Betas, gibt es jetzt als Flatpak – mit eigener Update-Quelle, sodass Discover, GNOME Software oder `flatpak update` es aktuell halten (stabiler und Beta-Kanal). Automatische Testbauten weisen sich unter „Über“ als solche aus und zeigen keine Update-Hinweise mehr.
- **Hänger-Wächter:** Reagiert das Fenster länger als 5 Sekunden nicht, steht im Protokoll, wo genau NeoNote hing und wie lange – so lässt sich ein Bericht wie „hängt beim Radio“ aufklären.
- **Beim Hinzufügen eines Radiosenders wird die Adresse geprüft:** Ist sie eine Webseite statt eines Streams, nicht erreichbar oder antwortet mit einem Fehler, sagt NeoNote das sofort und fragt vor dem Speichern nach.
- **Schließen-Button (✕)** (Einstellungen ▸ System): wahlweise beenden, in die Systemleiste verstecken und weiterspielen, oder verstecken und die Musik pausieren – so geht der Schnellstart im Hintergrund, ohne dass die Musik weiterläuft.
- „Zuletzt gespielt“ und „Meistgespielt“ aktualisieren sich sofort, wenn ein Titel gezählt wird, während man sie ansieht.
- **Auswahllisten** (z. B. die Qualität beim Streamen) zeigen jetzt einen kleinen Pfeil, damit man sieht, dass sie ein Menü öffnen.
- **Lautsprechersymbol** zeigt die Lautstärke wie unter Windows: ein, zwei oder drei Schallbögen, durchgestrichen bei „stumm“ oder 0 %. Beim Stummschalten geht auch der Lautstärkeregler auf 0 und danach wieder zurück; wer den Regler während „stumm“ bewegt, schaltet den Ton wieder ein.
- **Videos:** Das Fenster passt sich beim Öffnen ans Seitenverhältnis des Videos an – ohne schwarze Ränder. Ein Rechtsklick-Menü im Video bietet Seitenverhältnis (automatisch, 16:9, 4:3, 21:9, 1:1), Größe (50 %, 100 %, 200 %, Fenster ans Video anpassen) und Vollbild. Wird das Fenster geschlossen, während NeoNote in der Systemleiste weiterläuft, wird ein Video jetzt beendet und es geht zurück zur Bibliothek, statt unsichtbar weiterzulaufen (Musik läuft weiter).
- **Einstellungsfenster:** Der Player bleibt bedienbar, während die Einstellungen offen sind, und das Fenster lässt sich viel kleiner ziehen (die Reiter scrollen dann). „Online-Informationen“ und „Über“ haben jetzt denselben durchscheinenden Hintergrund wie die anderen Reiter.
- **„Wird gespielt“ wie im WMP12** (Vorschlag von @Elicraftpvp in #1): Das Fenster lässt sich jetzt viel kleiner ziehen – bis zu einem kompakten, fast quadratischen Player –, und die Steuerung passt sich Schritt für Schritt an. Bei Musik schwebt die Steuerung halb durchsichtig über dem Cover und blendet zusammen mit der Titelleiste aus, wenn die Maus das Fenster verlässt. Bibliothek und „Wird gespielt“ merken sich getrennte Fenstergrößen, und auch das Bibliotheksfenster lässt sich jetzt kleiner ziehen (bis 720 × 480). Beides lässt sich unter Einstellungen ▸ Darstellung abschalten. Ein Zahnrad in der Titelzeile und „Einstellungen…“ im Rechtsklick-Menü öffnen die Einstellungen direkt aus „Wird gespielt“.
- **Titel auf Wiedergabelisten ziehen:** Titel (oder Alben und Interpreten aus der Kachelansicht) per Drag & Drop links auf eine Wiedergabeliste ziehen fügt sie hinzu, auf „Wiedergabelisten“ legt eine neue Liste an, auf „Wiedergabeliste“ ganz unten reiht sie in die laufende Wiedergabe ein.
- **Funktionen-Seite** (Einstellungen ▸ Funktionen): Schalte aus, was du nicht brauchst – Jellyfin, Internetradio, Streamen, Songtexte, Infos zum Interpreten. Was aus ist, verschwindet ganz (Buttons, Einträge in der Navigation, Reiter in den Einstellungen); Einschalten bringt alles zurück, deine Einstellungen bleiben erhalten.
- **Jellyfin: Anmeldezeichen im Passwortspeicher des Systems** (KWallet, GNOME-Schlüsselbund, Windows-Anmeldeinformationsverwaltung) statt in den Einstellungen von NeoNote – ein vorhandenes zieht automatisch dorthin um. Ohne Passwortspeicher bleibt es wie bisher in den Einstellungen, und der Jellyfin-Reiter sagt das. Wer sich über unverschlüsseltes `http://` an einer Adresse außerhalb des Heimnetzes anmeldet, bekommt vorher eine Warnung.
- **Protokoll anzeigen** (Organisieren ▸ Protokoll anzeigen…): zeigt live, was NeoNote beim Abspielen und Streamen mitschreibt – mit „Alles kopieren“ für Fehlerberichte. Kein Terminal mehr nötig.
- **Bessere Suche:** In den Ansichten Interpret, Album, Genre und Ordner findet die Suche jetzt auch Songs (vorher nur Namen von Interpreten und Alben). Mehrere Wörter lassen sich über Felder hinweg kombinieren („queen bohemian“), Akzente und Satzzeichen spielen keine Rolle mehr („beyonce“ findet Beyoncé, „acdc“ findet AC/DC, „sweet child o mine“ findet „Sweet Child o' Mine“), und statt einer leeren Ansicht erscheint „Keine Treffer“.
- **Bildqualität** (Einstellungen ▸ Video): „Hoch“ nutzt schärfere Skalierfilter, glättet Streifen in Farbverläufen und rechnet HDR genauer um – für Videos über mpv, wirkt sofort. Voreingestellt bleibt „Standard“, weil „Hoch“ eine stärkere Grafikkarte braucht.

### 🐞 Behobene Fehler
- **GNOME, XFCE, Cinnamon & Co.:** Das Fenster konnte komplett durchsichtig sein (nur Text und Buttons sichtbar). Ohne Weichzeichner im Hintergrund – den es nur unter KDE Plasma und Windows gibt – bleibt NeoNote jetzt deckend; Deckkraft und Weichzeichner sind dort mit kurzer Erklärung ausgegraut.
- **Einstellungsfenster** öffnet wieder mittig über dem Player (es erschien teils links oben).
- **Radio:** Eine alte „Keine Verbindung“-Meldung bei den Interpreten-Infos bleibt beim Senderwechsel nicht mehr stehen, und ein Sender, der nicht spielt, wird als solcher gemeldet („Sender … konnte nicht abgespielt werden“ statt „Datei konnte nicht abgespielt werden“) – die Meldung verschwindet, sobald der nächste Sender spielt.
- **Umbenennen in der Titelliste** (F2): Das Eingabefeld hatte keinen Hintergrund, der alte Name schimmerte durch den neuen Text. Behoben.
- **Kurzinfos** haben links und rechts jetzt den gleichen Abstand (rechts konnten sie etwas breiter sein) und sind unter Linux immer rund und gleich hell – vorher waren sie zufällig mal eckig oder heller.
- **Kein Systembereich** (z. B. GNOME ohne AppIndicator-Erweiterung): Die Optionen dafür sind mit Hinweis ausgegraut, statt einfach nichts zu bewirken.
- **Flatpak:** Den Rechner während der Wiedergabe wach halten klappt jetzt auf jedem Desktop (über das Desktop-Portal); vorher konnte GNOME den Rechner bei laufender Musik schlafen legen. Die Mediensteuerung meldet den richtigen Programmnamen, und das Protokoll vermerkt, ob sie verbunden ist.
- **Einstellungen zu früh geschlossen:** Schloss man die Einstellungen, während Jellyfin oder Last.fm noch anmeldete, ging die Anmeldung verloren (und eine dort gestartete Update-Suche konnte verloren gehen). Sie wird jetzt im Hintergrund zu Ende gebracht.
- **Anmeldefelder:** Enter in den Feldern für Jellyfin oder Last.fm verbindet jetzt, statt die Einstellungen zu schließen (und das Eingegebene zu verlieren). Passwortfelder haben ein Auge zum Einblenden des Passworts.
- **Streamen, robuster:** AirPlay nutzt jetzt immer mindestens 2 s Puffer (der Yamaha meldet nur 0,1 s, kleine WLAN-Hänger brachten ihn zum Stehen), verbindet sich bis zu ~35 s lang neu, falls der Receiver neu startet, und trennt tote Verbindungen schneller. DLNA wiederholt „Play“, wenn ein Gerät direkt nach dem Laden noch nicht bereit ist („501 Action Failed“), nimmt die Titellänge aus der Datei und setzt nach 10 s statt erst nach einer Minute fort, wenn das Gerät mitten im Titel aufhört. Nach so einem Neustart prüft NeoNote, ob das Gerät wirklich an die alte Stelle gesprungen ist, und springt sonst erneut. Ein Gerät, das weiter Daten holt, aber eine stehende Spielzeit meldet (Yamaha nach einem WLAN-Aussetzer), wird nicht mehr unnötig neu gestartet.
- **Streamen:** Wer ein Gerät auswählte, während nichts lief, startete den Titel dort sofort (DLNA-Geräte überhören das gleich folgende „Pause“). Jetzt startet er erst beim Klick auf Abspielen.
- **Windows: NeoNote startete manchmal hinter anderen Fenstern.** Jetzt kommt es beim Start und beim erneuten Öffnen nach vorn.
- **Versehentliches Beenden:** Ein Klick auf das ✕ eines sich schließenden Dialogs (z. B. der Einstellungen) konnte auf dem ✕ von NeoNote darunter landen und den Player beenden. Solche Klicks direkt nach dem Schließen eines Dialogs werden jetzt ignoriert.
- **Protokoll:** Es hält jetzt fest, wodurch NeoNote beendet wurde, und das Protokoll des vorigen Starts bleibt immer als `crash-previous.log` erhalten.
- **Arch: `makepkg -si` direkt im entpackten Ordner schlug fehl** („en.json nicht gefunden“), nur `./install.sh` klappte. Jetzt geht beides.
- **Windows: Der Installer öffnete sich manchmal hinter anderen Fenstern.** Jetzt kommt er nach vorn.
- **Windows: NeoNote konnte beim Songwechsel während AirPlay abstürzen.** Der Decoder für den neuen Titel startet erst, wenn der alte ganz beendet ist. Außerdem bleibt das Protokoll jedes unerwarteten Endes jetzt als crash.log erhalten.
- Markierter Text im Protokoll-Fenster und anderen Textfeldern war unter Windows kaum lesbar (hell auf hell), und einige Buttons waren englisch beschriftet („Close“, „Cancel“). Behoben.
- **Windows: DLNA-Geräte wurden nicht gefunden** (z. B. erschien ein Yamaha-Receiver nur über AirPlay): NeoNote schickt die Suche jetzt ausdrücklich über jeden Netzwerkadapter. Das Ergebnis der Suche steht im Protokoll.
- **Streamen: Springen in manchen M4A-Dateien startete den Titel von vorn** (z. B. lange Mixe, deren Inhaltsverzeichnis am Dateiende steht): NeoNote liefert solche Dateien dem Gerät jetzt mit dem Inhaltsverzeichnis vorne aus. Die Datei auf der Festplatte bleibt unverändert.
- **Waveform und Visualisierung funktionieren jetzt auch beim Streamen** (DLNA, AirPlay, Chromecast). Vorher blieben sie leer, weil das Gerät den Ton abspielt.
- **Streamen brach nach ein paar Minuten ab** (DLNA und AirPlay, z. B. bei Yamaha-Receivern): Über AirPlay meldet NeoNote dem Gerät jetzt alle paar Sekunden den Fortschritt des Titels, so wie iTunes – ohne das hat der Yamaha nach etwa 7 Minuten aufgelegt. Legt ein Gerät trotzdem auf, verbindet NeoNote sich innerhalb weniger Sekunden neu und spielt an derselben Stelle weiter. Über DLNA fragt NeoNote den Status nur noch halb so oft ab, und hört das Gerät nach einer Weile mitten im Titel auf, startet NeoNote an derselben Stelle neu. Probleme beim Streamen stehen jetzt auch im Protokoll.
- Kurzinfos mit längerem Text (z. B. an den Buttons für Infos und Streamen) wurden am rechten Rand abgeschnitten. Behoben.

🙏 Danke an @Elicraftpvp für den ausführlichen Vorschlag und das Vergleichsvideo in #1 und an alle, die die Betas getestet haben!
