# Meilenstein 0 + 1: Gerüst und Rolle `packages` – Umsetzungsplan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Ein frischer oder bestehender Mac bekommt mit `bootstrap.sh` alle Apps aus der gemeinsamen Liste, idempotent.

**Architecture:** Die Collection `florianpick0.ansible_mac` (Repo `~/projekte/ansible_mac`) liefert die Rolle `packages`.
Das Playbook-Repo `~/projekte/mac_setup` enthält Inventar, Variablen, `site.yml` und `bootstrap.sh` und bindet die Collection
ein (Entwicklung über den Link `~/projekte/collections/ansible_collections/florianpick0/ansible_mac`).

**Tech Stack:** ansible-core ≥ 2.19 (installiert 2.21.4, Homebrew), community.general ≥ 13.0.0 (Module `homebrew_tap`,
`homebrew`, `homebrew_cask`, `mas`), ansible-lint (Profil `production`), yamllint, shellcheck, bash.

**Spec:** `docs/superpowers/specs/2026-12-19-mac-setup-design.md`

## Global Constraints

- FQCN für jedes Modul; `true`/`false`; Task-Namen im Imperativ; Zeilen ≤ 120 Zeichen.
- Rollenvariablen mit Präfix `packages_`, interne mit `__packages_`; Tags mit Präfix `packages_`.
- Jede Rollenvariable steht in `defaults/main.yml` und in `meta/argument_specs.yml`.
- Paketzustand `present`, nie `latest` im normalen Lauf; Upgrades nur mit `packages_upgrade: true`.
- Leere Listen = No-op; die Rolle läuft ohne Host-Variablen fehlerfrei durch.
- Keine Geheimnisse in den Repos. Lizenz MIT.
- Commits signiert (passiert automatisch über `~/.gitconfig`); Commit-Nachrichten auf Deutsch.
- Zweiter Lauf auf demselben Mac: `changed=0`.

## Review Focus

1. **Telegram liegt schon aus dem App Store in `/Applications`:** Der Cask `telegram` darf nicht mit „already an App“ scheitern → App-Store-Entfernen läuft vor den Casks (Task 3, Test `verify_order`).
2. **Niemand im App Store angemeldet:** Rolle warnt und läuft weiter, Casks/Formulae sind trotzdem installiert (Task 3, Test `verify_mas_rescue`).
3. **`bootstrap.sh` läuft ein zweites Mal:** `.zprofile` bekommt keine doppelte `brew shellenv`-Zeile, `git pull` statt erneutem Klonen (Task 5, Test `test_zprofile_idempotent`).
4. **Unbekannter Rechnername (z. B. Mac mini):** Skript fragt nach dem Inventarnamen statt abzubrechen; ungültige Eingabe wird abgelehnt (Task 5, Test `test_host_mapping`).
5. **App liegt schon manuell installiert in `/Applications`:** Cask wird per `--adopt` übernommen statt zu scheitern (Task 2, Test `verify_adopt_option`).

---

## Dateien

```
ansible_mac/
├── .ansible-lint  .yamllint  .pre-commit-config.yaml  Makefile          # Task 1
├── roles/packages/
│   ├── defaults/main.yml  meta/main.yml  meta/argument_specs.yml       # Task 2
│   ├── tasks/main.yml  tasks/homebrew.yml  tasks/mas.yml  README.md     # Task 2, 3
└── tests/packages/
    ├── inventory.yml                                                    # Task 2
    ├── verify_noop.yml  verify_argspec.yml  verify_adopt_option.yml     # Task 2
    └── verify_order.yml  verify_mas_rescue.yml                          # Task 3
mac_setup/
├── .ansible-lint  .yamllint  Makefile                                   # Task 4
├── site.yml  inventory/hosts.yml  inventory/group_vars/macs/packages.yml
├── inventory/host_vars/macbook_air.yml  inventory/host_vars/mac_mini.yml # Task 4
├── bootstrap.sh  tests/bootstrap_test.sh                                # Task 5
```

Tests der Rolle sind kleine Playbooks gegen `localhost`, die die Rolle mit Testvariablen ausführen und mit
`ansible.builtin.assert` prüfen. Gegen echte Pakete testet erst die Abnahme (Task 6); Molecule mit Tart folgt in Meilenstein 8.

---

### Task 1: Lint-Gerüst der Collection

**Files:**
- Create: `ansible_mac/.ansible-lint`, `ansible_mac/.yamllint`, `ansible_mac/.pre-commit-config.yaml`, `ansible_mac/Makefile`
- Modify: `ansible_mac/galaxy.yml` (nur falls Lint etwas bemängelt)

