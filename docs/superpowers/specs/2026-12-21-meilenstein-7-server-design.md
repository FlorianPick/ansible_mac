# Meilenstein 7: Server (Rolle `server`, nur Mac mini)

Status: **Entwurf, Ansatz von Florian bestätigt am 2026-12-21 („passt so“)**; das Dokument selbst wartet auf
Freigabe. Übergeordnetes Design: `2026-12-19-mac-setup-design.md` (Zeile „7 Server“).

## Absicht

Der Mac mini ist seit 2026-12-21 Florians Hauptrechner und der einzige Rechner, der ins Wiki schreibt. Er läuft
rund um die Uhr, damit Claude-Sitzungen, die geplanten Aufgaben der Claude-App und Remote Control funktionieren, wenn
Florian nicht davor sitzt. Bisher sind die nötigen Einstellungen teils von Hand gesetzt (`sleep 0`, SSH an), teils
fehlen sie. Die Rolle `server` schreibt sie fest, damit ein neu aufgesetzter mini wieder genauso dasteht.

## Ziele

1. Der mini schläft nie (nur die Bildschirme gehen aus).
2. Er wacht per Netzwerk auf (Wake-on-LAN), startet nach einem Stromausfall von selbst neu und meldet `fp` automatisch
   an, damit Claude-App, geplante Aufgaben und Remote Control danach ohne Florian wieder laufen (Florian, 2026-12-21).
3. Nach der Anmeldung startet die Claude-App von selbst (Florian, 2026-12-21: „mit aufnehmen“).
4. SSH (Entfernte Anmeldung) und Bildschirmfreigabe sind an, damit er unterwegs und vom Air erreichbar ist.
5. Updates werden geprüft und geladen, aber nicht selbst installiert (Neustarts bestimmt Florian).
6. Zweiter Lauf `changed=0`, `--check` ohne Fehler, wie bei allen Rollen.

## Nicht-Ziele (diesmal)

- **Hermes Agent** und **Bitwarden Secrets Manager (`bws`)**: erst in einer späteren Version, wenn klar ist, wofür.
  Die Arbeit, für die Hermes gedacht war, machen derzeit die Claude-App, ihre geplanten Aufgaben und Remote Control.
- **Unbeaufsichtigte Ansible-Läufe** ohne Florian: Der mini hat keinen Fingerabdrucksensor; Läufe brauchen weiter `-K`
  in Ghostty.
- **FileVault auf dem mini:** ausgeschlossen, weil macOS mit FileVault keine automatische Anmeldung erlaubt; Florian hat
  sich am 2026-12-21 für die automatische Anmeldung entschieden. Folge: Wer vor dem mini sitzt oder ihn mitnimmt, kommt
  an die Daten. Die Warnung der Rolle system zu FileVault wird auf dem mini abgeschaltet (siehe Einbindung).
- Homelab, Proxmox, lokale LLMs (eigener Teil laut Gesamt-Design).

## Anti-Ziele

- Der mini ist nach einem Lauf schlechter erreichbar als vorher (z. B. SSH aus, weil ein Befehl fehlschlug).
- Die Rolle schaltet still Schutz ab oder installiert Updates mit Neustart.
- Die Rolle läuft auf dem Air.

## Rahmen

- macOS 27.3, Apple M2 Pro, Benutzer `fp`, Gerätetyp `desktop` im Inventar von mac_setup.
- Ist-Zustand am 2026-12-21 (gelesen auf dem mini): `sleep 0` (von Hand), `womp 1`, `autorestart 0`, `powernap 1`,
  sshd geladen (SSH an, von Hand in Teil 3), Bildschirmfreigabe nicht geladen, Updates: Prüfen an, `AutomaticDownload 1`,
  Installieren aus; FileVault aus.
- Stil und Qualität wie in der Collection üblich: Red Hat CoP, FQCN, Präfix `server_`, `argument_specs.yml`, README,
  ansible-lint `production`, Tags mit Präfix, privilegierte Tasks zusätzlich mit Tag `server_privileged`.
