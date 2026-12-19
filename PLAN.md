# Plan: Mac vollständig per Ansible konfigurieren (eigene Rollen & Collection)

Stand: 2026-12-19 · Ziel-Hosts: MacBook Air M1, Mac mini M2 Pro (Apple Silicon) · IDE: VS Code

## Leitlinien

- **Eigene Rollen** in einer **eigenen Collection** `florianpick0.ansible_mac`. geerlingguy/mac-dev-playbook und
  `geerlingguy.mac` nur als Nachschlagewerk; Abhängigkeit nur auf `community.general` (und ggf. `ansible.posix`).
- **Reihenfolge**: System-Defaults → App-Installation → App-Konfiguration → Dotfiles.
- **Apps per Homebrew** (Formula/Cask). App Store (`mas`) nur, wenn es keinen Cask gibt.
- **Eine gemeinsame Konfiguration**, Unterschiede pro Host über `host_vars` (`*_common` + `*_host` werden gemerged).
- **Idempotent**: zweiter Lauf = `changed=0`. Jede Rolle hat Tags, Defaults und eine README.
- **Keine Geheimnisse im Repo**: Ansible Vault oder Abruf aus Bitwarden.
- **FQCN** überall (`ansible.builtin.copy`, `community.general.homebrew`, …), damit ansible-lint im Profil `production` passt.

---

## Phase 0 – Arbeitsumgebung (einmalig, auf dem Entwicklungs-Mac)

1. **VS Code** einrichten
   - Erweiterungen: `redhat.ansible` (Ansible-Sprachserver, nutzt ansible-lint), `redhat.vscode-yaml`,
     `ms-python.python`, `timonwong.shellcheck`, `eamodio.gitlens` (optional), `EditorConfig.EditorConfig`.
   - Workspace-Einstellungen (`.vscode/settings.json`): `files.associations` für `*.yml` → `ansible`,
     `ansible.python.interpreterPath` auf die venv, `ansible.validation.lint.enabled: true`.
   - `.vscode/extensions.json` mit Empfehlungen ins Repo, damit beide Macs gleich aussehen.
2. **Python-Umgebung für die Entwicklung** (getrennt vom Homebrew-Ansible, das zur Ausführung dient)
   - `uv` oder `mise` + `python -m venv .venv`
   - `requirements-dev.txt`: `ansible-core`, `ansible-lint`, `yamllint`, `molecule`, `molecule-plugins`, `pytest-testinfra`, `pre-commit`.
3. **Repo-Grundgerüst** in `ansible_mac`
   - `git init`, `.gitignore` (`.venv/`, `*.retry`, `collections/ansible_collections/*/` von Dritten), `.editorconfig`,
     `.yamllint`, `.ansible-lint` (Profil `production`), `.pre-commit-config.yaml` (yamllint, ansible-lint, shellcheck).
   - `README.md`, `CHANGELOG.md`, `Makefile` oder `justfile` mit `lint`, `test`, `run`, `check`.
4. **Repo-Zuschnitt** (entschieden): `ansible_mac` = Collection, `mac_setup` = Playbook-/Inventar-Repo, das sie einbindet.

## Phase 1 – Collection-Struktur anlegen

```
ansible_mac/
└── ansible_collections/florianpick0/ansible_mac/   # ansible-galaxy collection init florianpick0.ansible_mac
    ├── galaxy.yml                # Name, Version (SemVer), dependencies: community.general
    ├── meta/runtime.yml          # requires_ansible: ">=2.17"
    ├── README.md
    ├── roles/
    │   ├── clt/                  # Xcode Command Line Tools
    │   ├── homebrew/             # brew selbst, Taps, Formulae, Casks, Cleanup
    │   ├── mas/                  # App-Store-Apps (nur ohne Cask)
    │   ├── defaults/             # macOS-Systemeinstellungen (defaults write, pmset, scutil …)
    │   ├── dock/                 # Dock-Inhalte (dockutil)
    │   ├── default_apps/         # Standardbrowser (Brave), Dateizuordnungen (duti)
    │   ├── app_config/           # Konfiguration einzelner Apps
    │   ├── dotfiles/             # Dotfiles-Repo klonen + Symlinks
    │   └── shell/                # zsh, Starship, mise
    ├── playbooks/site.yml        # importierbar als florianpick0.ansible_mac.site
    ├── plugins/modules/          # später: eigene Module (z. B. macos_default mit Typ-Erkennung)
    ├── tests/                    # sanity / integration
    └── extensions/molecule/      # gemeinsame Molecule-Szenarien
```