**Interfaces:**
- Produces: `make lint` (yamllint + ansible-lint), `make test` (führt alle `tests/packages/verify_*.yml` aus). Spätere Tasks hängen nur Dateien an, keine neuen Targets.

- [ ] **Step 1:** Werkzeuge installieren: `brew install yamllint shellcheck pre-commit` (ansible-lint ist vorhanden).
- [ ] **Step 2:** `.ansible-lint` mit `profile: production`, `exclude_paths: [docs/, .git/]`; `.yamllint` auf Basis `extends: default` mit `line-length: {max: 120}`, `truthy: {allowed-values: ["true", "false"]}`, `comments: {min-spaces-from-content: 1}`, `octal-values: {forbid-implicit-octal: true, forbid-explicit-octal: true}` (die letzten drei verlangt ansible-lint).
- [ ] **Step 3:** `.pre-commit-config.yaml` mit Hooks yamllint, ansible-lint, shellcheck (lokale Hooks mit `language: system`, damit die Homebrew-Versionen laufen).
- [ ] **Step 4:** `Makefile` mit `lint:` → `yamllint . && ansible-lint` und `test:` → Schleife über `tests/packages/verify_*.yml` mit `ansible-playbook -i tests/packages/inventory.yml <datei>`.
- [ ] **Step 5:** `make lint` ausführen. Erwartet: beide ohne Befund (Exit 0). `pre-commit install` ausführen.
- [ ] **Step 6:** Commit „Lint-Gerüst: ansible-lint production, yamllint, pre-commit, Makefile“, push.

### Task 2: Rolle `packages` – Schnittstelle, Homebrew

**Files:**
- Create: `roles/packages/{defaults/main.yml,meta/main.yml,meta/argument_specs.yml,tasks/main.yml,tasks/homebrew.yml,README.md}`
- Test: `tests/packages/{inventory.yml,verify_noop.yml,verify_argspec.yml,verify_adopt_option.yml}`

**Interfaces:**
- Produces (Rollenvariablen, alle in `defaults/main.yml`):

| Variable | Typ | Standard |
|---|---|---|
| `packages_homebrew_taps`, `packages_homebrew_taps_host` | list[str] | `[]` |
| `packages_homebrew_formulae`, `packages_homebrew_formulae_host` | list[str] | `[]` |
| `packages_homebrew_casks`, `packages_homebrew_casks_host` | list[str] | `[]` |
| `packages_homebrew_formulae_absent`, `packages_homebrew_casks_absent` | list[str] | `[]` |
| `packages_mas_apps`, `packages_mas_apps_host` | list[dict{id:int, name:str}] | `[]` |
| `packages_mas_apps_absent` | list[dict{id:int, name:str}] | `[]` |
| `packages_homebrew_cask_adopt` | bool | `true` |
| `packages_upgrade` | bool | `false` |

- Produces (intern, in `tasks/main.yml` per `set_fact` gebildet): `__packages_taps`, `__packages_formulae`, `__packages_casks`, `__packages_mas_apps` = jeweils `<liste> + <liste>_host`, `unique`.
- Produces (Tags): `packages`, `packages_homebrew`, `packages_mas`, `packages_upgrade`.

- [ ] **Step 1: Tests schreiben.**
  - `inventory.yml`: `localhost` mit `ansible_connection: local`.
  - `verify_noop.yml`: führt `florianpick0.ansible_mac.packages` ohne Variablen aus (`register` über einen Folge-Task nicht möglich → stattdessen `ansible-playbook … | tee` und im Makefile mit `grep -q 'changed=0.*failed=0'` prüfen). Erwartet: `changed=0 failed=0`.
  - `verify_argspec.yml`: ruft die Rolle mit `packages_homebrew_casks: "ghostty"` (String statt Liste) in `block/rescue` auf; `rescue` setzt `__test_failed: true`; danach `assert: that: __test_failed | default(false)` mit `fail_msg: "argument_specs hat einen String statt einer Liste akzeptiert"`.
  - `verify_adopt_option.yml`: lädt nur `roles/packages/tasks/main.yml` mit `packages_homebrew_casks: [ghostty]` in `check_mode: true` und prüft per `assert`, dass der Cask-Task `install_options` = `['adopt']` setzt (über die registrierte Variable `__packages_cask_result.invocation.module_args.install_options`). Bei `packages_homebrew_cask_adopt: false` erwartet: `[]`.
