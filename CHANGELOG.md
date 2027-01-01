# Changelog

🇬🇧 **English** | 🇩🇪 [Deutsch](CHANGELOG.de.md)

## 1.5 (in progress)

### New features
- **Settings inside the player:** they now open as a page in the main window, with tabs at the top, one card per setting and switches instead of check boxes. Every change is saved right away, and the player stays usable meanwhile. In “Now playing” they still open in a separate window.
- **New “Sound” tab:** equalizer, equal loudness (ReplayGain), transitions, output device and speed in one place. The small equalizer window stays and always shows the same state.
- **Better equalizer:** 10 or 31 bands, plus a curve showing the overall sound. You can save your own presets under a name. The sliders move in steps of 0.5 dB, and a double-click sets them to 0. Neighboring bands no longer boost each other, so the built-in presets sound a little more subtle.
- **Collapsible navigation:** the button at the top left (or Ctrl+B) reduces the navigation to a narrow bar with icons, which grow smoothly. Names appear as tooltips; playlists, automatic lists and Jellyfin open as a small menu. The width is remembered, and the default stays wide.
- **Mini player with three views:** besides the slim bar there is now a large cover with synced lyrics and a view with just the cover, both in the colors of the cover. The controls appear when the mouse is over it, and you resize it by dragging the edges. Switch with a right-click or under Settings ▸ Appearance. NeoNote remembers the view, size and position.
- **Drop files onto the mini player:** music and folders start playing right away, and the mini player stays open. Only videos open the large window.
- **Large header for albums and artists:** the cover in front of a blurred version (for artists that of the playing album, or a photo if you like), with title, year, playing time and play buttons. It shrinks while scrolling. If you prefer the previous view, turn it off under Settings ▸ Appearance.
- **Play button on covers:** it appears under the mouse and plays the album, artist or genre right away. You can turn it off under Settings ▸ Appearance.
- **Accent color follows the cover:** if you like, sliders, buttons and selection softly take on the color of the playing album (Settings ▸ Appearance, off by default).
- **Smooth transitions** when switching between views. They can be turned off together with the other animations.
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

## 1.4.1 – 2026-12-28

### Improvements
- **.deb and .rpm packages** for Debian 13, Ubuntu 26.04 or newer and Fedora 43 or newer. Installed this way, NeoNote downloads new versions itself and installs them on request.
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

## 1.4 – 2026-12-23