Pro Rolle (`ansible-galaxy role init`): `defaults/main.yml`, `tasks/main.yml`, `handlers/main.yml`,
`meta/main.yml` (inkl. `argument_specs.yml` zur Variablen-Validierung!), `README.md`, `molecule/default/`.

Lernschritte dabei: Unterschied Rolle vs. Collection, `collections_path` in `ansible.cfg` auf `./` setzen, damit
VS Code und `ansible-playbook` die lokale Collection finden.

## Phase 2 – Bootstrap eines frischen Macs

Ziel: neuer Mac → ein Befehl → fertig.

1. `bootstrap.sh` (curl-bar, idempotent):
   1. Prüfen: Apple Silicon, macOS-Version, Admin-Rechte.
   2. **Xcode Command Line Tools** (`xcode-select --install`, warten bis `xcode-select -p` klappt;
      alternativ headless über `softwareupdate --list` / `--install`).
   3. **Rosetta 2** optional (`softwareupdate --install-rosetta --agree-to-license`), falls x86-Casks nötig.
   4. **Homebrew** (offizielles Install-Skript, `/opt/homebrew`), `brew shellenv` in `~/.zprofile`.
   5. **Ansible** per `brew install ansible` (bringt Python mit).
   6. Repo klonen (HTTPS; SSH-Key kommt später per Ansible/Bitwarden).
   7. `ansible-galaxy collection install -r requirements.yml` (Quelle git+https, Galaxy ist hier nicht immer erreichbar).
   8. `ansible-playbook site.yml -K --limit $(scutil --get LocalHostName)`.
2. **Manuelle Vorab-Schritte dokumentieren** (lassen sich nicht sinnvoll automatisieren):
   Apple-ID anmelden (nötig für `mas`), FileVault, Terminal/VS Code **Festplattenvollzugriff** und
   **Bedienungshilfen** erlauben (TCC lässt sich ohne MDM nicht per Skript setzen).

## Phase 3 – Inventar & Variablen

```
inventory/
├── hosts.yml                 # Gruppe macs: macbook-air, mac-mini (ansible_connection: local)
├── group_vars/macs/
│   ├── defaults.yml          # macos_defaults_common
│   ├── packages.yml          # homebrew_*_common, mas_apps_common
│   ├── dock.yml
│   └── vault.yml             # verschlüsselt
└── host_vars/
    ├── macbook-air.yml       # Akku/pmset, Trackpad, weniger Apps
    └── mac-mini.yml          # Energie: nie schlafen, Wake-on-LAN, Server-Tools
```

Konvention: Rolle liest `<rolle>_common + <rolle>_host` und merged (`| combine` bzw. Liste `+`).
Hostname-Erkennung: `scutil --get LocalHostName` muss zum Inventarnamen passen (Rolle `defaults` setzt ihn).

## Phase 4 – Systemeinstellungen (Rolle `defaults`)

Technik: `community.general.osx_defaults` (Domain, Key, Typ, Wert, `host: currentHost` wo nötig), danach Handler
`killall Dock/Finder/SystemUIServer/cfprefsd`. Für Dinge ohne defaults-Key: `pmset`, `scutil`, `systemsetup`,
`networksetup`, `nvram`, `fdesetup status` (nur prüfen).

Checkliste (jeweils als Variablenliste, nicht hart codiert):
- **Allgemein**: Computername/Hostname, Sprache/Region, Zeitzone, Erscheinungsbild (Dark/Auto), Akzentfarbe.
- **Tastatur**: Key-Repeat, Delay, Autokorrektur/Smart Quotes aus, Fn-Taste, Tastenkürzel.
- **Trackpad/Maus**: Tap to click, Scrollrichtung, Tracking-Speed (MacBook-spezifisch per host_vars).
- **Finder**: Dateiendungen anzeigen, Pfadleiste, Statusleiste, Standardansicht, neue Fenster → Home,
  keine `.DS_Store` auf Netzlaufwerken/USB, versteckte Dateien.