- [ ] **Step 2:** `make test` ausführen. Erwartet: FAIL, Rolle `florianpick0.ansible_mac.packages` nicht gefunden.
- [ ] **Step 3:** `defaults/main.yml` und `meta/argument_specs.yml` (Typen wie Tabelle; `elements: str` bzw. `elements: dict` mit `options: {id: {type: int, required: true}, name: {type: str, required: true}}`), `meta/main.yml` (Plattform `MacOSX`, `min_ansible_version: "2.19"`, Lizenz MIT).
- [ ] **Step 4:** `tasks/main.yml`: Listen zusammenführen, dann `ansible.builtin.import_tasks: mas.yml` mit Tag `packages_mas` **vor** `homebrew.yml` mit Tag `packages_homebrew` (Reihenfolge siehe Task 3; in diesem Task ist `mas.yml` noch leer bis auf einen Kommentar).
- [ ] **Step 5:** `tasks/homebrew.yml` in dieser Reihenfolge: Taps (`community.general.homebrew_tap`, `state: present`), Casks entfernen (`homebrew_cask state: absent`), Formulae entfernen (`homebrew state: absent`), Formulae installieren (`homebrew`, `state: present`, eine Task mit `name: "{{ __packages_formulae }}"`), Casks installieren (`homebrew_cask`, `state: present`, `install_options: "{{ ['adopt'] if packages_homebrew_cask_adopt else [] }}"`, `register: __packages_cask_result`). Jede Task mit `when: <liste> | length > 0`. Upgrade-Block (`homebrew: update_homebrew: true, upgrade_all: true` und `homebrew_cask: upgrade_all: true`) nur `when: packages_upgrade`, Tag `packages_upgrade`.
- [ ] **Step 6:** `make test` und `make lint`. Erwartet: PASS bzw. ohne Befund.
- [ ] **Step 7:** `README.md` der Rolle: Zweck, Variablentabelle, Beispiel aus `group_vars`, Idempotenz („zweiter Lauf changed=0“), Upgrade per `-e packages_upgrade=true --tags packages_upgrade`.
- [ ] **Step 8:** Commit „Rolle packages: Schnittstelle und Homebrew“, push.

### Task 3: Rolle `packages` – App Store

**Files:**
- Modify: `roles/packages/tasks/mas.yml`, `roles/packages/README.md`
- Test: `tests/packages/verify_order.yml`, `tests/packages/verify_mas_rescue.yml`

**Interfaces:**
- Consumes: `__packages_mas_apps`, `packages_mas_apps_absent` (Task 2).
- Produces: Fakt `__packages_mas_failed` (bool), damit `site.yml` am Ende eine Zusammenfassung ausgeben kann.

- [ ] **Step 1: Tests schreiben.**
  - `verify_order.yml`: liest `roles/packages/tasks/main.yml` per `ansible.builtin.slurp` und prüft per `assert`, dass `mas.yml` vor `homebrew.yml` importiert wird (`content | b64decode | regex_search('mas\\.yml[\\s\\S]*homebrew\\.yml')`), sowie in `mas.yml`, dass der Task mit `state: absent` vor dem mit `state: present` steht.
  - `verify_mas_rescue.yml`: Rolle mit `packages_mas_apps: [{id: 1, name: Gibtsnicht}]` und ohne Homebrew-Listen ausführen. Erwartet: Play ohne `failed`, danach `assert: that: __packages_mas_failed`.
- [ ] **Step 2:** `make test`. Erwartet: FAIL (`__packages_mas_failed` undefiniert bzw. Reihenfolge-Assert für `mas.yml` scheitert, weil leer).
- [ ] **Step 3:** `tasks/mas.yml`: `block:` mit (a) `community.general.mas` `id: "{{ packages_mas_apps_absent | map(attribute='id') }}"`, `state: absent`, `become: true`; (b) dasselbe mit `__packages_mas_apps`, `state: present`; beide `when: … | length > 0`. `rescue:` setzt `__packages_mas_failed: true` und gibt per `ansible.builtin.debug` (ohne `verbosity`, es ist eine echte Warnung) aus: „App-Store-Installation fehlgeschlagen. Apple-ID im App Store anmelden, dann: ansible-playbook site.yml --tags packages_mas“. Vor dem Block `__packages_mas_failed: false`.
- [ ] **Step 4:** `make test` und `make lint`. Erwartet: PASS bzw. ohne Befund.
- [ ] **Step 5:** README-Abschnitt „App Store“ (Anmeldung nötig, Verhalten ohne Anmeldung). Commit „Rolle packages: App Store mit Warnung statt Abbruch“, push.

### Task 4: Playbook-Repo `mac_setup`