### Improvements
- **Log “Always on top”** and **minimize and maximize for the settings window.**
- **Log from “Now playing”:** right-clicking in “Now playing” (also on a video) now offers “Show log…”.
- **Direct video output for very old graphics cards:** new option under Settings ▸ Video ▸ Video output. With “Direct”, mpv draws the video itself on the graphics card like VLC, without detours through NeoNote – much lighter, for computers where videos still stutter in performance mode. The control bar then sits below the picture; in full screen it hides as usual. If it doesn't work on a computer, NeoNote switches back by itself. When performance mode isn't enough, NeoNote points to the option once.
- **Library check finds inconsistent disc numbers:** a new section “Inconsistent disc numbers” lists single tracks whose disc number differs from the rest of their album (usually because it is missing in the file) and therefore appear in the wrong place. “Align disc number” fixes the ticked ones; Ctrl+Z undoes it. Real multi-disc albums are left alone.
- **Titles with download clutter get cleaned up:** titles like “Artist - Title (site.com)”, “03 - Title” or “Title [www.….net]” are now recognized during the online search, matched to the right track and replaced with the clean title and track number – also in “add missing only” mode. If the track is not on the album, NeoNote at least removes the clutter.
- **New placeholder {trackartist} for renaming:** inserts “Artist - ” only where it helps – on compilations, guest appearances and loose tracks without an album – and leaves it out on normal albums. New first preset: {albumartist}/{album}/{track} {trackartist}{title}.
- **Result of the online search at a glance:** after searching several albums (e.g. “Search all online” in the library check), a window lists every album with what was found – cover, year, genre, track numbers – and from which source, or “nothing found”. Double-click opens the search for that album to pick a match yourself. The library check updates itself afterwards.
- **Rename right after the online search:** the album search dialog has a new option “Then rename and organize the files”. After applying, it opens the familiar rename dialog for this album with the freshly completed tags – with a preview, nothing is moved without your confirmation. It also works when there is nothing to add, so you can tidy up odd file names. NeoNote remembers the choice.
- **Deezer as fallback source:** If MusicBrainz is busy, unreachable or finds nothing, the search for missing tags and covers now asks Deezer for covers, titles, year and genre. It only takes albums whose name, artist and number of tracks match, and also finds covers the Cover Art Archive does not have. In the search for a single album, the Deezer matches are listed below those from MusicBrainz (with a “Source” column). Can be switched off under Settings ▸ Online information.
- **Faster start:** NeoNote only wakes the Qt Multimedia backend when it is really needed (when mpv is missing). Before, that alone cost up to a second at start – it loads FFmpeg and probes hardware decoders. On Linux, Python now also caches the compiled program code instead of recompiling it on every start. Connecting to the system's media controls now happens a second after start instead of holding it up. The Jellyfin catalogue loads from a quick-start cache, like your own library.
- **Smoother video on older computers:** new performance mode under Settings ▸ Video ▸ Picture quality. It uses simpler filters, never renders larger than the video itself (a 720p video in 4K fullscreen used to be rendered in 4K) and fetches frames from the graphics card asynchronously instead of waiting for it on every frame. With “Automatic” (the default) NeoNote switches to performance mode by itself when a video stutters, and remembers that. Nothing changes on fast computers.
- **Listening statistics and year in review:** new “Statistics” entry in the library – listening time, plays, top artists, top tracks and top albums with covers, plus charts by month and time of day. Choose a year, the last 30 days or all time (from the play counts, so it works retroactively too). “Year in review” turns it into animated cards to click through: listening time, artist and song of the year, favourite month, your listening type, genres – over blurred covers. For this NeoNote now remembers what you listen to and when, only on your computer; can be turned off under Settings ▸ Features and deleted from the statistics page.
- **Calculate ReplayGain yourself:** NeoNote measures the loudness (EBU R128) and writes the ReplayGain values for track and album directly into the music files – MP3, FLAC, Ogg, Opus, M4A and more. Right-click an album, an artist or selected tracks ▸ ReplayGain ▸ “Calculate missing values” or “Recalculate all”, or for the whole library use “Calculate missing” in the equalizer. Existing values, for example from foobar2000 or Picard, stay untouched. Runs in the background, around 100 times faster than real time, and can be cancelled at any time. Writing is safe: first into a copy that then replaces the original – a power cut never leaves a damaged file (can be turned off under Settings ▸ Audio). Then turn on “Normalize volume” in the equalizer so all tracks play equally loud.
- **Show or hide the bottom-right buttons:** right-click the buttons or go to Settings ▸ Appearance to hide each one individually – artist info, lyrics, output device, equalizer and mini player.
- **No video after a restart:** if a video was playing when you closed NeoNote, it isn’t picked up again on the next start – just pressing play no longer drops you into the middle of a film. Music in the queue is kept. Resuming still works by double-clicking the video in the library. If you want the video reopened on start, turn that on under Settings ▸ Video.
- **Info and lyrics at the same time:** both buttons can now be on together. In the library, playlist, artist info and lyrics are stacked on the right – each can be shown or hidden on its own, the dividers can be dragged and are remembered. In “Now playing”, the info sits above the lyrics (with less height, the lyrics take priority).
- **Customise “Now playing”** under Settings ▸ Appearance: visualization, cover size (small, medium, large), cover shape (square, rounded, round), reflection on or off, and lyrics and info to the right or left of the cover.
- **Album cover as background:** under Settings ▸ Appearance ▸ Background image, NeoNote can show the current album cover – blurred – behind the glass instead of the desktop, fading smoothly into the next cover on track change. Alternatively your own picture; optionally only in “Now playing”, with adjustable blur (from clearly recognisable to soft colour fields) and darkening.
- **Spectrum bars at the bottom left:** a click on the small picture next to the title now switches between cover, waveform and spectrum bars in the accent colour.
- **Spectacular effects on the graphics card:** **Light tunnel** (rings rush towards you, faster with the bass), **Liquid** (swirling streams of colour driven by the music) and **Kaleidoscope** (ten mirrored segments that breathe with bass and treble) – in the colours of the album cover. Without a suitable graphics card, NeoNote automatically lowers the resolution so nothing stutters.
- **Four new visualizations** in “Now playing” (right-click ▸ Visualization, or Ctrl+Shift+V): **Ring around the cover** – a round cover with the spectrum radiating around it and pulsing to the beat; **Aurora** – soft northern-light veils that sway with the music; **Particles** – a swarm bursts from the cover on every bass hit; **Wave ribbon** – glowing strands flowing across the picture. All of them take their colours from the album cover.
- **More precise visualizations:** 20 frequency bands instead of 9, automatic level adjustment (quiet and loud tracks fill the picture equally) and beat detection; bars and waves now show the real music without artificial wobble and run at 60 frames per second.