- **Dock & Mission Control**: Größe, Autohide, keine zuletzt benutzten Apps, Hot Corners, Spaces nicht umsortieren.
- **Screenshots**: Zielordner, Format, ohne Schatten.
- **Sicherheit**: Bildschirmsperre sofort, Firewall an (`socketfilterfw`), Gatekeeper, FileVault-Status prüfen.
- **Energie** (`pmset`): pro Host verschieden (mini: Ruhezustand aus, `womp 1`; Air: Akku-Profil).
- **Softwareupdate**: automatische Prüfung/Installation.
- **Menüleiste/Control Center**: Akku-Prozent, Uhrformat.
- **sudo**: Touch ID für sudo (`/etc/pam.d/sudo_local`, überlebt Updates).

Fallstricke: Viele Keys ändern sich zwischen macOS-Versionen → Werte vorher mit `defaults read` vor/nach manueller
Änderung ermitteln (diff-Methode) und im Kommentar die macOS-Version notieren. Einige Einstellungen brauchen Logout.

## Phase 5 – App-Installation (Rollen `homebrew`, `mas`, `default_apps`)

1. `homebrew`: `brew update` (optional), Taps → Formulae → Casks über `community.general.homebrew`,
   `homebrew_tap`, `homebrew_cask`; Listen `installed` / `absent`; optional `brew bundle` per Brewfile als Alternative
   bewerten. Upgrades bewusst getrennt (Tag `upgrade`), damit normale Läufe nicht alles aktualisieren.
2. `mas`: nur Apps ohne Cask (aktuell z. B. Telegram, Bitwarden prüfen – Bitwarden gibt es als Cask!).
   Hinweis: `mas` kann sich seit einigen macOS-Versionen nicht mehr selbst anmelden → Apple-ID vorher manuell.
3. Weitere Paketquellen nur über eigene, kleine Tasks: `mise` (Node, Python …), `npm -g`, `pipx`/`uv tool`, VS-Code-Extensions
   (`code --install-extension`, idempotent über `code --list-extensions`).
4. `default_apps`: **Brave als Standardbrowser** (`defaultbrowser`-Formula oder Brave-Startparameter; Bestätigungsdialog
   von macOS beachten), Dateizuordnungen per `duti`.

## Phase 6 – App-Konfiguration (Rolle `app_config` bzw. je App eine Rolle)

Drei Muster, je App das passende wählen:
1. **Konfig-Datei** (Template/Copy/Symlink): VS Code `settings.json`, Ghostty, Starship, git, gh, Colima.
2. **defaults-Domain** (`osx_defaults`): Raycast, Rectangle, iTerm2, Brave-Policies (`com.brave.Browser`).
3. **App-eigener Export/CLI**: z. B. Raycast-Import, Obsidian-Vault-Ordner, Login-Items (`osascript` / `sfltool`).

Pro App festhalten: Was ist Datei, was defaults, was manuell (Lizenz, Login, Sync). Liste der Apps aus `group_vars`.
Abgrenzung zu Dotfiles: Was als Datei im Dotfiles-Repo lebt, verlinkt die Rolle `dotfiles`; `app_config`
übernimmt nur, was nicht als Datei abbildbar ist.

## Phase 7 – Dotfiles & Shell (Rollen `dotfiles`, `shell`)

- Dotfiles-Repo (`FlorianPick/dotfiles`) klonen nach `~/projekte/dotfiles`, Dateien per `ansible.builtin.file state=link`
  verlinken (Pfade mit Leerzeichen beachten, z. B. `Library/Application Support/Code/User`), vorhandene Dateien vorher sichern.
- zsh als Standardshell, Starship-Prompt, `mise` aktivieren, `~/.zshrc.local` für Host-Spezifisches.
- SSH-Key & git-Signing: Key aus Bitwarden (`bw`-CLI) oder neu erzeugen und bei GitHub hinterlegen (`gh ssh-key add`).

