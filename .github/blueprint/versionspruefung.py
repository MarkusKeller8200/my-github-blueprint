#!/usr/bin/env python3
"""Jede Änderung am Blueprint bekommt eine Versionsnummer (nur im Blueprint selbst, Workflow blueprint-selbsttest).

    python3 .github/blueprint/versionspruefung.py BASIS-COMMIT      Pull Request gegen BASIS-COMMIT prüfen

Ändert ein Pull Request etwas, das in Projekte kommt oder sie einrichtet (manifest.toml: art «laufzeit» bzw.
«einrichtung», ohne Selbsttests), muss .github/blueprint/VERSION höher sein als auf der Basis und CHANGELOG.md
einen Abschnitt «## [X.Y.Z]» für diese Version haben. Vorabversion X.Y.Z-beta.N (#120): die Einträge stehen unter
«Unveröffentlicht», der Abschnitt kommt erst mit der finalen Version. Nach dem Merge legt release.yml Tag und Release
an (Vorabversion: Pre-Release; final erst, wenn der Meilenstein leer ist). Projekte
vermerken den übernommenen Stand in ihrer .github/blueprint/VERSION («Version Commit»); die Konformität vergleicht
ihn mit dem aktuellen Blueprint. Reine Doku des Blueprints (art «blueprint») braucht keine neue Version.
Nur Standardbibliothek.
"""
from __future__ import annotations

import re
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE))
import manifest  # noqa: E402
import release  # noqa: E402

VERSION_DATEI = ".github/blueprint/VERSION"


def relevant(pfade: list[str], entries: list[dict] | None = None) -> list[str]:
    entries = entries if entries is not None else manifest.load()
    out = []
    for p in pfade:
        if p.startswith(".github/blueprint/tests/") or p == VERSION_DATEI:
            continue
        hits = manifest.entry_for(p, entries)
        if not hits or hits[0]["art"] != "blueprint":
            out.append(p)
    return out


def pruefen(pfade: list[str], alt: str, neu: str, changelog: str, entries: list[dict] | None = None) -> list[str]:
    geaendert = relevant(pfade, entries)
    if not geaendert:
        return []
    fehler = []
    vorab = bool(release.SEMVER.match(neu)) and "-" in neu
    if release.ist_dev(neu):
        fehler.append(f"{VERSION_DATEI}: {neu} ist eine DEV-Version – die steht nie in der Versionsdatei (#120)")
        return fehler
    if not release.SEMVER.match(neu) or not release.SEMVER.match(alt or "0.0.0") or release.key(neu) <= release.key(alt or "0.0.0"):
        fehler.append(f"{VERSION_DATEI}: {neu or '–'} muss höher sein als {alt} (geändert: {', '.join(geaendert[:5])}"
                      + (f" … +{len(geaendert) - 5}" if len(geaendert) > 5 else "") + ") – Patch für Korrekturen, "
                      "Minor für neue Regeln oder Funktionen")
    if vorab:
        if not release.unreleased_text(changelog):
            fehler.append("CHANGELOG.md: unter «Unveröffentlicht» fehlen die Einträge dieser Vorabversion")
    elif not re.search(rf"(?m)^## \[{re.escape(neu)}\]", changelog):
        fehler.append(f"CHANGELOG.md: Abschnitt «## [{neu}] – Datum» fehlt (Einträge aus «Unveröffentlicht» dorthin verschieben)")
    return fehler


def meilenstein_fehlt(neu: str, titel: list[str]) -> str:
    """Eigenes Meilensteinkonzept (Release-Meilensteine «X.Y.Z – …»): Fehler, wenn es für die neue Version keinen gibt."""
    neu = release.basis(neu) or neu
    if any(t == neu or t.startswith(f"{neu} ") for t in titel):
        return ""
    return (f"Release-Meilenstein «{neu} – …» fehlt: anlegen und die Issues dieser Version zuordnen "
            "(Meilenstein- und Issue-Konzept gilt auch für den Blueprint)")


def meilensteine(repo: str) -> list[str] | None:
    r = subprocess.run(["gh", "api", f"repos/{repo}/milestones?state=all&per_page=100", "--jq", ".[].title"],
                       capture_output=True, text=True, encoding="utf-8")
    return r.stdout.splitlines() if r.returncode == 0 else None


def _git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(ROOT), *args], capture_output=True, text=True, encoding="utf-8", check=True).stdout


def main(argv: list[str]) -> int:
    if not argv:
        print(__doc__)
        return 2
    basis = argv[0]
    pfade = [p for p in _git("diff", "--name-only", f"{basis}...HEAD").splitlines() if p]
    alt = (_git("show", f"{basis}:{VERSION_DATEI}").split() or ["0.0.0"])[0]
    neu = ((ROOT / VERSION_DATEI).read_text(encoding="utf-8").split() or [""])[0]
    fehler = pruefen(pfade, alt, neu, (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
    repo = os.environ.get("GITHUB_REPOSITORY", "")
    if neu != alt and repo and os.environ.get("GH_TOKEN"):
        titel = meilensteine(repo)
        if titel is None:
            print("::warning title=Blueprint-Version::Meilensteine nicht lesbar – Release-Meilenstein nicht geprüft")
        elif meilenstein_fehlt(neu, titel):
            fehler.append(meilenstein_fehlt(neu, titel))
    for f in fehler:
        print(f"::error title=Blueprint-Version::{f}")
    if not fehler:
        print(f"Blueprint-Version: {alt} → {neu}" if relevant(pfade) else "Nur Doku des Blueprints geändert – keine neue Version nötig.")
    return 1 if fehler else 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
