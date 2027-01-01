# Änderungen

🇬🇧 [English](CHANGELOG.md) | 🇩🇪 **Deutsch**

## 1.5 (in Arbeit)

### Neue Funktionen
- **Einstellungen im Player:** Sie öffnen sich jetzt als Seite im Hauptfenster, mit Reitern oben, einer Karte je Einstellung und Schaltern statt Häkchen. Jede Änderung wird sofort gespeichert, der Player bleibt dabei bedienbar. In „Wird gespielt“ öffnen sie sich weiterhin in einem eigenen Fenster.
- **Neuer Reiter „Klang“:** Equalizer, gleiche Lautstärke (ReplayGain), Übergänge, Ausgabegerät und Geschwindigkeit an einem Ort. Das kleine Equalizer-Fenster bleibt und zeigt immer denselben Stand.
- **Besserer Equalizer:** 10 oder 31 Bänder, dazu eine Kurve, die den Gesamtklang zeigt. Eigene Voreinstellungen speicherst du unter einem Namen. Die Regler gehen in Schritten von 0,5 dB, ein Doppelklick setzt sie auf 0. Benachbarte Bänder verstärken sich nicht mehr gegenseitig, die eingebauten Voreinstellungen klingen dadurch etwas dezenter.
- **Einklappbare Navigation:** Der Button oben links (oder Strg+B) verkleinert die Navigation auf eine schmale Leiste mit Symbolen, die dabei weich größer werden. Die Namen erscheinen als Kurzinfo, Wiedergabelisten, automatische Listen und Jellyfin öffnen sich als kleines Menü. Die Breite wird gemerkt, Standard bleibt die breite Ansicht.
- **Mini-Player in drei Ansichten:** Neben der schmalen Leiste gibt es jetzt ein großes Cover mit mitlaufendem Songtext und eine Ansicht nur mit Cover, beide in den Farben des Covers. Die Steuerung erscheint, sobald die Maus darüber ist, die Größe ziehst du am Rand. Wechseln per Rechtsklick oder unter Einstellungen ▸ Darstellung. Ansicht, Größe und Platz merkt sich NeoNote.
- **Dateien auf den Mini-Player ziehen:** Musik und Ordner spielen sofort los, der Mini-Player bleibt offen. Nur bei Videos öffnet sich das große Fenster.
- **Großer Kopfbereich bei Alben und Interpreten:** das Cover vor einer weichgezeichneten Fassung, bei Interpreten das des laufenden Albums oder auf Wunsch ein Foto, dazu Titel, Jahr, Spielzeit und Buttons zum Abspielen. Beim Scrollen wird er schmal. Wer die bisherige Ansicht lieber mag, schaltet ihn unter Einstellungen ▸ Darstellung aus.
- **Play-Button auf den Covern:** Er erscheint unter der Maus und spielt das Album, den Interpreten oder das Genre direkt ab. Abschaltbar unter Einstellungen ▸ Darstellung.
- **Akzentfarbe folgt dem Cover:** Auf Wunsch nehmen Regler, Buttons und Auswahl weich die Farbe des laufenden Albums an (Einstellungen ▸ Darstellung, ab Werk aus).
- **Weiche Übergänge** beim Wechsel zwischen den Ansichten. Sie lassen sich mit den übrigen Animationen abschalten.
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

## 1.4.1 – 28.12.2026

### Verbesserungen
- **.deb- und .rpm-Paket** für Debian 13, Ubuntu ab 26.04 und Fedora ab 43. So installiert, lädt NeoNote neue Versionen selbst und installiert sie auf Wunsch.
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

## 1.4 – 23.12.2026