## Phase 8 – Tests & Qualität

1. **Lint** bei jedem Commit (pre-commit): `yamllint`, `ansible-lint --profile production`, `shellcheck bootstrap.sh`.
2. **Syntax/Trockenlauf**: `ansible-playbook site.yml --syntax-check`, `--check --diff` auf dem echten Mac.
3. **Idempotenz-Test**: zweiter Lauf muss `changed=0` liefern (in `make test` automatisieren).
4. **Molecule** – Besonderheit macOS: Container können kein macOS. Optionen:
   - Treiber `default`/`delegated` gegen **localhost** (schnell, aber testet am echten System),
   - **macOS-VM** mit **Tart** (Apple-Virtualization, läuft auf M1/M2, Images von cirruslabs) als Molecule-Ziel per SSH → empfohlen,
   - Verifizierung mit `ansible.builtin.assert` (verify.yml) oder `pytest-testinfra`.
5. **CI** (später, GitHub Actions `macos-latest` Runner sind Apple Silicon): Lint + Syntax + Lauf eines Teil-Playbooks.
6. `ansible-test sanity` für die Collection, sobald eigene Module/Plugins dazukommen.

## Phase 9 – Betrieb & Pflege

- Tags: `system`, `apps`, `config`, `dotfiles`, `dock`, `upgrade` → gezielte Läufe (`--tags apps`).
- Versionierung der Collection (SemVer in `galaxy.yml`, CHANGELOG, Git-Tags), Einbindung per `requirements.yml` mit Version.
- Regelmäßig: `brew bundle dump`/`brew list` mit Inventar abgleichen (Drift erkennen), nach macOS-Updates defaults prüfen.
- Optional: geplanter Lauf per `launchd` (z. B. wöchentlich `--check`) mit Report.

---

## Reihenfolge der Umsetzung (Meilensteine)

| # | Meilenstein | Ergebnis |
|---|-------------|----------|
| 1 | Phase 0 + 1 | Lint-fähiges Repo, leere Collection, VS Code erkennt Ansible |
| 2 | Rolle `clt` + `homebrew` + Bootstrap | frischer Mac bekommt Werkzeuge + Apps |
| 3 | Rolle `defaults` (10–15 Einstellungen) | erste Systemeinstellungen idempotent |
| 4 | `mas`, `default_apps`, `dock` | App-Landschaft komplett, Brave Standard |
| 5 | `dotfiles`, `shell`, `app_config` | Arbeitsumgebung wie gewohnt |
| 6 | Molecule mit Tart-VM, pre-commit, CI | Änderungen gefahrlos testbar |
| 7 | Mac mini mit host_vars | zweiter Host läuft mit derselben Collection |

## Offene Entscheidungen

1. ~~Verhältnis `ansible_mac` ↔ Playbook-Repo~~ **Entschieden 2026-12-19:** `ansible_mac` enthält die Collection
   (Rollen, versioniert, getestet); `mac_setup` wird das schlanke Playbook-Repo (Inventar, host_vars, `site.yml`)
   und bindet die Collection per `requirements.yml` ein.
2. ~~Collection-Name~~ **Entschieden 2026-12-19:** `florianpick0.ansible_mac` (Galaxy-Namespace `florianpick0`,
   Name gleich dem Ordner `ansible_mac`; später evtl. `florianpick0.homelab` für Proxmox).
3. ~~Bisheriges Repo `macos`~~ **Entschieden 2026-12-19:** `mac_setup` löst `macos` ab (Paketlisten, Dotfile-Liste,
   bootstrap.sh übernehmen). Archivieren von `macos` auf GitHub erst nach Rückfrage.
4. ~~Secrets~~ **Entschieden 2026-12-19:** Bitwarden Secrets Manager über `community.general.bitwarden_secrets_manager`
   (`bws`-CLI aus GitHub-Releases, Token einmalig im Bootstrap → Schlüsselbund, Maschinenkonto je Mac, Tag `uses-secrets`).