- Einstellungen, die macOS nicht per Befehl erlaubt (z. B. weil sie Festplattenvollzugriff oder eine Bestätigung in den
  Systemeinstellungen brauchen), setzt die Rolle nicht mit Gewalt: Sie prüft und **warnt** mit dem Weg von Hand
  (Muster: Hintergrundbild und Schutzprüfung in der Rolle system).

## Ansätze

| | Ansatz | Vorteil | Nachteil |
|---|---|---|---|
| **A (gewählt)** | Eigene Rolle `server`, in `site.yml` nur für `mac_type == 'desktop'` | eine Stelle für alles Server-Typische, später Hermes/`bws` dazu; passt zum Gesamt-Design („ein Meilenstein = eine Rolle“) | Energie-Einstellungen teils in system, teils in server |
| B | Alles als Variablen der Rolle system, Werte in `group_vars/desktop` | keine neue Rolle | system wächst um Dienste (SSH, Bildschirmfreigabe), die nicht „Systemeinstellung“ sind; Hermes passt später nicht hinein |
| C | Von Hand lassen, nur im Wiki dokumentiert | kein Aufwand | ein neu aufgesetzter mini ist nicht erreichbar, bis jemand daran denkt |

Florian hat A bestätigt (2026-12-21).

## Entwurf der Rolle

Task-Dateien je Bereich, je zuerst lesen, dann nur bei Abweichung ändern (`changed_when: true` nur auf dem Ändern-Task):

| Datei | Variable (Standard) | Umsetzung (Vorschlag) |
|---|---|---|
| `energy.yml` | `server_sleep_never: true` | `pmset -c sleep 0` (nur Netzbetrieb), Lesen über `pmset -g custom` wie in system |
| | `server_wake_on_lan: true` | `pmset -a womp 1` |
| | `server_restart_after_power_loss: true` | `pmset -a autorestart 1` |
| `remote.yml` | `server_ssh: true` | Entfernte Anmeldung an; Lesen über `launchctl print system/com.openssh.sshd` bzw. `systemsetup -getremotelogin` |
| | `server_screen_sharing: true` | Bildschirmfreigabe an (`com.apple.screensharing`) |
| `login.yml` | `server_auto_login_user: "{{ ansible_user_id }}"` | **nur prüfen:** `defaults read /Library/Preferences/com.apple.loginwindow autoLoginUser`; weicht es ab, Warnung mit Weg von Hand (Systemeinstellungen → Benutzer:innen & Gruppen → „Automatisch anmelden als“). Setzen braucht das Anmeldepasswort, das nie in Ansible landen soll |
| `apps.yml` | `server_login_apps: [Claude]` | je App ein LaunchAgent `~/Library/LaunchAgents/de.florianpick.open.<app>.plist` mit `RunAtLoad`, der `/usr/bin/open -a <App>` einmal ausführt (Muster: Colima-LaunchAgent der Rolle packages). Kein Neustart der App bei jedem Lauf; nur geladen, wenn die Datei neu ist oder sich ändert. Grund für LaunchAgent statt Anmeldeobjekt der Systemeinstellungen: Anmeldeobjekte lassen sich nur über AppleScript mit eigener Freigabe für „System Events“ setzen (Claudes Entscheidung, korrigierbar) |
| `updates.yml` | `server_updates_check: true`, `server_updates_download: true`, `server_updates_install_macos: false` | Schlüssel in `/Library/Preferences/com.apple.SoftwareUpdate` (`AutomaticCheckEnabled`, `AutomaticDownload`, `AutomaticallyInstallMacOSUpdates`) |

**Bedeutung der Schalter (Claudes Entscheidung, korrigierbar):** `true` = sicherstellen, `false` oder `null` = nicht
anfassen. Die Rolle schaltet nie etwas ab, damit sich ein Lauf über SSH nicht selbst den Zugang nimmt (Anti-Ziel).