**Files:**
- Create: `mac_setup/site.yml`, `mac_setup/inventory/hosts.yml`, `mac_setup/inventory/group_vars/macs/packages.yml`, `mac_setup/inventory/host_vars/macbook_air.yml`, `mac_setup/inventory/host_vars/mac_mini.yml`, `mac_setup/.ansible-lint`, `mac_setup/.yamllint`, `mac_setup/Makefile`

**Interfaces:**
- Consumes: Rolle `florianpick0.ansible_mac.packages` und ihre Variablen (Task 2/3).
- Produces: Inventarnamen `macbook_air`, `mac_mini` (Task 5 nutzt sie), Gruppe `macs`; `make check` (= `ansible-playbook site.yml --syntax-check` + `ansible-inventory --graph`), `make lint`.

- [ ] **Step 1:** `.ansible-lint`/`.yamllint` wie in Task 1 kopieren; `Makefile` mit `lint`, `check`.
- [ ] **Step 2:** `make check` ausführen. Erwartet: FAIL (keine `site.yml`, kein Inventar).
- [ ] **Step 3:** `inventory/hosts.yml`: Gruppe `macs` mit `macbook_air` und `mac_mini`, Gruppenvariable `ansible_connection: local` in `group_vars/macs/` (eigene Datei `connection.yml`, keine Variablen in `hosts.yml`). `host_vars/*.yml` zunächst mit `packages_*_host: []` und einem Kommentar, was dort hingehört.
- [ ] **Step 4:** `group_vars/macs/packages.yml` mit genau diesen Werten aus der Spec:
  - Taps: `hashicorp/tap`
  - Formulae: `ansible`, `ansible-lint`, `colima`, `docker`, `docker-compose`, `gh`, `mas`, `node`, `wakeonlan`, `chezmoi`, `hashicorp/tap/terraform`, dazu `yamllint`, `shellcheck`, `pre-commit` (Werkzeuge aus Task 1, sonst fehlen sie auf dem mini)
  - Casks: `brave-browser`, `claude-code`, `obsidian`, `visual-studio-code`, `ghostty`, `telegram`, `font-jetbrains-mono-nerd-font`
  - App Store: `{id: 1352778147, name: Bitwarden}`
  - Entfernen: Formula `dnsmasq`; App Store `{id: 747648890, name: Telegram}`, `{id: 1018301773, name: AdBlock Pro}`
- [ ] **Step 5:** `site.yml`: ein Play `hosts: macs`, `gather_facts: true`, nur `roles:` (kein `tasks:`-Abschnitt) mit `florianpick0.ansible_mac.packages`, `tags: [packages]`. Kommentar mit der Zielreihenfolge der späteren Rollen (system → packages → secrets → theme → desktop → server).
- [ ] **Step 6:** `make check` und `make lint`. Erwartet: Syntax ok, Graph zeigt `@macs` mit beiden Hosts, Lint ohne Befund.
- [ ] **Step 7:** Commit „Inventar, Paketliste und site.yml“, push.

### Task 5: `bootstrap.sh`

**Files:**
- Create: `mac_setup/bootstrap.sh`, `mac_setup/tests/bootstrap_test.sh`
- Modify: `mac_setup/Makefile` (Target `test` → `bash tests/bootstrap_test.sh`; `lint` ergänzt um `shellcheck bootstrap.sh tests/bootstrap_test.sh`)

**Interfaces:**
- Consumes: Inventarnamen aus Task 4.
- Produces: Funktionen, die der Test per `BOOTSTRAP_SOURCE_ONLY=1 source bootstrap.sh` lädt:
  - `map_host <LocalHostName>` → gibt Inventarnamen aus oder Exit 1. Tabelle: `MacBook-Air-von-Florian` → `macbook_air`. (Mac mini wird ergänzt, sobald sein Name bekannt ist.)
  - `ask_host` → liest von `/dev/tty` (bzw. `$BOOTSTRAP_TTY` im Test), akzeptiert nur `macbook_air` oder `mac_mini`, fragt sonst erneut (höchstens 3-mal, dann Exit 1).
  - `ensure_zprofile_line <datei>` → hängt `eval "$(/opt/homebrew/bin/brew shellenv)"` an, nur wenn die Zeile fehlt.
  - `main` → Ablauf laut Spec, Schritte 1–8.

- [ ] **Step 1: Tests schreiben** (`tests/bootstrap_test.sh`, reines bash mit `assert_eq`-Hilfsfunktion):
  - `test_host_mapping`: `map_host MacBook-Air-von-Florian` = `macbook_air`; `map_host Unbekannt` → Exit 1; `ask_host` mit Eingaben `falsch\nmac_mini\n` über `BOOTSTRAP_TTY` = `mac_mini`; mit dreimal falscher Eingabe → Exit 1.
  - `test_zprofile_idempotent`: temporäre Datei, `ensure_zprofile_line` zweimal → genau eine Zeile `grep -c 'brew shellenv'` = `1`.
