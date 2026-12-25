#!/usr/bin/env python3
"""Wächter: rollt Zwischenstände der Module automatisch im lokalen Docker aus (#247). Anleitung: waechter/README.md

    python waechter.py start              läuft, bis «beenden» kommt (startet sonst mit der Windows-Anmeldung)
    python waechter.py einmal             eine Runde, dann Schluss
    python waechter.py status             was läuft, was ist angehalten, was ist fehlgeschlagen
    python waechter.py anhalten MODUL     Modul nicht mehr ausrollen; «weiter MODUL» hebt es auf
    python waechter.py nochmals MODUL     denselben Stand noch einmal bauen, z. B. nach einem Fehler
    python waechter.py beenden            laufenden Wächter beenden (ein begonnener Build läuft fertig)

Fragt GitHub nur ab und öffnet nichts nach aussen. Gebaut wird in eigenen Klonen über den einheitlichen Einstieg
docker/lokal.sh (#246). Standard ist main; ein offener PR mit dem Label «dev-pc» übernimmt den Container, solange er es
trägt. Vor dem Wechsel zu einem PR werden die Docker-Volumes gesichert und danach zurückgeholt. Nur Branches aus dem
eigenen Repository, nie aus Forks. Nur Standardbibliothek, Python 3.11+.
"""
from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import signal
import subprocess
import sys
import time
import tomllib
import traceback
import urllib.error
import urllib.request
from pathlib import Path

WINDOWS = os.name == "nt"
GIT_BASIS = "https://github.com"
API = "https://api.github.com"
# kopiert nur Dateien zwischen Volumes; fest auf einen Stand gepinnt
KOPIER_IMAGE = "alpine:3.22@sha256:49340b346798875b5592e5d420241f2f9cfba5f47e62ebb1446a1b34734e898f"
BUILD_MINUTEN = 40
MAIN = "main"
FERTIG = re.compile(r"^Bereit: (\S+) \(Stand ([0-9a-f]+)\)\s*$")


class Fehlschlag(Exception):
    """Dieser Stand lässt sich nicht ausrollen: melden und auf den nächsten Commit warten."""


class Spaeter(Exception):
    """Vorübergehend (kein Netz, Docker aus): in der nächsten Runde wieder versuchen."""


def standard_ordner() -> Path:
    if os.environ.get("WAECHTER_ORDNER"):
        return Path(os.environ["WAECHTER_ORDNER"])
    basis = os.environ.get("LOCALAPPDATA") if WINDOWS else None
    return (Path(basis) if basis else Path.home() / ".local" / "share") / "dev-pc-waechter"


def befehl(args: list[str], cwd: Path | None = None, timeout: float = 120, protokoll: Path | None = None,
           env: dict | None = None) -> tuple[int, str]:
    """Befehl ohne Fenster und ohne Rückfrage ausführen → (Rückgabewert, Ausgabe). Bei Zeitüberschreitung werden auch
    die Kindprozesse beendet."""
    umgebung = {**os.environ, "GIT_TERMINAL_PROMPT": "0", "GCM_INTERACTIVE": "never", **(env or {})}
    extra = {"creationflags": subprocess.CREATE_NO_WINDOW} if WINDOWS else {"start_new_session": True}
    ziel = open(protokoll, "ab") if protokoll else subprocess.PIPE
    ab = protokoll.stat().st_size if protokoll else 0
    try:
        p = subprocess.Popen(args, cwd=cwd, stdin=subprocess.DEVNULL, stdout=ziel, stderr=subprocess.STDOUT,
                             env=umgebung, **extra)
        try:
            roh, _ = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            if WINDOWS:
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(p.pid)], capture_output=True, **extra)
            else:
                os.killpg(p.pid, signal.SIGKILL)
            p.communicate()
            return 124, f"[Fehler] Nach {timeout / 60:.0f} Minuten abgebrochen"
    except FileNotFoundError:
        return 127, f"[Fehler] {args[0]} nicht gefunden"
    finally:
        if protokoll:
            ziel.close()
    if protokoll:
        with open(protokoll, "rb") as fh:
            fh.seek(ab)
            roh = fh.read()
    return p.returncode, (roh or b"").decode("utf-8", "replace")