5. **Testziel**: Tart-VM (empfohlen) oder nur localhost?

---

## Anhang: Referenz `linkarzu/dotfiles-latest` (nur gelesen, nichts übernommen oder ausgeführt)

Quelle: https://github.com/linkarzu/dotfiles-latest – das Setup ist mit Bash-Skripten automatisiert, Kern ist
`scripts/macos/mac/setup/010-firstTimeSetup.sh` (rund 900 Zeilen, interaktiv). Was es tut und was davon für unsere Rollen taugt:

### Ablauf des Skripts → passende Rolle

| Schritt im Skript | Umsetzung dort | Übertrag auf Ansible |
|---|---|---|
| Vorab-Abfragen (SIP für yabai aus, 1Password installiert, Git-E-Mail) | `read -p` | In `bootstrap.sh`/README als **manuelle Vorbedingungen**; Git-E-Mail als Variable bzw. Vault statt Eingabe |
| Xcode CLT, Homebrew, `brew shellenv` in `~/.zprofile` | Warten in Schleife, `grep -Fq` vor dem Anhängen | Rolle `clt` + `homebrew`; `ansible.builtin.lineinfile` für `.zprofile` (idempotent, ersetzt grep) |
| SSH-Keys: privater Key wird per `vim` eingefügt, `~/.ssh/config` geschrieben | manuell | Rolle `ssh`: Key aus Bitwarden (`community.general.bitwarden`-Lookup) oder Vault, `ssh/config` per Template, Rechte 0600/0700 |
| Mehrere private Repos klonen/aktualisieren | eigene Funktion `clone_and_update_repo` | `ansible.builtin.git` mit Liste `git_repos_common/_host` (Ziel, Branch, `update`) |
| **Brewfiles in Stufen**: `00-base`, `10-essential`, `15-nice-to-haves`, `20-optional` | `brew bundle` je Ordner | **Gute Idee übernehmen:** Paketlisten in Stufen/Gruppen gliedern (z. B. `homebrew_base`, `homebrew_dev`, `homebrew_optional`), pro Host wählen, welche Stufen gelten |
| VS-Code-Extensions im Brewfile (`vscode "…"`) | `brew bundle` | Liste `vscode_extensions` in Rolle `app_config`/`vscode`, Abgleich mit `code --list-extensions` |
| Fonts (Nerd Fonts als Cask, sketchybar-Font per curl) | Cask bzw. `curl` | Fonts als Casks (`font-…-nerd-font`); Downloads per `ansible.builtin.get_url` mit Checksumme |
| `brew doctor`, Prüfung, ob Fonts/Compiler da sind | `fc-list`, `gcc --version` | Rolle-eigene **Prüfschritte** (`assert`) bzw. Molecule `verify.yml` |
| Dotfiles per Symlink, vorher Backup mit Zeitstempel, `~/.config/*` Ordner anlegen | Funktion `create_symlink` (läuft bei jedem Shell-Start!) | Rolle `dotfiles`: `file state=directory` + `file state=link`, Backup-Task vorab; einmal bei Ansible-Lauf statt bei jedem Shell-Start |
| tmux-Plugin-Manager klonen | `git clone` | `ansible.builtin.git` in Rolle `shell`/`terminal` |
| Login-Items (kitty) | `osascript … make login item` | Task mit `osascript`, vorher Abfrage, ob Eintrag existiert (sonst nicht idempotent) |
| **System-Defaults** (Liste unten) | `defaults write` + `killall Dock/Finder` | Rolle `defaults` mit `community.general.osx_defaults` + Handler |
| `sudo nvram StartupMute=%01` (kein Startton) | `nvram` | `command` mit `changed_when` nach `nvram -p`-Vergleich, `become: true` |
| yabai: sudoers-Eintrag nach Hash des Binarys | `visudo -c`, Datei in `/private/etc/sudoers.d/` | Muster für eigene sudoers-Dateien: `ansible.builtin.copy`/`template` mit `validate: visudo -cf %s`, Modus 0440 |
| Dienste starten (yabai, sketchybar, karabiner) | `brew services`, `launchctl kickstart` | `community.general.homebrew_services` (neu genug) bzw. `launchctl`; LaunchAgents als Template + Handler |
| LaunchAgent für SMB-Mount und App-Policy (`020-…`, `030-…`) | Skript mit `--install/--uninstall/--status` | Rolle `launchd_agents`: plist per `template` nach `~/Library/LaunchAgents`, `launchctl bootstrap` im Handler |
| `.mobileconfig`-Profil für Browser-Policy | manuell installieren | Konfigurationsprofile lassen sich ohne MDM nicht still installieren → als manueller Schritt dokumentieren |
| Abschluss-Hinweise (Raycast-, BetterTouchTool-, OBS-Settings importieren, Setapp) | Text | Gute Vorlage für eine **Liste manueller Nacharbeiten** in der README |

