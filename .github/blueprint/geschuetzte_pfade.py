#!/usr/bin/env python3
"""Geschützte Pfade im Pull Request ausweisen und bestätigen lassen (GitHub-Blueprint, #219, Regel KW5).

Workflow geschuetzte-pfade.yml, läuft nur mit [geschuetzte_pfade] aktiv = true (Vorgabe: aus). Geschützt sind Dateien, die Workflows, Agenten und Werkzeuge steuern (PFADE, dazu
[geschuetzte_pfade] pfade). Ändert ein Pull Request auf den Standard-Branch solche Dateien, schreibt das Skript einen
Kommentar mit der Liste und setzt den Commit-Status «Geschützte Pfade» auf «wartet». Grün wird er erst, wenn die
verantwortliche Person die angezeigte Zeile «/geprueft <Code>» kommentiert. Der Code ist die Prüfsumme über Pfade und
Inhalte der geschützten Dateien: Ändert ein Push sie, braucht es eine neue Bestätigung.

Es zählen nur unbearbeitete Kommentare, die eine Person selbst auf GitHub schreibt (Eigentümer:in des Repositorys bzw.
Konten aus [geschuetzte_pfade] bestaetigen). Kommentare über eine App (performed_via_github_app, z. B. ein Agent unter
demselben Konto) zählen nicht. Grenze: Ein persönliches Token (PAT) in der Hand eines Agenten ist nicht erkennbar.

Das Skript läuft immer im Stand des Standard-Branches, nie mit Code aus dem Pull Request. Umgebung: GITHUB_REPOSITORY,
GH_TOKEN, PR_NUMMER (leer = alle offenen Pull Requests). Nur Python-Standardbibliothek.
"""
from __future__ import annotations

import fnmatch
import hashlib
import json
import os
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import release  # noqa: E402  (Konfiguration)

KONTEXT = "Geschützte Pfade"
MARKE = "<!-- blueprint:geschuetzte-pfade -->"
# «*» steht für beliebig viele Zeichen, auch «/»; Muster ohne «/» gelten für den Dateinamen in jedem Ordner
PFADE = (
    ".github/workflows/*", ".github/actions/*", ".github/blueprint/*", ".github/blueprint.toml", ".github/blueprint-repo.toml",
    ".github/dependabot.yml", ".github/dependabot.yaml", "renovate.json", "renovate.json5", ".renovaterc", ".renovaterc.json",
    ".github/renovate.json", ".github/renovate.json5", "CODEOWNERS",
    "AGENTS.md", "AGENTS.override.md", "CLAUDE.md", "CLAUDE.local.md", "GEMINI.md", ".github/copilot-instructions.md",
    ".github/instructions/*", ".github/prompts/*", ".github/agents/*", ".claude/*", "*/.claude/*", ".agents/*", ".codex/*",
    ".cursor/*", ".cursorrules", ".mcp.json", ".vscode/mcp.json", ".vscode/settings.json", ".vscode/tasks.json",
    ".devcontainer/*", ".devcontainer.json", ".gitmodules",
)
MAX_DATEIEN = 3000        # mehr liefert die API nicht
BEFEHL = re.compile(r"/gepr(?:ue|ü)ft\s+`?([0-9a-f]{12})`?", re.I)


def ist_geschuetzt(pfad: str, zusatz: list[str] | tuple[str, ...] = ()) -> bool:
    p = pfad.lower()
    name = p.rsplit("/", 1)[-1]
    return any(fnmatch.fnmatchcase(p if "/" in m else name, m.lower()) for m in (*PFADE, *zusatz) if m)


def geschuetzte(dateien: list[dict], zusatz: list[str] | tuple[str, ...] = ()) -> list[dict]:
    """Geschützte Dateien eines Pull Requests; beim Umbenennen zählen alter und neuer Pfad."""
    return [d for d in dateien if ist_geschuetzt(d.get("filename", ""), zusatz)
            or ist_geschuetzt(d.get("previous_filename") or "", zusatz)]


