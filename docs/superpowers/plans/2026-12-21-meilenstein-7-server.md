# Meilenstein 7: Rolle server, Umsetzungsplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Neue Rolle `florianpick0.ansible_mac.server`, die den Mac mini dauerhaft erreichbar hält (nie schlafen,
Wake-on-LAN, Neustart nach Stromausfall, SSH, Bildschirmfreigabe, Updates nur laden, Claude-App beim Anmelden,
Prüfung der automatischen Anmeldung), Release 0.8.0 und Einbindung in mac_setup.

**Architecture:** Eine Task-Datei je Bereich, jede liest zuerst den Ist-Zustand und ändert nur bei Abweichung.
Schalter heißen `true` = sicherstellen, `false`/`null` = nicht anfassen; die Rolle schaltet nie etwas ab. Was macOS
per Befehl nicht zulässt, wird nach dem Versuch erneut gelesen und sonst mit dem Weg von Hand gewarnt.

**Tech Stack:** ansible-core 2.19+ (Homebrew 15.1.0), community.general (`osx_defaults`), macOS 27.3, `pmset`,
`launchctl`, `systemsetup`, `defaults`, `softwareupdate`.

**Spec:** `docs/superpowers/specs/2026-12-21-meilenstein-7-server-design.md` (freigegeben 2026-12-21)

## Global Constraints

- Rollenname `server`, alle Variablen mit Präfix `server_`, interne mit `__server_`; FQCN überall; Task-Namen
  `Bereich | Imperativ` auf Englisch wie in den anderen Rollen; Kommentare und Warnungen auf Deutsch.
- Tags: `server` (in site.yml), je Datei `server_energy`, `server_remote`, `server_login`, `server_apps`,
  `server_updates`; jeder Task mit `become: true` zusätzlich `server_privileged`.
- Kein neues Collection-Abhängigkeitspaket (kein `ansible.posix`); nur `ansible.builtin` und `community.general`.
- Keine Passwörter, kein Anmeldepasswort, keine Härtung von sshd, kein FileVault-Schalter.
- ansible-lint Profil `production` und yamllint ohne Befund; README und `meta/argument_specs.yml` für die Rolle.
- Version 0.8.0 (neue Funktion), CHANGELOG-Eintrag, mac_setup `requirements.yml` → `v0.8.0`.
- Pushes und Tags in ansible_mac und mac_setup nur nach Florians Ok.
- Läufe mit sudo nur durch Florian in **Ghostty** mit `-K` (der mini hat keinen Fingerabdrucksensor; in der Shell der
  Claude-App scheitert sudo).

## Review Focus

1. **App nicht installiert** (`server_login_apps: [GibtEsNicht]`): kein LaunchAgent, Warnung statt Fehler → Test in Task 2.
2. **`~/.ssh` oder `authorized_keys` fehlt:** Ordner 0700 und Datei 0600 werden angelegt → Test in Task 3.
3. **Leerer Schlüssel im Inventar** (ein Mac ohne `ssh_server_public_key`): leere Einträge werden übersprungen, keine
   Leerzeile in `authorized_keys` → Test in Task 3.
4. **`pmset -g` zeigt „sleep 0 (sleep prevented by …)“:** Die Rolle liest `pmset -g custom` und erkennt `sleep 0` als
   erfüllt → Test in Task 4.
5. **Rolle auf dem Air:** site.yml bindet sie nur für `mac_type == 'desktop'` ein → Prüfung in Task 7.

---

### Task 1: Gerüst der Rolle, argument_specs, Testaufbau

**Files:**
- Create: `roles/server/{defaults/main.yml,meta/main.yml,meta/argument_specs.yml,tasks/main.yml,README.md}`
- Create: `tests/server/inventory.yml` (wie `tests/system/inventory.yml`), `tests/server/verify_argspec.yml`
- Modify: `Makefile` (Ziel `test`: für `tests/server/*` zusätzlich `--skip-tags server_privileged`)