def git_bash() -> str:
    """Unter Windows die Bash von Git für Windows; «bash» allein wäre dort oft WSL."""
    if not WINDOWS:
        return "bash"
    rc, pfad = befehl(["git", "--exec-path"])
    bash = Path(pfad.strip()).parents[2] / "bin" / "bash.exe" if rc == 0 else None
    if not bash or not bash.exists():
        raise Fehlschlag("Git Bash fehlt, bitte Git für Windows installieren")
    return str(bash)


# --- Windows-Hinweis -----------------------------------------------------------------------------------------------

HINWEIS_PS = r"""
$ErrorActionPreference = 'Stop'
[void][Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime]
$xml = [Windows.UI.Notifications.ToastNotificationManager]::GetTemplateContent([Windows.UI.Notifications.ToastTemplateType]::ToastText02)
$zeilen = $xml.GetElementsByTagName('text')
[void]$zeilen.Item(0).AppendChild($xml.CreateTextNode($env:WAECHTER_TITEL))
[void]$zeilen.Item(1).AppendChild($xml.CreateTextNode($env:WAECHTER_TEXT))
if ($env:WAECHTER_ZIEL) {
    $xml.DocumentElement.SetAttribute('activationType', 'protocol')
    $xml.DocumentElement.SetAttribute('launch', $env:WAECHTER_ZIEL)
}
$app = '{1AC14E77-02E7-4E5D-B744-2EB1AE5198B7}\WindowsPowerShell\v1.0\powershell.exe'
[Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier($app).Show([Windows.UI.Notifications.ToastNotification]::new($xml))
"""


def windows_hinweis(titel: str, text: str, ziel: str = "") -> None:
    """Texte gehen über Umgebungsvariablen und als Textknoten hinein, nie als Code (Commit-Titel sind fremder Text)."""
    if WINDOWS:
        befehl(["powershell.exe", "-NoProfile", "-NonInteractive", "-Command", HINWEIS_PS], timeout=30,
               env={"WAECHTER_TITEL": titel, "WAECHTER_TEXT": text, "WAECHTER_ZIEL": ziel})


# --- GitHub -------------------------------------------------------------------------------------------------------

class GitHub:
    """Offene Pull Requests je Repository. Mit ETag: Unverändertes (304) zählt mit Token nicht zum API-Limit."""
    def __init__(self, token: str = ""):
        self.token = token
        self.etag: dict[str, str] = {}

    def holen(self, pfad: str, etag: str = ""):
        kopf = {"Accept": "application/vnd.github+json", "User-Agent": "dev-pc-waechter"}
        if self.token:
            kopf["Authorization"] = f"Bearer {self.token}"
        if etag:
            kopf["If-None-Match"] = etag
        try:
            with urllib.request.urlopen(urllib.request.Request(f"{API}/{pfad}", headers=kopf), timeout=20) as r:
                return json.load(r), r.headers.get("ETag", "")
        except urllib.error.HTTPError as e:
            if e.code == 304:
                return None, etag
            grund = {401: "Token ungültig oder abgelaufen", 403: "Zugriff verweigert oder API-Limit erreicht",
                     404: "Repository nicht gefunden oder kein Zugriff", 429: "API-Limit erreicht"}.get(e.code, "")
            raise Spaeter(f"GitHub HTTP {e.code} {grund}".strip()) from e
        except (OSError, ValueError) as e:
            raise Spaeter(f"GitHub nicht erreichbar ({e})") from e

    def markierte(self, repo: str, label: str) -> list[dict] | None:
        """Offene PRs mit Label, zuletzt markierter zuerst; None = unverändert seit der letzten Abfrage."""
        prs, etag = self.holen(f"repos/{repo}/pulls?state=open&sort=updated&direction=desc&per_page=100", self.etag.get(repo, ""))
        if prs is None:
            return None
        treffer = auswahl(prs, repo, label)
        if len(treffer) > 1:
            for t in treffer:
                t["seit"] = self.markiert_seit(repo, t["nr"], label)
            treffer.sort(key=lambda t: t["seit"], reverse=True)
        self.etag[repo] = etag                          # erst merken, wenn alles gelesen ist
        return treffer

    def markiert_seit(self, repo: str, nr: int, label: str) -> str:
        seit, seite = "", 1
        while True:
            daten, _ = self.holen(f"repos/{repo}/issues/{nr}/events?per_page=100&page={seite}")
            for e in daten:
                if e.get("event") == "labeled" and (e.get("label") or {}).get("name") == label:
                    seit = max(seit, e.get("created_at", ""))
            if len(daten) < 100:
                return seit
            seite += 1