### Bug fixes
- **Videos upside down on Linux with Mesa graphics drivers:** NeoNote flipped the picture depending on a driver feature that has nothing to do with it. This was noticed in a virtual machine, but it can also affect AMD and Intel graphics. The orientation is now the same with every driver.
- **No false safe mode after a quick restart:** starting NeoNote again while the previous instance was still closing made it look like a crash – NeoNote then started in safe mode and both wrote into the same log. Now the new start briefly waits for the old one. The log also names the steps when closing takes unusually long.
- **Renaming the track that is playing:** “Rename and organize files” silently skipped the track currently playing. Now NeoNote says so and renames it automatically as soon as another track plays; undo covers it too.
- **Online search shows the reason:** When the search for missing tags and covers stops, NeoNote now says why (e.g. timeout, name lookup failed, MusicBrainz error code) instead of always reporting “no connection”. Each failed lookup is also written to the log.
- **Open file location:** NeoNote no longer freezes for a moment when the file manager first has to start. The request is now sent without waiting for an answer.
- **Settings stay in front:** toggling “Custom title bar” pushed the settings window behind the main window.
- **Closing is instant:** the window disappears right away when quitting, saving and shutting down continue invisibly. Starting NeoNote again right after no longer waits for the old instance to finish – on Windows that could cost a second or two before.
- **Double ✕ with the system frame:** without “Custom title bar”, NeoNote showed its own close button next to the one from Windows or the desktop.
- **Windows: “Open with NeoNote” brings the window to the front.** Whether NeoNote was already running or just starting, the window often only lit up in the taskbar and stayed behind Explorer. Now it reliably comes to the front.
- **Sliders easier to use:** a click anywhere on a slider (e.g. in the settings) now moves the handle right there and you can keep dragging – before, you had to hit the handle exactly.
- **Log, “Report a bug” and equalizer windows** now open centred over NeoNote instead of the top left corner of the screen, and have minimize (and, where it makes sense, maximize) buttons; double-clicking the title bar maximizes.
- **Covers in higher resolution:** NeoNote used to store every cover at no more than 400×400 pixels – too small for the large cover in “Now playing”, especially with display scaling. Covers are now stored at up to 800 pixels and downloaded in full size (1200 instead of 500 pixels from the Cover Art Archive). Existing covers are re-read once in the background from the music file or folder, if a larger picture is available there.
- **Sharp covers with display scaling above 100 %:** the small cover next to the title, the mini player, “Now playing”, the visualizations and some lists loaded covers at the logical size and then stretched them – they looked blurry. They are now loaded at the real pixel size of the screen.

## 1.3.5 – 2026-12-10