### Verbesserungen
- **Protokoll „Immer im Vordergrund“** sowie **Minimieren und Maximieren für das Einstellungsfenster.**
- **Protokoll aus „Wird gespielt“:** Ein Rechtsklick in „Wird gespielt“ (auch auf ein Video) bietet jetzt „Protokoll anzeigen…“.
- **Direkte Videoausgabe für sehr alte Grafikkarten:** neue Option unter Einstellungen ▸ Video ▸ Videoausgabe. Mit „Direkt“ zeichnet mpv das Video wie VLC selbst auf der Grafikkarte, ohne Umweg über NeoNote – deutlich sparsamer, für Rechner, auf denen Videos selbst im Performance-Modus noch ruckeln. Die Steuerleiste liegt dann unter dem Bild; im Vollbild blendet sie wie gewohnt aus. Klappt es auf einem Rechner nicht, schaltet NeoNote von selbst zurück. Reicht der Performance-Modus nicht, weist NeoNote einmal auf die Option hin.
- **„Bibliothek prüfen“ findet uneinheitliche CD-Nummern:** Ein neuer Abschnitt zeigt einzelne Titel, deren CD-Nummer vom Rest ihres Albums abweicht (meist, weil sie in der Datei fehlt) und die deshalb an der falschen Stelle stehen. „CD-Nummer angleichen“ korrigiert die angehakten; Strg+Z macht es rückgängig. Echte Alben mit mehreren CDs bleiben unberührt.
- **Titel mit Download-Ballast werden bereinigt:** Titel wie „Interpret - Titel (seite.com)“, „03 - Titel“ oder „Titel [www.….net]“ erkennt die Online-Suche jetzt, ordnet sie dem richtigen Stück zu und ersetzt sie durch den sauberen Titel samt Titelnummer – auch bei „Nur fehlende Angaben ergänzen“. Steht das Stück nicht auf dem Album, entfernt NeoNote wenigstens den Ballast.
- **Neuer Platzhalter {trackartist} beim Umbenennen:** setzt „Interpret - “ nur dort ein, wo er hilft – bei Samplern, Gastauftritten und losen Titeln ohne Album – und lässt ihn bei normalen Alben weg. Neue erste Vorgabe: {albumartist}/{album}/{track} {trackartist}{title}.
- **Ergebnis der Online-Suche auf einen Blick:** Nach der Suche für mehrere Alben (z. B. „Alle online suchen“ in „Bibliothek prüfen“) zeigt ein Fenster jedes Album mit dem, was gefunden wurde – Cover, Jahr, Genre, Titelnummern – und aus welcher Quelle, oder „Nichts gefunden“. Ein Doppelklick öffnet die Suche für dieses Album, um selbst einen Treffer zu wählen. „Bibliothek prüfen“ aktualisiert sich danach von selbst.
- **Gleich nach der Online-Suche umbenennen:** Im Dialog „Albuminformationen suchen“ gibt es das neue Häkchen „Dateien danach umbenennen und einsortieren“. Nach „Übernehmen“ öffnet sich für dieses Album das bekannte Fenster zum Umbenennen, schon mit den frisch ergänzten Tags – mit Vorschau, ohne deine Bestätigung wird nichts verschoben. Das geht auch, wenn nichts zu ergänzen ist, etwa um komische Dateinamen aufzuräumen. NeoNote merkt sich die Wahl.
- **Deezer als Ausweichquelle:** Ist MusicBrainz ausgelastet, nicht erreichbar oder findet nichts, fragt die Suche nach fehlenden Tags und Covern jetzt Deezer nach Cover, Titeln, Jahr und Genre. Übernommen werden nur Alben, deren Name, Interpret und Titelanzahl passen. Auch Cover, die das Cover Art Archive nicht hat, kommen so dazu. In der Suche für ein einzelnes Album stehen die Deezer-Treffer zusätzlich unter denen von MusicBrainz (mit Spalte „Quelle“). Abschaltbar unter Einstellungen ▸ Online-Informationen.
- **Schnellerer Start:** NeoNote weckt das Qt-Multimedia-Backend nur noch, wenn es wirklich gebraucht wird (wenn mpv fehlt). Vorher kostete allein das beim Start bis zu eine Sekunde – es lädt FFmpeg und sucht Hardware-Decoder. Unter Linux speichert Python den übersetzten Programmcode außerdem zwischen, statt ihn bei jedem Start neu zu übersetzen. Die Anbindung an die Medienanzeige des Systems folgt eine Sekunde nach dem Start, statt ihn aufzuhalten. Der Jellyfin-Katalog lädt wie die eigene Bibliothek aus einem Schnellstart-Zwischenspeicher.
- **Flüssigeres Video auf älteren Rechnern:** Neuer Performance-Modus unter Einstellungen ▸ Video ▸ Bildqualität. Er nutzt einfachere Filter, rechnet nicht größer als das Video selbst (ein 720p-Video im 4K-Vollbild wurde bisher in 4K berechnet) und holt die Bilder versetzt von der Grafikkarte ab, statt bei jedem Bild auf sie zu warten. Mit „Automatisch“ (Standard) schaltet NeoNote von selbst in den Performance-Modus, wenn ein Video ruckelt, und merkt sich das. Auf schnellen Rechnern ändert sich nichts.
- **Hörstatistik und Jahresrückblick:** Neuer Eintrag „Statistik“ in der Bibliothek – Hörzeit, Wiedergaben, Top-Interpreten, Top-Titel und Top-Alben mit Covern, dazu Diagramme nach Monat und Tageszeit. Wählbar pro Jahr, für die letzten 30 Tage oder gesamt (aus den Wiedergabezahlen, also auch rückwirkend). Mit „Jahresrückblick“ gibt es das Ganze als animierte Karten zum Durchklicken: Hörzeit, Interpret und Song des Jahres, Lieblingsmonat, dein Hörtyp, Genres – über weichgezeichneten Covern. Dafür merkt sich NeoNote ab jetzt, was du wann hörst, nur auf deinem Rechner; abschaltbar unter Einstellungen ▸ Funktionen, löschbar in der Statistik.
- **ReplayGain selbst berechnen:** NeoNote misst die Lautheit (EBU R128) und schreibt die ReplayGain-Werte für Titel und Album direkt in die Musikdateien – MP3, FLAC, Ogg, Opus, M4A und weitere. Per Rechtsklick auf ein Album, einen Interpreten oder ausgewählte Titel ▸ ReplayGain ▸ „Fehlende Werte berechnen“ oder „Alle neu berechnen“, oder für die ganze Bibliothek im Equalizer mit „Fehlende berechnen“. Vorhandene Werte, etwa aus foobar2000 oder Picard, bleiben dabei unangetastet. Läuft im Hintergrund, rund 100-mal schneller als Echtzeit, und lässt sich jederzeit abbrechen. Geschrieben wird sicher: erst in eine Kopie, die dann das Original ersetzt – ein Stromausfall hinterlässt so keine beschädigte Datei (abschaltbar unter Einstellungen ▸ Audio). Danach im Equalizer „Lautstärke angleichen“ einschalten, damit alle Titel gleich laut spielen.
- **Buttons unten rechts ein- und ausblenden:** Per Rechtsklick auf die Buttons oder unter Einstellungen ▸ Darstellung lässt sich jeder einzeln ausblenden – Interpreten-Infos, Songtext, Ausgabegerät, Equalizer und Mini-Player.
- **Kein Video mehr nach dem Neustart:** Lief beim Schließen ein Video, nimmt NeoNote es beim nächsten Start nicht wieder auf – wer einfach auf Abspielen drückt, landet nicht mehr mitten in einem Film. Musik in der Warteschlange bleibt erhalten. Weiterschauen geht wie gewohnt per Doppelklick auf das Video in der Bibliothek. Wer das Video beim Start wieder geöffnet haben möchte, schaltet das unter Einstellungen ▸ Video ein.
- **Infos und Songtext gleichzeitig:** Beide Buttons lassen sich jetzt zusammen einschalten. In der Bibliothek stehen rechts Wiedergabeliste, Interpreten-Infos und Songtext untereinander – jeder Bereich einzeln ein- und ausblendbar, die Trennlinien verschiebbar und gemerkt. In „Wird gespielt“ stehen die Infos über dem Songtext (bei wenig Höhe hat der Songtext Vorrang).
- **„Wird gespielt“ gestalten** unter Einstellungen ▸ Darstellung: Visualisierung, Covergröße (klein, mittel, groß), Coverform (eckig, abgerundet, rund), Spiegelung an oder aus und Songtext und Infos rechts oder links neben dem Cover.
- **Albumcover als Hintergrund:** Unter Einstellungen ▸ Darstellung ▸ Hintergrundbild zeigt NeoNote statt des Desktops das aktuelle Albumcover verschwommen hinter dem Glas und blendet beim Titelwechsel weich ins nächste über. Alternativ ein eigenes Bild; auf Wunsch nur in „Wird gespielt“, mit einstellbarer Unschärfe (von gut erkennbar bis zu weichen Farbflächen) und Abdunklung.
- **Spektrum-Balken unten links:** Ein Klick auf das kleine Bild neben dem Titel schaltet jetzt zwischen Cover, Waveform und Spektrum-Balken in der Akzentfarbe um.
- **Spektakuläre Effekte auf der Grafikkarte:** **Lichttunnel** (Ringe rasen auf einen zu, schneller mit dem Bass), **Flüssigkeit** (verwirbelte Farbströme, angetrieben von der Musik) und **Kaleidoskop** (zehn gespiegelte Segmente, die mit Bass und Höhen atmen) – in den Farben des Albumcovers. Ohne passende Grafikkarte senkt NeoNote die Auflösung automatisch, damit nichts ruckelt.
- **Vier neue Visualisierungen** in „Wird gespielt“ (Rechtsklick ▸ Visualisierung, oder Strg+Umschalt+V): **Ring ums Cover** – ein rundes Cover, um das das Spektrum strahlt und im Takt pulsiert; **Aurora** – weiche Polarlicht-Schleier, die mit der Musik wogen; **Partikel** – bei jedem Bassschlag stiebt ein Schwarm vom Cover davon; **Wellenband** – leuchtende Stränge fließen quer durchs Bild. Alle nehmen ihre Farben aus dem Albumcover.
- **Genauere Visualisierungen:** 20 Frequenzbänder statt 9, automatische Aussteuerung (leise und laute Titel füllen das Bild gleich gut) und Takterkennung; Balken und Wellen zeigen jetzt die echte Musik ohne künstliches Wackeln und laufen mit 60 Bildern pro Sekunde.

