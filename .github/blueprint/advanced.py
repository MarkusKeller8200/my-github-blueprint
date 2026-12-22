"""Weitere Repository-Einstellungen des GitHub-Blueprints: Actions, OIDC, Umgebungen, Webhooks, Pages,
Advanced Security, Deploy-Keys, Secrets und Variablen. Wird von settings.apply_settings aufgerufen
(nur mit Admin-Rechten). Fehlende Rechte oder Funktionen, die der Plan nicht bietet, werden gemeldet, nicht erzwungen.

Geheime Werte stehen NIE in der Konfiguration: Secrets werden aus gleichnamigen Umgebungsvariablen gesetzt
(z. B. DEPLOY_SSH_KEY=… python3 apply.py --ziel …), sonst – nur falls eingeschaltet – mit einem Platzhalter angelegt, damit der
Name sichtbar ist. Platzhalter müssen vor dem ersten Einsatz ersetzt werden.
"""
from __future__ import annotations

import os
import re
import subprocess
from pathlib import Path
from urllib.parse import quote

import release
from settings import _auto, _gh


def dateiname(titel: str) -> str:
    """Sauberer Dateiname für Schlüssel: «Server – Pull» → «server-pull» (#80)."""
    ersatz = str.maketrans({"ä": "ae", "ö": "oe", "ü": "ue", "ß": "ss", "é": "e", "è": "e", "à": "a"})
    return re.sub(r"[^a-z0-9]+", "-", titel.lower().translate(ersatz)).strip("-") or "deploy-key"

PLACEHOLDER = "NOCH-NICHT-GESETZT"


def _try(rep, label: str, fn) -> bool:
    rep._last_do = None                    # nur Schritte dieses Versuchs gelten bei einem Fehler als gescheitert
    try:
        fn()
        return True
    except RuntimeError as e:
        rep.fail(f"{label}: nicht möglich ({str(e)[:160]})")
        return False


# --- Actions ---------------------------------------------------------------------------------------------------

def ungepinnt(root: Path | None) -> list[str]:
    """Stellen in .github/workflows, die eine Action nicht über einen Commit-SHA einbinden (z. B. @v4, @main)."""
    folder = (root or Path(".")) / ".github" / "workflows"
    out = []
    for p in sorted(folder.glob("*.y*ml")) if folder.exists() else []:
        for action, ref in re.findall(r"uses:\s*([\w.-]+/[\w./-]+)@([\w.-]+)", p.read_text(encoding="utf-8", errors="replace")):
            if not re.fullmatch(r"[0-9a-f]{40}", ref):
                out.append(f"{p.name}: {action}@{ref}")
    return out