def code(dateien: list[dict]) -> str:
    """Kurze Prüfsumme über Art der Änderung, Pfade und Inhalte (Blob-SHA)."""
    zeilen = sorted(json.dumps([d.get("status"), d.get("previous_filename") or "", d.get("filename"), d.get("sha")])
                    for d in dateien)
    return hashlib.sha256("\n".join(zeilen).encode("utf-8")).hexdigest()[:12]


def bestaetigung(kommentare: list[dict], soll: str, konten: list[str]) -> tuple[str, str]:
    """→ (Login der Person, die bestätigt hat, bzw. leer; Grund, warum ein passender Kommentar nicht zählt)."""
    grund = ""
    erlaubt = {k.lower() for k in konten}
    for k in kommentare:
        m = BEFEHL.fullmatch((k.get("body") or "").strip())
        if not m or m.group(1).lower() != soll:
            continue
        user = k.get("user") or {}
        login = user.get("login") or ""
        if k.get("performed_via_github_app") or user.get("type") != "User":
            grund = "Bestätigung kam über eine App und zählt nicht"
        elif k.get("created_at") != k.get("updated_at"):
            grund = "Bestätigung wurde nachträglich bearbeitet und zählt nicht"
        elif not (login.lower() in erlaubt if erlaubt else k.get("author_association") == "OWNER"):
            grund = "Bestätigung kam von einem Konto ohne Berechtigung"
        else:
            return login, ""
    return "", grund


def pfad_text(d: dict) -> str:
    """Pfad für den Kommentar; Namen aus fremden Pull Requests dürfen kein Markdown einschleusen."""
    sauber = lambda s: re.sub(r"[`\x00-\x1f\x7f]", "?", s or "")
    art = {"added": "neu", "removed": "gelöscht", "renamed": "umbenannt"}.get(d.get("status", ""), "geändert")
    von = f" (vorher `{sauber(d['previous_filename'])}`)" if d.get("previous_filename") else ""
    return f"- `{sauber(d.get('filename', ''))}`{von}: {art}"


def kommentar(dateien: list[dict], soll: str, wer: str, bestaetigt: str, grund: str) -> str:
    if not dateien:
        return f"{MARKE}\n**Geschützte Pfade:** Dieser Pull Request ändert keine geschützten Dateien mehr."
    n = len(dateien)
    teile = [MARKE, f"### Geschützte Pfade: {n} {'Datei' if n == 1 else 'Dateien'}", "",
             "Diese Dateien steuern Workflows, KI-Agenten oder Werkzeuge. Bitte die Änderungen daran einzeln ansehen:", "",
             *[pfad_text(d) for d in dateien[:60]]]
    if n > 60:
        teile.append(f"- … und {n - 60} weitere (Reiter «Files changed»)")
    if bestaetigt:
        return "\n".join([*teile, "", f"✓ Bestätigt von {bestaetigt} für diesen Stand (`{soll}`)."])
    return "\n".join([*teile, "", f"**Zum Bestätigen** kommentiert {wer} selbst auf GitHub genau diese Zeile:", "",
                      f"```\n/geprueft {soll}\n```", "",
                      *([f"⚠ {grund}.", ""] if grund else []),
                      "Kommentare eines Agenten oder einer App zählen nicht. Ändern sich die geschützten Dateien, gilt ein "
                      "neuer Code."])


