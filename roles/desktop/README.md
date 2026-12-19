# Rolle `desktop`

Arbeitsplatz einrichten. Bisher nur der **Standardbrowser** (Tag `desktop_browser`).

## Standardbrowser

- Installiert `defaultbrowser` per Homebrew.
- Liest den aktuellen Standardbrowser und setzt ihn nur, wenn er abweicht. Weitere Läufe ändern nichts.
- Den aktuellen Standard liest sie aus LaunchServices (https-Handler), weil `defaultbrowser` Brave wegen der
  Groß-/Kleinschreibung der Bundle-ID (com.brave.Browser vs. com.brave.browser) nie mit `*` markiert.
- `desktop_default_browser` ist der Name, den `defaultbrowser` ohne Argument auflistet: Brave = `browser`.

**Von Hand:** macOS fragt beim Wechsel per Dialog nach. Dort **„Brave verwenden“** klicken. Ohne Klick bleibt
Safari Standard, und der nächste Lauf fragt erneut. Alternativ: Systemeinstellungen → Schreibtisch & Dock →
Standardwebbrowser.
