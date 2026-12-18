# Übergabe an einen neuen Chat – my-github-blueprint

Stand: **2026-12-17 (19:00)** – finale Version 0.14.0 (Freigabe Markus 17.12.): #185, #187, #188 und #190–#195
getestet, abgehakt und geschlossen. Nach dem Release legt `release.yml` den nächsten Meilenstein an.
Am Ende jedes Chats bzw. Threads nachführen, in dem alles erledigt ist; danach wird er geschlossen.

## Nachtrag 17.12.2026 (19:00) – Version 0.14.0

- Inhalt (alle Status: Erledigt): #187 `issue-status.yml` führt Status-Labels nach Pull Requests nach (`Refs #n`
  geöffnet: `_1 bereit` → `_2 in Arbeit`; gemergt: `_2 in Arbeit` → `_3 Beta-Test`; `Teil von #n` bleibt; `triage`
  und Forks unberührt). #185 gemeinsame Skills nur bei gleichnamigem Blueprint-Skill im Projekt übersprungen. #188
  Pakete über npm. #190 `release.py` zählt offene Issues im Meilenstein selbst. #191 `release.py set` führt
  package-lock.json nach. #192 `ordner` je Paket. #193 `[[variablen]]` nachführen, geheime Namen abgelehnt. #194
  Konformität: Jobs ohne `timeout-minutes`. #195 nur gelesener Abschnitt, peerDependencies bleiben.
- Markus nahm #185, #188 und #190–#195 zusätzlich in 0.14.0 auf, damit nicht gleich wieder eine Version nötig ist.
  Wunsch: Nach erledigter Arbeit Issues immer selbst auf `_3 Beta-Test` stellen. Status: Erledigt.