def actions(cfg: dict, repo: str, rep, public: bool, root: Path | None = None) -> None:
    a = cfg.get("actions", {})
    allowed = a.get("erlaubte_actions", "ausgewaehlt")
    perm = {"enabled": True, "allowed_actions": {"alle": "all", "ausgewaehlt": "selected", "nur_github": "local_only"}.get(allowed, "selected")}
    if _auto(a.get("sha_pinning", False), public, True, False):
        offen = ungepinnt(root)
        if offen:                                  # sonst starten die eigenen Workflows nicht mehr (#92)
            rep.warn(f"SHA-Pinning nicht eingeschaltet: {len(offen)} Action(s) ohne Commit-SHA – "
                     + "; ".join(offen[:5]) + (" …" if len(offen) > 5 else "")
                     + ". Zuerst pinnen (apply.py --aktualisieren führt Blueprint-Workflows nach), dann erneut anwenden.")
        else:
            perm["sha_pinning_required"] = True

    def check_perm():
        cur = _gh(f"repos/{repo}/actions/permissions")
        if cur.get("allowed_actions") != perm["allowed_actions"] or (perm.get("sha_pinning_required") and not cur.get("sha_pinning_required")):
            rep.do(f"Actions: erlaubte Actions «{allowed}»" + (", SHA-Pinning Pflicht" if perm.get("sha_pinning_required") else ""))
            if not rep.dry:
                _gh("-X", "PUT", f"repos/{repo}/actions/permissions", input_json=perm)
        if perm["allowed_actions"] == "selected":
            sel = {"github_owned_allowed": True, "verified_allowed": bool(a.get("verifizierte_erlauben", True)),
                   "patterns_allowed": list(a.get("zusaetzlich_erlaubt", []))}
            if str(cfg.get("aktualisieren", {}).get("workflows_als", "kopie")).strip().lower() == "referenz":
                quelle = str(cfg.get("einstellungen", {}).get("blueprint", "") or "").strip() \
                    or "MarkusKeller8200/my-github-blueprint"           # Workflows als Referenz (#165)
                sel["patterns_allowed"] += [m for m in (f"{quelle}/.github/workflows/*@*", f"{quelle}/.github/actions/*@*")
                                            if m not in sel["patterns_allowed"]]
            # Im Probelauf ist «selected» noch nicht gesetzt: dann lässt sich die Richtlinie nicht lesen (409) – nur planen
            cur_sel = None if (rep.dry and cur.get("allowed_actions") != "selected") else _gh(f"repos/{repo}/actions/permissions/selected-actions")
            if cur_sel != sel:
                rep.do(f"Actions-Richtlinie: GitHub-eigene{' + verifizierte' if sel['verified_allowed'] else ''} Actions"
                       + (f" + {', '.join(sel['patterns_allowed'])}" if sel["patterns_allowed"] else ""))
                if not rep.dry:
                    _gh("-X", "PUT", f"repos/{repo}/actions/permissions/selected-actions", input_json=sel)
    _try(rep, "Actions-Richtlinie", check_perm)

    def check_workflow():
        cur = _gh(f"repos/{repo}/actions/permissions/workflow")
        want = {"default_workflow_permissions": "write", "can_approve_pull_request_reviews": False}
        if any(cur.get(k) != v for k, v in want.items()):
            rep.do("Actions: Workflow-Rechte «Read and write», Workflows dürfen keine Pull Requests genehmigen")
            if not rep.dry:
                _gh("-X", "PUT", f"repos/{repo}/actions/permissions/workflow", input_json=want)
    _try(rep, "Actions-Workflow-Rechte", check_workflow)

    days = int(_auto(a.get("aufbewahrung_tage", "auto"), public, 90, 30))

    def check_retention():
        cur = _gh(f"repos/{repo}/actions/permissions/artifact-and-log-retention")
        if cur.get("days") != days:
            rep.do(f"Actions: Artefakte und Protokolle {days} Tage aufbewahren")
            if not rep.dry:
                _gh("-X", "PUT", f"repos/{repo}/actions/permissions/artifact-and-log-retention", input_json={"days": days})
    _try(rep, "Aufbewahrung Artefakte/Protokolle", check_retention)

    if public:
        policy = a.get("fork_freigabe", "all_external_contributors")

        def check_fork():
            cur = _gh(f"repos/{repo}/actions/permissions/fork-pr-contributor-approval")
            if cur.get("approval_policy") != policy:
                rep.do(f"Actions: Workflows aus Forks brauchen Freigabe ({policy})")
                if not rep.dry:
                    _gh("-X", "PUT", f"repos/{repo}/actions/permissions/fork-pr-contributor-approval", input_json={"approval_policy": policy})
        _try(rep, "Freigabe für Fork-Workflows", check_fork)

    oidc = a.get("oidc_claims", [])

    def check_oidc():
        cur = _gh(f"repos/{repo}/actions/oidc/customization/sub")
        want = {"use_default": True} if not oidc else {"use_default": False, "include_claim_keys": list(oidc)}
        if bool(cur.get("use_default")) != want["use_default"] or (oidc and cur.get("include_claim_keys") != oidc):
            rep.do("OIDC: " + ("Standard-Subject" if want["use_default"] else f"Subject aus {', '.join(oidc)}"))
            if not rep.dry:
                _gh("-X", "PUT", f"repos/{repo}/actions/oidc/customization/sub", input_json=want)
    _try(rep, "OIDC-Subject", check_oidc)


