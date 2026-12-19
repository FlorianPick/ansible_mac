# Design: Macs per Ansible einrichten (Collection `florianpick0.ansible_mac` + Playbook-Repo `mac_setup`)

Stand: 2026-12-19 · Autor: Florian (mit Claude) · Status: freigegeben (Florian, 2026-12-19)

## Absicht

Florian will einen frischen oder neu aufgesetzten Apple-Silicon-Mac mit **einem Befehl** reproduzierbar in seinen
**Wunsch-Zustand** bringen, nicht in den heutigen Ist-Stand (der ist unvollständig: Apps fehlen, Finder und
Systemeinstellungen sind nicht wie gewünscht). Gleichzeitig will er Ansible dabei sauber lernen, nach offiziellen
Best Practices (Red Hat CoP, ansible-lint Profil `production`).

Ziel-Hosts:

| Host | Hardware | Nutzung |
|---|---|---|
| MacBook Air (`MacBook-Air-von-Florian`) | M1 | Hauptgerät (99 % der Arbeit) |
| Mac mini | M2 Pro, 3 Bildschirme | Künftig gelegentlich Desktop, meist **Server**: Hermes Agent / Agenten mit Online-LLMs |

## Ziele

1. Ein Befehl auf einem frischen Mac: `bootstrap.sh` → Werkzeuge → Repo klonen → Collection installieren → Playbook.
2. Gemeinsame Konfiguration für beide Macs, Unterschiede nur über `host_vars`.
3. Idempotent: zweiter Lauf `changed=0`; `--check --diff` funktioniert sinnvoll.
4. Durchgängiges Theme (Vauxhall-Palette, dunkel) über System und Apps.
5. Keine Geheimnisse in den öffentlichen Repos.

## Nicht-Ziele

- Der große Server für lokale LLMs und das Proxmox-Cluster (eigener Homelab-Teil, ggf. `florianpick0.homelab`, Terraform).
- Verwaltung des mini per SSH vom Air aus (später möglich, Inventar soll es nicht verbauen).
- MDM, Konfigurationsprofile, TCC-Freigaben (lassen sich ohne MDM nicht automatisieren → manuelle Nacharbeiten).
- Helles Erscheinungsbild (immer dunkel).

## Anti-Ziele (wäre ein Fehlschlag, auch wenn es „läuft“)

- Jeder Lauf meldet Änderungen oder aktualisiert ungefragt alle Pakete.
- Geheimnisse im Repo oder in Logs (`-v`).
- Abhängigkeit von geerlingguy-Collections/-Rollen (nur Referenz).
- 200 Mini-Rollen à la „eine Rolle pro Programm“: Rollen sind datengetrieben.

## Entscheidungen (von Florian getroffen)

| Thema | Entscheidung |
|---|---|
| Repos | `ansible_mac` = Collection (Repo-Root = Collection-Root, `galaxy.yml` oben). `mac_setup` = Playbook-/Inventar-Repo, löst das alte Repo `macos` ab. Beide öffentlich auf GitHub, MIT-Lizenz. |
| Collection-Name | `florianpick0.ansible_mac` (Galaxy-Namespace `florianpick0`). Version 0.x bis stabil. |
| Bauweise | Collection von Anfang an; grob **ein Meilenstein = eine Rolle**. |
| Ausführung | Jeder Mac richtet sich selbst ein (`ansible_connection: local`), gestartet über `bootstrap.sh`. |
| Paketquellen | Homebrew, wo immer möglich. App Store (`mas`) nur für Ausnahmen wie Bitwarden. |
| Secrets | Bitwarden Secrets Manager (`community.general.bitwarden_secrets_manager`, `bws`). |
| Agenten auf dem mini | Laufen unter Florians eigenem Konto. |
| Erscheinungsbild | Immer dunkel; Theme abgeleitet aus dem Obsidian-Theme Vauxhall (MIT). |
| Terminal / IDE / Browser | Ghostty / VS Code / Brave (Standardbrowser). |
| Dotfiles | chezmoi löst die Rolle `dotfiles` ab (entschieden 2026-12-19). |
| Lizenz | MIT, wann immer möglich. |

## Bereits erledigt (2026-12-19)

- `dotfiles/.gitconfig`: Grundeinstellungen + SSH-Signing (`~/.ssh/id_ed25519_signing`, `~/.config/git/allowed_signers`).
  Offen: Key bei GitHub als Signing-Key (wartet auf `gh auth refresh -s admin:ssh_signing_key`).
- `ansible.cfg` in beiden Repos; Entwicklungs-Link `~/projekte/collections/ansible_collections/florianpick0/ansible_mac → ~/projekte/ansible_mac`.
- `galaxy.yml`, `meta/runtime.yml` (`requires_ansible: ">=2.19.0"`), `mac_setup/requirements.yml` (Collection per git, Branch `main`).
- Werkzeugstand: macOS 27.2.1, ansible-core 2.21.4 und ansible-lint (Homebrew), community.general 13.4.0.

