# Meilenstein 3: Geheimnisse (Bitwarden, Touch ID, SSH)

Status: **freigegeben (Florian, 2026-12-19)**. Übergeordnetes Design: `2026-12-19-mac-setup-design.md` (dort Zeile „3 Geheimnisse“).

## Ziel

Auf jedem Mac sind Geheimnisse da, ohne dass sie als Datei auf der Platte oder in einem Repo liegen, und ohne
dass Florian Passwörter tippt. Bestätigt wird mit Touch ID.

## Was Florian braucht (2026-12-19)

1. sudo-Passwort für Ansible-Läufe
2. SSH-Schlüssel für git (GitHub, inkl. Commit-Signatur)
3. SSH-Schlüssel für entfernte Rechner
4. Alfred-Powerpack-Lizenz

Entscheidungen: Bitwarden auf **allen** Macs; **eigene Schlüssel pro Mac** (einzeln sperrbar bei Verlust).

## Ansatz je Geheimnis

| Geheimnis | Lösung | Touch ID |
|---|---|---|
| sudo-Passwort | **Gar nicht speichern:** sudo mit Touch ID (`pam_tid`), Ansible ohne `-K` | ja, bei sudo |
| SSH git / Server | **SSH-Agent der Bitwarden-App:** private Schlüssel nur im Tresor | Bitwarden fragt bei jeder Nutzung; App wird mit Touch ID entsperrt |
| Alfred-Lizenz | Normaler Eintrag im Bitwarden-Tresor, **einmal pro Mac von Hand** aktivieren | beim Öffnen des Tresors |

Betrachtet und verworfen:

- **sudo-Passwort im Secrets Manager** (`bws`): Das Passwort läge im Klartext abrufbar für jeden, der das
  Maschinen-Token im Schlüsselbund liest. Touch ID ist sicherer und bequemer, getestet am 2026-12-19 auf dem Air
  (`ansible … -b -e ansible_become_flags='-H -S'` → Touch-ID-Dialog → `0`).
- **SSH-Schlüssel als Dateien in `~/.ssh`**, aus Bitwarden geschrieben: wieder Dateien auf der Platte.
- **Alfred-Lizenz automatisch eintragen:** Alfred dokumentiert nur die Aktivierung in den Einstellungen
  (Powerpack-Tab); eine Vorab-Aktivierungsdatei gibt es nur für Firmenlizenzen. Nicht stabil automatisierbar.

**Bitwarden Secrets Manager (`bws`) kommt in diesem Meilenstein nicht.** Nach den Entscheidungen oben braucht ihn
nichts. Er wird erst für den Mac mini in Meilenstein 7 gebraucht, wenn Läufe ohne Florian (ohne Finger) laufen
sollen. Free-Plan: 3 Maschinenkonten, 3 Projekte, reicht.

## Teil A: sudo mit Touch ID (Rolle `system`, neue Task-Datei `sudo.yml`)

- `/etc/pam.d/sudo_local` mit `auth sufficient pam_tid.so`, Inhalt wie `/etc/pam.d/sudo_local.template`
  (übersteht macOS-Updates). Variable `system_sudo_touch_id: true`. Eigentümer root, Modus 0444. `~/.ssh/config`: verwalteter Block am Anfang (blockinfile) statt ganzer Datei, keine Liste `ssh_servers`; eigene Einträge (Colima-Include, nas) bleiben darunter (Entscheidung beim Bau).
- `mac_setup/ansible.cfg`: `become_ask_pass = False`, `become_flags = -H -S` (ohne `-n`, sonst kein Touch ID).
- **Erster Lauf auf einem frischen Mac:** Touch ID ist noch nicht eingerichtet, also `-K`. `bootstrap.sh` übergibt
  `-K` weiterhin; ab dem zweiten Lauf reicht der Finger.
- Ohne Finger und ohne `-K` bricht Ansible mit „Missing sudo password“ ab (kein Hängen). Prüfen in der Abnahme.
- Zu prüfen in der Abnahme: wie oft Touch ID pro Lauf fragt (sudo merkt sich die Freigabe normalerweise 5 Minuten).

## Teil B: SSH über den Bitwarden-Agenten (neue Rolle `ssh`)

### Von Hand, einmal pro Mac (README der Rolle, Schritt für Schritt)

1. Bitwarden-App: Einstellungen → „SSH-Agent aktivieren“, Nachfrage „bei jeder Nutzung“.
2. Im Tresor zwei SSH-Schlüssel erzeugen (Neu → SSH-Schlüssel, Typ Ed25519):
   - `SSH github <mac>` (z. B. `SSH github macbook_air`): Anmeldung bei GitHub **und** Commit-Signatur
   - `SSH server <mac>`: entfernte Rechner
