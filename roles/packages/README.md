# Rolle `florianpick0.ansible_mac.packages`

Installiert Homebrew-Taps, -Formulae und -Casks sowie App-Store-Apps (`mas`) auf macOS.
Homebrew zuerst; den App Store nur für Apps ohne Cask.

## Variablen

Jede Liste gibt es zweimal: ohne Suffix für alle Hosts (`group_vars`) und mit `_host` für einen Host (`host_vars`).
Die Rolle vereinigt beide. Leere Listen bedeuten: nichts tun. Eine Liste darf auch nur als Schlüssel ohne Einträge
dastehen (`packages_homebrew_formulae_absent:`); das gilt als leere Liste.

| Variable | Typ | Standard | Zweck |
|---|---|---|---|
| `packages_homebrew_taps`, `…_host` | Liste | `[]` | Taps |
| `packages_homebrew_formulae`, `…_host` | Liste | `[]` | Formulae |
| `packages_homebrew_formulae_absent` | Liste | `[]` | Formulae entfernen |
| `packages_homebrew_casks`, `…_host` | Liste | `[]` | Casks |
| `packages_homebrew_casks_absent` | Liste | `[]` | Casks entfernen |
| `packages_homebrew_trust_taps` | bool | `true` | gelisteten Taps per `brew trust` vertrauen (ab Homebrew 7 nötig) |
| `packages_homebrew_cask_adopt` | bool | `true` | vorhandene Apps per `brew --adopt` übernehmen (siehe Verhalten) |
| `packages_mas_apps`, `…_host` | Liste `{id, name}` | `[]` | App-Store-Apps |
| `packages_mas_apps_absent` | Liste `{id, name}` | `[]` | App-Store-Apps entfernen |
| `packages_upgrade` | bool | `false` | alles aktualisieren |
| `packages_homebrew_prefix` | Text | `/opt/homebrew` | Homebrew-Verzeichnis |
| `packages_colima_autostart` | bool | `false` | Colima beim Anmelden starten (eigener LaunchAgent) |

## Beispiel

```yaml
# group_vars/macs/packages.yml
packages_homebrew_taps: [hashicorp/tap]
packages_homebrew_formulae: [gh, hashicorp/tap/terraform]
packages_homebrew_casks: [ghostty, visual-studio-code]
packages_mas_apps:
  - {id: 1352778147, name: Bitwarden}
```

```yaml
- hosts: macs
  roles:
    - florianpick0.ansible_mac.packages
```

## Verhalten

- **Idempotent:** Pakete werden mit `state: present` installiert, ein zweiter Lauf meldet `changed=0`.
- **Reihenfolge:** Taps und Formulae (darunter `mas`) → App Store → Casks. So ist `mas` vorhanden, und eine App,
  die vom App Store zu einem Cask umzieht, ist weg, bevor der Cask sie nach `/Applications` legt.
- **Entfernen aus dem App Store** bricht bei einem Fehler ab (kein Rescue). Sonst würde der Cask die App-Store-Kopie
  per `--adopt` übernehmen, und der nächste Lauf würde sie löschen.
- **`--adopt`** übernimmt Apps mit Selbstaktualisierung (die meisten) ohne Versionsvergleich. Bei Casks ohne
  Selbstaktualisierung (z. B. Schriften) muss die vorhandene Kopie genau der Cask-Version entsprechen, sonst bricht
  Homebrew ab („existing App is different“). Dann die App einmal von Hand löschen.
- **Upgrade** nur ausdrücklich: `ansible-playbook site.yml --limit <host> -K -e packages_upgrade=true --tags packages_upgrade`.
  Casks mit Selbstaktualisierung aktualisieren sich selbst und werden dabei übersprungen.
- **Colima-Autostart:** entfernt den Homebrew-Dienst (`brew services`) und legt
  `~/Library/LaunchAgents/de.florianpick.colima.plist` an. Grund: macOS startet den Homebrew-Dienst beim Anmelden
  ohne `$HOME`, Lima bricht dann ab (`panic: $HOME is not defined`); läuft Colima schon, startet launchd ihn alle
  10 Sekunden neu. Der LaunchAgent setzt `HOME` und `PATH`, führt `colima start` einmal aus und wiederholt nur nach
  einem Fehler (alle 30 s). `colima stop` von Hand bleibt gestoppt. Log: `~/Library/Logs/colima.log`.
- **Tags:** `packages`, `packages_homebrew`, `packages_mas`, `packages_colima`, `packages_upgrade`.

## App Store

`mas` braucht eine Apple-ID, die im App Store angemeldet ist; anmelden kann es sich nicht selbst.
Schlägt der App-Store-Schritt fehl (z. B. ohne Anmeldung), bricht die Rolle **nicht** ab: Sie setzt
`__packages_mas_failed: true`, gibt eine Warnung aus und installiert die Homebrew-Pakete trotzdem.
Danach anmelden und `ansible-playbook site.yml --limit <host> -K --tags packages_mas` ausführen.
