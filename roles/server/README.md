# Rolle `server`

Hält einen Mac als Server erreichbar: nie schlafen, Wake-on-LAN, Neustart nach Stromausfall, SSH und
Bildschirmfreigabe an, Updates prüfen und laden (macOS nicht selbst installieren), Apps beim Anmelden starten und die
automatische Anmeldung prüfen. Gedacht für den Mac mini (Gerätetyp `desktop` in mac_setup).

Schalter: `true` = sicherstellen, `false` oder `null` = nicht anfassen. Die Rolle schaltet nie etwas ab, damit ein Lauf
über SSH sich nicht selbst den Zugang nimmt und kein Schutz still verschwindet. **Ausnahme:**
`server_updates_install_macos`: `false` stellt sicher, dass macOS nicht selbst installiert, `null` = nicht anfassen. Was macOS per Befehl nicht zulässt, meldet sie als Warnung mit dem Weg von Hand.

## Variablen

| Variable | Standard | Zweck |
|---|---|---|
| `server_sleep_never` | `true` | nie schlafen im Netzbetrieb (`pmset -c sleep 0`) |
| `server_wake_on_lan` | `true` | Wake-on-LAN (`pmset -a womp 1`) |
| `server_restart_after_power_loss` | `true` | Neustart nach Stromausfall (`pmset -a autorestart 1`) |
| `server_ssh` | `true` | Entfernte Anmeldung (SSH) an |
| `server_screen_sharing` | `true` | Bildschirmfreigabe an (ohne Entfernte Verwaltung) |
| `server_ssh_authorized_keys` | `[]` | öffentliche Schlüssel für `authorized_keys` (nur hinzufügen) |
| `server_ssh_authorized_keys_file` | `~/.ssh/authorized_keys` | Datei dafür |
| `server_auto_login_user` | `$USER` | automatische Anmeldung dieses Benutzers prüfen (nur Warnung) |
| `server_login_apps` | `[Claude]` | Apps, die beim Anmelden starten (LaunchAgent mit `open -a`) |
| `server_launch_agents_dir` | `~/Library/LaunchAgents` | Ordner der LaunchAgents |
| `server_updates_check` | `true` | automatisch nach Updates suchen |
| `server_updates_download` | `true` | Updates automatisch laden |
| `server_updates_install_macos` | `false` | macOS-Updates automatisch installieren |
| `server_updates_security` | `true` | Sicherheitsdaten und XProtect automatisch installieren |
| `server_updates_report` | `true` | Hinweis, wenn Updates bereitliegen |

## Von Hand

- **Automatische Anmeldung:** Systemeinstellungen → Benutzer:innen & Gruppen → „Automatisch anmelden als“. Braucht das
  Anmeldepasswort, deshalb nicht in der Rolle; sie warnt nur. Geht nicht zusammen mit FileVault.

## Läufe

Die Energie-, SSH-, Bildschirmfreigabe- und Update-Tasks brauchen sudo (Tag `server_privileged`). Der Mac mini hat keinen
Fingerabdrucksensor: Läufe in einem echten Terminal (Ghostty) mit `-K`, nicht aus der Shell der Claude-App.

## Tags

`server_energy`, `server_remote`, `server_login`, `server_apps`, `server_updates`, `server_privileged`.

## Beispiel

```yaml
- role: florianpick0.ansible_mac.server
  when: mac_type == 'desktop'
```
