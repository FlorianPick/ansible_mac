# Rolle `ssh`

SSH über den Agenten der Bitwarden-App: Die privaten Schlüssel liegen nur im Bitwarden-Tresor, jede Nutzung muss
in Bitwarden bestätigt werden. Die Rolle richtet den Rest ein.

## Von Hand, einmal pro Mac

1. Bitwarden-App (App Store) anmelden und entsperren, Einstellungen → **SSH-Agent aktivieren**.
2. Im Tresor zwei Einträge **Neu → SSH-Schlüssel** (Ed25519) anlegen: `SSH github <mac>` und `SSH server <mac>`.
3. Öffentliche Schlüssel auslesen und in `host_vars/<mac>.yml` eintragen:
   `SSH_AUTH_SOCK=~/Library/Containers/com.bitwarden.desktop/Data/.bitwarden-ssh-agent.sock ssh-add -L`
4. `gh auth refresh -h github.com -s admin:public_key,admin:ssh_signing_key`, damit die Rolle die Schlüssel bei
   GitHub hinterlegen darf.

## Was die Rolle macht

- **LaunchAgent** setzt bei jeder Anmeldung `SSH_AUTH_SOCK` auf den Bitwarden-Socket, für alle Programme
  (git-Signatur nutzt nur diese Variable). Tag `ssh_launchd`.
- **`~/.ssh/github.pub`, `~/.ssh/server.pub`**: öffentliche Schlüssel dieses Macs.
- **`~/.ssh/config`**: ein verwalteter Block am Anfang (`IdentityAgent` für alle Hosts, `github.com` mit dem
  GitHub-Schlüssel). Eigene Einträge darunter bleiben unangetastet; dort für Server
  `IdentityFile ~/.ssh/server.pub` und `IdentitiesOnly yes` eintragen.
- **`~/.config/git/allowed_signers`** aus `ssh_allowed_signers` (alle Macs, auch frühere Schlüssel).
- **Prüfung:** warnt, wenn ein Schlüssel im Agenten fehlt (App gesperrt, Agent aus).
- **GitHub:** hinterlegt den GitHub-Schlüssel als Anmelde- und Signaturschlüssel, falls noch nicht da. Tag
  `ssh_github`.

## Nach dem ersten Lauf

`launchctl setenv` erreicht nur Programme, die danach starten. Terminal und VS Code einmal neu starten (oder
ab- und wieder anmelden); bis dahin schlägt das Signieren in schon offenen Fenstern fehl.

## Git

In der `.gitconfig`: `user.signingkey = ~/.ssh/github.pub`, `gpg.format = ssh`,
`gpg.ssh.allowedSignersFile = ~/.config/git/allowed_signers`.

## Variablen

Siehe `defaults/main.yml` und `meta/argument_specs.yml`.

## Lizenz

MIT