### Improvements
- **Report bugs by email or on GitHub:** after an unexpected exit the crash window now also offers “Send by email” – no GitHub account needed – with version, system and log already filled in. The same window is available anytime under ☰ ▸ “Report a bug…”.
- **Quickly switch the output device:** a round button at the bottom right (next to equalizer and mini player) opens a menu with the system default and your devices (speakers, headphones, digital output …) and switches instantly while playing. Only the devices from the system sound settings are offered – on Windows those of the Windows sound settings, on Linux those of the sound server (PipeWire/PulseAudio) instead of every ALSA variant. Turn it off or choose which devices appear under Settings ▸ System ▸ Audio output. If the chosen device is unplugged, NeoNote plays through the system default and switches back when it returns.
- **Arrange the buttons at the bottom right:** press an icon (info, lyrics, output device, equalizer, mini player) and drag it sideways – it follows the mouse and the others glide out of the way. A normal click works as before; the order is remembered.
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

## 1.3.4 – 2026-12-02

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

## 1.3.3 – 2026-11-27

### ✨ New features
- **8 new languages:** French, Spanish, Italian, Dutch, Polish, Portuguese (Brazil), Russian and Turkish. With “Automatic (system language)”, NeoNote picks your system language by itself; you can also choose it under Settings ▸ Appearance ▸ Language. The translations were made with AI – if you are a native speaker and spot something odd, corrections are very welcome (GitHub issue or pull request on `i18n/<language>.json`).
- **Casting – DLNA, Chromecast and AirPlay:** the new cast button next to the volume slider plays music and videos on devices in your home network – AV receivers (e.g. Yamaha MusicCast), smart TVs, Chromecast/Google TV, network speakers and AirPlay speakers. NeoNote finds them by itself and becomes the remote: play/pause, skip, seeking and volume control the device, the next track follows automatically, and title, artist and cover appear on the device. “Continue on this PC” switches back at the same position. AirPlay: music only, for devices that accept unencrypted streaming (devices that require pairing are shown as not supported). Firewall: on Windows the installer allows NeoNote for your home network automatically; on Linux NeoNote detects an active firewall (ufw, firewalld) and opens it with one click and your password – on first use it offers this by itself (also in Settings ▸ System). Tested with a Yamaha MusicCast receiver via DLNA and AirPlay; Chromecast has not yet been tested on a real device – feedback welcome. Suggested by Holgi in the Deskmodder forum.

### ⚡ Improvements
- “Always on top” now uses **Ctrl+Alt+T** (Ctrl+Shift+T is “reopen closed tab” in browsers and was easy to hit by accident), and a short hint shows when it is switched on or off. Thanks to Holgi from the Deskmodder forum, whose reports led to this.
- Tooltips can now be switched separately: on buttons and icons (on by default) and on tracks and albums in lists (off by default) – Settings ▸ Appearance.

### 🐞 Bug fixes
- “Always on top” is only restored a few seconds after startup, once NeoNote is running smoothly – if it froze at startup, a frozen window could otherwise cover everything. In safe mode it stays off. Also, with “always on top”, dialogs (settings, “What’s new?” …) opened behind the main window and blocked it – NeoNote looked frozen. Dialogs now open on top, and for the Windows settings NeoNote steps back until you return. Reported by Holgi in the Deskmodder forum.
- Windows: “Default apps ▸ NeoNote” no longer shows an empty page when file associations are switched off – leftovers of earlier installations are removed.

## 1.3.2 – 2026-11-26

### ✨ New features
- **Updates and beta channel for the Arch package:** if NeoNote was installed from the Arch zip, the updater now downloads new versions itself and installs them in a terminal window (makepkg asks for your password there), then restarts NeoNote. Test versions (beta) are now also available as an Arch zip.
- **Safe mode and crash report:** if NeoNote closes unexpectedly shortly after starting, it starts once in safe mode next time (without hardware video decoding, background blur and media controls) and shows a report to copy – on Windows including the entry from the Windows Event Viewer. Safe mode can also be turned on permanently (Settings ▸ About).
- **Open music and videos with NeoNote** like VLC does: the installer option (and the button under Settings ▸ System) now makes NeoNote the default for every format that has no app chosen yet. Formats you or Windows already assigned stay protected by Windows – those you switch by hand. You can pick which formats: music and videos separately or one by one – in the installer and later under Settings ▸ System. Suggested by Holgi in the Deskmodder forum.
- **Animated dialogs:** settings and other dialogs fade in and glide up slightly when opening, and fade out when closing (Settings ▸ Appearance, can be turned off).
- **Update progress:** when NeoNote updates itself, a small window in the installer's look now shows the progress instead of nothing happening until NeoNote restarts.
- **Start in the background when signing in** (Settings ▸ System): NeoNote loads invisibly into the system tray when you sign in – clicking NeoNote then opens the window instantly. Closing only hides it; quit from the tray icon's menu.
- **What's new after an update:** after updating, NeoNote shows once what's new in this version (Settings ▸ About, can be turned off). “What's new?” in the update bar now starts right with the changes. Both are sorted into “New features”, “Improvements” and “Bug fixes”.
- **Uninstall:** like VLC, the uninstaller now offers to also delete your library, playlists, settings and cached covers (default: keep everything; music and video files are never touched). Suggested by Holgi in the Deskmodder forum.
- **Smoother window moving on older PCs (Windows):** Settings ▸ Appearance ▸ “Pause blur while moving the window” – the blur is switched off only while dragging or resizing.
- **Beta channel:** Settings ▸ System or ▸ About ▸ “Also offer test versions (beta)” – the updater then also offers test versions before they are officially released.

