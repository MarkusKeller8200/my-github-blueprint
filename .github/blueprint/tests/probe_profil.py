#!/usr/bin/env python3
"""Probe-Modul (#254): «Konformität prüfen» mit dem Profil eduksx-modul auf dem frisch erzeugten Modul, nur Dateien.

    python3 probe_profil.py ORDNER

Das Probe-Modul hat noch keine Oberfläche. Darum muss genau die Regel «Sitemap vorhanden» offen sein: Fehlt sie, greift das
Profil nicht; ist mehr offen, passt die Vorlage nicht mehr. Zusätzlich muss dependabot.yml Composer nennen (#256)."""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import konformitaet as k  # noqa: E402

ERWARTET = {"Sitemap vorhanden (Profil eduksx-modul)"}


def befunde(results: list[dict], dependabot: str) -> list[str]:
    """Abweichungen vom erwarteten Ergebnis; leer = in Ordnung."""
    offen = {r["regel"]: r["hinweis"] for r in results if r["status"] == k.NICHT}
    out = [f"nicht bestanden: {regel} – {hinweis}" for regel, hinweis in offen.items() if regel not in ERWARTET]
    out += [f"Profil greift nicht: «{regel}» müsste ohne Oberfläche offen sein" for regel in sorted(ERWARTET - set(offen))]
    if '"composer"' not in dependabot:
        out.append("dependabot.yml nennt Composer nicht")
    return out


def main(argv: list[str]) -> int:
    root = Path(argv[0]).resolve()
    version = (k.HERE / "VERSION").read_text(encoding="utf-8").strip()
    results = k.run_checks(k.LocalFiles(root), "", version, False)
    print(k.text_report(results, ""))
    fehler = befunde(results, (root / ".github" / "dependabot.yml").read_text(encoding="utf-8"))
    for f in fehler:
        print(f"::error title=Probe-Modul::{f}")
    if not fehler:
        print("\nIn Ordnung: offen ist nur die Sitemap, wie bei einem Modul ohne Oberfläche erwartet.")
    return 1 if fehler else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