**Interfaces:**
- Produces (Defaults, in argument_specs mit Typ und deutscher Beschreibung):
  - `server_sleep_never: true`, `server_wake_on_lan: true`, `server_restart_after_power_loss: true` (bool, nullable)
  - `server_ssh: true`, `server_screen_sharing: true` (bool, nullable)
  - `server_ssh_authorized_keys: []` (list of str), `server_ssh_authorized_keys_file: "~/.ssh/authorized_keys"` (str)
  - `server_auto_login_user: "{{ lookup('ansible.builtin.env', 'USER') }}"` (str, nullable = nicht prüfen)
  - `server_login_apps: [Claude]` (list of str), `server_launch_agents_dir: "~/Library/LaunchAgents"` (str)
  - `server_updates_check: true`, `server_updates_download: true`, `server_updates_install_macos: false`,
    `server_updates_security: true`, `server_updates_report: true` (bool, nullable)
- `tasks/main.yml` bindet in dieser Reihenfolge ein: `energy.yml`, `remote.yml`, `login.yml`, `apps.yml`, `updates.yml`
  (je `ansible.builtin.import_tasks` mit dem Datei-Tag). Pfade mit `~` werden einmal per `| expanduser` in interne
  Fakten `__server_*_path` umgerechnet.

- [ ] **Step 1: Test schreiben** `tests/server/verify_argspec.yml` nach dem Muster von `tests/system/verify_argspec.yml`:
  Rolle mit `server_sleep_never: vielleicht` einbinden; Assert: `'argument_errors' in ansible_failed_result`.
- [ ] **Step 2: Test laufen lassen, muss fehlschlagen**
  Run: `ansible-playbook -i tests/server/inventory.yml tests/server/verify_argspec.yml`
  Expected: FAIL (Rolle `server` nicht gefunden).
- [ ] **Step 3: Gerüst anlegen** (Defaults, argument_specs, meta mit `role_name: server`, leere Task-Dateien, README
  mit Variablentabelle und Hinweis „nur Mac mini, Läufe mit `-K` in Ghostty“).
- [ ] **Step 4: Test laufen lassen, muss bestehen**; dazu `make lint` ohne Befund.
- [ ] **Step 5: Commit** `git add roles/server tests/server Makefile && git commit -m "server: Gerüst, argument_specs, Tests"`

### Task 2: Claude-App beim Anmelden (`apps.yml`)

**Files:**
- Modify: `roles/server/tasks/apps.yml`
- Create: `tests/server/verify_apps.yml`

**Interfaces:**
- Consumes: `server_login_apps`, `server_launch_agents_dir`
- Produces: je App mit vorhandenem `/Applications/<App>.app` die Datei
  `<server_launch_agents_dir>/de.florianpick.open.<app | lower>.plist` (Modus 0644) mit `Label` =
  `de.florianpick.open.<app | lower>`, `ProgramArguments` = `[/usr/bin/open, -a, <App>]`, `RunAtLoad` true,
  `LimitLoadToSessionType` Aqua, ohne `KeepAlive`. Fakt `__server_apps_missing` (Liste der nicht installierten Apps).
  Der Agent wird **nicht** sofort geladen (er greift ab der nächsten Anmeldung; kein Neustart der laufenden App).

- [ ] **Step 1: Test schreiben** `verify_apps.yml`: Rolle mit `tags: server_apps`-Teil per
  `include_role` + `tasks_from: apps.yml`, `server_launch_agents_dir: "{{ playbook_dir }}/../output/LaunchAgents"`,
  `server_login_apps: [Claude, GibtEsNicht]`. Asserts:
  - `output/LaunchAgents/de.florianpick.open.claude.plist` existiert, `plutil -lint` rc 0,
    `plutil -extract ProgramArguments.2 raw` = `Claude`
  - keine Datei `de.florianpick.open.gibtesnicht.plist`; `__server_apps_missing == ['GibtEsNicht']`