### Brauchbare Defaults aus dem Skript (Kandidaten für `macos_defaults_common`)

Werte nur als Ideen; vor Übernahme auf deinem macOS mit `defaults read` prüfen.

- Tastatur: `NSGlobalDomain KeyRepeat` (int, dort 1), `InitialKeyRepeat` (int, dort 50)
- Fenster: `NSGlobalDomain AppleWindowTabbingMode = always`, `NSWindowShouldDragOnGesture = true` (Fenster mit Ctrl+Cmd ziehen)
- Trackpad/Maus: `com.apple.AppleMultitouchTrackpad TrackpadThreeFingerDrag = true`, `NSGlobalDomain com.apple.trackpad.scaling`,
  `com.apple.mouse.scaling`, `com.apple.driver.AppleBluetoothMultitouch.mouse MouseButtonMode = TwoButton`
- Bedienungshilfen: `com.apple.universalaccess reduceMotion`, `reduceTransparency`, `com.apple.Accessibility ReduceMotionEnabled`
  (Hinweis: `universalaccess` braucht oft Festplattenvollzugriff für das Terminal)
- Dock: `autohide = true`, `autohide-delay` (float), `tilesize` (int), `show-recents = false`, `mru-spaces = false`
- Hot Corners: `com.apple.dock wvous-{tl,tr,bl,br}-corner` (int) + `-modifier` (1048576 = Cmd)
- Menüleiste: `NSGlobalDomain _HIHideMenuBar` (automatisch ausblenden), `com.apple.menuextra.clock IsAnalog`
- Finder: `FXPreferredViewStyle = clmv` (Spalten), `_FXSortFoldersFirst`, `_FXSortFoldersFirstOnDesktop`, `ShowPathbar`
- Ton: `NSGlobalDomain com.apple.sound.uiaudio.enabled = 0` (keine UI-Sounds), `nvram StartupMute=%01`
- Safari: `ShowFullURLInSmartSearchField` (für uns nachrangig, Brave ist Standard)

### Was wir bewusst **nicht** übernehmen

- Interaktive Abfragen und `vim` zum Einfügen von Keys → nicht automatisierbar, ersetzt durch Variablen/Vault/Bitwarden.
- `rm -rf` und Neu-Klonen bei Problemen, `chmod 000` auf loginwindow-Prefs → zu destruktiv bzw. schwer nachvollziehbar.
- SIP-Deaktivierung für yabai → Sicherheitsrisiko; Fenster-Management lieber ohne SIP-Änderung (z. B. Raycast/Rectangle/AeroSpace).
- `curl | bash` ohne Prüfsumme für Zusatzdateien.
- Symlink-Erzeugung bei jedem Shell-Start → gehört in den Ansible-Lauf.

### Ergänzungen zum Plan, die sich daraus ergeben

1. Neue Rolle **`ssh`** (Keys, `~/.ssh/config`) vor `dotfiles`, weil private Repos SSH brauchen.
2. Neue Rolle **`git_repos`** (Liste zu klonender Repos, z. B. dotfiles, Obsidian-Vault).
3. Neue Rolle **`launchd_agents`** für eigene Hintergrund-Jobs (z. B. NAS-Mount im Homelab).
4. Paketlisten in **Stufen** gliedern (base/dev/optional) und pro Host auswählen.
5. README-Abschnitt **„Manuelle Nacharbeiten“** analog zu den Abschluss-Hinweisen des Skripts.
6. Muster **sudoers mit `validate: visudo -cf %s`** in die Konventionen aufnehmen.

