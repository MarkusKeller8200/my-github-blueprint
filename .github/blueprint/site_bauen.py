#!/usr/bin/env python3
"""Webseite des Blueprints bauen (https://markuskeller8200.github.io/my-github-blueprint/).

    python3 .github/blueprint/site_bauen.py [--ziel _site] [--uebersicht issue.md]

Kopiert .github/blueprint-site nach --ziel, setzt in den HTML-Dateien {{version}} und {{datum}} (aus
.github/blueprint/VERSION und dem CHANGELOG) und erzeugt aus CHANGELOG.md die Seite versionen.html mit den
Release-Notes aller freigegebenen Versionen. projekte.html zeigt die Projekte-Übersicht (#101) aus --uebersicht:
dem Text des Issues «Projekte: Übersicht» (enthält die Daten als Kommentar) oder einer JSON-Datei. Die Daten sind
schon öffentlich gefiltert (private Repositorys nur als Anzahl); ohne Daten zeigt die Seite einen Hinweis.
Nur Python-Standardbibliothek; läuft im Workflow «blueprint-site».
"""
from __future__ import annotations

import argparse
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
QUELLE = ROOT / ".github" / "blueprint-site"
MONATE = ["Januar", "Februar", "März", "April", "Mai", "Juni", "Juli", "August", "September", "Oktober",
          "November", "Dezember"]
REPO = "https://github.com/MarkusKeller8200/my-github-blueprint"
DATEN = re.compile(r"<!-- blueprint:uebersicht-daten (.*?) -->", re.S)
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


def uebersicht_lesen(text: str) -> dict | None:
    """Daten der Projekte-Übersicht aus dem Issue-Text (Kommentar) oder reinem JSON; sonst None."""
    m = DATEN.search(text or "")
    roh = m.group(1) if m else (text or "").strip()
    try:
        daten = json.loads(roh) if roh.startswith("{") else None
    except json.JSONDecodeError:
        return None
    return daten if isinstance(daten, dict) and isinstance(daten.get("projekte"), list) else None


def _repo_link(repo: str) -> str:
    name = repo.split("/", 1)[-1]
    return f'<a href="https://github.com/{html.escape(repo)}">{html.escape(name)}</a>'


def uebersicht_html(daten: dict | None) -> str:
    """Kennzahlen, Tabelle und Hinweise der Seite projekte.html."""
    if not daten:
        return ('<p class="hinweis">Noch keine Übersicht veröffentlicht. Sie entsteht, sobald der Workflow '
                '«Projekte-Übersicht» die Repositorys geprüft hat (monatlich und von Hand, braucht das Secret '
                '<code>BLUEPRINT_LESE_TOKEN</code>).</p>')
    aktuell = daten.get("blueprint") or ""
    staende = {aktuell, daten.get("vorab") or ""} - {""}      # Testprojekte auf der aktuellen Beta gelten als aktuell (#138)
    projekte = sorted(daten["projekte"], key=lambda p: (-int(p.get("nicht", 0)), p["repo"].lower()))
    privat = daten.get("privat") or {}
    hinweise = [f'<li>{_repo_link(p["repo"])}: {html.escape(h)}</li>' for p in projekte for h in p.get("hinweise") or []]
    if daten.get("lese_ablauf"):
        hinweise.insert(0, f'<li>Blueprint: BLUEPRINT_LESE_TOKEN läuft am {html.escape(daten["lese_ablauf"])} ab</li>')
    anzahl = len(projekte) + int(privat.get("anzahl", 0))
    mit_offen = sum(1 for p in projekte if p.get("nicht")) + int(privat.get("offen", 0))
    alt = sum(1 for p in projekte if aktuell and p.get("stand") not in staende) + int(privat.get("alt", 0))
    ok = anzahl - mit_offen
    kacheln = [(anzahl, "Projekte"), (ok, "alle Pflichtregeln erfüllt"), (mit_offen, "mit offenen Pflichtregeln"),
               (alt, f"nicht auf {html.escape(aktuell) or 'dem aktuellen Stand'}")]
    teile = ['<div class="kacheln">' + "".join(f'<div class="kachel"><strong>{z}</strong><span>{t}</span></div>'
                                             for z, t in kacheln) + "</div>"]
    if daten.get("geprueft"):
        teile.append(f'<p class="muted">Geprüft: {html.escape(daten["geprueft"])} · Blueprint {html.escape(aktuell)}</p>')
    zeilen = []
    for p in projekte:
        bestanden, nicht = int(p.get("bestanden", 0)), int(p.get("nicht", 0))
        anteil = round(100 * bestanden / (bestanden + nicht)) if bestanden + nicht else 100
        stand = p.get("stand") or "–"
        ist = stand in staende
        stand_html = (f'<span class="stand {"ok" if ist else "alt"}" '
                      f'title="{"aktuell" if ist else "älterer Stand"}">{html.escape(stand)}</span>')
        offen = p.get("offen") or []
        regeln = ("<details><summary>" + f"{len(offen)} offen</summary><ul>"
                  + "".join(f"<li>{html.escape(r)}</li>" for r in offen) + "</ul></details>") if offen else "✓ alles erfüllt"
        g = p.get("gemeldet") if isinstance(p.get("gemeldet"), dict) else {}
        meldung = (f'{html.escape(g.get("zeit") or "")}<br><span class="muted">{html.escape(g.get("anlass") or "")}</span>'
                   if g.get("zeit") else '<span class="muted">noch keine</span>')
        prs = p.get("prs") if isinstance(p.get("prs"), dict) else None
        prs_html = (f'{int(prs.get("alt", 0))} <span class="muted">von {int(prs.get("offen", 0))} offenen</span>'
                    if prs else '<span class="muted">–</span>')
        zeilen.append(
            f'<tr class="{"offen" if nicht else "gut"}"><td>{_repo_link(p["repo"])}</td><td>{stand_html}</td>'
            f'<td><div class="balken" title="{anteil} % bestanden"><span style="width:{anteil}%"></span></div>'
            f'<span class="zahl">{bestanden} ✓ · {nicht} ✗</span></td><td>{regeln}</td><td>{prs_html}</td><td>{meldung}</td></tr>')
    if zeilen:
        teile.append('<div class="tabelle"><table><thead><tr><th>Repository</th><th>Blueprint-Stand</th>'
                     '<th>Pflichtregeln</th><th>Offene Regeln</th><th>PRs über 14 Tage</th><th>Letzte Meldung</th></tr></thead><tbody>\n'
                     + "\n".join(zeilen) + "\n</tbody></table></div>")
    if hinweise:
        teile.append("<h2>Updates, Meldungen und Tokens</h2><ul>" + "".join(hinweise) + "</ul>")
    if privat.get("anzahl"):
        teile.append(f'<p>Dazu {int(privat["anzahl"])} private Repositorys ({int(privat.get("offen", 0))} mit offenen '
                     f'Pflichtregeln, {int(privat.get("alt", 0))} nicht aktuell'
                     + (f', {int(privat["prs_alt"])} Pull Requests länger als 14 Tage offen' if privat.get("prs_alt") else "")
                     + (f', {int(privat["hinweise"])} mit Hinweisen zu Updates, Meldung oder Tokens' if privat.get("hinweise") else "")
                     + "). Namen und Befunde privater "
                     "Repositorys erscheinen hier nicht, weil diese Seite öffentlich ist.</p>")
    ohne = daten.get("ohne") or {}
    namen, rest = ohne.get("namen") or [], int(ohne.get("privat", 0))
    if namen or rest:
        liste = ", ".join(_repo_link(n) for n in namen) + (f"{', ' if namen else ''}{rest} private" if rest else "")
        teile.append(f"<p>Nicht mit dem Blueprint eingerichtet ({len(namen) + rest}): {liste}.</p>")
    return "\n".join(teile)


