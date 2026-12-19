# Meilenstein 2: Rolle `system` (Systemeinstellungen)

Status: **zur Freigabe** (alle Bereiche entschieden, nur eigene Tastenkürzel folgen später).
Übergeordnetes Design: `2026-12-19-mac-setup-design.md`.

## Ziel

Jeder Mac sieht nach einem Lauf gleich aus und verhält sich gleich, ohne dass Florian Systemeinstellungen von Hand
setzt. Die Rolle `system` setzt Einstellungen per `community.general.osx_defaults`, je Bereich eine Task-Datei.

## Ansatz

Betrachtet:

1. **Je Bereich eine Task-Datei mit `community.general.osx_defaults`** (gewählt). Jede Einstellung ist eine
   Rollenvariable mit dem Wert aus diesem Design als Vorgabe; `host_vars` können sie je Mac überstimmen. Für
   Einstellungen ohne `defaults`-Schlüssel (Firewall, `pmset`, Bildschirmsperre) ein `command` mit Prüfung vorher,
   damit der Lauf idempotent bleibt. Finder und Dock werden per Handler neu gestartet.
2. Eine einzige Liste von `{domain, key, type, value}` in einer Variable, abgearbeitet in einer Schleife. Kürzer,
   aber ohne sprechende Variablen und ohne `argument_specs`, die Werte prüfen; Abweichungen je Mac schwerer zu lesen.
3. `.plist`-Dateien kopieren. Überschreibt alles, was nicht im Repo steht, und bricht bei macOS-Updates leicht.

Gewählt ist 1, passend zu Meilenstein 1 (Rolle mit Präfix-Variablen, `argument_specs`, Tests) und zum
Gesamt-Design („je Bereich eine Task-Datei“).

## Bereiche

| Bereich | Stand |
|---|---|
| Finder | entschieden |
| Dock | entschieden |
| Tastatur | entschieden |
| Eigene Tastenkürzel | später, Florian meldet sich |
| Trackpad | entschieden |
| Sicherheit | entschieden |
| Energie | entschieden |

## Finder (entschieden)

Florians Ärger: Der Finder sieht je nach Weg, auf dem man ihn öffnet, anders aus. Ursache: Ansichten pro Ordner
in `.DS_Store` überstimmen die Vorgabe.

Soll-Stand ist Florians Einstellung vom 2026-12-19 (Screenshots):

- **Allgemein:** Auf dem Schreibtisch nur externe Festplatten, CDs/DVDs/iPods und verbundene Server. Neue Fenster
  zeigen „Dokumente“. Schreibtisch und Dokumente in iCloud an. Ordner nicht in Tabs. Dateinamen vorschlagen aus.
- **Seitenleiste:** Zuletzt benutzt, Geteilt, Cloud-Speicher, „Auf meinem Mac“, Rechner und Festplatten aus.
  Favoriten Programme, Schreibtisch, Dokumente, Downloads, Filme, Musik, Bilder. Orte iCloud Drive, Benutzerordner,
  externe Festplatten, CDs/DVDs/iOS-Geräte, AirDrop, Bonjour-Computer, verbundene Server, Papierkorb an.
- **Erweitert:** Dateisuffixe nicht alle einblenden. Warnung vor Suffix-Änderung, vor dem Entfernen aus iCloud Drive
  und vor dem Entleeren des Papierkorbs an. Papierkorb nach 30 Tagen leeren an. Ordner beim Sortieren nicht oben
  (Fenster und Schreibtisch). Suche durchsucht „Diesen Mac“.
- **Ansicht:** überall Liste.
- **Einmaliges Aufräumen:** gemerkte Ordneransichten (`.DS_Store`) im Benutzerordner löschen, damit die Vorgabe
  greift. Vor dem Lauf Florian fragen. Kein Zurücksetzen bei jedem Lauf (würde bewusste Änderungen überschreiben).
- Keine `.DS_Store` auf Netzlaufwerken und USB-Datenträgern.

Für den Builder: Die Seitenleisten-Favoriten (Auswahl, Reihenfolge) sind vermutlich nicht per `defaults` setzbar.
Beim Bauen prüfen und Florian sagen, was geht.