### ⚡ Improvements
- Tooltips look lighter: more translucent, finer border, properly rounded corners on Windows too (without the hard Windows shadow).
- Tooltips are now off by default (Settings ▸ Appearance ▸ “Show tooltips when hovering with the mouse”).
- Test versions show “Beta” next to the version number.
- **Faster start:** the finished library (albums, compilations, editions) is kept in a quick-start cache – with large libraries the library step takes only about a third of the time.
- **Instant start feedback (Windows):** a start screen appears right when you click NeoNote, before Python and Qt are loaded – previously nothing happened for about two seconds.
- **Reopening a running NeoNote is much faster (Windows):** it hands over to the running instance before loading Qt – especially noticeable with “Start in the background when signing in” and when opening files.

### 🐞 Bug fixes
- Arch zip: `./install.sh` stopped with “en.json was not found” (1.3.1). Fixed.
- Windows: after installing or updating, an empty folder “NeoNote-Setup.tmp” could be left behind in “Program Files”. The installer now removes it reliably; the uninstaller also cleans up leftovers from older versions. Reported by Holgi in the Deskmodder forum.
- Appearance: changing colors or the blur reacted slowly. The blur now switches instantly, and color changes no longer reload every cover from disk.
- Settings open faster: the audio device list and file associations load right after the window appears.
- Settings: the window opens at its usual size again and can be made smaller; long tabs scroll instead of being squeezed.
- **Frozen NeoNote in the background (Windows):** if a running (e.g. preloaded) NeoNote no longer responds, clicking NeoNote used to do nothing at all. NeoNote now notices this after a few seconds and offers to end the frozen instance and start fresh.
- The start screen shown on click is now closed again as a safety measure if it stays up for some reason; dialogs always close even if their fade-out animation gets stuck.

## 1.3.1 – 2026-11-24

### ⚡ Improvements
- **Always on top:** pin button next to “Minimize” (and in the ☰ menu, Ctrl+Shift+T). Suggested by Holgi in the Deskmodder forum.
- Tooltips and right-click menus now match the window: translucent, rounded corners and blur. Can be turned off under Settings ▸ Appearance.

### 🐞 Bug fixes
- Update check: if the GitHub API can't be reached (e.g. rate limit), NeoNote falls back to the release page; the message now shows the reason.
- Update check and all online features failed on fresh Windows installations (e.g. Windows Sandbox) with “No connection to GitHub”: Windows only downloads missing root certificates when a browser needs them. NeoNote now ships its own certificate list as a fallback.
- Windows: “Always on top” didn't keep the window on top – fixed in the 1.3.1 download on release day.
- Settings: the window is tall enough for the largest tab (rows were squeezed together before).

## 1.3 – 2026-11-23