**Weitere Entscheidungen von Claude nach der Prüfung durch den Builder (korrigierbar):**
- **SSH-Zugang vom Air:** Bisher ist der öffentliche Schlüssel `SSH server macbook_air` von Hand in
  `~/.ssh/authorized_keys` des mini eingetragen (Teil 3). Die Rolle trägt künftig die `ssh_server_public_key` aller
  anderen Macs aus dem Inventar dort ein (nur hinzufügen, nichts entfernen; `ansible.posix.authorized_key` oder
  `lineinfile`), Variable `server_ssh_authorized_keys` (Standard: aus dem Inventar). Keine Härtung von `sshd`
  (Passwort-Anmeldung bleibt, wie sie ist); das wäre ein eigenes Thema.
- **Sicherheits-Updates:** `CriticalUpdateInstall` und `ConfigDataInstall` (Sicherheitsdaten, XProtect) hält die
  Rolle auf an; macOS-Updates installiert sie nicht (`AutomaticallyInstallMacOSUpdates` 0). App-Store-Updates fasst sie
  nicht an. Statt der Warnung der Rolle system („automatische Updates aus“, auf dem mini abgeschaltet) meldet die Rolle
  server bei jedem Lauf, ob macOS-Updates geladen bereitliegen (`softwareupdate --list`, nur Hinweis).
- **Bildschirmfreigabe:** nur die Bildschirmfreigabe, nicht „Entfernte Verwaltung“ (ARD). Zugriffsrechte
  (wer sich anmelden darf) für SSH und Bildschirmfreigabe bleiben beim macOS-Standard; die Rolle fasst sie nicht an.

**Bitte beim Bau prüfen, nicht raten** (macOS 27.3):
- ob `systemsetup -setremotelogin` ohne Festplattenvollzugriff für das Terminal geht; sonst `launchctl enable` +
  `bootstrap` des sshd-Dienstes oder Warnung mit Weg von Hand.
- ob sich die Bildschirmfreigabe per Befehl einschalten lässt; sonst Warnung (Systemeinstellungen → Allgemein → Teilen).
- dass `pmset -c sleep 0` bei laufender Claude-App nicht als Abweichung erkannt wird (`pmset -g custom` statt `-g`).

## Einbindung in mac_setup

- `site.yml`: Rolle `florianpick0.ansible_mac.server` als letzte, `when: mac_type == 'desktop'`, Tag `server`.
- `inventory/group_vars/desktop/system.yml`: `system_security_check_auto_updates: false` (Nicht-Installieren ist
  gewollt) und `system_security_check_filevault: false` (FileVault ausgeschlossen); sonst warnen beide bei jedem Lauf.
- README von mac_setup, „Manuelle Nacharbeiten“: automatische Anmeldung auf dem mini von Hand einschalten.
- `requirements.yml` auf das neue Tag.

## Abnahme

- Lauf auf dem mini in Ghostty mit `-K`, zweiter Lauf `changed=0`, `--check` ohne Fehler; Air: Rolle übersprungen.
- Danach auf dem mini: `pmset -g custom` (sleep 0, womp 1, autorestart 1), SSH vom Air, Bildschirmfreigabe vom Air,
  `defaults read /Library/Preferences/com.apple.SoftwareUpdate`.
- Neustart-Test nach Stromausfall nur, wenn Florian ihn will (Stecker ziehen): danach ist `fp` angemeldet, die Claude-App
  läuft und Remote Control erreicht den mini.
- Ohne Stecker ziehen: abmelden und wieder anmelden; danach läuft die Claude-App
  (`ps -axo comm | grep -x /Applications/Claude.app/Contents/MacOS/Claude`; `pgrep -x Claude` fand sie am 2026-12-21 nicht).

## Release

ansible_mac **0.8.0** (neue Funktion, nach der Regel für Versionsnummern), CHANGELOG, README der Collection; danach
mac_setup auf `v0.8.0`. Wiki: neue Rohquellen einlesen, Meilenstein 7 in den Meilensteinen.

## Dem Builder überlassen

Namen der Tasks, genaue Befehle zum Lesen und Setzen (nach Prüfung auf macOS 27.3), Wortlaut der Warnungen, Aufbau
des README.