- Erster echter Lauf der Label-Wechsel aus #187 beim nächsten PR mit `Refs #n` beobachten. Status: Offen.
- EduKSX-Registry PR 374 und EduKSX-Glossary PR 710 warten auf den Update-PR mit 0.14.0 (#188). Status: Offen.

## Nachtrag 18.12.2026 – CI sparsam, Stufe 1 (#201)

- Messung und Sparplan: `CI-VERBRAUCH.md` (PR #200). Entscheid Markus 18.12.: «Sparen auf GitHub, in Stufen»;
  Stufe 1 #201 (Blueprint), Stufe 2 #202 (Pilot Registry und Core), Stufe 3 #203 (übrige Repos, Ident, Operation).
- 0.15.0-beta.1: Entwürfe prüfen schnell, CodeQL nur bei Code, Baustein `nur-doku` mit `voll`, Konformitäts-Hinweis
  zu Push und `concurrency`. Status: Im Test (Testliste in #201).

## Nachtrag 18.12.2026 – CI-Verbrauch (Messung und Sparplan)

- Messung 04.–18.12.2026 über 10 Repos, Vollständiger Bericht im Projektordner (`ci-verbrauch/ci-verbrauch-vorschlag.md`), hier die Kurzfassung. Status: Erledigt.
- Befund: 9 von 10 Repos sind öffentlich, GitHub-Läufe dort ohne Minuten; nur MarKusSX-Operation ist privat (ca. 700
  abgerechnete Min, unter 2000). Gesamt rund 11 900 Min. Teuer: doppelte push+PR-Läufe (~2100 Min), CodeQL (~2100 Min),
  Registry `image` wiederholt `ci`. Status: Erledigt.
- Entscheid Markus 18.12.2026 (Kachel): «Sparen auf GitHub, in Stufen». Reihenfolge: wiederverwendbare Workflows im
  Blueprint, Pilot Registry und Core mit Messung nach 3 Tagen, dann übrige Repos. Lokaler Runner vorerst nicht
  (Fremd-PRs und Deploys dürften nie lokal laufen). Status: Offen.
- Wichtigste Sparhebel (Schätzung 40–55 %): Push nur auf main (~2100 Min), CodeQL nur bei Code, auf main und wöchentlich
  (~1200–1500), Doku-Pfadfilter, Entwürfe nur schnelle Tests, `image` ohne zweites `ci`, concurrency. Ident hat 105
  `startup_failure`. Status: Offen.
- Umsetzung braucht Issues mit `triage` und je eine Version für Änderungen, die in Projekte kommen. Status: In Arbeit
  (#201–#203, siehe Nachtrag oben).

## Start nächster Chat

**Zuerst lesen:** [README.md](README.md) → dieser Abschnitt → [CHANGELOG.md](CHANGELOG.md) (Abschnitt
«Unveröffentlicht») → [CHECKLISTE.md](CHECKLISTE.md).

**Stand Code und CI**

- Version in `.github/blueprint/VERSION`; Projekte erhalten neue Stände über den wöchentlichen Update-PR
  («Blueprint aktualisieren»).
- Prüfen: `python3 -m unittest discover -s .github/blueprint/tests`, `python3 .github/blueprint/manifest.py --pruefen`,
  `python3 .github/blueprint/release.py check`, Prettier 3.8.1 auf geänderten Markdown- und YAML-Dateien.

**Offene Issues und ihr Status**

| Issue | Meilenstein | Status   | Inhalt                                                          |
| ----- | ----------- | -------- | --------------------------------------------------------------- |
| #82   | –           | Workflow | «Projekte: Übersicht», öffnet und schliesst der Workflow selbst |

Schliessen erst nach abgehakter Testliste. Finale Versionen nur nach ausdrücklicher Freigabe.

**Testschritte in den Projekten (17.12.2026, im Browser bei GitHub erledigt):**

- #165: EduKSX-Prototyp ist das Testprojekt (`kanal = "beta"`, `workflows_als = "referenz"`, Prototyp #151). Update-PR
  Prototyp #152 auf 0.13.0-beta.7 gemergt: 9 Workflows sind Aufrufe auf den Blueprint-Commit, alle Läufe grün,
  Konformität «Workflows als Referenz auf dem Blueprint-Stand» bestanden. Beide Testpunkte von #165 erfüllt.
- #166: Glossary und Registry haben `[container]` mit `aktiv = false` (Glossary #687, Registry #354). Dockerfiles
  bleiben, bis ein Basis-Image gebaut ist; Umstellung in Glossary #688 und Registry #355 (Port 8080, Benutzer `app`
  statt `www-data`, Volumes, `image.yml` und `container.yml` zusammenführen). Testpunkte von #166 am 17.12. von Markus freigegeben, Umstellung läuft in den Projekten.
- #167: In allen EduKSX-Repos `architektur_repo = "MarkusKeller8200/EduKSX-Architektur"` und
  `skills_quelle = "MarkusKeller8200/EduKSX-Registry"` (Architektur ohne `architektur_repo`, Registry ohne
  `skills_quelle`). Wirkt erst mit finaler 0.13.0, ausser in Prototyp. Befunde: Im ersten Update-PR fehlte das Token
  für die Skills (altes `aktualisieren.py` im Projekt gibt `BLUEPRINT_SKILLS_TOKEN` noch nicht weiter); die Registry
  hat nur Skills mit den Namen der Blueprint-Skills, die übersprungen werden – gemeinsame Skills kommen so keine an.
- Vorbestehend rot: Glossary «ci» auf main.

**Arbeitsregeln**

- Jede Änderung hat ein Issue; PRs mit `Refs #n`; nach dem Merge Issue auf `_3 Beta-Test`.
- Änderungen, die in Projekte kommen, bekommen eine Version (Vorabversion `X.Y.Z-beta.N`, final nur mit Freigabe).
  Reine Doku des Blueprints (Webseite, README, CHECKLISTE.md, diese Datei) braucht keine Version.
- Leerer Meilenstein darf released werden; Tags und Releases legt `release.yml` an, nie von Hand.
- Webseite aus `.github/blueprint-site` (`site_bauen.py`); bei neuen Funktionen die Karte «Neu seit …» nachführen,
  bei geändertem Ablauf die KI-Anweisungen (`ki-anweisungen.html`).

## Entscheide

- Entscheid 2026-12-17 (#195, KI): «Pakete aus Releases» ändert nur den Abschnitt, aus dem die Angabe gelesen wurde;
  `peerDependencies` bleiben (Verträglichkeitsbereich).
- Entscheid 2026-12-17 (#187): Variante A – Status-Label wechselt beim Merge auf `_3 Beta-Test`, Ausnahme für
  Teil-PRs heisst `Teil von #n`, beim Öffnen eines PR wechselt `_1 bereit` automatisch auf `_2 in Arbeit`.

- Entscheid 2026-12-17 (#182): Auf der Seite KI-Anweisungen gibt es «Update im Projekt auslösen» und «Update in
  allen Projekten auslösen» (Workflow «Blueprint aktualisieren» sofort starten, Merge nur nach Freigabe). Getestet
  und geschlossen.

- Entscheid 2026-12-17: Die Issues aus dem Meilenstein «Referenz statt Kopie» (#165–#167) gehören in 0.13.0 und
  sind umgesetzt. Workflows als Referenz bleiben freiwillig (Standard «kopie»); `pruefungen.yml` und
  `blueprint-aktualisieren.yml` bleiben Kopien. Konzept «ein Image je Modul» bleibt, gemeinsam ist das Basis-Image.
- Entscheid 2026-12-17: Jedes Projekt mit Pages zeigt `einstellungen.html` mit allen Details, auch private
  Repositorys (die Seite ist öffentlich). Bewusste Ausnahmen mit Begründung in `[konformitaet] abweichungen`;
  abschalten mit `[pages] einstellungen = false` (#169).

- Entscheid 2026-12-17: Das Token `BLUEPRINT_ADMIN_TOKEN` entsteht nur einmal und gilt für mehrere Repositorys; beim
  Einrichten fehlt höchstens das Secret im neuen Repository (#168).
- Entscheid 2026-12-16: Ist in einem Chat oder Thread alles erledigt, führt die KI die Übergabedatei nach (Stand,
  offene Punkte, Entscheide) und schliesst ihn danach (#163).
- Entscheid 2026-12-16: Einstellungen ohne API setzt die KI auf Rückfrage im eingebauten Browser (#159).
