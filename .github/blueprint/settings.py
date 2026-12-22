"""Repository-Einstellungen nach dem GitHub-Blueprint ([repository] und [sponsoring] in .github/blueprint.toml).

Wird von apply.py aufgerufen. Einstellungen ändern braucht Admin-Rechte: lokal mit «gh auth login» als Eigentümer:in
oder im Projekt über den Workflow «Einstellungen anwenden» mit dem Secret BLUEPRINT_ADMIN_TOKEN (einstellungen.py).
Der GITHUB_TOKEN in Actions darf das nicht.
Was GitHub nicht per API anbietet, erscheint als Liste «Von Hand» mit Link.
"""
from __future__ import annotations

import json
import os
import subprocess

# Pull-Request-Profile: solo = eine Person bzw. kleines Team mit direkten Pushes, team = Beiträge über Pull Requests
PR_PROFILES = {
    "solo": {
        "allow_merge_commit": False, "allow_squash_merge": True, "allow_rebase_merge": True,
        "allow_auto_merge": False, "delete_branch_on_merge": True, "allow_update_branch": True,
        "squash_merge_commit_title": "PR_TITLE", "squash_merge_commit_message": "PR_BODY",
    },
    "team": {
        "allow_merge_commit": False, "allow_squash_merge": True, "allow_rebase_merge": False,
        "allow_auto_merge": True, "delete_branch_on_merge": True, "allow_update_branch": True,
        "squash_merge_commit_title": "PR_TITLE", "squash_merge_commit_message": "PR_BODY",
    },
}
BASE = "https://github.com"
SECRET_ADMIN = "BLUEPRINT_ADMIN_TOKEN"    # nur Namen, nie Werte
SECRET_MELDEN = "BLUEPRINT_MELDE_TOKEN"
FUNDING_KEYS = ["github", "buy_me_a_coffee", "ko_fi", "liberapay", "patreon", "open_collective", "polar"]


def _gh(*args: str, input_json: dict | None = None):
    cmd = ["gh", "api", *args]
    if input_json is not None:
        cmd += ["--input", "-"]
    r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", input=json.dumps(input_json) if input_json is not None else None)
    if r.returncode != 0:
        raise RuntimeError(f"gh api {args[-1] if args else ''}: {(r.stderr or r.stdout).strip()[:300]}")
    return json.loads(r.stdout) if r.stdout.strip() else None


def _auto(value, public: bool, if_public, if_private):
    return (if_public if public else if_private) if value == "auto" else value


def target(cfg: dict, current: dict, change_visibility: bool) -> tuple[dict, bool, list[str]]:
    """Gewünschte Einstellungen (PATCH /repos) und ob das Ziel öffentlich ist."""
    r = cfg.get("repository", {})
    notes: list[str] = []
    is_public = current.get("visibility") == "public"
    wants_public = r["sichtbarkeit"] == "oeffentlich" if "sichtbarkeit" in r else is_public   # fehlt: wie auf GitHub (#78)
    public = wants_public if change_visibility else is_public
    if wants_public != is_public and not change_visibility:
        notes.append(f"Sichtbarkeit: konfiguriert «{r.get('sichtbarkeit')}», auf GitHub «{current.get('visibility')}» – "
                     "nicht geändert (nur mit --sichtbarkeit; vorher Checkliste «Öffentlich machen» prüfen)")
    profile = _auto(r.get("pr_profil", "auto"), public, "team", "solo")
    patch: dict = {
        "has_issues": bool(r.get("issues", True)),
        "has_projects": bool(r.get("projekte", True)),
        "has_wiki": bool(_auto(r.get("wiki", "auto"), public, True, False)),
        "has_discussions": bool(_auto(r.get("diskussionen", "auto"), public, True, False)),
        "web_commit_signoff_required": bool(_auto(r.get("web_commit_signoff", "auto"), public, True, False)),
        **PR_PROFILES[profile],
    }
    if not public and patch["has_wiki"]:
        notes.append("Wiki in privaten Repositorys nur mit kostenpflichtigem Plan – ausgeschaltet")
        patch["has_wiki"] = False
    if r.get("standard_branch"):
        patch["default_branch"] = r["standard_branch"]
    if "vorlage" in r:
        patch["is_template"] = bool(r["vorlage"])
    if r.get("beschreibung"):
        patch["description"] = r["beschreibung"]
    home = homepage(cfg, current.get("full_name") or "", current)
    if home:
        patch["homepage"] = home
    if change_visibility and wants_public != is_public:
        patch["visibility"] = "public" if wants_public else "private"
    if public and _auto(r.get("secret_scanning", "auto"), public, True, False):
        patch["security_and_analysis"] = {
            "secret_scanning": {"status": "enabled"},
            "secret_scanning_push_protection": {"status": "enabled"},
        }
    return patch, public, notes