def bauen(ziel: Path, root: Path = ROOT, uebersicht: dict | None = None) -> dict[str, str]:
    quelle = root / ".github" / "blueprint-site"
    version = (root / ".github" / "blueprint" / "VERSION").read_text(encoding="utf-8").split()[0]
    liste = versionen((root / "CHANGELOG.md").read_text(encoding="utf-8"))
    if "-" in version and liste:      # Vorabversion (#120): die Seite zeigt den letzten finalen Stand
        version = liste[0][0]
    datum = next((datum_de(d) for v, d, _ in liste if v == version), "")
    werte = {"{{version}}": version, "{{datum}}": datum}
    if ziel.exists():
        shutil.rmtree(ziel)
    shutil.copytree(quelle, ziel)
    vorlage = ziel / "versionen.html"
    if vorlage.exists():
        vorlage.write_text(versionen_seite(liste, vorlage.read_text(encoding="utf-8")), encoding="utf-8")
    projekte = ziel / "projekte.html"
    if projekte.exists():
        projekte.write_text(projekte.read_text(encoding="utf-8").replace("{{uebersicht}}", uebersicht_html(uebersicht)),
                            encoding="utf-8")
    for f in ziel.glob("*.html"):
        text = f.read_text(encoding="utf-8")
        for k, w in werte.items():
            text = text.replace(k, html.escape(w))
        f.write_text(text, encoding="utf-8")
    return {"version": version, "datum": datum, "versionen": str(len(liste)),
            "projekte": str(len(uebersicht["projekte"])) if uebersicht else "keine"}


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("--ziel", default="_site", help="Ausgabeordner (wird ersetzt)")
    p.add_argument("--uebersicht", default="", metavar="DATEI",
                   help="Issue-Text «Projekte: Übersicht» oder JSON für projekte.html (fehlt/leer: Hinweis statt Tabelle)")
    a = p.parse_args(argv)
    daten = None
    if a.uebersicht and Path(a.uebersicht).exists():
        daten = uebersicht_lesen(Path(a.uebersicht).read_text(encoding="utf-8"))
    info = bauen(Path(a.ziel), uebersicht=daten)
    print(f"✓ Webseite für Version {info['version']} ({info['datum']}) mit {info['versionen']} Versionen "
          f"und Projekte-Übersicht ({info['projekte']}) in {a.ziel}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
