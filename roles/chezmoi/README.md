# Rolle `chezmoi`

Holt die **Dotfiles** mit [chezmoi](https://www.chezmoi.io) und wendet sie an (Tag `chezmoi`).

- `chezmoi_repo` (z. B. `FlorianPick/my_dotfiles`): beim ersten Lauf `chezmoi init`, das klont nach
  `chezmoi_source`. Leer = die Rolle tut nichts.
- `chezmoi_source` (Standard leer = `~/.local/share/chezmoi`): Ordner der chezmoi-Quelle. Alle chezmoi-Befehle der
  Rolle bekommen ihn als `--source`. Ein führendes `~` steht für den Benutzerordner, z. B. `~/projekte/my_dotfiles`
  für eine einzige Arbeitskopie. Damit auch `chezmoi` von Hand diesen Ordner nimmt, setzt das Dotfiles-Repo
  `sourceDir` in seiner `.chezmoi.toml.tmpl`.
  Gibt es `~/.local/share/chezmoi` noch, obwohl `chezmoi_source` woanders liegt, bricht die Rolle ab und nennt die
  Schritte zum Umziehen. Ist das Repo von Hand geklont, erzeugt sie die Konfiguration aus der Vorlage (`chezmoi init`
  ohne Repo).
- `chezmoi_update` (Standard `true`): bei späteren Läufen vorher `chezmoi git pull -- --ff-only`.
- Liest `chezmoi status` und ruft `chezmoi apply` nur auf, wenn etwas abweicht. Weitere Läufe ändern nichts.
- Im Check-Modus holt und schreibt sie nichts, sie meldet nur.
- chezmoi selbst kommt über die Rolle `packages`; fehlt es, bricht die Rolle mit einer Meldung ab.

## Lokale Änderungen

Hat jemand eine Datei geändert, die chezmoi geschrieben hatte, würde `chezmoi apply` nachfragen (und ohne Terminal
abbrechen). Die Rolle bricht deshalb vorher ab und nennt die Dateien. Dann von Hand:

```bash
chezmoi diff               # Unterschiede ansehen
chezmoi apply              # Fassung aus dem Repo übernehmen (fragt je Datei)
chezmoi add ~/.zprofile    # oder: lokale Fassung ins Repo übernehmen
```

**Achtung:** Eine Datei, die schon vor dem ersten `chezmoi apply` da war (z. B. eine `~/.zprofile` vom
Homebrew-Installer), gilt für chezmoi nicht als lokal geändert und wird ohne Nachfrage überschrieben.
Vorher `chezmoi diff` ansehen, wenn so eine Datei wichtig ist.
