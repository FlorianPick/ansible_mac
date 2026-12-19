# Meilenstein 2: Rolle `system` (Systemeinstellungen)

Status: **Entwurf, Brainstorming läuft** (Finder, Dock, Tastatur, Trackpad entschieden).
Übergeordnetes Design: `2026-12-19-mac-setup-design.md`.

## Ziel

Jeder Mac sieht nach einem Lauf gleich aus und verhält sich gleich, ohne dass Florian Systemeinstellungen von Hand
setzt. Die Rolle `system` setzt Einstellungen per `community.general.osx_defaults`, je Bereich eine Task-Datei.

## Bereiche

| Bereich | Stand |
|---|---|
| Finder | entschieden |
| Dock | entschieden |
| Tastatur | entschieden |
| Eigene Tastenkürzel | später, Florian meldet sich |
| Trackpad | entschieden |
| Sicherheit | offen |
| Energie | offen |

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