- [ ] **Step 2:** `make test`. Erwartet: FAIL, `bootstrap.sh` fehlt.
- [ ] **Step 3:** `bootstrap.sh` schreiben: `#!/usr/bin/env bash`, `set -euo pipefail`, Funktionen wie oben, am Ende `[[ "${BOOTSTRAP_SOURCE_ONLY:-0}" == 1 ]] || main "$@"`. In `main`, in dieser Reihenfolge:
  1. `uname -m` = `arm64` und Mitglied der Gruppe `admin` (`id -Gn`), sonst Meldung + Exit 1.
  2. Homebrew nur installieren, wenn `/opt/homebrew/bin/brew` fehlt (offizieller Installer, `NONINTERACTIVE` **nicht** setzen, damit sudo fragen kann; stdin von `/dev/tty`), dann `ensure_zprofile_line ~/.zprofile` und `eval "$(/opt/homebrew/bin/brew shellenv)"`.
  3. `brew list ansible >/dev/null 2>&1 || brew install ansible`.
  4. `~/projekte/mac_setup` klonen (`https://github.com/FlorianPick/mac_setup.git`) oder, wenn vorhanden, `git -C … pull --ff-only`.
  5. Wenn `~/projekte/collections/ansible_collections/florianpick0/ansible_mac` **nicht** existiert: `ansible-galaxy collection install -r requirements.yml -p ./collections --force`.
  6. Frage „Im App Store angemeldet? [j/n]“ von `/dev/tty`; bei `n`: `open -a "App Store"`, dann „Enter drücken, sobald angemeldet“.
  7. Host: `map_host "$(scutil --get LocalHostName)" || ask_host`; dann `ansible-playbook site.yml --limit "$host" -K` (stdin von `/dev/tty`).
  8. `chezmoi init --apply FlorianPick/my_dotfiles`; danach Meldung „Fertig“ und Hinweis auf manuelle Nacharbeiten (README).
- [ ] **Step 4:** `make test` und `make lint`. Erwartet: alle Tests PASS, shellcheck ohne Befund.
- [ ] **Step 5:** `mac_setup/README.md` um „Frischen Mac einrichten“ (curl-Befehl) und „Manuelle Nacharbeiten“ ergänzen. Commit „bootstrap.sh mit Tests“, push.

### Task 6: Abnahme auf dem MacBook Air

**Files:**
- Modify: `ansible_mac/galaxy.yml` (bleibt 0.1.0), Git-Tag `v0.1.0` in `ansible_mac`

**Interfaces:**
- Consumes: alles aus Task 1–5.

- [ ] **Step 1:** In `mac_setup`: `ansible-playbook site.yml --limit macbook_air --check --diff -K`. Erwartet: kein `failed`; geplante Änderungen = neue Pakete (ghostty, telegram-Cask, terraform, chezmoi falls fehlt, Font, yamllint/shellcheck/pre-commit) und Entfernen der App-Store-Telegram-App.
- [ ] **Step 2:** **Florian bestätigen lassen**, dass die App-Store-Version von Telegram entfernt werden darf (Chats liegen in der Cloud, aber die App wird deinstalliert). Erst dann echter Lauf: `ansible-playbook site.yml --limit macbook_air -K`. Erwartet: `failed=0`.
- [ ] **Step 3:** Zweiter Lauf, gleicher Befehl. Erwartet: `changed=0 failed=0`.
- [ ] **Step 4:** `bootstrap.sh` einmal auf dem Air laufen lassen (`bash ~/projekte/mac_setup/bootstrap.sh`, Schritt 8 chezmoi erst nach Florians OK, weil es die heutigen Symlinks ins alte `dotfiles`-Repo durch Dateien ersetzt). Erwartet: kein Fehler, `.zprofile` unverändert.
- [ ] **Step 5:** In `ansible_mac`: `git tag -s v0.1.0 -m "Meilenstein 1: Rolle packages"`, `git push --tags`; in `mac_setup/requirements.yml` `version: v0.1.0`. Commit, push.

---

## Nicht in diesem Plan

Mac-mini-Rechnername in der Zuordnungstabelle (sobald bekannt), Archivieren von `macos`/`dotfiles` (Rückfrage),
GitHub-Signing-Key (wartet auf `gh auth refresh`), Meilensteine 2–8.