# --- Umgebungen ------------------------------------------------------------------------------------------------

# Vorgaben für die Umgebungen aus [betrieb] umgebungen (Einträge in [[umgebungen]] gehen vor)
ENV_DEFAULTS = {
    "entwicklung": {},
    "test": {"nur_branches": ["main"]},
    "produktion": {"pruefer": True, "nur_branches": ["main"], "nur_tags": ["v*"], "wartezeit": 0},
}


def planned_environments(cfg: dict) -> list[dict]:
    """Umgebungen: [betrieb] umgebungen (Namen) ergänzt um die Details aus [[umgebungen]]; ohne [betrieb] umgebungen
    nur die [[umgebungen]] (ältere Konfigurationen)."""
    detail = {e["name"]: e for e in cfg.get("umgebungen", []) if e.get("name")}
    names = cfg.get("betrieb", {}).get("umgebungen")
    if names is None:
        return list(detail.values())
    out = [{"name": n, **ENV_DEFAULTS.get(n, {}), **detail.get(n, {})} for n in names if n]
    return out + [e for n, e in detail.items() if n not in names]


def environment_body(env: dict, owner_id: int | None) -> dict:
    """Anfrage für PUT environments/NAME. «prevent_self_review» nur mit Prüfern: GitHub lehnt es sonst ab (#145)."""
    body: dict = {"wait_timer": int(env.get("wartezeit", 0))}
    if env.get("pruefer") and owner_id:
        body["reviewers"] = [{"type": "User", "id": owner_id}]
        body["prevent_self_review"] = False
    return body


def environments(cfg: dict, repo: str, rep, owner_id: int | None) -> None:
    for env in planned_environments(cfg):
        name = env["name"]

        def apply_env(env=env, name=name):
            existing = {e["name"] for e in (_gh(f"repos/{repo}/environments") or {}).get("environments", [])}
            if name in existing:
                return
            body = environment_body(env, owner_id)
            refs = [("branch", b) for b in env.get("nur_branches", [])] + [("tag", t) for t in env.get("nur_tags", [])]
            if refs:
                body["deployment_branch_policy"] = {"protected_branches": False, "custom_branch_policies": True}
            rep.do(f"Umgebung «{name}»" + (" mit Freigabe" if body.get("reviewers") else "")
                   + (f", nur {', '.join(r for _, r in refs)}" if refs else ""))
            if rep.dry:
                return
            _gh("-X", "PUT", f"repos/{repo}/environments/{quote(name)}", input_json=body)
            for kind, ref in refs:
                _gh("-X", "POST", f"repos/{repo}/environments/{quote(name)}/deployment-branch-policies", input_json={"name": ref, "type": kind})
        _try(rep, f"Umgebung «{name}» (Freigaben in privaten Repositorys nur mit kostenpflichtigem Plan)", apply_env)


# --- Webhooks --------------------------------------------------------------------------------------------------

def webhooks(cfg: dict, repo: str, rep) -> None:
    hooks = cfg.get("webhooks", [])
    if not hooks:
        return

    def apply_hooks():
        existing = {h["config"].get("url") for h in _gh(f"repos/{repo}/hooks") or []}
        for h in hooks:
            if h["url"] in existing:
                continue
            secret = os.environ.get(h.get("secret_env", ""), "") if h.get("secret_env") else ""
            if h.get("secret_env") and not secret:
                rep.warn(f"Webhook {h['url']}: Umgebungsvariable {h['secret_env']} für das Geheimnis fehlt – nicht angelegt")
                continue
            rep.do(f"Webhook {h['url']} ({', '.join(h.get('ereignisse', ['push']))})")
            if not rep.dry:
                conf = {"url": h["url"], "content_type": "json", "insecure_ssl": "0"}
                if secret:
                    conf["secret"] = secret
                _gh("-X", "POST", f"repos/{repo}/hooks", input_json={"name": "web", "active": True, "events": h.get("ereignisse", ["push"]), "config": conf})
    _try(rep, "Webhooks", apply_hooks)


