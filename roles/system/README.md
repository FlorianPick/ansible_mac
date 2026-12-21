# Rolle `system`

Setzt macOS-Systemeinstellungen: Finder, Dock, Tastatur, Trackpad, Sicherheit und Energie. Jede Einstellung ist eine
Variable mit Präfix `system_` (alle Variablen und Vorgaben: `defaults/main.yml`, geprüft über
`meta/argument_specs.yml`). Je Mac überstimmbar in `host_vars`.

## Beispiel

```yaml
- hosts: macbook_air
  roles:
    - role: florianpick0.ansible_mac.system
      vars:
        system_firewall_enabled: true
```

## Verhalten

- **Idempotent:** Jede Einstellung wird nur geschrieben, wenn sie abweicht. Finder und Dock starten nur nach einer
  Änderung neu.
- **sudo** brauchen nur Firewall, Energie (`pmset`) und das Ablegen des Hintergrundbilds; diese Tasks tragen den Tag `system_privileged`. Ohne
  sudo: `--skip-tags system_privileged`.
- **Nur geprüft, nie geschaltet:** FileVault, Gatekeeper, automatische macOS-Updates und „Passwort sofort“ nach dem
  Ruhezustand. Ist etwas davon aus, erscheint eine Warnung mit der Abhilfe. Die Bildschirmsperre lässt sich nur mit
  dem Anmeldepasswort setzen (`sysadminctl -screenLock immediate -password -`), das nicht in Ansible landen soll.
- **Gemerkte Ordneransichten** (`.DS_Store`) überstimmen die Finder-Vorgabe. Einmalig zurücksetzen:
  `-e system_finder_reset_folder_views=true` (löscht sie im Benutzerordner, `~/Library` bleibt).
- **Firewall:** `system_firewall_enabled` ist standardmäßig `null` (nicht anfassen); `true`/`false` schaltet.
- **Trackpad und Tastatur** wirken in manchen Apps erst nach dem Ab- und Anmelden.

## Erscheinungsbild

- `system_appearance_dark: true`: immer dunkel, automatischer Wechsel aus.
- `system_accent_color`: Akzentfarbe (z. B. `purple`), leer = nicht anfassen.
- `system_wallpaper_url`: Hintergrundbild (https:// oder file://). Wird einmal nach `/Library/Desktop Pictures`
  geladen (mit sudo, Name über `system_wallpaper_name`).
- `system_wallpaper_set` (Standard `true`): das Bild für alle Spaces und Bildschirme setzen. AppleScript und
  desktoppr erreichen nur den aktiven Space; deshalb schreibt `files/wallpaper_store.py` die Einstellung, die macOS
  selbst nutzt (`~/Library/Application Support/com.apple.wallpaper/Store/Index.plist`, Abschnitt
  `AllSpacesAndDisplays`, wie „Auf allen Spaces anzeigen“), und startet den `WallpaperAgent` neu. Nur wenn ein
  anderes Bild drinsteht. Das Format ist nicht dokumentiert: Kennt das Skript es nicht (neues macOS), warnt die Rolle
  und das Bild ist von Hand zu setzen. `system_wallpaper_store` setzt nur ein Test eine eigene Datei.

Dunkelmodus und Akzentfarbe greifen in manchen Apps erst nach Ab- und Anmelden.

## sudo mit Touch ID

`system_sudo_touch_id: true` schreibt `/etc/pam.d/sudo_local` mit `pam_tid.so`. Damit Ansible statt nach dem
Passwort nach dem Finger fragt, im Playbook-Repo `ansible.cfg`:

```ini
[privilege_escalation]
become_ask_pass = False
become_flags = -H -S
```

Ohne `-n` darf sudo nachfragen (Touch ID). Der erste Lauf auf einem frischen Mac braucht noch `-K`.

## Tags

`system`, `system_sudo`, `system_appearance_all` (darin `system_appearance`, `system_wallpaper_download`, `system_wallpaper_set`), `system_finder`, `system_dock`, `system_keyboard`, `system_trackpad`, `system_security`,
`system_energy`, `system_privileged`.

## Nicht automatisierbar

- Seitenleisten-Favoriten im Finder (Auswahl und Reihenfolge): macOS speichert sie nicht als einfache Einstellung.
- Übrige Seitenleisten-Schalter (Zuletzt benutzt, Geteilt, Orte …) aus demselben Grund.
- „Dateinamen vorschlagen“: kein bekannter `defaults`-Schlüssel.
- Schreibtisch und Dokumente in iCloud: hängt an der Apple-ID-Anmeldung.

## Lizenz

MIT