- [ ] **Step 2: laufen lassen, muss fehlschlagen.**
- [ ] **Step 3: `apps.yml` umsetzen** (Ordner anlegen 0755, `stat` je App unter `/Applications`, `ansible.builtin.copy`
  mit Inhalt wie der Colima-LaunchAgent in `roles/packages/tasks/colima.yml`, Warnung per `debug` je fehlender App:
  „Warnung: <App> ist nicht installiert, startet nicht beim Anmelden.“).
- [ ] **Step 4: laufen lassen, muss bestehen.**
- [ ] **Step 5: Commit** `server: Apps beim Anmelden starten (LaunchAgent)`

### Task 3: SSH-Schlüssel der anderen Macs (`remote.yml`, Teil ohne sudo)

**Files:**
- Modify: `roles/server/tasks/remote.yml`
- Create: `tests/server/verify_authorized_keys.yml`

**Interfaces:**
- Consumes: `server_ssh_authorized_keys`, `server_ssh_authorized_keys_file`
- Produces: jede nicht leere Zeile aus `server_ssh_authorized_keys` steht genau einmal in der Datei; vorhandene Zeilen
  bleiben; Ordner 0700, Datei 0600 (`ansible.builtin.lineinfile`, `create: true`).

- [ ] **Step 1: Test schreiben** `verify_authorized_keys.yml`: Datei `output/ssh/authorized_keys` vorab löschen und mit
  einer Zeile `ssh-ed25519 AAAAvorhanden alt` anlegen; Rolle (`tasks_from: remote.yml`, `--skip-tags server_privileged`)
  mit Schlüsseln `["ssh-ed25519 AAAAeins air", "", "ssh-ed25519 AAAAeins air"]`. Asserts: Datei hat genau 2 Zeilen
  (`alt` und `air`), keine Leerzeile, Modus `0600`, Ordner `0700`. Zweiter Fall: Ordner `output/ssh-neu` existiert nicht
  → wird mit 0700 angelegt.
- [ ] **Step 2: laufen lassen, muss fehlschlagen.**
- [ ] **Step 3: umsetzen** (Schlüssel mit `select` und `unique` filtern).
- [ ] **Step 4: laufen lassen, muss bestehen.**
- [ ] **Step 5: Commit** `server: Schlüssel der anderen Macs in authorized_keys`

### Task 4: Energie (`energy.yml`)

**Files:**
- Modify: `roles/server/tasks/energy.yml`
- Create: `tests/server/verify_energy_read.yml`

**Interfaces:**
- Produces: Fakt `__server_energy_current` = Dict der Zeilen `name zahl` aus dem Abschnitt `AC Power:` von
  `pmset -g custom` (Parser wie in `roles/system/tasks/energy.yml`); Änderungs-Tasks mit `become: true`,
  Tag `server_privileged`, `changed_when: true`, nur bei Abweichung:
  `pmset -c sleep 0` (wenn `server_sleep_never`), `pmset -a womp 1`, `pmset -a autorestart 1`.

- [ ] **Step 1: Test schreiben** `verify_energy_read.yml` (mit `--skip-tags server_privileged`): Asserts
  `__server_energy_current.sleep is defined` und `(__server_energy_current.sleep | int) >= 0` und
  `__server_energy_current.womp is defined`. (Auf dem mini zeigt `pmset -g` gerade „sleep 0 (sleep prevented by …)“;
  der Parser muss trotzdem `'0'` liefern.)
- [ ] **Step 2: laufen lassen, muss fehlschlagen.**
- [ ] **Step 3: umsetzen.**
- [ ] **Step 4: laufen lassen, muss bestehen.**
- [ ] **Step 5: Commit** `server: Energie (nie schlafen, Wake-on-LAN, Neustart nach Stromausfall)`

### Task 5: SSH und Bildschirmfreigabe einschalten (`remote.yml`, Teil mit sudo)