def homepage(cfg: dict, repo: str, current: dict | None = None) -> str:
    """Website bei «About»: eigene Adresse, "docs" (Ordner docs/) oder "auto" – Pages-Adresse, App-Adresse
    (Variable APP_URL der Umgebung «produktion»), eine bereits gesetzte Adresse, sonst die README-Seite."""
    value = str(cfg.get("repository", {}).get("webseite", "auto") or "auto").strip()
    if not repo:
        return value if value.startswith("http") else ""
    owner, name = repo.split("/", 1)
    branch = cfg.get("repository", {}).get("standard_branch", "main")
    if value == "docs":
        return f"https://github.com/{repo}/tree/{branch}/docs"
    if value != "auto":
        return value
    if cfg.get("pages", {}).get("aktiv"):
        return f"https://{owner.lower()}.github.io/{name}/"
    for v in cfg.get("variablen", []):
        if v.get("name") == "APP_URL" and v.get("bereich") == "umgebung:produktion" and v.get("wert"):
            return v["wert"]
    if current and (current.get("homepage") or "").strip():
        return current["homepage"].strip()
    return f"https://github.com/{repo}#readme"


SCHUTZ_PFADE = "Geschützte Pfade bestätigen"
GITHUB_ACTIONS_APP = 15368            # App-ID von GitHub Actions auf github.com


def rulesets(cfg: dict, public: bool) -> list[dict]:
    r = cfg.get("repository", {})
    if not r.get("branch_schutz", True):
        return []
    bypass = [{"actor_id": 5, "actor_type": "RepositoryRole", "bypass_mode": "always"}]  # Admin (Eigentümer:in)
    rules = [{"type": "deletion"}, {"type": "non_fast_forward"}]
    checks = list(r.get("pflicht_pruefungen", []))
    if checks:
        rules.append({"type": "required_status_checks", "parameters": {
            "strict_required_status_checks_policy": False, "do_not_enforce_on_create": True,
            "required_status_checks": [{"context": c} for c in checks]}})
    if _auto(r.get("lineare_historie", "auto"), public, True, False):
        rules.append({"type": "required_linear_history"})
    if _auto(cfg.get("copilot", {}).get("code_review", False), public, True, False):
        rules.append({"type": "copilot_code_review", "parameters": {"review_on_push": True, "review_draft_pull_requests": False}})
    if _auto(r.get("pr_pflicht", "auto"), public, True, False):
        rules.append({"type": "pull_request", "parameters": {
            "required_approving_review_count": 0, "dismiss_stale_reviews_on_push": False,
            "require_code_owner_review": False, "require_last_push_approval": False,
            "required_review_thread_resolution": False}})
    pfade = cfg.get("geschuetzte_pfade", {})
    schutz = [{
        # #219: ohne Ausnahme für Admins, sonst könnte ein Agent mit dem Konto der Eigentümer:in vorbeimergen. Nur der Status
        # von GitHub Actions zählt (integration_id), nicht einer, den eine andere App oder ein Token setzt.
        "name": SCHUTZ_PFADE, "target": "branch", "enforcement": "active", "bypass_actors": [],
        "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}},
        "rules": [{"type": "required_status_checks", "parameters": {
            "strict_required_status_checks_policy": False, "do_not_enforce_on_create": True,
            "required_status_checks": [{"context": "Geschützte Pfade", "integration_id": GITHUB_ACTIONS_APP}]}}],
    }] if pfade.get("aktiv") and pfade.get("pflicht") else []
    return [
        {"name": "Standard-Branch schützen", "target": "branch", "enforcement": "active", "bypass_actors": bypass,
         "conditions": {"ref_name": {"include": ["~DEFAULT_BRANCH"], "exclude": []}}, "rules": rules},
        {"name": "Versions-Tags schützen", "target": "tag", "enforcement": "active", "bypass_actors": bypass,
         "conditions": {"ref_name": {"include": ["refs/tags/v*"], "exclude": []}},
         "rules": [{"type": "deletion"}, {"type": "update"}, {"type": "non_fast_forward"}]},
        *schutz,
    ]