## Bauweisen (betrachtet)

1. **Collection von Anfang an** – gewählt. Mehr Gerüst am Start, kein Umbau später, lernt die richtige Struktur.
2. Erst Rollen im Playbook-Repo, später in die Collection ziehen – schneller erster Lauf, aber Umbau.
3. Brewfile + `brew bundle` – am einfachsten, aber schlecht für host-spezifische Unterschiede und `--check`, wenig Ansible.

## Meilensteine und Rollen

| # | Meilenstein | Rolle | Inhalt |
|---|---|---|---|
| 0 | Gerüst | – | Lint-Konfiguration (`.ansible-lint` Profil `production`, `.yamllint`, pre-commit), Inventar für beide Macs, `site.yml`, `bootstrap.sh` in `mac_setup` |
| 1 | Apps | `packages` | Homebrew-Taps, Formulae, Casks + `mas` |
| 2 | Systemeinstellungen | `system` | Finder, Dock-Verhalten, Tastatur, Trackpad, Sicherheit, Energie; je Bereich eine Task-Datei |
| 3 | Geheimnisse | `secrets` | `bws` aus GitHub-Releases (mit Prüfsumme), Token aus dem Schlüsselbund bereitstellen |
| 4 | Dotfiles | – (chezmoi) | keine Ansible-Rolle: chezmoi kommt über `packages`; `bootstrap.sh` ruft nach dem Playbook einmal `chezmoi init --apply FlorianPick/my_dotfiles` auf (neues Repo in chezmoi-Struktur, löst `dotfiles` ab) |
| 5 | Theme | `theme` | Palette + Schriften als Variablen; Systemfarben, Hintergrund, Vorlagen für Ghostty/VS Code |
| 6 | Arbeitsplatz | `desktop` | Brave als Standardbrowser, Dock-Inhalte, Anmeldeobjekte |
| 7 | Server | `server` | nur mini: Energie, SSH, Bildschirmfreigabe, Hermes Agent |
| 8 | Tests | – | Molecule gegen Tart-VM, CI |

`site.yml` ruft die Rollen in Florians Wunschreihenfolge auf: System → Apps → App-Konfiguration/Dotfiles/Theme.
Für den ersten Lauf zählt nur Meilenstein 0 + 1.

## Meilenstein 0 + 1 im Detail

### `mac_setup`-Struktur

```
mac_setup/
├── ansible.cfg              # vorhanden
├── requirements.yml         # vorhanden
├── bootstrap.sh
├── site.yml                 # - hosts: macs → roles: florianpick0.ansible_mac.packages
└── inventory/
    ├── hosts.yml            # Gruppe macs: macbook_air, mac_mini (ansible_connection: local)
    ├── group_vars/macs/packages.yml
    └── host_vars/{macbook_air,mac_mini}.yml
```

Host-Zuordnung: Jeder Mac läuft mit `--limit <inventarname>`. `bootstrap.sh` bildet den Inventarnamen aus
`scutil --get LocalHostName` über eine kleine Zuordnungstabelle (Builder-Entscheidung, wie genau).

### `bootstrap.sh` (idempotent, `set -euo pipefail`, shellcheck-sauber)

Abgestimmt mit Florian am 2026-12-19. Start per `curl -fsSL …/mac_setup/main/bootstrap.sh | bash`.

1. Prüfen: Apple Silicon, Admin-Benutzer (sonst klare Meldung und Abbruch).
2. Homebrew nach `/opt/homebrew` (der offizielle Installer installiert fehlende Xcode Command Line Tools selbst,
   deshalb kein eigener CLT-Schritt), `brew shellenv` in `~/.zprofile` (nur wenn noch nicht vorhanden).
3. `brew install ansible` (eigenes aktuelles Python; Apples Python 3.9 reicht für ansible-core ≥ 2.20 nicht, das braucht ≥ 3.12).
4. `mac_setup` nach `~/projekte/mac_setup` klonen bzw. `git pull`.
5. `ansible-galaxy collection install -r requirements.yml -p ./collections` (übersprungen, wenn der Entwicklungs-Link existiert).
6. Abfrage „Im App Store angemeldet? [j/n]“; bei „n“ App Store öffnen und warten.
7. `ansible-playbook site.yml --limit <host> -K` (Host aus Zuordnungstabelle oder Abfrage).
8. `chezmoi init --apply FlorianPick/my_dotfiles`.

Das Bitwarden-Token gehört erst zu Meilenstein 3 und ist hier nicht nötig.

### Rolle `packages`

Variablen (CoP: Präfix `packages_`, interne mit `__packages_`; `meta/argument_specs.yml` validiert):

