# Meilenstein 2: Rolle system – Umsetzungsplan

> **For agentic workers:** REQUIRED SUB-SKILL: superpowers:executing-plans. Schritte mit `- [ ]`.

**Goal:** Rolle `florianpick0.ansible_mac.system` setzt Finder, Dock, Tastatur, Trackpad, Sicherheit und Energie wie im Design.
**Architecture:** Je Bereich eine Task-Datei mit `community.general.osx_defaults`; jede Einstellung eine Variable `system_*` mit Design-Wert als Vorgabe. Befehle mit `sudo` (Firewall, pmset) tragen den Tag `system_privileged`, lesen den Ist-Stand vorher und ändern nur bei Abweichung. Handler starten Finder und Dock neu.
**Tech Stack:** ansible-core 2.21, community.general ≥ 13, macOS 27.
**Spec:** `docs/superpowers/specs/2026-12-19-meilenstein-2-system-design.md`

## Global Constraints
- Variablen mit Präfix `system_`, interne mit `__system_`; `meta/argument_specs.yml` für alle Variablen.
- ansible-lint Profil `production` ohne Befund; yamllint wie Meilenstein 1.
- Tests ändern keine echten Einstellungen: sie laufen mit `--check` (Makefile: Dateiname enthält `checkmode`) und mit `--skip-tags system_privileged`.
- Keine Geheimnisse; kein Passwort in Dateien oder Variablen.

## Review Focus
1. Zweiter Lauf meldet `changed=0` (auch pmset und Firewall).
2. Lauf ohne sudo-Passwort im Test: privilegierte Tasks nicht erreicht.
3. Bluetooth-Trackpad am Mac mini bekommt dieselben Werte.
4. `.DS_Store`-Aufräumen läuft nur mit Schalter und nur im Benutzerordner.
5. Handler starten Finder/Dock nur bei Änderung.

---

### Task 1: Gerüst und Finder
Files: `roles/system/{defaults,meta,tasks,handlers}/main.yml`, `meta/argument_specs.yml`, `tasks/finder.yml`, `README.md`, `tests/system/inventory.yml` (Kopie aus packages), `tests/system/verify_checkmode_role.yml`, `tests/system/verify_argspec.yml`. Makefile `test` über `tests/*/verify_*.yml`, Skip-Tag für `tests/system/*`.
- [ ] Tests schreiben (Rolle im Check-Modus ohne Fehler; argspec lehnt `system_finder_view_style: Riesig` ab), rot sehen.
- [ ] Finder-Schlüssel (Design „Finder“), `system_finder_reset_folder_views: false` (löscht `.DS_Store` unter `~` ohne `~/Library`), Handler `Restart Finder`.
- [ ] grün, lint, commit „Rolle system: Gerüst und Finder“.

### Task 2: Dock
- [ ] `tasks/dock.yml`: persistent-apps/-others leer, show-recents aus, autohide an, autohide-delay 900.0, minimize-to-application an; Handler `Restart Dock`. Test: Check-Lauf grün. Commit.

### Task 3: Tastatur und Trackpad
- [ ] `tasks/keyboard.yml` (KeyRepeat, InitialKeyRepeat, Autokorrektur/Großschreibung/Punkt/Anführungszeichen/Striche aus, AppleKeyboardUIMode 2), `tasks/trackpad.yml` (Clicking und TrackpadThreeFingerDrag in beiden Trackpad-Domänen, tapBehavior 1 global und currentHost, Drei-Finger-Wischgesten 0 / Vier-Finger 2, scaling). Commit.

### Task 4: Sicherheit und Energie (privilegiert)
- [ ] `tasks/security.yml`: Firewall/Tarnmodus nach `system_firewall_enabled` (Standard false) per socketfilterfw mit Ist-Abfrage; Prüfungen FileVault, Gatekeeper, Auto-Updates, Bildschirmsperre → Warnung per debug. `tasks/energy.yml`: pmset `-b`/`-c` displaysleep und sleep, powernap, nur bei Abweichung. Test: Fakten zur Abweichungs-Ermittlung im Check-Modus. Commit.

### Task 5: mac_setup einbinden
- [ ] `site.yml`: Rolle system vor packages (Tag system); `host_vars/macbook_air.yml`: `system_firewall_enabled: true`; Paketliste: Cask `alfred`. `make check lint test` grün. Commit.

### Task 6: Abnahme (Florian startet, sudo)
- [ ] `--check --diff`, dann echter Lauf mit `-e system_finder_reset_folder_views=true`, zweiter Lauf `changed=0`. Merge, Tag v0.2.0, requirements auf v0.2.0.