def ruleset_ergaenzen(soll: list[dict], ist: list[dict]) -> tuple[list[dict], list[str]] | None:
    """Regeln eines bestehenden Rulesets um fehlende Soll-Regeln ergänzen (#111); vorhandene bleiben unverändert,
    nichts wird entfernt. Pflicht-Prüfungen werden zu den vorhandenen hinzugefügt. None = nichts zu tun."""
    neu, was = [dict(x) for x in ist], []
    typen = {x.get("type"): x for x in neu}
    for regel in soll:
        t = regel.get("type")
        if t not in typen:
            neu.append(regel)
            was.append(t)
        elif t == "required_status_checks":
            par = dict(typen[t].get("parameters") or {})
            da = list(par.get("required_status_checks") or [])
            fehlt = [c for c in regel["parameters"]["required_status_checks"]
                     if c["context"] not in {x.get("context") for x in da}]
            if fehlt:
                par["required_status_checks"] = da + fehlt
                typen[t]["parameters"] = par
                was.append("Pflicht-Prüfungen " + ", ".join(c["context"] for c in fehlt))
    return (neu, was) if was else None


def funding(cfg: dict) -> str:
    """Inhalt für .github/FUNDING.yml (leer = keine Unterstützungsmöglichkeiten konfiguriert oder proprietäre Lizenz, #94)."""
    lic = str(cfg.get("projekt", {}).get("lizenz", "")).strip()
    if lic.lower() in ("proprietär", "proprietaer", "proprietary", "alle rechte vorbehalten") or lic.startswith("LicenseRef-"):
        return ""
    s = cfg.get("sponsoring", {})
    lines = []
    for key in FUNDING_KEYS:
        value = s.get(key, "")
        if value:
            lines.append(f"{key}: {json.dumps(value) if isinstance(value, list) else value}")
    links = [l for l in s.get("links", []) if l][:4]
    if links:
        lines.append("custom: [" + ", ".join(json.dumps(l) for l in links) + "]")
    return ("# Unterstützungsmöglichkeiten (GitHub-Blueprint, [sponsoring] in .github/blueprint.toml)\n" + "\n".join(lines) + "\n") if lines else ""


def secret_namen(repo: str) -> set[str] | None:
    """Namen der Actions-Secrets im Projekt (GitHub liefert nie Werte); None, wenn nicht lesbar (ohne Admin-Rechte
    bzw. mit einem Token ohne «Secrets: Read», etwa im Workflow «Einstellungen anwenden»)."""
    try:
        data = _gh(f"repos/{repo}/actions/secrets?per_page=100")
    except RuntimeError:
        return None
    return {str(x.get("name", "")) for x in (data or {}).get("secrets", [])}


def secrets_eintragen(repo: str, rep, namen: set[str] | None) -> set[str] | None:
    """Fehlende Blueprint-Secrets aus gleichnamigen Umgebungsvariablen eintragen – nur lokal, Wert nur über stdin an
    «gh secret set», nie in Ausgabe oder Datei. So muss für ein neues Repository kein neues Token erzeugt werden (#168)."""
    if namen is None or os.environ.get("GITHUB_ACTIONS") == "true":
        return namen
    for name in (SECRET_ADMIN, SECRET_MELDEN):
        wert = os.environ.get(name, "").strip()
        if name in namen or not wert:
            continue
        rep.do(f"Secret {name} eingetragen (Wert aus der gleichnamigen Umgebungsvariablen)")
        if rep.dry:
            continue
        cmd = ["gh", "secret", "set", name, "--repo", repo]
        r = subprocess.run(cmd, input=wert, capture_output=True, text=True, encoding="utf-8")
        if r.returncode != 0:
            rep.fail(f"Secret {name} nicht eingetragen ({(r.stderr or r.stdout).strip()[:140]})")
        else:
            namen = namen | {name}
    return namen


