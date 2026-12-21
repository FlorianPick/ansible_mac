# florianpick0.ansible_mac

Ansible-Collection, die meine Apple-Silicon-Macs (MacBook Air, Mac mini) einrichtet.
Eingebunden wird sie vom Playbook-Repo [mac_setup](https://github.com/FlorianPick/mac_setup).

Stand: im Aufbau, siehe [PLAN.md](PLAN.md).

## Rollen

`packages`, `system`, `ssh`, `browser`, `chezmoi` und `server` (nur Mac mini); je Rolle ein README unter `roles/<rolle>/`.

## Installation

```bash
ansible-galaxy collection install git+https://github.com/FlorianPick/ansible_mac.git
```

## Versionen

Semantic Versioning (`MAJOR.MINOR.PATCH`), Änderungen im [CHANGELOG](CHANGELOG.md):

- **PATCH:** nur Fehler behoben.
- **MINOR:** neue Funktion oder Variable; bestehende Playbooks laufen weiter.
- **MAJOR:** Playbooks müssen angepasst werden. Solange die Version mit 0 beginnt, darf auch MINOR das tun
  (im CHANGELOG ausdrücklich genannt).

## Lizenz

MIT, siehe [LICENSE](LICENSE).
