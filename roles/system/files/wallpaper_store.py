#!/usr/bin/env python3
"""Setzt das Hintergrundbild für alle Spaces und Bildschirme.

macOS speichert die Wahl aus Systemeinstellungen > Hintergrundbild in
~/Library/Application Support/com.apple.wallpaper/Store/Index.plist; der Abschnitt AllSpacesAndDisplays entspricht
„Auf allen Spaces anzeigen“. Das Format ist nicht dokumentiert: Kennt das Skript es nicht, ändert es nichts und
meldet status=unknown. Ausgabe: JSON mit changed, status, current, target.

Aufruf: wallpaper_store.py STORE BILD [--check]
"""
import argparse
import base64
import datetime
import json
import pathlib
import plistlib

PROVIDER = "com.apple.wallpaper.choice.image"
# Anzeige „Bildschirm füllen“, so wie die Systemeinstellungen sie schreiben
DEFAULT_OPTIONS = base64.b64decode(
    "YnBsaXN0MDDRAQJWdmFsdWVz0QMEWXBsYWNlbWVudNEFBlZwaWNrZXLRBwhSXzDRCQpSaWRaRmlsbFNjcmVlbggLEhUfIiksLzI1"
    "AAAAAAAAAQEAAAAAAAAACwAAAAAAAAAAAAAAAAAAAEA="
)


def current_url(data):
    try:
        cfg = data["AllSpacesAndDisplays"]["Linked"]["Content"]["Choices"][0]["Configuration"]
        return plistlib.loads(cfg)["url"]["relative"]
    except (KeyError, IndexError, TypeError, ValueError, plistlib.InvalidFileException):
        return None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("store")
    parser.add_argument("image")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()

    store = pathlib.Path(args.store)
    target = pathlib.Path(args.image).as_uri()
    result = {"changed": False, "status": "ok", "current": None, "target": target}

    data = {}
    if store.exists():
        try:
            data = plistlib.loads(store.read_bytes())
        except (plistlib.InvalidFileException, ValueError):
            data = None
    if not isinstance(data, dict):
        result["status"] = "unknown"
        print(json.dumps(result))
        return

    result["current"] = current_url(data)
    if result["current"] == target and not data.get("Spaces") and not data.get("Displays"):
        print(json.dumps(result))
        return

    result["changed"] = True
    if not args.check:
        try:
            options = data["AllSpacesAndDisplays"]["Linked"]["Content"]["EncodedOptionValues"]
        except (KeyError, TypeError):
            options = DEFAULT_OPTIONS
        now = datetime.datetime.now(datetime.timezone.utc).replace(microsecond=0, tzinfo=None)  # plist-Datum in UTC
        config = plistlib.dumps({"type": "imageFile", "url": {"relative": target}}, fmt=plistlib.FMT_BINARY)
        data["AllSpacesAndDisplays"] = {
            "Linked": {
                "Content": {
                    "Choices": [{"Configuration": config, "Files": [], "Provider": PROVIDER}],
                    "EncodedOptionValues": options,
                    "Shuffle": "$null",
                },
                "LastSet": now,
                "LastUse": now,
            },
            "Type": "linked",
        }
        # Einstellungen je Space oder Bildschirm würden das Bild für alle überdecken
        data["Spaces"] = {}
        data["Displays"] = {}
        store.parent.mkdir(parents=True, exist_ok=True)
        tmp = store.with_suffix(".plist.tmp")
        tmp.write_bytes(plistlib.dumps(data, fmt=plistlib.FMT_BINARY))
        tmp.replace(store)
    print(json.dumps(result))


if __name__ == "__main__":
    main()