**Files:**
- Modify: `roles/server/tasks/remote.yml`

**Interfaces:**
- Lesen ohne sudo: `launchctl print system/com.openssh.sshd` bzw. `system/com.apple.screensharing`, rc 0 = an.
- Einschalten nur wenn Schalter `true` und aus: SSH `systemsetup -setremotelogin on`; Bildschirmfreigabe
  `launchctl enable system/com.apple.screensharing` und
  `launchctl bootstrap system /System/Library/LaunchDaemons/com.apple.screensharing.plist`
  (`become: true`, `server_privileged`, `failed_when: false`). Danach erneut lesen; ist es weiter aus: Warnung
  „Warnung: <Dienst> ließ sich nicht einschalten. Systemeinstellungen → Allgemein → Teilen → <Entfernte Anmeldung |
  Bildschirmfreigabe>.“
- **Prüfen beim Bau** (Spec): ob `systemsetup` ohne Festplattenvollzugriff geht; das Ergebnis des ersten Laufs in
  einem Kommentar über dem Task festhalten.

- [ ] **Step 1: `--check`-Lauf ohne sudo**: `ansible-playbook -i tests/server/inventory.yml tests/server/verify_checkmode_role.yml --check --skip-tags server_privileged`
  (neue Datei: ganze Rolle mit Ausgabepfaden unter `tests/output/`), Expected: `failed=0`.
- [ ] **Step 2: umsetzen.**
- [ ] **Step 3: Step 1 wiederholen**, Expected: `failed=0`.
- [ ] **Step 4: Commit** `server: SSH und Bildschirmfreigabe einschalten`

### Task 6: Anmeldung prüfen und Updates (`login.yml`, `updates.yml`)

**Files:**
- Modify: `roles/server/tasks/login.yml`, `roles/server/tasks/updates.yml`
- Create: `tests/server/verify_login_warning.yml`

**Interfaces:**
- `login.yml`: `defaults read /Library/Preferences/com.apple.loginwindow autoLoginUser` (`failed_when: false`,
  `changed_when: false`, `check_mode: false`); Fakt `__server_auto_login_ok` (bool); bei `false` Warnung „Warnung:
  Automatische Anmeldung ist nicht für <user> an. Systemeinstellungen → Benutzer:innen & Gruppen → Automatisch anmelden
  als <user>.“ Übersprungen, wenn `server_auto_login_user` leer oder `null`.
- `updates.yml`: `community.general.osx_defaults` mit `domain: /Library/Preferences/com.apple.SoftwareUpdate`,
  `become: true`, Tag `server_privileged`: `AutomaticCheckEnabled` ← `server_updates_check`, `AutomaticDownload` ←
  `server_updates_download`, `AutomaticallyInstallMacOSUpdates` ← `server_updates_install_macos`,
  `CriticalUpdateInstall` und `ConfigDataInstall` ← `server_updates_security`; Einträge mit `null` überspringen.
  Hinweis (ohne sudo, `changed_when: false`): `softwareupdate --list`, nur wenn `server_updates_report`; bei Treffern
  „Hinweis: macOS-Updates liegen bereit: <Namen>. Installieren entscheidet Florian.“

- [ ] **Step 1: Test schreiben** `verify_login_warning.yml`: `tasks_from: login.yml`, `server_auto_login_user:
  niemand-xyz`; Assert `not __server_auto_login_ok`. Zweiter Play mit `server_auto_login_user: null`; Assert
  `__server_auto_login_ok is not defined`.
- [ ] **Step 2: laufen lassen, muss fehlschlagen.**
- [ ] **Step 3: beide Dateien umsetzen.**
- [ ] **Step 4: Test und `verify_checkmode_role.yml` laufen lassen, müssen bestehen**; dazu `tests/server/verify_noop.yml`
  anlegen (ganze Rolle ohne `server_privileged`, mit genau den Variablen aus `verify_apps.yml` und dem ersten Fall von
  `verify_authorized_keys.yml`, damit nichts mehr zu ändern ist; `make test` führt die Dateien alphabetisch aus, `verify_noop` zuletzt); `make test` → alle grün, `verify_noop`
  mit `changed=0`; `make lint` ohne Befund.