def auswahl(prs: list[dict], repo: str, label: str) -> list[dict]:
    """PRs mit Label aus dem eigenen Repository. Forks zählen nie: Ihr Code läuft nicht auf dem Rechner."""
    return [{"nr": p["number"], "branch": p["head"]["ref"]} for p in prs
            if any(l.get("name") == label for l in p.get("labels", []))
            and ((p["head"].get("repo") or {}).get("full_name") or "").lower() == repo.lower()]


# --- Docker -------------------------------------------------------------------------------------------------------

class Docker:
    def __call__(self, *args: str, timeout: float = 120) -> str:
        rc, aus = befehl(["docker", *args], timeout=timeout)
        if rc:
            raise Fehlschlag(f"docker {args[0]} {args[1] if len(args) > 1 else ''}: {aus.strip()[-300:]}")
        return aus

    def bereit(self) -> bool:
        return befehl(["docker", "info"], timeout=30)[0] == 0

    def volumes(self, projekt: str, weitere: list[str]) -> list[str]:
        """Benannte Volumes des Compose-Projekts und die zusätzlich genannten, soweit vorhanden."""
        eigene = self("volume", "ls", "-q", "--filter", f"label=com.docker.compose.project={projekt}").split()
        alle = set(self("volume", "ls", "-q").split())
        return sorted({v for v in [*eigene, *weitere] if v in alle and not re.fullmatch(r"[0-9a-f]{64}", v)})

    def anhalten(self, projekt: str, volumes: list[str]) -> list[str]:
        laufend = set(self("ps", "-q", "--filter", f"label=com.docker.compose.project={projekt}").split())
        for v in volumes:
            laufend |= set(self("ps", "-q", "--filter", f"volume={v}").split())
        if laufend:
            self("stop", *sorted(laufend), timeout=180)
        return sorted(laufend)

    def starten(self, container: list[str]) -> None:
        if container:
            self("start", *container)

    def vorhanden(self, volumes: list[str]) -> bool:
        return set(volumes) <= set(self("volume", "ls", "-q").split())

    def kopieren(self, von: str, nach: str) -> None:
        self("run", "--rm", "--network", "none", "-v", f"{von}:/von:ro", "-v", f"{nach}:/nach", KOPIER_IMAGE, "sh", "-c",
             "find /nach -mindepth 1 -delete && cp -a /von/. /nach/", timeout=1800)

    def leeren(self, volume: str) -> None:
        self("run", "--rm", "--network", "none", "-v", f"{volume}:/nach", KOPIER_IMAGE, "find", "/nach", "-mindepth", "1",
             "-delete", timeout=600)

    def loeschen(self, volumes: list[str]) -> None:
        for v in volumes:
            befehl(["docker", "volume", "rm", v])


def sicherung_von(volume: str) -> str:
    return f"waechter-main-{volume}"


# --- Wächter ------------------------------------------------------------------------------------------------------