### Behobene Fehler
- **Videos unter Linux mit Mesa-Grafiktreibern auf dem Kopf:** NeoNote drehte das Bild abhängig von einer Treiberfunktion, die damit gar nichts zu tun hat. Aufgefallen ist es in einer virtuellen Maschine, es kann aber auch AMD- und Intel-Grafik betreffen. Die Ausrichtung ist jetzt bei jedem Treiber gleich.
- **Kein falscher sicherer Modus nach schnellem Neustart:** Wurde NeoNote wieder gestartet, während die vorige Instanz noch beim Beenden war, sah das wie ein Absturz aus – NeoNote startete dann im sicheren Modus, und beide schrieben ins selbe Protokoll. Jetzt wartet der neue Start kurz auf den alten. Dauert das Beenden ungewöhnlich lange, nennt das Protokoll außerdem die Schritte.
- **Umbenennen des laufenden Titels:** „Dateien umbenennen und einsortieren“ hat den gerade spielenden Titel stillschweigend ausgelassen. Jetzt sagt NeoNote Bescheid und benennt ihn automatisch um, sobald ein anderer Titel spielt; „Rückgängig“ erfasst ihn mit.
- **Online-Suche nennt den Grund:** Bricht die Suche nach fehlenden Tags und Covern ab, sagt NeoNote jetzt, warum (z. B. Zeitüberschreitung, Name nicht auflösbar, Fehlercode von MusicBrainz), statt immer nur „keine Verbindung“ zu melden. Jede fehlgeschlagene Anfrage steht außerdem im Protokoll.
- **Dateispeicherort öffnen:** NeoNote friert nicht mehr kurz ein, wenn der Dateimanager erst noch starten muss. Die Anfrage wird jetzt abgeschickt, ohne auf die Antwort zu warten.
- **Einstellungen bleiben vorn:** Beim Umschalten von „Eigene Fensterleiste“ rutschte das Einstellungsfenster hinter das Hauptfenster.
- **Schließen geht sofort:** Das Fenster verschwindet beim Beenden gleich, Speichern und Herunterfahren laufen unsichtbar weiter. Wer NeoNote direkt danach wieder startet, muss nicht mehr warten, bis die alte Instanz ganz beendet ist – vorher konnte das unter Windows ein, zwei Sekunden kosten.
- **Doppeltes ✕ mit Systemrahmen:** Ohne „Eigene Fensterleiste“ zeigte NeoNote neben dem ✕ von Windows bzw. des Desktops noch sein eigenes Schließen-Kreuz.
- **Windows: „Öffnen mit NeoNote“ holt das Fenster nach vorn.** Egal ob NeoNote schon lief oder neu startete, das Fenster ging oft nur in der Taskleiste auf und blieb hinter dem Explorer. Jetzt kommt es zuverlässig nach vorn.
- **Regler leichter zu bedienen:** Ein Klick irgendwo auf einen Regler (z. B. in den Einstellungen) setzt den Griff jetzt direkt dorthin, und man kann gleich weiterziehen – vorher musste man den Griff genau treffen.
- **Fenster Protokoll, „Fehler melden“ und Equalizer** öffnen jetzt mittig über NeoNote statt oben links auf dem Bildschirm und haben Buttons zum Minimieren (und wo sinnvoll Maximieren); ein Doppelklick auf die Titelleiste maximiert.
- **Cover in höherer Auflösung:** NeoNote hat jedes Cover mit höchstens 400×400 Pixeln gespeichert – zu klein für das große Cover in „Wird gespielt“, besonders bei Bildschirmskalierung. Jetzt werden Cover mit bis zu 800 Pixeln gespeichert und in voller Größe heruntergeladen (1200 statt 500 Pixel aus dem Cover Art Archive). Vorhandene Cover werden einmalig im Hintergrund neu aus der Musikdatei bzw. dem Ordner eingelesen, wenn es dort ein größeres Bild gibt.
- **Scharfe Cover bei Bildschirmskalierung über 100 %:** Das kleine Cover neben dem Titel, der Mini-Player, „Wird gespielt“, die Visualisierungen und einige Listen luden die Cover in der logischen Größe und zogen sie dann hoch – sie wirkten matschig. Jetzt werden sie in der echten Pixelgröße des Bildschirms geladen.

## 1.3.5 – 10.12.2026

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

## 1.3.4 – 02.12.2026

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

## 1.3.3 – 27.11.2026

### ✨ Neue Funktionen
- **8 neue Sprachen:** Französisch, Spanisch, Italienisch, Niederländisch, Polnisch, Portugiesisch (Brasilien), Russisch und Türkisch. Mit „Automatisch (Systemsprache)“ wählt NeoNote die Sprache des Systems selbst; einstellen lässt sie sich auch unter Einstellungen ▸ Darstellung ▸ Sprache. Die Übersetzungen wurden mit KI erstellt – wer die Sprache als Muttersprache spricht und etwas Holpriges findet: Korrekturen sind sehr willkommen (GitHub-Issue oder Pull-Request auf `i18n/<sprache>.json`).
- **Streamen – DLNA, Chromecast und AirPlay:** Der neue Streamen-Knopf neben der Lautstärke spielt Musik und Videos auf Geräten im Heimnetz ab – AV-Receiver (z. B. Yamaha MusicCast), Smart-TVs, Chromecast/Google TV, Netzwerk- und AirPlay-Lautsprecher. NeoNote findet sie selbst und wird zur Fernbedienung: Play/Pause, Weiter, Springen und Lautstärke steuern das Gerät, der nächste Titel folgt automatisch, Titel, Interpret und Cover erscheinen am Gerät. „Auf diesem PC weiterhören“ schaltet an derselben Stelle zurück. AirPlay: nur Musik, für Geräte, die unverschlüsselte Übertragung annehmen (Geräte mit Pflicht-Kopplung werden als nicht unterstützt angezeigt). Firewall: Unter Windows gibt der Installer NeoNote automatisch fürs Heimnetz frei; unter Linux erkennt NeoNote eine aktive Firewall (ufw, firewalld) und gibt sie mit einem Klick und deinem Passwort frei – beim ersten Mal bietet es das von selbst an (auch unter Einstellungen ▸ System). Getestet mit einem Yamaha-MusicCast-Receiver über DLNA und AirPlay; Chromecast ist noch nicht an einem echten Gerät getestet – Rückmeldungen willkommen. Ein Wunsch von Holgi aus dem Deskmodder-Forum.