def token_hinweis(repo: str, namen: set[str] | None) -> str:
    """Hinweis zum Secret BLUEPRINT_ADMIN_TOKEN; leer, wenn es im Projekt eingetragen ist (#168). Das Token selbst
    entsteht nur einmal und gilt für mehrere Repositorys – darum nie «Token erzeugen» verlangen, wenn nur das Secret
    im neuen Repository fehlt."""
    if namen is not None and SECRET_ADMIN in namen:
        return ""
    if namen is None and os.environ.get("GITHUB_ACTIONS") == "true":
        return ""                                      # «Einstellungen anwenden» läuft nur mit dem Secret
    url = f"{BASE}/{repo}/settings/secrets/actions"
    wie = (f"das bestehende Token dort als {SECRET_ADMIN} eintragen (kein neues erzeugen) oder vor apply.py die "
           f"Umgebungsvariable {SECRET_ADMIN} setzen, dann trägt apply.py das Secret selbst ein. Ein neues Token nur, "
           "wenn keins existiert oder es abgelaufen ist; schliesst es dieses Repository nicht ein, beim Token "
           "«Repository access» ergänzen – ANLEITUNG-EINSTELLUNGEN.md Teil B")
    if namen is None:
        return f"[erledigen] Secret {SECRET_ADMIN} im Projekt prüfen ({url}, Liste nicht lesbar): fehlt es, {wie}"
    return f"[erledigen] Secret {SECRET_ADMIN} fehlt im Projekt ({url}): {wie}"


def manual_steps(cfg: dict, repo: str, public: bool, token: str = "") -> list[str]:
    """Liste «Offen bzw. von Hand» aus von_hand.py (Kennung, Seite, Schalter, Sollwert); erledigte Punkte
    ([konformitaet] von_hand_erledigt bzw. startseite_geprueft) fehlen. Im eingebauten Browser abarbeitbar.
    token: Hinweis aus token_hinweis() – leer, wenn das Secret schon im Projekt steht."""
    import von_hand
    steps = [von_hand.zeile(p) for p in von_hand.liste(cfg, repo, public)]
    if token:
        steps.append(token)
    steps.append(f"Anleitung mit Empfehlungen (Secret {SECRET_ADMIN}, Workflow «Einstellungen anwenden», "
                 f"Liste von Hand auch mit Claude im eingebauten Browser): {von_hand.ANLEITUNG}")
    return steps


