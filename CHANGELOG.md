# Changelog

## 0.8.0 (2026-12-21)

- Neue Rolle `server` (Meilenstein 7, gedacht für den Mac mini): nie schlafen im Netzbetrieb, Wake-on-LAN, Neustart
  nach Stromausfall, SSH und Bildschirmfreigabe an, öffentliche Schlüssel in `authorized_keys` (nur hinzufügen),
  Updates prüfen und laden (macOS nicht selbst installieren, Sicherheitsdaten schon), Apps beim Anmelden starten
  (LaunchAgent mit `open -a`, Standard `Claude`) und Prüfung der automatischen Anmeldung (nur Warnung). Die Rolle
  schaltet nie etwas ab. Tasks mit sudo tragen den Tag `server_privileged`.

## 0.7.0 (2026-12-21)

- Rolle `system`: setzt das Hintergrundbild jetzt selbst für alle Spaces und Bildschirme (`system_wallpaper_set`,
  Standard `true`, Tag `system_wallpaper_set`). Ein Skript schreibt dazu die Wallpaper-Einstellungen von macOS
  (`Index.plist`) und startet den `WallpaperAgent` neu. Bei unbekanntem Format nur eine Warnung.

## 0.6.1 (2026-12-21)

- Rolle `chezmoi`: Liegt `chezmoi_source` nicht am Standardort und gibt es `~/.local/share/chezmoi` noch, bricht die
  Rolle mit den Schritten zum Umziehen ab, statt still einen zweiten Klon anzulegen.
- Rolle `chezmoi`: Wurde das Dotfiles-Repo von Hand geklont, erzeugt die Rolle die chezmoi-Konfiguration aus
  `.chezmoi.toml.tmpl` (`chezmoi init` ohne Repo), sobald `chezmoi source-path` nicht auf `chezmoi_source` zeigt.
- Tests: Der Test zum Hintergrundbild räumt vorher auf und läuft ohne `--skip-tags system_privileged`; bisher
  bestätigte er nur eine Datei aus einem früheren Lauf.

## 0.6.0 (2026-12-21)

- Rolle `chezmoi`: Neue Variable `chezmoi_source` für den Ordner der chezmoi-Quelle (Standard wie bisher
  `~/.local/share/chezmoi`, führendes `~` = Benutzerordner). Alle chezmoi-Befehle der Rolle bekommen ihn als
  `--source`. Damit kann das Dotfiles-Repo als einzige Arbeitskopie z. B. unter `~/projekte/my_dotfiles` liegen.
- Rolle `system`: Alle Tasks mit sudo tragen den Tag `system_privileged`, jetzt auch Ordner und Download des
  Hintergrundbilds. `--skip-tags system_privileged` läuft damit ohne sudo durch.

## 0.5.0 (2026-12-19)

- Neue Rolle `chezmoi`: holt die Dotfiles (`chezmoi_repo`, beim ersten Lauf `chezmoi init`, danach
  `chezmoi git pull --ff-only`) und wendet sie nur an, wenn `chezmoi status` Abweichungen zeigt. Bei lokal geänderten
  Dateien bricht sie mit den Dateinamen ab, statt zu überschreiben.
- Rolle `desktop` heißt jetzt `browser`, die Variable `desktop_default_browser` heißt `browser_default`, die Tags
  `browser` und `browser_default`. Grund: `desktop` ist jetzt der Gerätetyp des Mac mini (Gegenstück zu `laptop`).
- Rolle `packages`: Colima beim Anmelden starten (`packages_colima_autostart`) über einen eigenen LaunchAgent mit `HOME`
  statt des Homebrew-Dienstes, der unter macOS 27 ohne `$HOME` startet und abbricht.
- Rollen `packages` und `ssh`: Listen, die nur als Schlüssel ohne Einträge dastehen (YAML `null`), gelten als leer,
  statt an den argument_specs abzubrechen.

## 0.4.0 (2026-12-19)

- Rolle `system`: Theme mit Dunkelmodus (`system_appearance_dark`), Akzentfarbe (`system_accent_color`) und
  Hintergrundbild (`system_wallpaper_url`, `system_wallpaper_name`). Das Bild wird nach `/Library/Desktop Pictures`
  geladen und von Hand für alle Spaces ausgewählt.
- Neue Rolle `desktop`: setzt den Standardbrowser per `defaultbrowser` (`desktop_default_browser`), prüft über LaunchServices
  (idempotent), macOS fragt per Dialog nach.

## 0.3.0 (2026-12-19)

- Neue Rolle `ssh`: SSH über den Agenten der Bitwarden-App (Schlüssel nur im Tresor), `~/.ssh/config`-Block,
  `allowed_signers` für die Commit-Signatur, Schlüssel bei GitHub hinterlegen.
- Rolle `system`: sudo mit Touch ID (`/etc/pam.d/sudo_local`), Schalter `system_sudo_touch_id`.

## 0.2.0 (2026-12-19)

- Rolle `system`: Finder, Dock, Tastatur, Trackpad, Firewall und Energie; prüft FileVault, Gatekeeper,
  automatische Updates und die Bildschirmsperre.
- Rolle `packages`: Ein/Aus-Schalter funktionieren auch per `-e var=true`.

## 0.1.0 (2026-12-19)

- Rolle `packages`: Homebrew-Taps, -Formulae, -Casks und App-Store-Apps.
- `brew trust` für gelistete Taps (Homebrew 7), abschaltbar mit `packages_homebrew_trust_taps: false`.