### ⚡ Verbesserungen
- „Immer im Vordergrund“ hat jetzt das Kürzel **Strg+Alt+T** (Strg+Umschalt+T ist im Browser „geschlossenen Tab öffnen“ und wurde leicht versehentlich gedrückt), und ein kurzer Hinweis zeigt an, wenn es ein- oder ausgeschaltet wird. Danke an Holgi aus dem Deskmodder-Forum, dessen Meldungen dazu geführt haben.
- Kurzinfos lassen sich jetzt getrennt schalten: über Knöpfen und Symbolen (standardmäßig an) und über Titeln und Alben in Listen (standardmäßig aus) – Einstellungen ▸ Darstellung.

### 🐞 Behobene Fehler
- „Immer im Vordergrund“ wird beim Start erst nach ein paar Sekunden wiederhergestellt, wenn NeoNote flüssig läuft – fror es beim Start ein, lag sonst ein hängendes Fenster über allem. Im sicheren Modus bleibt es aus. Außerdem öffneten sich bei „Immer im Vordergrund“ Dialoge (Einstellungen, „Was ist neu?“ …) hinter dem Hauptfenster und sperrten es – NeoNote wirkte eingefroren. Dialoge erscheinen jetzt obenauf, und für die Windows-Einstellungen tritt NeoNote zurück, bis du wieder hineinklickst. Gemeldet von Holgi im Deskmodder-Forum.
- Windows: „Standard-Apps ▸ NeoNote“ zeigt keine leere Seite mehr, wenn die Verknüpfungen aus sind – Reste früherer Installationen werden entfernt.

## 1.3.2 – 26.11.2026

### ✨ Neue Funktionen
- **Updates und Beta-Kanal für das Arch-Paket:** Wurde NeoNote über die Arch-Zip installiert, lädt der Updater neue Versionen jetzt selbst und installiert sie in einem Terminalfenster (makepkg fragt dort nach dem Passwort), danach startet NeoNote neu. Testversionen (Beta) gibt es jetzt auch als Arch-Zip.
- **Sicherer Modus und Absturzbericht:** Endet NeoNote kurz nach dem Start unerwartet, startet es beim nächsten Mal einmal im sicheren Modus (ohne Hardware-Videodecodierung, Weichzeichner und Mediensteuerung) und zeigt einen Bericht zum Kopieren – unter Windows samt Eintrag aus der Ereignisanzeige. Der sichere Modus lässt sich auch dauerhaft einschalten (Einstellungen ▸ Über).
- **Musik und Videos mit NeoNote öffnen** wie bei VLC: Die Option im Installer (und der Knopf unter Einstellungen ▸ System) macht NeoNote jetzt zum Standard für alle Formate, für die noch kein Programm gewählt ist. Formate, die du oder Windows schon zugeordnet habt, schützt Windows – die stellst du von Hand um. Welche Formate, lässt sich auswählen: Musik und Videos getrennt oder einzeln – im Installer und später unter Einstellungen ▸ System. Ein Hinweis von Holgi aus dem Deskmodder-Forum.
- **Animierte Dialoge:** Einstellungen und andere Dialoge blenden sich beim Öffnen weich ein und gleiten leicht nach oben, beim Schließen blenden sie aus (Einstellungen ▸ Darstellung, abschaltbar).
- **Update-Fortschritt:** Aktualisiert sich NeoNote selbst, zeigt jetzt ein kleines Fenster im Look des Installers den Fortschritt – vorher passierte bis zum Neustart sichtbar nichts.
- **Beim Anmelden im Hintergrund starten** (Einstellungen ▸ System): NeoNote lädt beim Anmelden unsichtbar in die Systemleiste – ein Klick auf NeoNote öffnet das Fenster dann sofort. Schließen versteckt es nur, beendet wird über das Menü des Symbols.
- **Neuerungen nach einem Update:** Nach dem Aktualisieren zeigt NeoNote einmal, was in dieser Version neu ist (Einstellungen ▸ Über, abschaltbar). „Was ist neu?“ in der Update-Leiste beginnt jetzt direkt mit den Neuerungen. Beides ist in „Neue Funktionen“, „Verbesserungen“ und „Behobene Fehler“ gegliedert.
- **Deinstallation:** Wie bei VLC bietet der Deinstaller jetzt an, auch Bibliothek, Wiedergabelisten, Einstellungen und zwischengespeicherte Cover zu löschen (Standard: alles behalten; Musik- und Videodateien werden nie angefasst). Ein Hinweis von Holgi aus dem Deskmodder-Forum.
- **Flüssigeres Verschieben auf älteren Rechnern (Windows):** Einstellungen ▸ Darstellung ▸ „Weichzeichner beim Verschieben pausieren“ – der Weichzeichner ist nur während des Ziehens oder Größenänderns aus.
- **Beta-Kanal:** Einstellungen ▸ System oder ▸ Über ▸ „Auch Testversionen (Beta) anbieten“ – der Updater bietet dann auch Testversionen an, bevor sie offiziell erscheinen.

### ⚡ Verbesserungen
- Kurzinfos wirken zarter: durchscheinender, feinerer Rand, auch unter Windows sauber runde Ecken (ohne den harten Windows-Schatten).
- Kurzinfos sind jetzt standardmäßig aus (Einstellungen ▸ Darstellung ▸ „Kurzinfos beim Darüberfahren mit der Maus anzeigen“).
- Testversionen zeigen „Beta“ hinter der Versionsnummer.
- **Schnellerer Start:** Die fertig sortierte Bibliothek (Alben, Sampler, Editionen) liegt in einem Schnellstart-Zwischenspeicher – bei großen Bibliotheken dauert dieser Schritt nur noch etwa ein Drittel.
- **Sofortige Rückmeldung beim Start (Windows):** Ein Startbild erscheint direkt beim Klick auf NeoNote, noch bevor Python und Qt geladen sind – vorher passierte rund zwei Sekunden lang nichts.
- **Ein laufendes NeoNote öffnet sich viel schneller (Windows):** Es übergibt an die laufende Instanz, bevor Qt geladen wird – spürbar vor allem mit „Beim Anmelden im Hintergrund starten“ und beim Öffnen von Dateien.

### 🐞 Behobene Fehler
- Arch-Zip: `./install.sh` brach mit „en.json wurde nicht gefunden“ ab (1.3.1). Behoben.
- Windows: Nach dem Installieren oder Aktualisieren konnte ein leerer Ordner „NeoNote-Setup.tmp“ in „Programme“ zurückbleiben. Der Installer entfernt ihn jetzt zuverlässig, der Deinstaller räumt auch Reste älterer Versionen weg. Gemeldet von Holgi im Deskmodder-Forum.
- Darstellung: Farbwechsel und Weichzeichner reagierten träge. Der Weichzeichner schaltet jetzt sofort um, und bei Farbwechseln liest NeoNote nicht mehr alle Cover neu von der Platte.
- Einstellungen öffnen schneller: Geräteliste und Dateizuordnung laden erst direkt nach dem Öffnen.
- Einstellungen: Das Fenster öffnet wieder in der gewohnten Größe und lässt sich kleiner ziehen; lange Reiter scrollen, statt gequetscht zu werden.
- **Hängendes NeoNote im Hintergrund (Windows):** Reagierte ein laufendes (z. B. vorgeladenes) NeoNote nicht mehr, passierte beim Klick auf NeoNote einfach gar nichts. Jetzt merkt NeoNote das nach ein paar Sekunden und bietet an, die hängende Instanz zu beenden und neu zu starten.
- Das Startbild beim Klick wird zur Sicherheit noch einmal geschlossen, falls es aus irgendeinem Grund stehen bleibt; Dialoge schließen sich auch dann, wenn ihre Ausblend-Animation hängt.