def apply_settings(cfg: dict, repo: str, rep, change_visibility: bool, root=None) -> list[str]:
    current = _gh(f"repos/{repo}")
    admin = bool((current.get("permissions") or {}).get("admin"))
    patch, public, notes = target(cfg, current, change_visibility)
    for n in notes:
        rep.warn(n)
    r_ = cfg.get("repository", {})
    wants_public = r_["sichtbarkeit"] == "oeffentlich" if "sichtbarkeit" in r_ else current.get("visibility") == "public"
    if not wants_public and current.get("visibility") == "public" and not change_visibility:
        rep.visibility_risk = True                     # apply.py bricht mit Anleitung ab (Exit 1)
    plan = plan_name(current)
    gratis_privat = current.get("visibility") != "public" and plan == "free"
    nicht_verfuegbar: list[str] = []
    diff = {}
    for k, v in patch.items():
        if k == "security_and_analysis":
            cur = current.get("security_and_analysis") or {}
            if any((cur.get(x) or {}).get("status") != y["status"] for x, y in v.items()):
                diff[k] = v
        elif current.get(k) != v:
            diff[k] = v
    if diff:
        text = ", ".join(f"{k}={'…' if isinstance(v, dict) else v}" for k, v in diff.items())
        if not admin:
            rep.warn(f"Einstellungen weichen ab ({text}) – ohne Admin-Rechte nicht geändert; lokal mit «gh auth login» als "
                     "Eigentümer:in oder mit dem Workflow «Einstellungen anwenden» (Secret BLUEPRINT_ADMIN_TOKEN) anwenden")
        else:
            rep.do(f"Einstellungen: {text}")
            if not rep.dry:
                try:
                    _gh("-X", "PATCH", f"repos/{repo}", input_json=diff)
                except RuntimeError as e:
                    rep.fail(f"Einstellungen nicht gesetzt ({str(e)[:140]}) – lokal mit eigener gh-Anmeldung ausführen")
                    if "visibility" in diff:
                        rep.visibility_risk = diff["visibility"] == "private"
                else:
                    if "visibility" in diff:
                        after = _gh(f"repos/{repo}").get("visibility")
                        if after != diff["visibility"]:
                            rep.fail(f"Sichtbarkeit nicht übernommen (GitHub meldet «{after}») – von Hand umstellen: "
                                     "Settings → General → Danger Zone → Change visibility")
                            rep.visibility_risk = diff["visibility"] == "private"
    if admin and gratis_privat:
        nicht_verfuegbar.append(f"[nicht verfügbar] Rulesets: im privaten Repository mit Gratis-Plan nicht verfügbar – "
                                f"Branch-Schutz erst mit kostenpflichtigem Plan bzw. öffentlich ({BASE}/{repo}/settings/rules)")
    elif not admin and rulesets(cfg, public):
        try:
            existing = {x["name"] for x in _gh(f"repos/{repo}/rulesets") or []}
        except RuntimeError:
            existing = set()
        fehlt = [rs["name"] for rs in rulesets(cfg, public) if rs["name"] not in existing]
        if fehlt:
            rep.fail(f"Branch-Schutz nicht angelegt ({', '.join(fehlt)}) – ohne Admin-Rechte nicht möglich: Secret "
                     "BLUEPRINT_ADMIN_TOKEN eintragen und Actions → «Einstellungen anwenden» starten, bzw. apply.py lokal "
                     "als Eigentümer:in (ANLEITUNG-EINSTELLUNGEN.md)")
    elif admin:
        try:
            existing = {x["name"]: x["id"] for x in _gh(f"repos/{repo}/rulesets") or []}
            for rs in rulesets(cfg, public):
                if rs["name"] in existing:
                    ist = (_gh(f"repos/{repo}/rulesets/{existing[rs['name']]}") or {}).get("rules") or []
                    erg = ruleset_ergaenzen(rs["rules"], ist)
                    if erg:
                        rep.do(f"Ruleset «{rs['name']}» ergänzt: {', '.join(erg[1])}")
                        if not rep.dry:
                            _gh("-X", "PUT", f"repos/{repo}/rulesets/{existing[rs['name']]}", input_json={"rules": erg[0]})
                    continue
                rep.do(f"Ruleset «{rs['name']}» angelegt")
                if not rep.dry:
                    _gh("-X", "POST", f"repos/{repo}/rulesets", input_json=rs)
        except RuntimeError as e:
            rep.fail(f"Rulesets nicht möglich ({str(e)[:160]}) – bei privaten Repositorys im Free-Plan nicht verfügbar")
    topics = cfg.get("repository", {}).get("themen", [])
    if topics and admin and sorted(current.get("topics") or []) != sorted(topics):
        rep.do(f"Themen: {', '.join(topics)}")
        if not rep.dry:
            try:
                _gh("-X", "PUT", f"repos/{repo}/topics", input_json={"names": topics})
            except RuntimeError as e:
                rep.fail(f"Themen nicht gesetzt ({str(e)[:140]})")
    todo: list[str] = []
    if admin:
        import advanced
        from pathlib import Path
        if gratis_privat and cfg.get("pages", {}).get("aktiv", False):
            nicht_verfuegbar.append(f"[nicht verfügbar] GitHub Pages: im privaten Repository mit Gratis-Plan nicht verfügbar "
                                    f"({BASE}/{repo}/settings/pages)")
        todo = advanced.apply_advanced(cfg, repo, rep, public, current, Path(root) if root else Path.cwd(), ohne_pages=gratis_privat)
    namen = secrets_eintragen(repo, rep, secret_namen(repo)) if admin else None
    rep.token_hinweis = token_hinweis(repo, namen)
    return nicht_verfuegbar + todo + manual_steps(cfg, repo, public, rep.token_hinweis)


def plan_name(current: dict) -> str:
    """Plan des Eigentümers («free», «pro», «team» …); leer, wenn er sich nicht lesen lässt."""
    owner = current.get("owner") or {}
    try:
        if owner.get("type") == "Organization":
            return ((_gh(f"orgs/{owner.get('login')}") or {}).get("plan") or {}).get("name", "")
        me = _gh("user") or {}
        if me.get("login") == owner.get("login"):
            return (me.get("plan") or {}).get("name", "")
    except RuntimeError:
        pass
    return ""