def gh(pfad: str, methode: str = "GET", daten: dict | None = None):
    r = subprocess.run(["gh", "api", "-X", methode, pfad] + (["--input", "-"] if daten is not None else []),
                       input=json.dumps(daten) if daten is not None else None, capture_output=True, text=True, encoding="utf-8")
    if r.returncode != 0:
        raise RuntimeError(f"{methode} {pfad.split('?')[0]}: {r.stderr.strip()[:300]}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def alle(api, pfad: str, seiten: int = 30) -> list[dict]:
    out: list[dict] = []
    for seite in range(1, seiten + 1):
        teil = api(f"{pfad}{'&' if '?' in pfad else '?'}per_page=100&page={seite}") or []
        out += teil
        if len(teil) < 100:
            break
    return out


def pruefen(repo: str, nummer: int, cfg: dict, api=gh) -> str:
    """Einen Pull Request prüfen, Status und Kommentar setzen. → Status («success», «pending», «failure») bzw. leer."""
    pr = api(f"repos/{repo}/pulls/{nummer}")
    basis = pr["base"]
    if pr.get("state") != "open" or basis["ref"] != basis["repo"]["default_branch"]:
        return ""                           # der Status hängt am Commit: nur ein Vergleich mit dem Standard-Branch zählt
    einst = cfg.get("geschuetzte_pfade", {})
    kopf = pr["head"]["sha"]
    dateien = alle(api, f"repos/{repo}/pulls/{nummer}/files")
    funde = geschuetzte(dateien, einst.get("pfade", []) or [])
    kommentare = alle(api, f"repos/{repo}/issues/{nummer}/comments")
    if api(f"repos/{repo}/pulls/{nummer}")["head"]["sha"] != kopf:
        return ""                           # während der Prüfung gepusht: der Lauf zum neuen Stand entscheidet
    soll, bestaetigt, grund = code(funde), "", ""
    if len(dateien) >= MAX_DATEIEN or len(dateien) < int(pr.get("changed_files") or 0):
        status, text = "failure", "Zu viele Dateien für die Prüfung – Pull Request aufteilen"
    elif not funde:
        status, text = "success", "Keine geschützten Dateien geändert"
    else:
        bestaetigt, grund = bestaetigung(kommentare, soll, einst.get("bestaetigen", []) or [])
        n = f"{len(funde)} geschützte {'Datei' if len(funde) == 1 else 'Dateien'}"
        status = "success" if bestaetigt else "pending"
        text = f"{n}, bestätigt von {bestaetigt}" if bestaetigt else (grund or f"{n}: Bestätigung nötig, siehe Kommentar")
    eigener = next((k for k in kommentare if MARKE in (k.get("body") or "")
                    and (k.get("user") or {}).get("login") == "github-actions[bot]"), None)
    if funde or eigener:
        wer = cfg.get("projekt", {}).get("verantwortlich", "") or "die verantwortliche Person"
        inhalt = kommentar(funde, soll, wer, bestaetigt, grund)
        if not eigener:
            api(f"repos/{repo}/issues/{nummer}/comments", "POST", {"body": inhalt})
        elif eigener.get("body") != inhalt:
            api(f"repos/{repo}/issues/comments/{eigener['id']}", "PATCH", {"body": inhalt})
    api(f"repos/{repo}/statuses/{kopf}", "POST", {"state": status, "context": KONTEXT, "description": text[:140],
                                                  "target_url": pr.get("html_url", "")})
    print(f"#{nummer}: {status} – {text}")
    return status


def main() -> int:
    cfg = release.config()
    if not cfg.get("geschuetzte_pfade", {}).get("aktiv", False):
        print("[geschuetzte_pfade] aktiv = false – nichts zu tun.")
        return 0
    repo, nummer = os.environ["GITHUB_REPOSITORY"], os.environ.get("PR_NUMMER", "").strip()
    nummern = [int(nummer)] if nummer else [p["number"] for p in alle(gh, f"repos/{repo}/pulls?state=open")]
    fehler = 0
    for n in nummern:
        try:
            pruefen(repo, n, cfg)
        except RuntimeError as e:           # ohne Status bleibt der Merge gesperrt
            fehler += 1
            print(f"::error title=Geschützte Pfade::#{n}: {e}")
    return 1 if fehler else 0


if __name__ == "__main__":
    raise SystemExit(main())