## 1.3.1 – 24.11.2026

### ⚡ Verbesserungen
- **Immer im Vordergrund:** Stecknadel-Knopf neben „Minimieren“ (und im ☰-Menü, Strg+Umschalt+T). Ein Wunsch von Holgi aus dem Deskmodder-Forum.
- Kurzinfos (Tooltips) und Rechtsklick-Menüs passen jetzt zum Fenster: durchscheinend, mit runden Ecken und Weichzeichner. Abschaltbar unter Einstellungen ▸ Darstellung.

### 🐞 Behobene Fehler
- Update-Prüfung: Ist die GitHub-API nicht erreichbar (z. B. Abfragelimit), nutzt NeoNote die Release-Seite; die Meldung nennt jetzt den Grund.
- Update-Prüfung und alle Online-Funktionen scheiterten auf frischen Windows-Installationen (z. B. Windows-Sandbox) mit „Keine Verbindung zu GitHub“: Windows lädt fehlende Stammzertifikate erst nach, wenn ein Browser sie braucht. NeoNote bringt jetzt eine eigene Zertifikatsliste als Rückfall mit.
- Windows: „Immer im Vordergrund“ hielt das Fenster nicht oben – noch am Veröffentlichungstag im Download von 1.3.1 behoben.
- Einstellungen: Das Fenster ist hoch genug für den größten Reiter (vorher wurden Zeilen zusammengequetscht).

## 1.3 – 23.11.2026

### ✨ Neue Funktionen
- **Überblenden** zwischen Titeln (Einstellungen ▸ System ▸ Übergänge, 1–12 Sekunden): Der nächste Titel wird eingeblendet, während der laufende ausklingt. Innerhalb eines Albums bleibt es auf Wunsch lückenlos – Live- und Konzeptalben werden nicht zerhackt.
- **Wiedergabegeschwindigkeit** 0,5× bis 2× mit Tonhöhenkorrektur (☰-Menü) – praktisch für Hörbücher und Podcasts; eine Anzeige in der Steuerleiste zeigt, wenn es nicht 1× ist.
- **Ausgabegerät wählen und bitgenaue Wiedergabe** für externe DACs (Einstellungen ▸ System ▸ Audioausgabe): exklusiver Zugriff (unter Windows WASAPI exklusiv), die Musik geht unverändert in Abtastrate und Bittiefe der Datei ans Gerät – ohne Lautstärke, Equalizer, ReplayGain oder Umrechnung. Wer trotzdem lieber mit dem Regler in NeoNote arbeitet, kann das zuschalten (exklusiv, aber nicht mehr streng bitgenau).
- **Ordneransicht:** durch die Musikordner stöbern wie im Dateimanager – Ordner als Kacheln mit Coverstapeln, die Titel eines Ordners als Liste (neuer Eintrag „Ordner“ in der Navigation).
- **Dateien umbenennen und einsortieren** nach Muster, z. B. `{albumartist}/{album}/{track} {title}` – mit Vorschau, bevor etwas verschoben wird. `.lrc`-Dateien wandern mit, Sterne, Wiedergabezähler und Wiedergabelisten werden nachgezogen, leere Ordner entfernt. Organisieren ▸ „Letztes Einsortieren rückgängig machen“ holt alles zurück.
- **Scrobbeln** zu ListenBrainz (Benutzer-Token) und Last.fm (eigener, kostenloser API-Schlüssel, das Passwort wird nicht gespeichert): Ein Titel zählt, wenn er wirklich zur Hälfte (oder 4 Minuten) gehört wurde; ohne Verbindung wird nachgereicht.
- **Infos zum Interpreten** in „Wird gespielt“ und rechts in der Bibliothek (Knopf neben dem Songtext, `Strg+I`): Biografie aus der Wikipedia, Lebensdaten, Herkunft und Genres von MusicBrainz, ähnliche Interpreten von ListenBrainz – die aus deiner Sammlung sind anklickbar.
- **Visualisierung** in „Wird gespielt“ (Rechtsklick ▸ Visualisierung, `Strg+Umschalt+V`): Spektrum-Balken mit fallenden Spitzen oder fließende Wellen in der Akzentfarbe – aus echten Frequenzbändern der Musik.
- **Auto-DJ:** Rechtsklick auf einen Titel ▸ „Auto-DJ ab diesem Titel“ oder ☰ ▸ Auto-DJ – passende Musik ohne Ende aus der eigenen Sammlung (gleiches Genre, ähnliche Interpreten, ähnliche Zeit, deine Bewertungen), nie zweimal derselbe Interpret hintereinander.
- **Sternbewertungen stehen jetzt in den Musikdateien**, so wie es Windows Media Player macht: bei MP3 und WMA im Format von WMP (WMP12 zeigt sie also auch an), bei FLAC, Ogg und Opus als `FMPS_RATING` (lesen Strawberry, Clementine, Amarok). Damit überstehen die Sterne Abstürze, Neuinstallationen und den Wechsel zwischen Windows und Linux. Schon vergebene Sterne trägt NeoNote einmalig nach. Das Änderungsdatum der Datei bleibt gleich, Sicherungs- und Sync-Programme halten die Dateien also nicht für neu. Der gerade laufende Titel wird erst nach dem Ende beschrieben. Abschaltbar unter Einstellungen ▸ Online-Informationen.

### ⚡ Verbesserungen
- Installer: Statt des grauen Kastens „Setup wird vorbereitet …“ erscheint beim Entpacken ein Startfenster im NeoNote-Look – mit Neon-Note, Version und laufendem Fortschrittsbalken; es blendet sich aus, sobald das Setup-Fenster da ist.
- Die Einstellungen haben jetzt **OK**, **Übernehmen** und **Abbrechen**: „Übernehmen“ speichert, ohne das Fenster zu schließen. Das Fenster ist breit genug für alle Reiter.
- Dialoge haben genau dieselbe Deckkraft wie das Hauptfenster, und der Deckkraft-Regler reagiert sofort (nur neu zeichnen statt die ganze Darstellung neu aufzubauen).