### ✨ New features
- **Crossfade** between tracks (Settings ▸ System ▸ Transitions, 1–12 seconds): the next track fades in while the current one fades out. Within an album NeoNote stays gapless if you like, so live and concept albums aren't cut up.
- **Playback speed** 0.5× to 2× with pitch correction (☰ menu) – great for audiobooks and podcasts; a badge in the control bar shows when it's not 1×.
- **Choose the output device and bit-perfect playback** for external DACs (Settings ▸ System ▸ Audio output): exclusive access (WASAPI exclusive on Windows), music goes to the device unchanged at the file's sample rate and bit depth – without volume, equalizer, ReplayGain or resampling. If you'd still rather use NeoNote's volume slider, there's an option for that (exclusive, but no longer strictly bit-perfect).
- **Folder view:** browse your music folders like in a file manager – folders as tiles with cover stacks, the tracks of a folder as a list (new “Folders” entry in the navigation).
- **Rename and organize files** by pattern, e.g. `{albumartist}/{album}/{track} {title}` – with a preview before anything moves. `.lrc` files move along; stars, play counts and playlists are updated; empty folders are removed. Organize ▸ “Undo last organize” moves everything back.
- **Scrobbling** to ListenBrainz (user token) and Last.fm (your own free API key, the password isn't stored): tracks count once you've actually listened to half (or 4 minutes); without a connection they're sent later.
- **Artist info** in “Now playing” and in the right column (button next to lyrics, `Ctrl+I`): biography from Wikipedia, years active, origin and genres from MusicBrainz, similar artists from ListenBrainz – the ones in your collection are clickable.
- **Visualization** in “Now playing” (right-click ▸ Visualization, `Ctrl+Shift+V`): spectrum bars with falling peaks or flowing waves in your accent color – based on real frequency bands of the music.
- **Auto DJ:** right-click a track ▸ “Auto DJ from this track”, or ☰ ▸ Auto DJ – endless matching music from your own collection (same genre, similar artists, similar era, your ratings), never the same artist twice in a row.
- **Star ratings are now written into the music files**, just like Windows Media Player does: MP3 and WMA in WMP's own format (so WMP12 shows them too), FLAC, Ogg and Opus as `FMPS_RATING` (read by Strawberry, Clementine, Amarok). Your stars survive crashes, reinstalls and switching between Windows and Linux. Ratings you already gave in NeoNote are added to the files once. The file's modification date stays the same, so backup and sync tools don't treat the files as new. The track that is currently playing is written after it ends. Can be turned off under Settings ▸ Online information.

### ⚡ Improvements
- Installer: instead of the gray “Preparing setup …” box, a start window in NeoNote's look appears while the files are unpacked – with the neon note, version and a running progress bar; it fades out as soon as the setup window opens.
- Settings now have **OK**, **Apply** and **Cancel**: “Apply” saves without closing the window. The window is wide enough for all tabs.
- Dialogs have exactly the same opacity as the main window, and the opacity slider reacts instantly (only repaints instead of rebuilding the whole look).

### 🐞 Bug fixes
- Movies with 5.1/7.1 audio (e.g. DTS) had no voices on stereo speakers and headphones because the center channel got lost. NeoNote now downmixes movie audio to stereo itself; with a surround system you can switch to unchanged multichannel output (Settings ▸ Video).
- Flatpak: mpv didn't start (missing Lua options), so everything ran through the less capable Qt Multimedia fallback – no image subtitles, no DTS audio, freezes. Fixed; the fallback itself no longer crashes on Linux either.
- Lyrics: if a file only contains plain lyrics without timestamps (common in ripped MP3s), NeoNote now also looks for synced lyrics on LRCLIB and prefers them – so the lyrics scroll along. Plain lyrics now also move along slowly with the song.
- With the playlist hidden, the lyrics button no longer jumps to “Now playing”; it shows the playlist together with the lyrics below it.
- Clearing a track's stars in NeoNote now stays cleared – a full rescan no longer brings back an old rating from the file.
- Linux: dialogs were opaque with black corners instead of translucent with rounded corners. Fixed.
- Linux/KDE: NeoNote's window was missing from the task manager (and pinned launchers weren't marked as running); the app icon now has a margin so the “running” line underneath is visible.
- Flatpak: music folders on other drives (e.g. `/media/…` or internal NTFS disks) can now be added; if a folder isn't readable, NeoNote says so clearly. Dialog buttons no longer show KDE icons.

