# Meilenstein 5: Theme (Vauxhall, dunkel)

Status: **freigegeben (Florian, 2026-12-19)**. Übergeordnetes Design: `2026-12-19-mac-setup-design.md` (Zeile „5 Theme“).

## Ziel

Terminal, Editor und macOS sehen einheitlich aus: dunkel, Farben aus dem Obsidian-Theme Vauxhall (MIT),
Schrift JetBrains Mono. So einfach wie möglich (Florian 2026-12-19).

## Entscheidungen mit Florian (2026-12-19)

- **Keine eigene Rolle `theme`.** App-Farben liegen in den Dateien, die chezmoi schon verwaltet; macOS-Teile
  in der Rolle `system`; die Schrift in `packages`.
- **VS Code:** das installierte Theme **Catppuccin Macchiato** behalten und seine 26 Grundfarben per
  `catppuccin.colorOverrides` auf Vauxhall legen. Keine Transparenz (ginge nur mit Erweiterungen, die VS Code
  verändern).
- **Ghostty:** dieselben Farben, **90 % Deckkraft** mit leichter Unschärfe.
- **Schrift:** JetBrains Mono, Größe 14, in Ghostty und VS Code.
- **macOS:** immer dunkel, Akzentfarbe Violett, Hintergrundbild **0257** (Polarlicht) aus der Sammlung
  dwt1/wallpapers (Florians Ordner `~/projekte/wallpapers`).

## Farbzuordnung (Catppuccin-Name → Farbe)

Aus Vauxhall: pink #e54f9b, mauve #9446f8, red #e3365e, maroon #c952ed, peach #fa9f50, yellow #ffd85e,
green #52eea3, teal #51e1e9, sky #43cfea, sapphire #54b6f8, blue #437cf3, lavender #6f51f4, text #E8E0FF,
overlay0 #515768, base #03030B.

Abgeleitet: rosewater #f5d0f0, flamingo #e98cc0, subtext1 #C9C1E0, subtext0 #AAA3C2, overlay2 #8B85A3,
overlay1 #6E6985, surface2 #3A3B4A, surface1 #272836, surface0 #171824, mantle #020208, crust #010105.

Ghostty bekommt `background` = base, `foreground` = text, die 16 ANSI-Farben aus derselben Tabelle
(schwarz surface1/surface2, rot red, grün green, gelb yellow, blau blue, magenta pink, cyan teal,
weiß subtext0/text; helle Varianten gleich), Cursor rosewater, Auswahl surface2.

## Umsetzung

| Wo | Was |
|---|---|
| `my_dotfiles` VS Code `settings.json` | `catppuccin.colorOverrides.macchiato`, `editor.fontFamily` JetBrains Mono, Größe 14, `terminal.integrated.fontFamily` |
| `my_dotfiles` `config.ghostty` | Farben, `font-family`, `font-size = 14`, `background-opacity = 0.9`, `background-blur = true` |
| `mac_setup` `group_vars/macs/packages.yml` | Casks `font-jetbrains-mono`, `desktoppr` |
| Rolle `system`, neue Task-Datei `appearance.yml` | `AppleInterfaceStyle Dark`, automatisch aus, `AppleAccentColor 5` (Violett) + passende Hervorhebung; Hintergrundbild mit `desktoppr` auf allen Bildschirmen |

Hintergrundbild: Variable `system_wallpaper_url` (Standard leer = nicht anfassen). Akzentfarbe `system_accent_color` leer = nicht anfassen (Entscheidung beim Bau: leer statt null wegen argument_specs-choices). In `mac_setup`:
`https://gitlab.com/dwt1/wallpapers/-/raw/master/0257.jpg`. Die Rolle lädt es (Entscheidung nach Test: nach `/Library/Desktop Pictures`, Auswahl + „Auf allen Spaces anzeigen“ von Hand; desktoppr entfernt, setzt nur den aktiven Space) nach
`~/Pictures/Wallpaper/` (nur wenn noch nicht da) und setzt es nur, wenn `desktoppr` ein anderes Bild meldet.
Das Bild selbst kommt in kein Repo (Urheberrecht laut Sammlung unklar; privater Gebrauch).

`desktoppr` (scriptingosx, Apache-2.0) setzt das Bild ohne AppleScript, also ohne Automations-Freigabe.

Dunkelmodus und Akzentfarbe per `defaults` greifen in manchen Apps erst nach Ab- und Anmelden.

## Abnahme

1. Ghostty und VS Code zeigen die Vauxhall-Farben, Ghostty leicht durchsichtig.
2. Nach Ab-/Anmelden: dunkel, Akzent Violett, Polarlicht-Hintergrund auf allen Bildschirmen.
3. Zweiter Lauf `changed=0`, `chezmoi status` leer.