### 🐞 Behobene Fehler
- Filme mit 5.1/7.1-Ton (z. B. DTS) hatten an Stereo-Lautsprechern und Kopfhörern keine Stimmen, weil der Mittenkanal verloren ging. NeoNote mischt Filmton jetzt selbst auf Stereo; mit Surround-Anlage lässt sich unveränderte Mehrkanal-Ausgabe einschalten (Einstellungen ▸ Video).
- Flatpak: mpv startete nicht (fehlende Lua-Optionen), dadurch lief alles über den schwächeren Ersatzweg Qt Multimedia – keine Bild-Untertitel, kein DTS-Ton, Hänger. Behoben; der Ersatzweg stürzt unter Linux außerdem nicht mehr ab.
- Songtexte: Steht in der Datei nur ein einfacher Text ohne Zeitstempel (häufig bei gerippten MP3s), sucht NeoNote jetzt zusätzlich bei LRCLIB nach einem zeitgesteuerten Text und nimmt diesen – so läuft der Text mit. Einfache Texte wandern außerdem langsam mit dem Lied mit.
- Bei ausgeblendeter Wiedergabeliste springt der Songtext-Knopf nicht mehr nach „Wird gespielt“, sondern blendet die Wiedergabeliste mit dem Songtext darunter ein.
- In NeoNote gelöschte Sterne bleiben gelöscht – „Komplett neu einlesen“ holt keine alte Bewertung aus der Datei mehr zurück.
- Linux: Dialoge waren deckend mit schwarzen Ecken statt durchscheinend mit runden Ecken. Behoben.
- Linux/KDE: Das NeoNote-Fenster fehlte in der Fensterleiste (angeheftete Starter wurden nicht als geöffnet markiert); das App-Symbol hat jetzt einen Rand, damit der Strich für „geöffnet“ darunter sichtbar ist.
- Flatpak: Musikordner auf anderen Laufwerken (z. B. `/media/…` oder interne NTFS-Platten) lassen sich jetzt hinzufügen; ist ein Ordner nicht lesbar, sagt NeoNote das verständlich. Dialogknöpfe zeigen keine KDE-Symbole mehr.

## 1.2 – 20.11.2026

### ✨ Neue Funktionen
- **Videos über mpv:** Videos laufen jetzt über mpv, das direkt auf der Grafikkarte zeichnet – flüssiges 4K, HDR-Videos mit richtigen Farben auf normalen Bildschirmen, Hardware-Decodierung über D3D11VA, VA-API oder NVDEC. Bild-Untertitel von Blu-rays und DVDs (PGS, VobSub) funktionieren jetzt, ebenso .ass- und .vtt-Untertitel. Untertitel weichen nach oben aus, solange die Steuerleiste eingeblendet ist. Abschaltbar unter Einstellungen ▸ Video; ohne mpv laufen Videos wie bisher über Qt Multimedia.
- War zuletzt ein Video geöffnet, zeigt NeoNote beim Start nicht mehr dessen Standbild; das Video steht nur in der Warteschlange und setzt beim Abspielen an der letzten Stelle fort. Wer das Standbild wieder möchte: Einstellungen ▸ Video.
- **Absturzschutz für Videos:** Stürzt NeoNote beim Start eines Videos ab, decodiert es beim nächsten Mal ohne Hardwarebeschleunigung; passiert es dann wieder, laufen Videos über Qt Multimedia. Ein Hinweis sagt, was umgestellt wurde. Unter Windows nutzt mpv die stabilen Kopier-Modi (z. B. `d3d11va-copy`) – decodiert wird weiter auf der Grafikkarte.
- **Intelligente Wiedergabelisten** wie im WMP12: Regeln für Interpret, Albuminterpret, Album, Titel, Genre, Jahr, Bewertung, Wiedergaben, zuletzt gespielt, hinzugefügt, Länge, Dateityp und Ordner – z. B. „Genre enthält Rock“ und „Jahr zwischen 1980 und 1989“ oder „noch nie gespielt“. Alle oder mindestens eine Regel, begrenzbar auf eine Anzahl Titel oder Minuten, sortiert nach Wunsch (auch zufällig, täglich neu gemischt). Der Editor zeigt sofort, wie viele Titel passen. Die Listen aktualisieren sich von selbst und stehen mit Blitz-Symbol bei den Wiedergabelisten (Organisieren ▸ „Neue intelligente Wiedergabeliste…“ oder Rechtsklick auf „Wiedergabelisten“).
- **Einschlaf-Timer** (☰-Menü und Systemleiste): nach 15, 30, 45, 60, 90 Minuten oder einer eigenen Zeit, nach diesem Titel oder nach diesem Album. Am Ende wird die Lautstärke in 10 Sekunden ausgeblendet und die Wiedergabe angehalten – „Abspielen“ macht später an derselben Stelle weiter. Solange er läuft, zeigt ein Mond in der Steuerleiste die Restzeit; ein Klick darauf ändert oder beendet ihn.
- **Kapitel:** Filme mit Kapiteln zeigen im Spuren-Menü eine Kapitelliste; `Strg+Bild↓` / `Strg+Bild↑` springt zum nächsten bzw. vorherigen Kapitel.
- **Songtexte** in „Wird gespielt“: Das Cover rückt nach links, rechts steht der Text. Zeitgesteuerte Texte laufen mit, die aktuelle Zeile ist hervorgehoben; ein Klick auf eine Zeile springt dorthin, mit dem Mausrad lässt sich vor- und zurückblättern. Quellen in dieser Reihenfolge: eine `.lrc`-Datei mit gleichem Namen neben dem Titel, ein in der Datei gespeicherter Text (MP3, FLAC, OGG, M4A, WMA …), sonst online von **LRCLIB** (abschaltbar unter Einstellungen ▸ Online-Informationen). Ein- und ausblenden über den neuen Knopf in der Steuerleiste oder `Strg+T`. In der Bibliothek erscheint der Text rechts unter der Wiedergabeliste (Höhe per Teiler einstellbar), in „Wird gespielt“ groß neben dem Cover. Per Rechtsklick lässt sich ein gefundener Online-Text als `.lrc` neben dem Titel speichern.
- **Dialoge im Look des Fensters:** Bei eigener Fensterleiste haben jetzt auch Einstellungen, Equalizer, Albuminfos, Rückfragen und alle anderen Dialoge keinen Systemrahmen mehr, sondern eine eigene Titelleiste, runde Ecken und denselben durchscheinenden, weichgezeichneten Hintergrund wie das Hauptfenster (etwas deckender, damit Text gut lesbar bleibt). Verschieben an der Titelleiste, Größe ändern an den Rändern. Abschaltbar unter Einstellungen ▸ Darstellung.
- **Weiterschauen:** Lange Videos und Hörbücher (ab 20 Minuten) merken sich, wo du aufgehört hast, und setzen beim nächsten Mal dort fort. Wer bis kurz vor Schluss geschaut hat, beginnt wieder von vorn. Abschaltbar unter Einstellungen ▸ Video.
- **Flatpak** für alle Linux-Systeme (Fedora, Ubuntu, Mint, openSUSE, Steam Deck …): `NeoNote-1.2-x86_64.flatpak` hängt an der Release, Installation per Doppelklick in Discover/GNOME Software oder mit `flatpak install`. Bringt libmpv und alles Nötige mit; Updates zeigt NeoNote an, installiert werden sie über Discover bzw. `flatpak update`.