# --- Pages -----------------------------------------------------------------------------------------------------

def pages(cfg: dict, repo: str, rep) -> None:
    p = cfg.get("pages", {})
    if not p.get("aktiv", False) or release.pages_ordner_problem(cfg):   # Ordner «docs» (#221): apply_files meldet es
        return

    def apply_pages():
        r = subprocess.run(["gh", "api", f"repos/{repo}/pages", "--silent"], capture_output=True, text=True, encoding="utf-8")
        if r.returncode == 0:
            return
        rep.do("GitHub Pages eingeschaltet (Quelle: GitHub Actions)")
        if not rep.dry:
            _gh("-X", "POST", f"repos/{repo}/pages", input_json={"build_type": "workflow"})
    _try(rep, "GitHub Pages (in privaten Repositorys nur mit kostenpflichtigem Plan)", apply_pages)


# --- Advanced Security -----------------------------------------------------------------------------------------

def codeql_workflow(cfg: dict, public: bool, root: Path | None) -> bool:
    """Übernimmt der Workflow codeql-erweitert.yml das Code Scanning (Funde als Issues)? Dann darf das
    Standard-Setup nicht eingeschaltet sein – GitHub lehnt sonst die Ergebnisse des Workflows ab."""
    mode = cfg.get("codeql", {}).get("workflow", "auto")
    if mode is True:
        return True
    if mode is not True and mode != "auto":
        return False
    if not _auto(cfg.get("sicherheit", {}).get("code_scanning", "auto"), public, True, False):
        return False
    folder = (root or Path(".")) / ".github" / "workflows"
    if not (folder / "codeql-erweitert.yml").exists():
        return False
    return not any("github/codeql-action/analyze" in p.read_text(encoding="utf-8", errors="replace")
                   for p in folder.glob("*.y*ml") if p.name != "codeql-erweitert.yml")


def eigene_codeql_workflows(root: Path | None) -> list[str]:
    """Workflows ausser «CodeQL erweitert», die CodeQL selbst ausführen (erweiterte Einrichtung)."""
    folder = (root or Path(".")) / ".github" / "workflows"
    return [p.name for p in sorted(folder.glob("*.y*ml")) if folder.exists() and p.name != "codeql-erweitert.yml"
            and "github/codeql-action/analyze" in p.read_text(encoding="utf-8", errors="replace")]


