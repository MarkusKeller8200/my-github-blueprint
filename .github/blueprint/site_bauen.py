#!/usr/bin/env python3
"""Webseite des Blueprints bauen (https://markuskeller8200.github.io/my-github-blueprint/).

    python3 .github/blueprint/site_bauen.py [--ziel _site]

Kopiert .github/blueprint-site nach --ziel, setzt in den HTML-Dateien {{version}} und {{datum}} (aus
.github/blueprint/VERSION und dem CHANGELOG) und erzeugt aus CHANGELOG.md die Seite versionen.html mit den
Release-Notes aller freigegebenen Versionen. Nur Python-Standardbibliothek; läuft im Workflow «blueprint-site».
"""
from __future__ import annotations

import argparse
import html
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUELLE = ROOT / ".github" / "blueprint-site"
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober",
          "November", "Dezember"]
REPO = "https://github.com/MarkusKeller8200/my-github-blueprint"
KOPF = re.compile(r"^## \[(\d+\.\d+\.\d+[^\]]*)\]\s*[–-]?\s*(\d{4}-\d{2}-\d{2})?", re.M)


def datum_de(iso: str) -> str:
    """2026-12-06 → 6. Dezember 2026"""
    if not iso:
        return ""
    j, m, t = (int(x) for x in iso.split("-"))
    return f"{t}. {MONATE[m - 1]} {j}"


def versionen(changelog: str) -> list[tuple[str, str, str]]:
    """Freigegebene Versionen aus dem CHANGELOG: (Version, Datum ISO, Markdown-Text), neueste zuerst."""
    treffer = list(KOPF.finditer(changelog))
    aus = []
    for i, m in enumerate(treffer):
        ende = treffer[i + 1].start() if i + 1 < len(treffer) else len(changelog)
        aus.append((m.group(1), m.group(2) or "", changelog[m.end():ende].strip()))
    return aus


def inline(text: str) -> str:
    """Escapen, dann **fett**, `code`, [Text](URL) und #12 als Issue-Link."""
    teile = re.split(r"(`[^`]+`)", text)
    aus = []
    for t in teile:
        if t.startswith("`") and t.endswith("`") and len(t) > 1:
            aus.append(f"<code>{html.escape(t[1:-1])}</code>")
            continue
        t = html.escape(t, quote=False)
        t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
        t = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", lambda m: f'<a href="{html.escape(m.group(2))}">{m.group(1)}</a>', t)
        t = re.sub(r"(?<![\w/&])#(\d+)\b", rf'<a href="{REPO}/issues/\1">#\1</a>', t)
        aus.append(t)
    return "".join(aus)


def markdown_html(md: str) -> str:
    """Kleiner Ausschnitt aus Markdown, wie ihn der CHANGELOG braucht: ###, Listen mit Folgezeilen, Absätze."""
    bloecke: list[str] = []
    liste: list[str] | None = None
    absatz: list[str] = []

    def absatz_schliessen():
        if absatz:
            bloecke.append(f"<p>{inline(' '.join(absatz))}</p>")
            absatz.clear()

    def liste_schliessen():
        nonlocal liste
        if liste is not None:
            bloecke.append("<ul>\n" + "\n".join(f"<li>{inline(x)}</li>" for x in liste) + "\n</ul>")
            liste = None

    for zeile in md.splitlines():
        s = zeile.strip()
        if not s:
            absatz_schliessen()
            liste_schliessen()
        elif s.startswith("### "):
            absatz_schliessen()
            liste_schliessen()
            bloecke.append(f"<h3>{inline(s[4:])}</h3>")
        elif s.startswith("- "):
            absatz_schliessen()
            liste = liste if liste is not None else []
            liste.append(s[2:])
        elif liste is not None and zeile.startswith("  "):
            liste[-1] += " " + s
        else:
            liste_schliessen()
            absatz.append(s)
    absatz_schliessen()
    liste_schliessen()
    return "\n".join(bloecke)


def versionen_seite(liste: list[tuple[str, str, str]], vorlage: str) -> str:
    inhalt = []
    navi = []
    for v, d, text in liste:
        anker = "v" + v.replace(".", "-")
        navi.append(f'<li><a href="#{anker}">{html.escape(v)}</a> <span class="muted">{datum_de(d)}</span></li>')
        inhalt.append(
            f'<section class="version" id="{anker}">\n'
            f'<h2>Version {html.escape(v)} <span class="muted">· {datum_de(d)}</span></h2>\n'
            f'<p class="links"><a href="{REPO}/releases/tag/v{html.escape(v)}">Release auf GitHub</a></p>\n'
            f"{markdown_html(text) or '<p>Keine Angaben.</p>'}\n</section>")
    return vorlage.replace("{{navi}}", "\n".join(navi)).replace("{{inhalt}}", "\n".join(inhalt))


def bauen(ziel: Path, root: Path = ROOT) -> dict[str, str]:
    quelle = root / ".github" / "blueprint-site"
    version = (root / ".github" / "blueprint" / "VERSION").read_text(encoding="utf-8").split()[0]
    liste = versionen((root / "CHANGELOG.md").read_text(encoding="utf-8"))
    datum = next((datum_de(d) for v, d, _ in liste if v == version), "")
    werte = {"{{version}}": version, "{{datum}}": datum}
    if ziel.exists():
        shutil.rmtree(ziel)
    shutil.copytree(quelle, ziel)
    vorlage = ziel / "versionen.html"
    if vorlage.exists():
        vorlage.write_text(versionen_seite(liste, vorlage.read_text(encoding="utf-8")), encoding="utf-8")
    for f in ziel.glob("*.html"):
        text = f.read_text(encoding="utf-8")
        for k, w in werte.items():
            text = text.replace(k, html.escape(w))
        f.write_text(text, encoding="utf-8")
    return {"version": version, "datum": datum, "versionen": str(len(liste))}


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--ziel", default="_site", help="Ausgabeordner (wird ersetzt)")
    a = p.parse_args(argv)
    info = bauen(Path(a.ziel))
    print(f"✓ Webseite für Version {info['version']} ({info['datum']}) mit {info['versionen']} Versionen in {a.ziel}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