- [ ] **Step 5: Commit** `server: Anmeldung prüfen, Updates nur laden`

### Task 7: Release 0.8.0 und Einbindung in mac_setup

**Files:**
- Modify (ansible_mac): `galaxy.yml` (`version: 0.8.0`), `CHANGELOG.md`, `README.md` (Rolle server in der Liste)
- Modify (mac_setup): `site.yml` (Rolle `florianpick0.ansible_mac.server`, `tags: [server]`,
  `when: mac_type == 'desktop'`, als letzte; Kommentar „später server“ entfernen), `requirements.yml` (`v0.8.0`),
  `README.md` (Manuelle Nacharbeiten: automatische Anmeldung auf dem mini)
- Create (mac_setup): `inventory/group_vars/desktop/system.yml` (`system_security_check_auto_updates: false`,
  `system_security_check_filevault: false`), `inventory/group_vars/desktop/server.yml` mit
  `server_ssh_authorized_keys: "{{ groups['macs'] | difference([inventory_hostname]) | map('extract', hostvars, 'ssh_server_public_key') | select | list }}"`

- [ ] **Step 1:** ansible_mac `make lint` und `make test` grün; Commit `Version 0.8.0`.
- [ ] **Step 2:** mac_setup ändern, `make lint` grün; `ansible-playbook site.yml --check --tags server --skip-tags server_privileged`
  → Tasks nur für `mac_mini`, `macbook_air` nach der Geräteerkennung beendet (Review Focus 5). Commit
  `ansible_mac v0.8.0 (Rolle server)`.
- [ ] **Step 3: Florian fragen**, ob ansible_mac (mit Tag `v0.8.0`) und mac_setup gepusht werden dürfen; erst dann pushen.

### Task 8: Abnahme auf dem mini und Wiki

- [ ] **Step 1: Florian in Ghostty:** `cd ~/projekte/mac_setup && ansible-playbook site.yml -K | tee ~/run-m7-1.log`,
  danach dasselbe nach `~/run-m7-2.log`.
- [ ] **Step 2: Claude wertet aus:** Lauf 1 `failed=0`; Lauf 2 `changed=0`; keine Warnung zu FileVault und
  automatischen Updates; Warnung zur automatischen Anmeldung nur, solange Florian sie nicht eingeschaltet hat.
- [ ] **Step 3: Claude prüft:** `pmset -g custom` (AC: `sleep 0`, `womp 1`, `autorestart 1`); `launchctl print
  system/com.openssh.sshd` und `system/com.apple.screensharing` rc 0; `defaults read
  /Library/Preferences/com.apple.SoftwareUpdate`; `plutil -lint ~/Library/LaunchAgents/de.florianpick.open.claude.plist`;
  `grep -c "SSH server macbook_air" ~/.ssh/authorized_keys` = 1.
- [ ] **Step 4: Florian:** automatische Anmeldung einschalten; abmelden und anmelden; Claude prüft danach
  `ps -axo comm | grep -x /Applications/Claude.app/Contents/MacOS/Claude`. Bildschirmfreigabe vom Air testen.
  Stecker-Test nur, wenn Florian ihn will.
- [ ] **Step 5: Wiki** (nur auf dem mini): neue Repo-Stände einlesen (ansible_mac 0.8.0, mac_setup), neue Seite
  `entities/rolle-server.md`, Gespräch mit Florians Aussagen, Meilenstein 7 in `concepts/meilensteine.md`,
  Offene Punkte (Server-Einstellungen aus „Vorgeschlagen“, `sleep 0` nicht mehr von Hand), Mac mini; `okf_check.py`,
  committen, pushen.