---

## Anhang: Referenz `mpereira/macbook-playbook` (nur gelesen, nichts übernommen oder ausgeführt)

Quelle: https://github.com/mpereira/macbook-playbook (letzter Commit 10.12.2026). Ein reines Ansible-Playbook für einen
MacBook Pro, gepflegt seit Catalina. Aufbau:

- `Makefile` mit `make bootstrap` (pip-Ansible, `bootstrap.yml`, Collections, Rosetta) und `make provision` (`main.yml`)
- `main.yml` (rund 830 Zeilen) ruft **209 kleine Rollen** auf, meist **eine Rolle pro Programm** (`tree`, `vscode`, `go` …)
- `group_vars/all` für globale Variablen (`user`, `home_directory`, `downloads_directory`)
- `configure.sh`: macOS-Defaults als **Bash-Skript**, nicht als Rolle
- `requirements.yml`: nur `ansible.posix`; Secrets in einem **separaten privaten Repo** mit Ansible Vault

### Muster, die gut zu unseren Rollen passen

| Muster | Wo dort | Übernahme bei uns |
|---|---|---|
| **Tag-Taxonomie**: jede Rolle trägt Kategorie-Tags plus eigenen Namen, z. B. `[foundational, brew-pkg, git]`, `[desktop-applications, brew-cask-pkg, …]`, `uses-secrets` | `main.yml` | Feste Tag-Liste definieren: Phase (`system`, `apps`, `config`, `dotfiles`), Quelle (`brew`, `cask`, `mas`), `uses-secrets`, Rollenname. Dann geht z. B. `--skip-tags uses-secrets` auf einem neuen Mac ohne Vault |
| **`never`-Tag für Rückbau-Rollen**: `default-wallpaper-screensaver` macht `simple-wallpaper-screensaver` rückgängig und läuft nur, wenn man den Tag ausdrücklich angibt | `main.yml` | Für umkehrbare Einstellungen eine Rolle bzw. einen Task-Block `restore` mit `tags: [never, <rolle>_restore]` |
| **Abhängigkeiten als Kommentar** („Depends on homebrew.“) und eine Reihenfolge: foundational → fonts → … | `main.yml` | Bei uns besser über `meta/main.yml` `dependencies` oder feste Reihenfolge in `site.yml` plus README-Grafik |
| **Homebrew-Installation nur, wenn `brew` fehlt** (`stat` auf `/opt/homebrew/bin/brew` und `/usr/local/bin/brew`), weil der Installer sonst ein langsames `chown -R` macht | `roles/homebrew` | So in unsere Rolle `homebrew` übernehmen |
| **Touch ID für sudo**: `assert`, dass `/etc/pam.d/sudo_local.template` existiert (ab macOS 14), dann `copy remote_src force:no` + `lineinfile` für `pam_tid.so` | `roles/passwordless-sudo` | Sehr sauberes Vorbild für Phase 4 („sudo: Touch ID“). Achtung: Die Rolle schreibt auch `/etc/sudoers.d/<user>`. Bei uns nur mit `validate: visudo -cf %s` |
| **Secrets-Schutz in Schleifen**: `no_log: true` und `loop_control.label`; Schleife über *Namen* statt über Einträge, damit `-v` keine Private Keys ausgibt | `roles/ssh-keys` | 1:1 als Konvention für unsere Rolle `ssh` |
| **Leere Defaults = Rolle überspringt**: `dotfiles_repository: ""`, `ssh_keys: []`, `symlinks: []` mit `when: … | length > 0` | `roles/dotfiles`, `symlinks` | Gute Regel: jede Rolle läuft ohne Host-Variablen fehlerfrei durch und tut dann nichts |
| **Defaults gut dokumentieren**: `defaults/main.yml` erklärt jedes Feld und warum (z. B. Spotlight: „Reihenfolge so lassen, wie der Einstellungsdialog sie schreibt, sonst meldet jeder Lauf eine Änderung“) | `roles/spotlight` | Vorbild für unsere `defaults`-Rolle: Kommentar mit macOS-Version und Herkunft des Wertes |
| **Handler mit `failed_when: false`** für `killall Spotlight` (Prozess läuft evtl. nicht) | `roles/spotlight` | Für alle `killall`-Handler (Dock, Finder, SystemUIServer) |
| **Symlink-Rolle**: Elternordner anlegen, dann `file state=link force:true follow:false` (funktioniert auch, wenn das Ziel auf einem nicht eingehängten Volume liegt) | `roles/symlinks` | Für unsere Rolle `dotfiles` übernehmen |
| **Standardbrowser idempotent**: aktuellen Handler per JXA-Skript lesen (`changed_when: false`, `check_mode: false`), nur bei Abweichung setzen, danach prüfen | `roles/finicky` | Genau das Muster für **Brave als Standardbrowser** in `default_apps` |
| `check_mode: false` + `changed_when: false` für reine Lese-Tasks | mehrere | Damit `--check --diff` sinnvoll funktioniert |
| `ansible.cfg`: `become_flags = -H -S`, damit sudo per Touch ID statt Passwort klappt; `callback_result_format = yaml` | `ansible.cfg` | Übernehmen, lesbare Ausgabe und Touch ID beim Lauf |
| **Secrets extern**: Vault-Dateien im privaten Repo, Pfade in `~/.config/<projekt>/secrets.mk`, Vault-Passwort-Skript per Touch ID (`age-plugin-se`) | README, `roles/touch-id-secret` | Option für unsere Secrets-Entscheidung neben Bitwarden; Tabelle „Welche Rolle braucht welches Secret“ in die README |
| Doku-Tabelle der **manuellen Nacharbeiten** (Tastaturlayout, Bedienungshilfen, Lizenzen) | README | Bestätigt Abschnitt „Manuelle Nacharbeiten“ |
| Tests für eigene Hilfsskripte (`roles/<rolle>/tests/…` mit Stubs) | `touch-id-secret`, `simple-wallpaper-screensaver` | Wenn eine Rolle ein Skript mitbringt, gehört ein kleiner Test dazu |