def security(cfg: dict, repo: str, rep, public: bool, current: dict, root: Path | None = None) -> None:
    s = cfg.get("sicherheit", {})

    if s.get("dependabot_warnungen", True):
        def alerts():
            r = subprocess.run(["gh", "api", f"repos/{repo}/vulnerability-alerts", "--silent"], capture_output=True, text=True, encoding="utf-8")
            if r.returncode != 0:
                rep.do("Dependabot-Warnungen eingeschaltet")
                if not rep.dry:
                    _gh("-X", "PUT", f"repos/{repo}/vulnerability-alerts")
        _try(rep, "Dependabot-Warnungen", alerts)

    if s.get("dependabot_sicherheitsupdates", True):
        def fixes():
            cur = _gh(f"repos/{repo}/automated-security-fixes")
            if not cur.get("enabled"):
                rep.do("Dependabot-Sicherheitsupdates eingeschaltet")
                if not rep.dry:
                    _gh("-X", "PUT", f"repos/{repo}/automated-security-fixes")
        _try(rep, "Dependabot-Sicherheitsupdates", fixes)

    if codeql_workflow(cfg, public, root):
        def codeql_off():
            cur = _gh(f"repos/{repo}/code-scanning/default-setup")
            if cur.get("state") == "configured":
                rep.do("Code Scanning: Standard-Setup ausgeschaltet – der Workflow «CodeQL erweitert» übernimmt (Funde als Issues)")
                if not rep.dry:
                    _gh("-X", "PATCH", f"repos/{repo}/code-scanning/default-setup", input_json={"state": "not-configured"})
        _try(rep, "Code Scanning (Workflow «CodeQL erweitert»)", codeql_off)
    elif _auto(s.get("code_scanning", "auto"), public, True, False) and eigene_codeql_workflows(root):
        rep.warn("Code Scanning: Standard-Setup bleibt aus – eigener CodeQL-Workflow ("
                 + ", ".join(eigene_codeql_workflows(root)) + "); beides zusammen geht nicht (#92)")
    elif _auto(s.get("code_scanning", "auto"), public, True, False):
        def codeql():
            cur = _gh(f"repos/{repo}/code-scanning/default-setup")
            if cur.get("state") != "configured":
                rep.do("Code Scanning (CodeQL, Standard-Setup) eingeschaltet")
                if not rep.dry:
                    _gh("-X", "PATCH", f"repos/{repo}/code-scanning/default-setup", input_json={"state": "configured", "query_suite": "default"})
        _try(rep, "Code Scanning (privat nur mit GitHub Advanced Security)", codeql)

    if public and s.get("private_meldungen", True):
        def pvr():
            cur = _gh(f"repos/{repo}/private-vulnerability-reporting")
            if not cur.get("enabled"):
                rep.do("Private Sicherheitsmeldungen («Report a vulnerability») eingeschaltet")
                if not rep.dry:
                    _gh("-X", "PUT", f"repos/{repo}/private-vulnerability-reporting")
        _try(rep, "Private Sicherheitsmeldungen", pvr)


# --- Deploy-Keys -----------------------------------------------------------------------------------------------

def deploy_keys(cfg: dict, repo: str, rep, root: Path) -> list[str]:
    """Vorgesehene Deploy-Keys: mit öffentlichem Schlüssel (Datei) anlegen, sonst als offener Punkt melden."""
    todo = []
    keys = cfg.get("deploy_keys", [])
    if not keys:
        return todo
    try:
        existing = {k["title"] for k in _gh(f"repos/{repo}/keys") or []}
    except RuntimeError as e:
        rep.warn(f"Deploy-Keys nicht lesbar ({e})")
        return todo
    for k in keys:
        if k["titel"] in existing:
            continue
        pub = k.get("oeffentlicher_schluessel", "")
        pub = os.path.expanduser(pub) if pub else ""
        path = (root / pub) if pub and not os.path.isabs(pub) else Path(pub) if pub else None
        if path and path.exists():
            rep.do(f"Deploy-Key «{k['titel']}» ({'nur lesen' if k.get('nur_lesen', True) else 'schreiben'}) angelegt")
            if not rep.dry:
                _gh("-X", "POST", f"repos/{repo}/keys", input_json={"title": k["titel"], "key": path.read_text().strip(), "read_only": bool(k.get("nur_lesen", True))})
        else:
            slug = dateiname(k["titel"])
            todo.append(f"Deploy-Key «{k['titel']}» ({k.get('zweck', '')}): ssh-keygen -t ed25519 -N '' -C '{repo} {k['titel']}' -f ~/.ssh/{slug} "
                        f"→ öffentlichen Teil eintragen: gh repo deploy-key add ~/.ssh/{slug}.pub -R {repo} -t '{k['titel']}'"
                        + ("" if k.get("nur_lesen", True) else " -w") + " (privaten Teil nur dort hinterlegen, wo er gebraucht wird)")
    return todo


# --- Secrets und Variablen -------------------------------------------------------------------------------------

GEHEIM_MUSTER = re.compile(r"TOKEN|KEY|SECRET|PASSWORD|PASSWORT|PASSWD|CREDENTIAL", re.IGNORECASE)


def geheimer_name(name: str) -> bool:
    """Name nach üblichem Geheimnis-Muster (#193): solche Werte gehören in ein Secret, nie in blueprint.toml."""
    return bool(GEHEIM_MUSTER.search(name or ""))