## 1.2 – 2026-11-20

### ✨ New features
- **Videos via mpv:** videos now play through mpv, which renders directly on the graphics card – smooth 4K, HDR videos with correct colors on regular screens, hardware decoding via D3D11VA, VA-API or NVDEC. Image subtitles from Blu-rays and DVDs (PGS, VobSub) now work, as do .ass and .vtt subtitles. Subtitles move up while the control bar is visible. Can be turned off under Settings ▸ Video; without mpv, videos play through Qt Multimedia as before.
- **Lyrics** in “Now playing”: the cover moves to the left, the lyrics appear on the right. Synced lyrics scroll along with the current line highlighted; click a line to jump there, scroll with the mouse wheel. Sources in this order: a `.lrc` file with the same name next to the track, lyrics stored in the file (MP3, FLAC, OGG, M4A, WMA …), otherwise online from **LRCLIB** (can be turned off under Settings ▸ Online information). Toggle with the new button in the control bar or `Ctrl+T`. In the library the lyrics appear on the right below the playlist (height adjustable with the splitter). Right-click to save lyrics found online as a `.lrc` file next to the track.
- **Smart playlists** like in WMP12: rules for artist, album artist, album, title, genre, year, rating, play count, last played, date added, length, file type and folder – e.g. “genre contains rock” and “year between 1980 and 1989”, or “never played”. Match all or any rule, limit to a number of tracks or minutes, sort as you like (including random, reshuffled daily). The editor shows right away how many tracks match. The lists update themselves and appear with a lightning icon under Playlists (Organize ▸ “New smart playlist…” or right-click “Playlists”).
- **Sleep timer** (☰ menu and system tray): after 15, 30, 45, 60, 90 minutes or a custom time, after this track or after this album. At the end the volume fades out over 10 seconds and playback pauses – “Play” later continues at the same spot. While it runs, a moon in the control bar shows the remaining time; click it to change or stop the timer.
- **Dialogs in the window's look:** with the custom title bar, Settings, Equalizer, album info, confirmations and all other dialogs now have no system frame either, but their own title bar, rounded corners and the same translucent, blurred background as the main window (slightly more opaque so text stays readable). Move them by the title bar, resize at the edges. Can be turned off under Settings ▸ Appearance.
- **Resume:** long videos and audiobooks (20 minutes or more) remember where you stopped and continue there next time. If you watched almost to the end, it starts from the beginning. Can be turned off under Settings ▸ Video.
- **Chapters:** movies with chapters show a chapter list in the tracks menu; `Ctrl+PgDown` / `Ctrl+PgUp` jumps to the next or previous chapter.
- **Crash protection for videos:** if NeoNote crashes while starting a video, it decodes without hardware acceleration next time; if it crashes again, videos play through Qt Multimedia. A notice says what was changed. On Windows, mpv uses the stable copy modes (e.g. `d3d11va-copy`) – decoding still happens on the graphics card.
- If a video was open last, NeoNote no longer shows its still frame at startup; the video just sits in the queue and continues where you left off when played. To get the still frame back: Settings ▸ Video.
- **Flatpak** for all Linux systems (Fedora, Ubuntu, Mint, openSUSE, Steam Deck …): `NeoNote-1.2-x86_64.flatpak` is attached to the release; install with a double-click in Discover/GNOME Software or with `flatpak install`. Includes libmpv and everything else needed; NeoNote shows updates, which you install via Discover or `flatpak update`.

### 🐞 Bug fixes
- When editing directly in the track list (F2), the selected text was white on a light background and hard to read; the input field also cut off the text at the top and bottom.
- After a movie, the “Tracks” button stayed visible while listening to music.
- Library, statistics (ratings, play counts, “Recently played”), edits and playlists are now saved safely: first to a temporary file, then swapped, with the previous version kept as `.bak`. If NeoNote crashes while saving, nothing is lost – the backup is read at the next start.

## Earlier versions

The changes up to 1.1.9 are described in German in [CHANGELOG.de.md](CHANGELOG.de.md); English descriptions are in the [release notes](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases).