### 🐞 Behobene Fehler
- Beim Bearbeiten direkt in der Titelliste (F2) war der markierte Text weiß auf hellem Grund und kaum lesbar; außerdem schnitt das Eingabefeld die Schrift oben und unten ab.
- Nach einem Film blieb beim Hören von Musik der Knopf „Spuren“ stehen.
- Bibliothek, Statistik (Bewertungen, Wiedergabezähler, „Zuletzt gespielt“), Bearbeitungen und Wiedergabelisten werden jetzt sicher gespeichert: erst in eine Hilfsdatei, dann getauscht, die vorige Fassung bleibt als `.bak`. Stürzt NeoNote mitten im Speichern ab, geht nichts mehr verloren – beim nächsten Start wird die Sicherung gelesen.

## 1.1.9 – 20.11.2026

### ✨ Neue Funktionen
- **Interpreten zusammenführen** wie im WMP12: In der Interpretenansicht eine Kachel (oder mehrere markierte) auf einen anderen Interpreten ziehen. Nach einer Rückfrage wandern alle Titel dorthin – Interpret bzw. Albuminterpret wird auf den Zielnamen gesetzt (in die Dateien geschrieben oder nur in der Bibliothek, je nach Einstellung).
- **Angaben neben dem Cover anklickbar:** In der Titelliste öffnet ein Klick auf Albumtitel, Interpret, Genre oder Jahr die passende Ansicht. Neu ist dabei die Jahresansicht mit allen Alben aus diesem Jahr, wie im WMP12.

### ⚡ Verbesserungen
- Wie im WMP12 lässt sich das Fenster jetzt auch an der Steuerleiste unten verschieben – an allen freien Stellen und über Titel und Interpret. Doppelklick dort maximiert, wie oben.
- Zurück und Vor merken sich ihren Verlauf jetzt auch über einen Neustart hinweg (die letzten 50 Ansichten, mit Scrollposition).
- Installer: Läuft NeoNote noch, bittet der Installer es jetzt, sich selbst zu beenden – so werden Wiedergabeposition und Verlauf noch gespeichert. Erst wenn das nach ein paar Sekunden nicht geklappt hat, wird es wie bisher hart beendet. (Wirkt ab dem Update von 1.1.9 auf spätere Versionen.)
- Absturzprotokoll: Stürzt NeoNote ab, steht in `crash.log` im Datenordner, wo es passiert ist und welches Video bzw. welche Spur zuletzt geöffnet war.
- Beim Start schreibt NeoNote die Dauer jedes Startschritts in `startup.log` im Datenordner – hilft, langsame Starts aufzuspüren.
- Im Menü ☰ steht „Befehlsleiste anzeigen“ jetzt bei „Darstellung…“ statt ganz unten.
- Windows 11: Die Titelleisten der Dialoge (Einstellungen, Equalizer, Albuminfos …) haben jetzt dieselbe Farbe wie das Fenster – eine durchgehende Fläche statt eines abgesetzten Balkens. Gilt auch fürs Hauptfenster mit Systemrahmen und passt sich beim Farbwechsel sofort an.

### 🐞 Behobene Fehler
- Absturz beim Einschalten von Bild-Untertiteln (PGS von Blu-rays, VobSub von DVDs, DVB) in MKV-Videos: Qt Multimedia kommt damit nicht zurecht. NeoNote erkennt diese Spuren jetzt selbst und zeigt sie im Menü ausgegraut („noch nicht unterstützt“); Text-Untertitel funktionieren wie gewohnt.
- Große Videos (4K, HDR) stauen keine Bilder mehr auf: Kommen sie schneller, als NeoNote sie zeichnen kann, werden Zwischenbilder ausgelassen. Ganz flüssig wird 4K-HDR erst mit der Wiedergabe über mpv (geplant für 1.2).

## 1.1.8 – 19.11.2026

### ✨ Neue Funktionen
- **Updates:** NeoNote sucht auf Wunsch nach neuen Versionen – bei jedem Start, einmal am Tag (Standard), einmal pro Woche oder nie (Einstellungen ▸ System ▸ Updates, außerdem „Nach Updates suchen“ unter Über NeoNote). Es wird nur die Release-Seite auf GitHub gelesen.
  - Windows: „Jetzt aktualisieren“ lädt den Installer (Prüfsumme wird kontrolliert), installiert ihn still und startet NeoNote neu. Alternativ: automatisch herunterladen und beim Beenden installieren.
  - Linux: Hinweis mit „Was ist neu?“; aktualisiert wird über die Paketverwaltung.
- **Installer:** Desktop-Verknüpfung, „Öffnen mit“ und Standardplayer sind bei der Installation nicht mehr vorausgewählt – du entscheidest selbst. Updates aus NeoNote heraus übernehmen die bisherige Einrichtung.
- **Sampler:** Alben mit vielen verschiedenen Interpreten erscheinen als ein Album unter „Verschiedene Interpreten“ statt verstreut bei jedem einzelnen Interpreten. Erkannt am Sampler-Kennzeichen in den Tags oder daran, dass im selben Ordner mindestens drei Interpreten dasselbe Album ohne Albuminterpreten haben. An den Dateien ändert sich nichts; ein selbst gesetzter Albuminterpret hat immer Vorrang.
- **Menü ☰ neben dem Zahnrad:** Alles aus „Organisieren“ gibt es jetzt auch als Menü rechts neben dem Zahnrad. Ist die Befehlsleiste ausgeblendet, erscheinen Zahnrad und Menü oben in der Titelleiste, und über das Menü lässt sich die Befehlsleiste wieder einblenden.
- **Einstellungen ▸ Über:** „Über NeoNote“ ist jetzt ein eigener Reiter in den Einstellungen – mit Datum der Version, Credits, den genauen Versionen von FFmpeg (für Videos und für Musik in mpv), Qt und mpv sowie „Versionen kopieren“ für Fehlermeldungen.
- **Einstellungen ▸ Video:** Hardwarebeschleunigung wählbar (Automatisch, nur Prozessor oder ein bestimmtes Verfahren wie D3D11VA, VA-API oder CUDA) und GPU-Umwandlung abschaltbar – hilfreich, wenn ein Video ruckelt oder schwarz bleibt. Außerdem: bevorzugte Tonspur, Untertitel automatisch einschalten (nie, bei fremdsprachigem Ton oder immer) mit Wunschsprache, und ob eine gleichnamige .srt-Datei automatisch geladen wird.
- **Zeitanzeige:** Ein Klick wechselt jetzt zwischen drei Anzeigen: verstrichene Zeit / Länge, Restzeit / Länge und nur die Restzeit.
- **Windows: mpv ist dabei.** `libmpv-2.dll` liegt dem Installer bei – Equalizer und lückenlose Wiedergabe laufen sofort, ohne Download. Mit jedem Update kommt auch eine aktuelle libmpv (mit eigenem FFmpeg). Eine früher heruntergeladene Kopie wird entfernt.