def variable_aktion(wert: str, vorhanden: dict[str, str], name: str) -> str:
    """«anlegen», «aendern» oder «" (unverändert) für eine Variable aus blueprint.toml (#193)."""
    if name not in vorhanden:
        return "anlegen"
    return "aendern" if vorhanden[name] != wert else ""


def variables(cfg: dict, repo: str, rep) -> None:
    """[[variablen]] anlegen und nachführen (#193). Nur nicht geheime Werte; Namen nach Geheimnis-Muster werden
    abgelehnt. Variablen, die nicht in der Liste stehen, bleiben unberührt (kein Löschen). Token-Recht: «Variables»
    (Repository) bzw. «Environments» (Umgebung): Read and write."""
    for v in cfg.get("variablen", []):
        scope = v.get("bereich", "actions")
        name = str(v.get("name", "")).strip()
        if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", name) or name.upper().startswith("GITHUB_"):
            rep.warn(f"Variable «{name}» ({scope}): ungültiger Name – Buchstaben, Ziffern und _, nicht GITHUB_…")
            continue
        if geheimer_name(name):
            rep.warn(f"Variable {name} ({scope}) abgelehnt: Der Name sieht nach einem Geheimnis aus – als [[secrets]] "
                     "eintragen, der Wert gehört nie in .github/blueprint.toml")
            continue
        if not str(v.get("wert", "")).strip():
            rep.warn(f"Variable {name} ({scope}) ohne Wert – in .github/blueprint.toml eintragen, dann erneut anwenden")
            continue

        def apply_var(v=v, scope=scope, name=name):
            base = f"repos/{repo}/environments/{quote(scope.split(':', 1)[1])}/variables" if scope.startswith("umgebung:") else f"repos/{repo}/actions/variables"
            vorhanden = {x["name"]: str(x.get("value", "")) for x in (_gh(f"{base}?per_page=100") or {}).get("variables", [])}
            wert = str(v.get("wert", ""))
            aktion = variable_aktion(wert, vorhanden, name)
            if aktion == "anlegen":
                rep.do(f"Variable {name} ({scope}) = «{wert}»")
                if not rep.dry:
                    _gh("-X", "POST", base, input_json={"name": name, "value": wert})
            elif aktion == "aendern":
                rep.do(f"Variable {name} ({scope}): «{vorhanden[name]}» → «{wert}»")
                if not rep.dry:
                    _gh("-X", "PATCH", f"{base}/{quote(name)}", input_json={"name": name, "value": wert})
        _try(rep, f"Variable {name}", apply_var)


def secrets(cfg: dict, repo: str, rep) -> list[str]:
    todo = []
    placeholder = bool(cfg.get("secrets_einstellungen", {}).get("platzhalter", False))
    wanted = list(cfg.get("secrets", []))
    if cfg.get("release_dateien", {}).get("virustotal", False) and not any(x.get("name") == "VIRUSTOTAL_API_KEY" for x in wanted):
        wanted.append({"name": "VIRUSTOTAL_API_KEY", "bereich": "actions",
                       "beschreibung": "API-Schlüssel von virustotal.com (kostenloses Konto) für die Prüfung der Release-Dateien"})
    for s in wanted:
        scope = s.get("bereich", "actions")
        name = s["name"]
        if scope.startswith("umgebung:"):
            env = scope.split(":", 1)[1]
            list_path, args = f"repos/{repo}/environments/{quote(env)}/secrets", ["--env", env]
        elif scope == "agents":
            list_path, args = f"repos/{repo}/environments/copilot/secrets", ["--env", "copilot"]
        else:
            list_path = f"repos/{repo}/{ {'actions': 'actions', 'codespaces': 'codespaces', 'dependabot': 'dependabot'}.get(scope, 'actions') }/secrets"
            args = ["--app", scope if scope in ("actions", "codespaces", "dependabot") else "actions"]
        try:
            names = {x["name"] for x in (_gh(f"{list_path}?per_page=100") or {}).get("secrets", [])}
        except RuntimeError as e:
            rep.warn(f"Secrets {scope} nicht lesbar ({str(e)[:120]})")
            continue
        if name in names:
            continue
        von_hand = bool(s.get("nur_von_hand"))          # z. B. KOMODO_WEBHOOK_SECRET (#155): nie Platzhalter
        value = "" if von_hand else os.environ.get(name, "")
        cmd = ["gh", "secret", "set", name, "-R", repo, *args]
        if value or (placeholder and not von_hand):
            rep.do(f"Secret {name} ({scope}) " + ("aus Umgebungsvariable gesetzt" if value else f"mit Platzhalter «{PLACEHOLDER}» angelegt – bitte ersetzen"))
            if not rep.dry:
                r = subprocess.run([*cmd, "--body", value or PLACEHOLDER], capture_output=True, text=True, encoding="utf-8")
                if r.returncode != 0:
                    rep.warn(f"Secret {name}: {r.stderr.strip()[:160]}")
        if not value:
            todo.append(f"Secret {name} ({scope}{', ' + s['beschreibung'] if s.get('beschreibung') else ''}): {' '.join(cmd)}  (Wert wird abgefragt)")
    return todo


