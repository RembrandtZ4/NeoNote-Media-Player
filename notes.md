🧪 **Beta / test version** · 🇩🇪 Deutsch unten

This is a **test version** for everyone who wants to try new features early. It may still contain bugs. The regular version is still [1.3.3](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/latest).

**Download:**
- **Windows 10/11:** `NeoNote-Setup-1.3.3.95.exe` – install over your existing NeoNote, settings and library are kept.
- **Arch Linux / CachyOS:** `neonote-1.3.3.95-linux-arch.zip` – unpack and run `./install.sh` (or `makepkg -si`). With 1.3.2 or newer, NeoNote offers this update itself once test versions are enabled.
- **Flatpak:** test builds are available in the [test](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/tag/test) pre-release.

**Get test versions automatically:** Settings ▸ System (or ▸ About) ▸ “Also offer test versions (beta)”.

### ⚡ Improvements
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
- **Sign-in fields:** pressing Enter in the Jellyfin or Last.fm sign-in fields now connects instead of closing the settings (and losing what you typed). Password fields have an eye button to show the password.
- **Casting, more robust:** AirPlay now always uses a buffer of at least 2 s (the Yamaha only reports 0.1 s, so small Wi-Fi hiccups made it hang), reconnects for up to ~35 s if the receiver restarts, and hangs up faster on a dead connection. DLNA retries Play when a device isn't ready yet right after loading (“501 Action Failed”), takes the track length from the file, and resumes after 10 s instead of a minute if the device stops mid-track.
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

🙏 Thanks to @Elicraftpvp for the detailed suggestion and the comparison video in #1!

---

🧪 **Beta / Testversion**

Das ist eine **Testversion** für alle, die neue Funktionen früh ausprobieren möchten. Sie kann noch Fehler enthalten. Die reguläre Version ist weiterhin [1.3.3](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/latest).

**Download:**
- **Windows 10/11:** `NeoNote-Setup-1.3.3.95.exe` – einfach über das vorhandene NeoNote installieren, Einstellungen und Bibliothek bleiben erhalten.
- **Arch Linux / CachyOS:** `neonote-1.3.3.95-linux-arch.zip` – entpacken und `./install.sh` (oder `makepkg -si`) ausführen. Ab 1.3.2 bietet NeoNote dieses Update selbst an, sobald Testversionen eingeschaltet sind.
- **Flatpak:** Testversionen gibt es in der Vorabversion [test](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/tag/test).

**Testversionen automatisch erhalten:** Einstellungen ▸ System (oder ▸ Über) ▸ „Auch Testversionen (Beta) anbieten“.

### ⚡ Verbesserungen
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
- **Anmeldefelder:** Enter in den Feldern für Jellyfin oder Last.fm verbindet jetzt, statt die Einstellungen zu schließen (und das Eingegebene zu verlieren). Passwortfelder haben ein Auge zum Einblenden des Passworts.
- **Streamen, robuster:** AirPlay nutzt jetzt immer mindestens 2 s Puffer (der Yamaha meldet nur 0,1 s, kleine WLAN-Hänger brachten ihn zum Stehen), verbindet sich bis zu ~35 s lang neu, falls der Receiver neu startet, und trennt tote Verbindungen schneller. DLNA wiederholt „Play“, wenn ein Gerät direkt nach dem Laden noch nicht bereit ist („501 Action Failed“), nimmt die Titellänge aus der Datei und setzt nach 10 s statt erst nach einer Minute fort, wenn das Gerät mitten im Titel aufhört.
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

🙏 Danke an @Elicraftpvp für den ausführlichen Vorschlag und das Vergleichsvideo in #1!