| Variable | Typ | Zweck |
|---|---|---|
| `packages_homebrew_taps` / `_host` | Liste | Taps |
| `packages_homebrew_formulae` / `_host` | Liste | Formulae |
| `packages_homebrew_casks` / `_host` | Liste | Casks |
| `packages_mas_apps` / `_host` | Liste von `{id, name}` | App-Store-Apps |
| `packages_*_absent` | Listen | ausdrücklich zu entfernende Pakete |
| `packages_upgrade` | bool, Standard `false` | Upgrades nur auf Wunsch (Tag `packages_upgrade`) |

Die Rolle vereinigt jeweils `<liste> + <liste>_host`. Leere Listen = No-op.
Module: `community.general.homebrew_tap`, `community.general.homebrew`, `community.general.homebrew_cask`,
`community.general.mas`. Zustand `present`, nie `latest` im normalen Lauf.

Startbestand (`group_vars/macs/packages.yml`):

- Taps: `hashicorp/tap`
- Formulae: `ansible`, `ansible-lint`, `colima`, `docker`, `docker-compose`, `gh`, `mas`, `node`, `wakeonlan`,
  `chezmoi`, `hashicorp/tap/terraform`
- Casks: `brave-browser`, `claude-code`, `obsidian`, `visual-studio-code`, `ghostty`, `telegram`, `font-jetbrains-mono-nerd-font`
- App Store: Bitwarden (`1352778147`)
- Entfernen: `dnsmasq` (aus altem Repo übernommen); App Store Telegram (`747648890`) und AdBlock Pro (`1018301773`)
  werden deinstalliert, Telegram kommt stattdessen als Cask.

Host-spezifisch zunächst leer; der mini bekommt `hermes-agent` erst mit Meilenstein 7.

### Qualität

- ansible-lint Profil `production` und yamllint ohne Befund.
- FQCN überall, `true`/`false`, Task-Namen im Imperativ, Tags mit Rollenpräfix.
- Rolle hat README (Variablen, Beispiel, Idempotenz), `argument_specs.yml`.
- Abnahme: Lauf auf dem Air, zweiter Lauf `changed=0`, `--check` ohne Fehler.

## Vorgeschlagen, noch nicht ausdrücklich bestätigt

- Tag `uses-secrets` für Rollen mit Geheimnissen; Bitwarden-Maschinenkonto je Mac, nur Lesezugriff auf ein Projekt „macs“.
- mini: nie schlafen (nur Bildschirme), Wake-on-LAN, Neustart nach Stromausfall, SSH + Bildschirmfreigabe an,
  Updates laden aber nicht automatisch installieren; FileVault bleibt an (Entsperren per SSH ab macOS 26).
- Testziel Meilenstein 8: Tart-VM.

## Klärungen aus der Prüfung (Claudes Entscheidungen, korrigierbar)

- **Apps außerhalb von Homebrew:** Auf dem Air sind Brave, VS Code, Obsidian und Claude Code schon Casks. Bitwarden und
  Telegram stammen aus dem App Store. Die Rolle deinstalliert zuerst die `mas`-Abwesenheitsliste, dann installiert sie Casks.
  So kollidiert der Cask `telegram` nicht mit der App-Store-App. Für fremd installierte Apps gibt es die
  Option `packages_homebrew_cask_adopt` (Standard `true`, setzt `--adopt`).
- **App Store ohne Anmeldung:** `bootstrap.sh` fragt vorher ab. Zusätzlich steht der `mas`-Block in `block/rescue`: Schlägt er
  trotzdem fehl, warnt die Rolle („Apple-ID im App Store anmelden, dann `--tags packages_mas` erneut“) und läuft weiter.
- **Start von `bootstrap.sh`:** Auf einem frischen Mac per
  `curl -fsSL https://raw.githubusercontent.com/FlorianPick/mac_setup/main/bootstrap.sh | bash`. Das Skript muss deshalb ohne
  Checkout laufen. Interaktive Schritte (sudo, CLT-Dialog) lesen von `/dev/tty`.
- **Entwicklung vs. frischer Mac:** `collections_path` in `mac_setup/ansible.cfg` wird zu `../collections:./collections:~/.ansible/collections`.
  Auf dem Entwicklungs-Mac gewinnt der Link auf den Arbeitsstand, auf einem frischen Mac (kein Link) die per git installierte
  Collection. `bootstrap.sh` überspringt die Galaxy-Installation, wenn der Link existiert.
- **Host-Zuordnung:** Tabelle `LocalHostName → Inventarname` in `bootstrap.sh`. Unbekannter Name → das Skript fragt nach dem
  Inventarnamen. Hostnamen setzt erst die Rolle `system` (Meilenstein 2).

## Dem Builder überlassen

- Genaue Task-Aufteilung in der Rolle, Handler, Tag-Namen innerhalb der Konvention.
- Form der Host-Zuordnung in `bootstrap.sh`.
- Lint-/pre-commit-Details, Makefile/justfile.

## Manuelle Nacharbeiten (wachsende Liste)

- Apple-ID im App Store anmelden (vor `mas`).
- Später: TCC-Freigaben (Festplattenvollzugriff, Bedienungshilfen) für Terminal/VS Code.
