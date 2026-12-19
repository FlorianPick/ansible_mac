# Changelog

## 0.2.0 (2026-12-19)

- Rolle `system`: Finder, Dock, Tastatur, Trackpad, Firewall und Energie; prüft FileVault, Gatekeeper,
  automatische Updates und die Bildschirmsperre.
- Rolle `packages`: Ein/Aus-Schalter funktionieren auch per `-e var=true`.

## 0.1.0 (2026-12-19)

- Rolle `packages`: Homebrew-Taps, -Formulae, -Casks und App-Store-Apps.
- `brew trust` für gelistete Taps (Homebrew 7), abschaltbar mit `packages_homebrew_trust_taps: false`.