def mit_test_ausrollen(cfg: dict) -> dict:
    """[test_ausrollen] aktiv (#155): Umgebung «test» (nur main), Variablen KOMODO_URL, KOMODO_TEST_STACKS und
    KOMODO_BRANCH sowie das Secret KOMODO_WEBHOOK_SECRET (nur von Hand) zur Konfiguration hinzufügen."""
    t = cfg.get("test_ausrollen", {})
    if not t.get("aktiv", False):
        return cfg
    cfg = dict(cfg)
    names = cfg.get("betrieb", {}).get("umgebungen")
    if names is not None and "test" not in names:
        cfg["betrieb"] = {**cfg.get("betrieb", {}), "umgebungen": [*names, "test"]}
    elif names is None and not any(e.get("name") == "test" for e in cfg.get("umgebungen", [])):
        cfg["umgebungen"] = [*cfg.get("umgebungen", []), {"name": "test", **ENV_DEFAULTS["test"]}]
    stacks = t.get("stacks", [])
    stacks = ",".join([stacks] if isinstance(stacks, str) else stacks)
    eigene = {v.get("name") for v in cfg.get("variablen", [])}
    neu = [{"name": n, "wert": w, "bereich": "umgebung:test"} for n, w in
           (("KOMODO_URL", t.get("url", "")), ("KOMODO_TEST_STACKS", stacks), ("KOMODO_BRANCH", t.get("branch", "main")))
           if n not in eigene]
    cfg["variablen"] = [*cfg.get("variablen", []), *neu]
    if not any(x.get("name") == "KOMODO_WEBHOOK_SECRET" for x in cfg.get("secrets", [])):
        cfg["secrets"] = [*cfg.get("secrets", []), {"name": "KOMODO_WEBHOOK_SECRET", "bereich": "umgebung:test", "nur_von_hand": True,
                          "beschreibung": "Webhook-Secret der Test-Stacks in Komodo, nur von der Eigentümerin bzw. dem Eigentümer"}]
    return cfg


def apply_advanced(cfg: dict, repo: str, rep, public: bool, current: dict, root: Path, ohne_pages: bool = False) -> list[str]:
    cfg = mit_test_ausrollen(cfg)
    owner_id = (current.get("owner") or {}).get("id")
    actions(cfg, repo, rep, public, root)
    environments(cfg, repo, rep, owner_id)
    webhooks(cfg, repo, rep)
    if not ohne_pages:
        pages(cfg, repo, rep)
    security(cfg, repo, rep, public, current, root)
    variables(cfg, repo, rep)
    todo = secrets(cfg, repo, rep)
    todo += deploy_keys(cfg, repo, rep, root)
    return todo