### Was wir anders machen (Schwächen dort)

- **Eine Rolle pro Programm** (209 Rollen, viele mit 3 Zeilen) → viel Boilerplate. Bei uns: **datengetriebene** Rollen
  (`homebrew` mit Listen), eigene Rolle nur, wenn eine App wirklich Konfiguration braucht.
- `state: latest` überall → jeder Lauf aktualisiert. Bei uns `present`, Upgrade nur mit Tag `upgrade`.
- **macOS-Defaults als Bash-Skript** (`configure.sh`) außerhalb von Ansible → nicht idempotent, kein `--check`. Bei uns Rolle mit `osx_defaults`.
- Kurze Modulnamen (`homebrew`, `copy`) statt FQCN, keine `argument_specs`, kein Lint/Molecule → bei uns Profil `production`.
- Pakete teils als `.pkg`/Quellcode statt Homebrew (Python, Go, Node, `defaultbrowser` per `make install`) → widerspricht unserer Regel „Homebrew zuerst“.
- `cp -r` / `command` ohne `creates` bzw. `changed_when` → meldet jedes Mal „changed“.
- Kein Inventar mit mehreren Hosts → wir haben `host_vars` für Air und mini.

### Konkrete Ergänzungen zum Plan

1. **Tag-Konzept** in Phase 9 festschreiben (Phase, Quelle, `uses-secrets`, `never` für Restore).
2. Rolle `default_apps`: Standardbrowser nach dem **Lesen → Vergleichen → Setzen → Prüfen**-Muster.
3. Rolle `sudo` (Touch ID) nach dem Vorbild `passwordless-sudo`, aber ohne NOPASSWD.
4. Konventionen ergänzen: `no_log` + `loop_control.label` bei Secrets; leere Defaults = No-op; `failed_when: false` bei `killall`-Handlern.
5. `ansible.cfg` mit `become_flags = -H -S` und YAML-Ausgabe.