class Waechter:
    def __init__(self, ordner: Path, github: GitHub | None = None, docker: Docker | None = None, hinweis=windows_hinweis):
        self.ordner = ordner
        for unter in ("klone", "protokoll", "anhalten", "nochmals"):
            (ordner / unter).mkdir(parents=True, exist_ok=True)
        token = ordner / "token.txt"
        self.github = github or GitHub(token.read_text(encoding="utf-8-sig").strip() if token.exists() else "")
        self.docker = docker or Docker()
        self.hinweis = hinweis
        self.stand_datei = ordner / "stand.json"
        self.stand: dict[str, dict] = json.loads(self.stand_datei.read_text(encoding="utf-8")) if self.stand_datei.exists() else {}
        self.cfg: dict = {}
        self.naechste_abfrage: dict[str, float] = {}
        self.zuletzt: dict[str, str] = {}

    # Hilfen
    def log(self, text: str, einmal_fuer: str = "") -> bool:
        """Zeile ins Protokoll; mit «einmal_fuer» nur, wenn sich der Text für diesen Schlüssel geändert hat."""
        if einmal_fuer:
            if self.zuletzt.get(einmal_fuer) == text:
                return False
            self.zuletzt[einmal_fuer] = text
        datei = self.ordner / "protokoll" / "waechter.log"
        if datei.exists() and datei.stat().st_size > 1_000_000:
            datei.replace(datei.with_suffix(".alt.log"))
        zeile = f"{datetime.datetime.now():%Y-%m-%d %H:%M:%S}  {text}"
        with open(datei, "a", encoding="utf-8") as fh:
            fh.write(zeile + "\n")
        if sys.stdout:                                  # pythonw hat keine Konsole
            print(zeile, flush=True)
        return True

    def speichern(self) -> None:
        neu = self.stand_datei.with_suffix(".neu")
        neu.write_text(json.dumps(self.stand, ensure_ascii=False, indent=2), encoding="utf-8")
        neu.replace(self.stand_datei)

    def konfiguration(self) -> None:
        """Vor jeder Runde neu lesen; eine fehlerhafte Datei ändert nichts, der letzte gute Stand gilt weiter."""
        try:
            cfg = tomllib.loads((self.ordner / "waechter.toml").read_text(encoding="utf-8-sig"))
            for m in cfg.get("modul", []):
                if not re.fullmatch(r"[\w.-]+/[\w.-]+", str(m.get("repo", ""))):
                    raise ValueError(f"repo «{m.get('repo', '')}» ist nicht «konto/name»")
            self.cfg = cfg
            self.zuletzt.pop("cfg", None)
        except (OSError, ValueError) as e:
            if self.log(f"waechter.toml nicht lesbar: {e}", "cfg"):
                self.hinweis("Wächter: Einstellungen fehlerhaft", str(e))

    def module(self) -> list[dict]:
        return [{**m, "name": m["repo"].split("/")[1]} for m in self.cfg.get("modul", [])]

    def git(self, klon: Path, *args: str, timeout: float = 300) -> str:
        rc, aus = befehl(["git", "-C", str(klon), *args], timeout=timeout)
        if rc:
            raise Spaeter(f"git {args[0]}: {aus.strip()[-300:]}")
        return aus.strip()

    # Was soll laufen?
    def pr_aktualisieren(self, m: dict, st: dict) -> None:
        """Markierten PR nachführen. Ohne Token nur so oft, wie das Limit von 60 Abfragen je Stunde zulässt. Ist GitHub
        nicht erreichbar, bleibt der bisherige PR: Ein Netzausfall wechselt nie zurück auf main."""
        name = m["name"]
        if time.monotonic() < self.naechste_abfrage.get(name, 0):
            return
        pause = 0 if self.github.token else 75 * max(1, len(self.cfg.get("modul", [])))
        self.naechste_abfrage[name] = time.monotonic() + pause
        try:
            markiert = self.github.markierte(m["repo"], self.cfg.get("label", "dev-pc"))
        except Spaeter as e:
            if self.log(f"{name}: Pull Requests nicht lesbar – {e}", f"pr:{name}") and "401" in str(e):
                self.hinweis("Wächter: GitHub-Token", str(e))
            return
        self.zuletzt.pop(f"pr:{name}", None)
        if markiert is None:
            return
        if len(markiert) > 1:
            text = f"{name}: Label an {', '.join('#' + str(p['nr']) for p in markiert)}, es gilt der zuletzt markierte #{markiert[0]['nr']}"
            if self.log(text, f"mehrere:{name}"):
                self.hinweis(f"{name}: mehrere PRs markiert", f"Es gilt der zuletzt markierte PR #{markiert[0]['nr']}.")
        else:
            self.zuletzt.pop(f"mehrere:{name}", None)
        st["pr"] = markiert[0] if markiert else None
        self.speichern()

    def commit_von(self, repo: str, branch: str) -> str:
        rc, aus = befehl(["git", "ls-remote", f"{GIT_BASIS}/{repo}.git", f"refs/heads/{branch}"], timeout=60)
        if rc:
            raise Spaeter(f"GitHub nicht erreichbar: {aus.strip()[-200:]}")
        return aus.split()[0] if aus.strip() else ""

    def ziel(self, m: dict, st: dict) -> dict:
        pr = st.get("pr")
        if pr:
            commit = self.commit_von(m["repo"], pr["branch"])
            if commit:
                return {"quelle": f"PR {pr['nr']}", "branch": pr["branch"], "commit": commit}
            # Branch gelöscht (meist nach dem Merge), die Liste der PRs zieht gleich nach
        commit = self.commit_von(m["repo"], MAIN)
        if not commit:
            raise Spaeter("Branch main nicht gefunden")
        return {"quelle": MAIN, "branch": MAIN, "commit": commit}

    # Ausrollen
    def klon_vorbereiten(self, m: dict, ziel: dict) -> Path:
        """Eigener Klon auf genau diesem Commit. Ignorierte Dateien (z. B. Ausgaben des Containers) bleiben liegen."""
        klon = self.ordner / "klone" / m["name"]
        url = f"{GIT_BASIS}/{m['repo']}.git"
        if not (klon / ".git").exists():
            shutil.rmtree(klon, ignore_errors=True)
            rc, aus = befehl(["git", "-c", "core.autocrlf=false", "-c", "core.longpaths=true", "clone", "--no-checkout", url,
                              str(klon)], timeout=1800)
            if rc:
                raise Spaeter(f"Klonen: {aus.strip()[-300:]}")
            self.git(klon, "config", "core.autocrlf", "false")      # Shell-Skripte laufen im Linux-Container
            self.git(klon, "config", "core.longpaths", "true")
        self.git(klon, "fetch", "--force", "--tags", url, f"+refs/heads/{ziel['branch']}:refs/remotes/origin/{ziel['branch']}",
                 timeout=1800)
        self.git(klon, "checkout", "--force", "--detach", ziel["commit"])
        self.git(klon, "clean", "-fdq")
        return klon

    def dateien_uebernehmen(self, m: dict, klon: Path, dateien: list[str]) -> None:
        """Nicht versionierte Einstellungen (z. B. docker/.env) aus dem Arbeitsordner lesen; geschrieben wird dort nie."""
        if not m.get("arbeitsordner"):
            return
        quelle = Path(m["arbeitsordner"]).resolve()
        for rel in dateien:
            von, nach = (quelle / rel).resolve(), (klon / rel).resolve()
            if not von.is_relative_to(quelle) or not nach.is_relative_to(klon.resolve()):
                raise Fehlschlag(f"[lokal] dateien: «{rel}» liegt ausserhalb des Projekts")
            if von.is_file():
                nach.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(von, nach)

    def einstieg(self, m: dict, klon: Path, option: str) -> str:
        rc, aus = befehl([git_bash(), "docker/lokal.sh", option], cwd=klon, timeout=BUILD_MINUTEN * 60,
                         protokoll=self.protokoll(m))
        if rc:
            zeilen = [z.strip() for z in aus.splitlines() if z.strip()]
            grund = next((z for z in reversed(zeilen) if z.startswith("[Fehler]")), zeilen[-1] if zeilen else f"Rückgabewert {rc}")
            raise Fehlschlag(grund.removeprefix("[Fehler]").strip())
        adresse = next((t.group(1) for z in reversed(aus.splitlines()) if (t := FERTIG.match(z))), "")
        return adresse if adresse.startswith(("http://", "https://")) else ""

    def protokoll(self, m: dict) -> Path:
        return self.ordner / "protokoll" / f"{m['name']}.log"

    def daten_wechseln(self, m: dict, st: dict, ziel: dict, lokal: dict) -> None:
        """Entscheid 25.12.2026: Der Stand von main wird vor einem PR gesichert und danach zurückgeholt. «daten» im Stand
        sagt, wessen Daten in den Volumes liegen; es wechselt erst, wenn die Kopie vollständig ist. Ein Abbruch
        dazwischen wiederholt den Schritt."""
        projekt, weitere = str(lokal.get("projekt") or m["name"].lower()), list(lokal.get("volumes", []))
        volumes = self.docker.volumes(projekt, weitere)
        container = self.docker.anhalten(projekt, volumes)
        try:
            if st.get("daten", MAIN) == MAIN:
                for v in volumes:
                    self.docker.kopieren(v, sicherung_von(v))
                st["sicherung"] = volumes
                self.log(f"{m['name']}: Daten von main gesichert ({len(volumes)} Volumes)")
            else:
                gesichert = st.get("sicherung", [])
                if self.docker.vorhanden([sicherung_von(v) for v in gesichert]):
                    for v in gesichert:
                        self.docker.kopieren(sicherung_von(v), v)
                    for v in volumes:
                        if v not in gesichert:              # erst mit dem PR entstanden
                            self.docker.leeren(v)
                    self.log(f"{m['name']}: Daten von main zurückgeholt")
                else:
                    self.log(f"{m['name']}: Sicherung von main fehlt, die Daten aus {st['daten']} bleiben")
                    self.hinweis(f"{m['name']}: Sicherung fehlt", f"Die Daten aus {st['daten']} bleiben in der Datenbank.")
                    if ziel["quelle"] != MAIN:
                        for v in volumes:
                            self.docker.kopieren(v, sicherung_von(v))
                        st["sicherung"] = volumes
            st["daten"] = ziel["quelle"]
            self.speichern()
        except BaseException:
            self.docker.starten(container)
            raise

    def ausrollen(self, m: dict, st: dict, ziel: dict) -> None:
        name, kurz = m["name"], ziel["commit"][:7]
        prot = self.protokoll(m)
        if prot.exists():
            prot.replace(prot.with_suffix(".vorher.log"))
        prot.write_text(f"{name} · {ziel['quelle']} ({ziel['branch']}) · {ziel['commit']}\n", encoding="utf-8")
        beginn = time.monotonic()
        self.log(f"{name}: baue {ziel['quelle']} {kurz}")
        klon = self.klon_vorbereiten(m, ziel)
        titel = self.git(klon, "log", "-1", "--format=%s")
        try:
            if not (klon / "docker" / "lokal.sh").is_file():
                raise Fehlschlag("docker/lokal.sh fehlt, das Modul hat den einheitlichen Einstieg noch nicht")
            konfig = klon / ".github" / "blueprint.toml"
            try:
                lokal = tomllib.loads(konfig.read_text(encoding="utf-8")).get("lokal", {}) if konfig.is_file() else {}
            except ValueError as e:
                raise Fehlschlag(f".github/blueprint.toml nicht lesbar: {e}") from e
            self.dateien_uebernehmen(m, klon, list(lokal.get("dateien", [])))
            if st.get("daten", MAIN) != ziel["quelle"]:
                self.einstieg(m, klon, "--nur-bauen")       # Daten erst anfassen, wenn der Build gelungen ist
                self.daten_wechseln(m, st, ziel, lokal)
            adresse = self.einstieg(m, klon, "--ohne-pull")
        except Fehlschlag as e:
            st["fehler"] = {**ziel, "grund": str(e), "zeit": f"{datetime.datetime.now():%Y-%m-%d %H:%M}"}
            self.speichern()
            self.log(f"{name}: FEHLER {ziel['quelle']} {kurz}: {e}")
            self.hinweis(f"{name}: {ziel['quelle']} {kurz} fehlgeschlagen", str(e)[:200], prot.as_uri())
            return
        if ziel["quelle"] == MAIN and st.get("sicherung"):
            self.docker.loeschen([sicherung_von(v) for v in st["sicherung"]])
            st["sicherung"] = []
        st["laeuft"] = {**ziel, "adresse": adresse, "zeit": f"{datetime.datetime.now():%Y-%m-%d %H:%M}"}
        st["fehler"] = None
        self.speichern()
        self.log(f"{name}: läuft mit {ziel['quelle']} {kurz} nach {time.monotonic() - beginn:.0f} s {adresse}")
        self.hinweis(f"{name}: {ziel['quelle']} {kurz} läuft", titel[:200], adresse)

    def pruefen(self, m: dict) -> None:
        name = m["name"]
        if (self.ordner / "anhalten" / name).exists():
            return
        st = self.stand.setdefault(name, {})
        self.pr_aktualisieren(m, st)
        ziel = self.ziel(m, st)
        nochmals = self.ordner / "nochmals" / name
        gleich = lambda a: bool(a) and (a["quelle"], a["commit"]) == (ziel["quelle"], ziel["commit"])
        if not nochmals.exists() and (gleich(st.get("fehler")) or (gleich(st.get("laeuft")) and not st.get("fehler"))):
            return
        if not self.docker.bereit():
            raise Spaeter("Docker läuft nicht, der neue Stand wartet")
        nochmals.unlink(missing_ok=True)
        self.ausrollen(m, st, ziel)

    def runde(self) -> None:
        self.konfiguration()
        for m in self.module():
            if self.soll_enden():
                return
            try:
                self.pruefen(m)
                self.zuletzt.pop(f"runde:{m['name']}", None)
            except Spaeter as e:
                self.log(f"{m['name']}: {e}", f"runde:{m['name']}")
            except Exception:                           # ein Modul darf die anderen nicht aufhalten
                self.log(f"{m['name']}: unerwarteter Fehler\n{traceback.format_exc()}", f"runde:{m['name']}")

    def soll_enden(self) -> bool:
        return (self.ordner / "beenden").exists()

    def laufen(self) -> None:
        (self.ordner / "beenden").unlink(missing_ok=True)
        self.log("Wächter gestartet" + ("" if self.github.token else " (ohne Token: Labels nur alle paar Minuten)"))
        while not self.soll_enden():
            self.runde()
            ende = time.monotonic() + max(10, int(self.cfg.get("abstand_sekunden", 30)))
            while time.monotonic() < ende and not self.soll_enden():
                time.sleep(1)
        (self.ordner / "beenden").unlink(missing_ok=True)
        self.log("Wächter beendet")