## Dock (entschieden)

Florian nutzt das Dock nicht, sondern Spotlight bzw. Alfred.

- Leer: keine angehefteten Apps, keine zuletzt benutzten Apps.
- Ausgeblendet mit sehr langer Einblendverzögerung (`autohide-delay` rund 900 s): erscheint praktisch nur über ⌥⌘D.
- Minimierte Fenster wandern in ihre App (`minimize-to-application`).
- **Alfred** (Cask `alfred`) kommt auf die Paketliste. Powerpack-Lizenz, falls vorhanden, über Bitwarden in
  Meilenstein 3.

## Tastatur (entschieden)

- Tastenwiederholung schneller, mit kürzerer Wartezeit (Regler kurz vor dem rechten Anschlag, nicht ganz rechts).
- Akzentmenü beim Gedrückthalten **bleibt an** (`ApplePressAndHoldEnabled` nicht anfassen).
- Aus: Autokorrektur, automatische Großschreibung, Punkt nach doppeltem Leerzeichen, typografische
  Anführungszeichen, typografische Striche.
- Tastaturnavigation an: Tab springt durch alle Bedienelemente.
- Layout Deutsch und fn-/Globus-Taste unverändert.
- Eigene Tastenkürzel: später (Florian meldet sich), Zusammenspiel mit Alfred dann klären.

## Trackpad (entschieden)

- Tippen zum Klicken an (eingebautes und Bluetooth-Trackpad).
- Ziehen mit drei Fingern an; Mission-Control-Gesten wandern damit auf vier Finger.
- Scrollrichtung „natürlich“ bleibt.
- Zeigergeschwindigkeit etwa 75 % des Reglers (`com.apple.trackpad.scaling`), auf beiden Macs.
- Klickstärke mittel und Force Click unverändert.

## Sicherheit (entschieden)

- Firewall mit Tarnmodus an, **nur auf dem Air** (Variable je Host). Mac mini: in Meilenstein 7 passend zu den Diensten.
- Passwort sofort nach Ruhezustand oder Bildschirmschoner, beide Macs.
- FileVault, Gatekeeper und automatische macOS-Updates sind an und bleiben so: die Rolle prüft sie nur und warnt,
  wenn eins aus ist (sie schaltet nichts davon selbst ein oder aus).

## Energie (entschieden)

- Air mit Akku: Bildschirm aus nach 5 Minuten. Am Netzteil: nach 15 Minuten.
- Power Nap bleibt an.
- Mac mini: Schlaf und Aufwachen über das Netz in Meilenstein 7.

## Nicht in diesem Meilenstein

- Eigene Tastenkürzel (Florian meldet sich), Zusammenspiel mit Alfred.
- Server-Einstellungen des Mac mini (Firewall, Schlaf, entfernte Anmeldung): Meilenstein 7.
- Farben, Schriften, Hintergrund: Meilenstein 5.

## Meine Entscheidungen (bitte prüfen)

- **Rechnernamen setzt die Rolle nicht.** Das Gesamt-Design sah das vor, solange `bootstrap.sh` den Mac am Namen
  erkannte. Seit der Erkennung am Modell braucht es keinen bestimmten Namen mehr.
- **Werte, die Florian als Prozent oder Reglerstellung genannt hat**, übersetze ich beim Bauen in die
  `defaults`-Werte und prüfe sie in den Systemeinstellungen (Tastenwiederholung, Zeigergeschwindigkeit 75 %).
- **Einmaliges Aufräumen der Ordneransichten** läuft als eigener Schalter (Standard aus), den Florian beim ersten
  Lauf einmal setzt, damit es nicht bei jedem Lauf passiert.
- **Alfred** kommt in die Paketliste von `mac_setup` (Rolle `packages`), nicht in die Rolle `system`.

## Dem Builder überlassen

Variablennamen (Präfix `system_`), Aufteilung der Task-Dateien, Tests nach dem Muster von Meilenstein 1, und wie die
Seitenleisten-Favoriten gesetzt werden, falls überhaupt möglich (sonst Florian sagen und im README als manuelle
Nacharbeit aufführen).
