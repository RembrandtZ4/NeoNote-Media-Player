**Beta / test version** · Deutsch unten

This is the **third test version of NeoNote 1.4**, a small fix on top of [Beta 2](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/tag/v1.3.5.91) – all new features of 1.4 are listed there. It may still contain bugs. The regular version is still [1.3.5](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/latest).

**Download:**
- **Windows 10/11:** `NeoNote-Setup-1.3.5.92.exe` – install over your existing NeoNote, settings and library are kept.
- **Linux (all distributions):** `NeoNote-1.3.5.92-x86_64.flatpak` (attached a few minutes after publishing), or install the beta channel with automatic beta updates: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote-beta.flatpakref`
- **Arch Linux / CachyOS:** `neonote-1.3.5.92-linux-arch.zip` – unpack and run `makepkg -si` in the folder.

**Get test versions automatically (Windows, Arch):** Settings ▸ System (or ▸ About) ▸ “Also offer test versions (beta)”.

### Bug fixes
- **Videos upside down in virtual machines:** with virtual and software graphics drivers (e.g. llvmpipe, virgl, VMware) videos were shown upside down. NeoNote now recognizes them. For other drivers that report incorrectly there is a new option under Settings ▸ Video: “Flip the video picture (if videos are upside down)”.
- **Flatpak: no start delay** from the check for a previous instance that is still closing – it doesn't apply inside the Flatpak sandbox.

---

**Beta / Testversion**

Das ist die **dritte Testversion von NeoNote 1.4**, eine kleine Korrektur zu [Beta 2](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/tag/v1.3.5.91) – dort stehen alle Neuerungen von 1.4. Sie kann noch Fehler enthalten. Die reguläre Version bleibt vorerst [1.3.5](https://github.com/RembrandtZ4/NeoNote-Media-Player/releases/latest).

**Download:**
- **Windows 10/11:** `NeoNote-Setup-1.3.5.92.exe` – einfach über das vorhandene NeoNote installieren, Einstellungen und Bibliothek bleiben erhalten.
- **Linux (alle Distributionen):** `NeoNote-1.3.5.92-x86_64.flatpak` (wird wenige Minuten nach der Veröffentlichung angehängt) oder den Beta-Kanal mit automatischen Beta-Updates installieren: `flatpak install --user https://rembrandtz4.github.io/NeoNote-Media-Player/flatpak/neonote-beta.flatpakref`
- **Arch Linux / CachyOS:** `neonote-1.3.5.92-linux-arch.zip` – entpacken und im Ordner `makepkg -si` ausführen.

**Testversionen automatisch bekommen (Windows, Arch):** Einstellungen ▸ System (bzw. ▸ Über) ▸ „Auch Testversionen (Beta) anbieten“.

### Behobene Fehler
- **Videos in virtuellen Maschinen auf dem Kopf:** Mit virtuellen und Software-Grafiktreibern (z. B. llvmpipe, virgl, VMware) standen Videos auf dem Kopf. NeoNote erkennt sie jetzt. Für andere Treiber, die sich falsch melden, gibt es unter Einstellungen ▸ Video die neue Option „Videobild umdrehen (falls Videos auf dem Kopf stehen)“.
- **Flatpak: keine Startverzögerung** durch die Prüfung auf eine noch beendende Instanz – in der Flatpak-Sandbox greift sie nicht.