3. Die beiden öffentlichen Schlüssel in `mac_setup/inventory/host_vars/<mac>.yml` eintragen
   (öffentliche Schlüssel sind kein Geheimnis). Claude kann sie mit `ssh-add -L` auslesen, sobald der Agent läuft.

### Was die Rolle macht

- **`SSH_AUTH_SOCK` für alle Programme:** LaunchAgent `~/Library/LaunchAgents/de.florianpick.ssh-auth-sock.plist`
  setzt beim Anmelden `launchctl setenv SSH_AUTH_SOCK ~/Library/Containers/com.bitwarden.desktop/Data/.bitwarden-ssh-agent.sock`
  (App-Store-Bitwarden). Gilt für Terminal, VS Code und git-Signatur (`ssh-keygen -Y sign` nutzt nur
  `SSH_AUTH_SOCK`, nicht `~/.ssh/config`).
- **`~/.ssh/config`** (verwaltet, `ansible_managed`-Kopf): `IdentityAgent` auf den Socket; `github.com` mit
  `IdentityFile ~/.ssh/github.pub` und `IdentitiesOnly yes`; je Server aus `ssh_servers` (Name, Host, Benutzer)
  ein Block mit `~/.ssh/server.pub`. Liste anfangs leer.
- **`~/.ssh/github.pub`, `~/.ssh/server.pub`:** die öffentlichen Schlüssel dieses Macs (wählen im Agenten den
  richtigen Schlüssel aus).
- **Commit-Signatur:** `~/.config/git/allowed_signers` mit den Signatur-Schlüsseln **aller** Macs, damit jeder Mac
  die Commits der anderen prüfen kann. In `my_dotfiles/dot_gitconfig` `signingkey = ~/.ssh/github.pub`
  (gleich auf allen Macs, kein Template nötig).
- **GitHub:** Schlüssel per `gh ssh-key add` hinterlegen, als Anmelde- und als Signaturschlüssel, nur wenn noch
  nicht da (`gh ssh-key list`). Braucht die gh-Rechte `admin:public_key` und `admin:ssh_signing_key`
  (`admin:ssh_signing_key` ist schon da).
- **Prüfung:** Socket vorhanden und `ssh-add -l` zeigt beide Schlüssel, sonst Warnung mit Verweis auf die Schritte
  von Hand. `ssh -T git@github.com` als Abschlusstest in der Abnahme.

### Umzug auf dem Air

Heute liegen `~/.ssh/id_ed25519` (GitHub-Anmeldung) und `~/.ssh/id_ed25519_signing` (Signatur) als Dateien vor.
Nach erfolgreicher Abnahme: alte Schlüssel bei GitHub entfernen und die Dateien löschen, **beides erst nach
Florians OK**. Ältere Commits bleiben gültig signiert, solange der alte Signaturschlüssel in `allowed_signers`
steht; er bleibt dort als „früher“ stehen.

## Teil C: Alfred-Lizenz

- Florian legt den Lizenzblock („BEGIN ALFRED LICENSE …“) als sichere Notiz im Bitwarden-Tresor ab.
- README von `mac_setup`, „Manuelle Nacharbeiten“: Alfred → Einstellungen → Powerpack → aktivieren, Lizenz aus
  Bitwarden einfügen.

## Nicht in diesem Meilenstein

- Bitwarden Secrets Manager, `bws`, Maschinenkonten: Meilenstein 7 (Mac mini unbeaufsichtigt).
- Welche Server per SSH erreichbar sind: Liste `ssh_servers` füllt Florian, sobald es sie gibt.
- `authorized_keys` auf den Servern selbst.

## Meine Entscheidungen (bitte prüfen)

- **Neue Rolle heißt `ssh`** statt `secrets`, weil sie nur noch SSH macht.
- **Ein Schlüssel für GitHub-Anmeldung und Signatur** pro Mac statt zwei; GitHub erlaubt das, und es ist ein
  Schlüssel weniger zu pflegen. Getrennt bleibt der Server-Schlüssel.
- **Neue Schlüssel im Tresor erzeugen** statt die alten Dateien zu importieren; so liegt ein Schlüssel nie als Datei.
- **Touch ID für sudo** gehört zur Rolle `system`, weil es eine Systemeinstellung ist.

## Abnahme

1. `ssh-add -l` zeigt die zwei Schlüssel des Macs.
2. `ssh -T git@github.com` meldet Florians Namen, mit Bitwarden-Nachfrage.
3. Ein signierter Test-Commit, `git log --show-signature` zeigt „Good signature“.
4. `ansible-playbook site.yml --limit macbook_air` ohne `-K`: Touch ID statt Passwort, zweiter Lauf `changed=0`.
