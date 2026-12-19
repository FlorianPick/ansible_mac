# Rolle `desktop`

Arbeitsplatz einrichten. Bisher nur der **Standardbrowser** (Tag `desktop_browser`).

## Standardbrowser

- Installiert `defaultbrowser` per Homebrew.
- Liest den aktuellen Standardbrowser und setzt ihn nur, wenn er abweicht. Weitere Läufe ändern nichts.
- `desktop_default_browser` ist der Name, den `defaultbrowser` ohne Argument auflistet: Brave = `browser`.

**Von Hand:** macOS fragt beim Wechsel per Dialog nach. Dort **„Brave verwenden“** klicken. Ohne Klick bleibt
Safari Standard, und der nächste Lauf fragt erneut. Alternativ: Systemeinstellungen → Schreibtisch & Dock →
Standardwebbrowser.