def sperren(ordner: Path):
    """Nur ein Wächter gleichzeitig; das Betriebssystem gibt die Sperre auch nach einem Absturz frei."""
    fh = open(ordner / "sperre", "a+")
    try:
        if WINDOWS:
            import msvcrt
            fh.seek(0)
            msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(fh, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        fh.close()
        return None
    return fh


def status_text(w: Waechter) -> str:
    zeilen = []
    for m in w.module():
        st = w.stand.get(m["name"], {})
        l, f = st.get("laeuft"), st.get("fehler")
        zeile = f"{m['name']}: " + (f"{l['quelle']} {l['commit'][:7]} seit {l['zeit']} {l['adresse']}" if l else "noch nie ausgerollt")
        if (w.ordner / "anhalten" / m["name"]).exists():
            zeile += "  [angehalten]"
        if f:
            zeile += f"\n    Fehler bei {f['quelle']} {f['commit'][:7]} ({f['zeit']}): {f['grund']}\n    Protokoll: {w.protokoll(m)}"
        zeilen.append(zeile)
    return "\n".join(zeilen) or "Keine Module eingetragen."


def main(argv: list[str]) -> int:
    if sys.stdout and hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    aktion = argv[0] if argv else ""
    ordner = standard_ordner()
    if aktion in ("start", "einmal"):
        ordner.mkdir(parents=True, exist_ok=True)
        frist = time.monotonic() + 10                   # ein eben beendeter Wächter gibt die Sperre gleich frei
        while not (sperre := sperren(ordner)) and time.monotonic() < frist:
            time.sleep(1)
        if not sperre:
            print("Der Wächter läuft schon.") if sys.stdout else None
            return 0 if aktion == "start" else 1
        w = Waechter(ordner)
        w.laufen() if aktion == "start" else w.runde()
        return 0
    if aktion in ("status", "anhalten", "weiter", "nochmals", "beenden"):
        w = Waechter(ordner)
        w.konfiguration()
        if aktion == "status":
            print(status_text(w))
        elif aktion == "beenden":
            sperre = sperren(ordner)
            if sperre:
                print("Der Wächter läuft nicht.")
            else:
                (ordner / "beenden").touch()
                print("Der Wächter endet, sobald ein laufender Build fertig ist.")
        else:
            namen = {m["name"].lower(): m["name"] for m in w.module()}
            name = namen.get(argv[1].lower()) if len(argv) > 1 else None
            if not name:
                print("Modul angeben: " + ", ".join(namen.values()))
                return 2
            marke = ordner / ("nochmals" if aktion == "nochmals" else "anhalten") / name
            marke.unlink(missing_ok=True) if aktion == "weiter" else marke.touch()
            print(f"{name}: {aktion}")
        return 0
    print(__doc__)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
