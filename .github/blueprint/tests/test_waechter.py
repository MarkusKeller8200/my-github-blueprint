"""Tests des Wächters (#247): echte Git-Repositorys, Docker und GitHub nachgestellt."""
from __future__ import annotations

import contextlib
import io
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "waechter"))
import waechter as w  # noqa: E402

REPO = "konto/Modul"
# schreibt jeden Aufruf auf; «kaputt» bzw. «krank» im Stand lassen Build bzw. Start scheitern
LOKAL = """#!/usr/bin/env bash
echo "$1 $(cat inhalt) $(cat docker/.env 2>/dev/null)" >> "$AUFRUFE"
grep -q kaputt inhalt && { echo "[Fehler] Bauen fehlgeschlagen" >&2; exit 1; }
[ "$1" = --nur-bauen ] && exit 0
grep -q krank inhalt && { echo "[Fehler] nicht gesund" >&2; exit 1; }
echo "Bereit: http://localhost:8090 (Stand $(git rev-parse --short HEAD))"
"""


class Docker:
    """Volumes als dict Name → Inhalt."""
    def __init__(self):
        self.v, self.an, self.gestartet = {"modul_db": "main"}, True, []

    def bereit(self):
        return self.an

    def volumes(self, projekt, weitere):
        return sorted(n for n in self.v if n.startswith(projekt + "_"))

    def anhalten(self, projekt, volumes):
        return ["c1"]

    def starten(self, container):
        self.gestartet += container

    def vorhanden(self, volumes):
        return set(volumes) <= set(self.v)

    def kopieren(self, von, nach):
        self.v[nach] = self.v[von]

    def leeren(self, volume):
        self.v[volume] = ""

    def loeschen(self, volumes):
        for n in volumes:
            self.v.pop(n, None)


class GitHub:
    token = "x"

    def __init__(self):
        self.prs, self.fehler = [], None

    def markierte(self, repo, label):
        if self.fehler:
            raise w.Spaeter(self.fehler)
        return list(self.prs)


class WaechterTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = Path(tmp.name)
        self.quelle = self.tmp / "github" / "konto" / "Modul.git"
        (self.quelle / "docker").mkdir(parents=True)
        self.git("init", "-q", "-b", "main")
        (self.quelle / "docker/lokal.sh").write_text(LOKAL, encoding="utf-8")
        (self.quelle / ".github").mkdir()
        (self.quelle / ".github/blueprint.toml").write_text('[lokal]\nprojekt = "modul"\ndateien = ["docker/.env"]\n')
        (self.quelle / ".gitignore").write_text("docker/.env\n")
        self.push("main", "eins")
        arbeit = self.tmp / "arbeit" / "docker"
        arbeit.mkdir(parents=True)
        (arbeit / ".env").write_text("PORT=1")
        self.ordner = self.tmp / "daten"
        self.ordner.mkdir()
        (self.ordner / "waechter.toml").write_text(f"[[modul]]\nrepo = '{REPO}'\narbeitsordner = '{arbeit.parent}'\n")
        alt, w.GIT_BASIS = w.GIT_BASIS, (self.tmp / "github").as_uri()
        self.addCleanup(setattr, w, "GIT_BASIS", alt)
        os.environ["AUFRUFE"] = str(self.tmp / "aufrufe")
        self.addCleanup(os.environ.pop, "AUFRUFE")
        self.docker, self.github, self.hinweise = Docker(), GitHub(), []
        self.neu()

    def neu(self):
        self.w = w.Waechter(self.ordner, self.github, self.docker, lambda *a: self.hinweise.append(a))

    def git(self, *args):
        return subprocess.run(["git", "-c", "user.name=T", "-c", "user.email=t@example.org", "-C", str(self.quelle), *args],
                              check=True, capture_output=True, text=True).stdout.strip()

    def push(self, branch, inhalt):
        if branch != "main":
            self.git("checkout", "-q", "-B", branch)
        (self.quelle / "inhalt").write_text(inhalt)
        self.git("add", "-A")
        self.git("commit", "-qm", inhalt)
        commit = self.git("rev-parse", "HEAD")
        self.git("checkout", "-q", "main")
        return commit

    def runde(self):
        """→ Aufrufe von docker/lokal.sh in dieser Runde"""
        datei = Path(os.environ["AUFRUFE"])
        datei.write_text("")
        with contextlib.redirect_stdout(io.StringIO()) as aus:
            self.w.runde()
        self.assertNotIn("Traceback", aus.getvalue())
        return datei.read_text().splitlines()

    def test_main_folgt_dem_neusten_stand(self):
        self.assertEqual(self.runde(), ["--ohne-pull eins PORT=1"])
        self.assertEqual(self.runde(), [], "gleicher Stand wird nicht nochmals gebaut")
        self.push("main", "zwei")
        commit = self.push("main", "drei")
        self.assertEqual(self.runde(), ["--ohne-pull drei PORT=1"], "nur der neuste Stand")
        self.assertEqual(self.hinweise[-1], (f"Modul: main {commit[:7]} läuft", "drei", "http://localhost:8090"))
        self.neu()
        self.assertEqual(self.runde(), [], "Stand überlebt den Neustart")

    def test_pr_mit_sicherung_und_zurueck(self):
        self.runde()
        self.push("thema", "pr")
        self.github.prs = [{"nr": 5, "branch": "thema"}]
        self.assertEqual([z.split()[0] for z in self.runde()], ["--nur-bauen", "--ohne-pull"])
        self.assertEqual(self.docker.v["waechter-main-modul_db"], "main")
        self.docker.v.update({"modul_db": "vom PR", "modul_neu": "vom PR"})
        self.push("thema", "pr2")
        self.assertEqual(self.runde(), ["--ohne-pull pr2 PORT=1"], "gleicher PR: Daten bleiben")
        self.assertEqual(self.docker.v["modul_db"], "vom PR")
        self.push("main", "main2")
        self.assertEqual(self.runde(), [], "main wartet, solange das Label gilt")
        self.push("anderer", "pr3")
        self.github.prs = [{"nr": 6, "branch": "anderer"}]
        self.runde()
        self.assertEqual(self.docker.v["modul_db"], "main", "auch der nächste PR beginnt mit dem Stand von main")
        self.docker.v["modul_db"] = "vom PR"
        self.github.prs = []
        self.assertEqual(self.runde()[-1], "--ohne-pull main2 PORT=1")
        self.assertEqual(self.docker.v, {"modul_db": "main", "modul_neu": ""}, "Sicherung aufgeräumt")

    def test_fehlgeschlagener_build_laesst_daten_und_container(self):
        self.runde()
        self.push("thema", "kaputt")
        self.github.prs = [{"nr": 5, "branch": "thema"}]
        self.assertEqual(self.runde(), ["--nur-bauen kaputt PORT=1"])
        self.assertEqual(self.docker.v, {"modul_db": "main"})
        self.assertIn("fehlgeschlagen", self.hinweise[-1][0])
        self.assertIn("Bauen fehlgeschlagen", self.hinweise[-1][1])
        self.assertEqual(self.runde(), [], "nicht endlos wiederholen")
        (self.ordner / "nochmals" / "Modul").touch()
        self.assertEqual(len(self.runde()), 1)
        self.assertIn("Fehler bei PR 5", w.status_text(self.w))

    def test_pr_startet_nicht_main_kommt_mit_eigenen_daten_zurueck(self):
        self.runde()
        self.push("thema", "krank")
        self.github.prs = [{"nr": 5, "branch": "thema"}]
        self.runde()
        self.docker.v["modul_db"] = "halb migriert"
        self.github.prs = []
        self.assertEqual(self.runde()[-1], "--ohne-pull eins PORT=1")
        self.assertEqual(self.docker.v, {"modul_db": "main"})

    def test_abbruch_beim_sichern(self):
        self.runde()
        self.push("thema", "pr")
        self.github.prs = [{"nr": 5, "branch": "thema"}]
        def voll(von, nach):
            raise w.Fehlschlag("kein Platz")
        self.docker.kopieren = voll
        self.runde()
        self.assertEqual(self.docker.gestartet, ["c1"], "angehaltene Container laufen wieder")
        self.assertEqual(self.w.stand["Modul"].get("daten", "main"), "main")

    def test_sicherung_fehlt(self):
        self.runde()
        self.push("thema", "pr")
        self.github.prs = [{"nr": 5, "branch": "thema"}]
        self.runde()
        self.docker.v = {"modul_db": "vom PR"}
        self.github.prs = []
        self.runde()
        self.assertEqual(self.docker.v["modul_db"], "vom PR", "nie mit leerer Sicherung überschreiben")
        self.assertTrue(any("Sicherung fehlt" in h[0] for h in self.hinweise))

    def test_netz_docker_und_anhalten(self):
        self.runde()
        self.push("thema", "pr")
        self.github.prs = [{"nr": 5, "branch": "thema"}]
        self.runde()
        self.github.fehler = "offline"
        commit = self.push("thema", "pr2")
        self.assertEqual(self.runde(), ["--ohne-pull pr2 PORT=1"], "ohne API bleibt der bisherige PR")
        self.assertEqual(self.w.stand["Modul"]["laeuft"]["commit"], commit)
        self.push("thema", "pr3")
        self.docker.an = False
        self.assertEqual(self.runde(), [])
        self.assertIsNone(self.w.stand["Modul"]["fehler"], "Docker aus ist kein Fehler des Standes")
        self.docker.an = True
        (self.ordner / "anhalten" / "Modul").touch()
        self.assertEqual(self.runde(), [])
        (self.ordner / "anhalten" / "Modul").unlink()
        self.assertEqual(len(self.runde()), 1)

    def test_dateien_nur_aus_dem_arbeitsordner(self):
        with self.assertRaises(w.Fehlschlag):
            self.w.dateien_uebernehmen({"arbeitsordner": str(self.tmp / "arbeit")}, self.tmp / "klon", ["../github/x"])

    def test_auswahl_ohne_forks(self):
        pr = lambda nr, repo, label="dev-pc": {"number": nr, "labels": [{"name": label}],
                                               "head": {"ref": f"b{nr}", "repo": repo and {"full_name": repo}}}
        prs = [pr(1, "fremd/Modul"), pr(2, None), pr(3, "Konto/modul"), pr(4, REPO, "anderes")]
        self.assertEqual(w.auswahl(prs, REPO, "dev-pc"), [{"nr": 3, "branch": "b3"}])

    def test_zuletzt_markierter_und_etag(self):
        pr = lambda nr: {"number": nr, "labels": [{"name": "dev-pc"}], "head": {"ref": f"b{nr}", "repo": {"full_name": REPO}}}
        ereignis = lambda zeit: {"event": "labeled", "label": {"name": "dev-pc"}, "created_at": zeit}
        gh = w.GitHub("x")
        def holen(pfad, etag=""):
            if "/events" in pfad:
                return [ereignis("2026-01-03" if "/1/" in pfad else "2026-01-02")], ""
            return (None, etag) if etag else ([pr(2), pr(1)], "e1")
        gh.holen = holen
        self.assertEqual([p["nr"] for p in gh.markierte(REPO, "dev-pc")], [1, 2])
        self.assertIsNone(gh.markierte(REPO, "dev-pc"), "unverändert")

    def test_fehlerhafte_einstellungen(self):
        self.runde()
        (self.ordner / "waechter.toml").write_text("[[modul]\n")
        self.push("main", "zwei")
        self.assertEqual(len(self.runde()), 1, "letzter guter Stand gilt weiter")
        self.runde()
        self.assertEqual(sum("Einstellungen" in h[0] for h in self.hinweise), 1, "nur einmal melden")

    def test_stand_ist_lesbar(self):
        self.runde()
        self.assertEqual(json.loads((self.ordner / "stand.json").read_text(encoding="utf-8"))["Modul"]["laeuft"]["quelle"], "main")


if __name__ == "__main__":
    unittest.main()