### 🔄 Geändert
- „Wird gespielt“ bei Musik wieder wie in 1.1.5: normale Titelleiste oben mit Zurück/Vor und den Fensterknöpfen (ohne Suche und Überschrift), Steuerleiste unten. Der doppelte Bibliotheks-Knopf oben rechts im Bild entfällt – er sitzt unten rechts in der Steuerleiste. Die über dem Bild schwebenden, ausblendenden Leisten gibt es weiterhin bei Videos.

### 🐞 Behobene Fehler
- Das Einstellungsfenster schloss sich mit ✕ oder „Abbrechen“ spürbar verzögert, weil die ganze Darstellung neu aufgebaut wurde – auch ohne Änderungen. Jetzt wird nur zurückgenommen, was du wirklich geändert hast. Ebenso beim Ein- und Ausblenden der Befehlsleiste: Das geht jetzt sofort.
- Bei Titeln über einer Stunde wurde die Zeitanzeige abgeschnitten („12:01 …:03:11“). Das Feld passt sich jetzt an.
- „Zurück“ aus einem Interpreten oder Album führte in der Interpreten- und Albenansicht wieder ganz nach oben. Jetzt landest du an derselben Stelle wie vorher, und der eben geöffnete Eintrag ist markiert (auch mit „Vor“).
- Musikordner mit Ordner-Verknüpfungen (Symlinks), die auf einen übergeordneten Ordner zeigen, wurden mehrfach eingelesen – Titel erschienen doppelt. Jeder Ordner wird jetzt nur einmal gelesen.

## 1.1.7 – 19.11.2026

### 🐞 Behobene Fehler
- Liegt ein Album doppelt vor (z. B. einmal als FLAC, einmal als MP3 in eigenen Ordnern), wurden beide Fassungen zu einem Album zusammengeworfen. Jetzt erscheinen sie wie im WMP12 als getrennte Alben, mit dem Format neben dem Jahr („2000 · FLAC“). Alben, die nur auf mehrere Ordner verteilt sind (CD1/CD2), bleiben zusammen.
- Springen per Buchstabe in der Interpreten- und Albenansicht: Der Abschnitt erscheint jetzt oben statt am unteren Rand.
- Fortschrittsbalken und Lautstärkeregler zeigen beim Darüberfahren eine Hand als Mauszeiger.
- Die Hover- und Auswahlfläche in der Titelliste reichte über den Albumcover-Block hinaus. Sie bleibt jetzt bei den Titelspalten.

## 1.1.6 – 18.11.2026

### ⚡ Verbesserungen
- „Wird gespielt“ bei Musik wie bei Videos: Statt der Titelleiste mit Suche gibt es nur noch eine schmale Leiste mit Titel, Minimieren, Maximieren und Schließen. Oben und unten laufen die Leisten jetzt durchgehend transparent ins Bild aus – ohne Kanten und Trennlinien.
- Ziehen der Fenstergröße deutlich flüssiger: Kacheln werden als fertige Bilder gezeichnet, ihre Größe liest Qt direkt aus dem Modell, der Fensterhintergrund wird schneller gefüllt (bei 800 Interpreten etwa doppelt so schnell).

### 🐞 Behobene Fehler
- Windows: Der Weichzeichner wird beim Ziehen der Fenstergröße nicht mehr bei jeder kurzen Pause neu gesetzt (das ganze Fenster wurde dabei neu gezeichnet).
- Der Größenpfeil vom Fensterrand blieb stehen, wenn man die Maus ohne Klick zurück ins Fenster bewegte.

## 1.1.5 – 17.11.2026

### Neu seit 1.1.0
- **Jellyfin-Anbindung:** Musik vom eigenen Jellyfin-Server mit denselben Ansichten wie die eigene Bibliothek. Wählbare Streaming-Qualität (Original bis 128 kbit/s), Titel und Alben offline speichern, Favoriten und gespielte Titel werden mit dem Server abgeglichen.
- **Bibliothek prüfen:** findet doppelte Titel (beste Fassung vorausgewählt), Alben ohne Cover, lückenhafte Tags und fehlende Dateien; verschobene Dateien werden wiedergefunden.
- **Englische Oberfläche:** Sprache unter Einstellungen ▸ Darstellung, automatisch nach Systemsprache.
- **„Über NeoNote“** mit Version, verwendeten Bausteinen und Datenordnern.
- **Kein Standby während der Wiedergabe** (wie im WMP): Bei Musik bleibt der Rechner wach, bei Videos zusätzlich der Bildschirm. Abschaltbar unter Einstellungen ▸ System.

### ⚡ Verbesserungen
- Flüssiges Scrollen auch bei sehr großen Bibliotheken: Cover laden im Hintergrund und werden beim Entpacken gleich verkleinert, Cover-Stapel und Album-Blöcke werden nur einmal gezeichnet. Bei 800 Interpreten etwa 4–8 ms statt 17–80 ms pro Bild.
- Schnellerer Start: die Titelliste wird nur noch einmal statt dreimal aufgebaut, die zuletzt geöffnete Ansicht erscheint direkt, die Suche nach geänderten Dateien beginnt erst, wenn das Fenster steht.
- Unter Windows deutlich schnelleres Prüfen der Musikordner auf Änderungen.

### 🐞 Behobene Fehler
- Windows: Minimieren und Wiederherstellen werden jetzt wie bei anderen Programmen animiert (vorher verschwand das Fenster einfach).
- Windows: Ein an die Taskleiste angeheftetes NeoNote (auch mit eigenem Symbol) erzeugte beim Start einen zweiten Taskleisten-Knopf. Fenster und angeheftetes Symbol gehören jetzt zusammen.
- Windows: „Als Standardplayer festlegen“ öffnete den Explorer statt der Windows-Einstellungen.
- Ein erneuter Start von NeoNote holt das laufende Fenster jetzt auch aus der Systemleiste oder dem Mini-Player zurück.
- Windows: `NeoNote.exe` trägt jetzt Programmname und Version (Task-Manager, Mediensteuerung, Dateieigenschaften).
- Gespeicherte Platzhalter wie „Unbekannter Interpret“ oder „Internetradio“ erscheinen in der gewählten Sprache.

## 1.0.8
- Sicherheit: Der Installer entpackt nicht mehr in den Temp-Ordner, die Verbindung zwischen zwei NeoNote-Fenstern nimmt nur Anfragen des eigenen Benutzers an, Titel aus Dateien werden nur als reiner Text angezeigt.

## 1.0
- Erste vollständige Version für Linux und Windows.
