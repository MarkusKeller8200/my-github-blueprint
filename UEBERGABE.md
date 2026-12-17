# Übergabe an einen neuen Chat – my-github-blueprint

Stand: **2026-12-17 (10:15)** – finale Version 0.13.0 (Freigabe Markus 17.12.): #163, #165–#169 und #176 getestet,
abgehakt und geschlossen. Nach dem Release legt `release.yml` den nächsten Meilenstein an.
Am Ende jedes Chats bzw. Threads nachführen, in dem alles erledigt ist; danach wird er geschlossen.

## Nachtrag 17.12.2026 (19:15) – 0.14.0-beta.2 (#185, #187, #190–#195)

- Markus nahm #185, #188 und #190 zusätzlich in Meilenstein 0.14.0 auf, damit nicht gleich wieder eine Version nötig
  ist. Status: Erledigt.
- #187: `issue-status.yml` führt Status-Labels nach Pull Requests nach (`Refs #n` geöffnet: `_1 bereit` →
  `_2 in Arbeit`; gemergt: `_2 in Arbeit` → `_3 Beta-Test`; `Teil von #n` bleibt; `triage` und Forks unberührt).
  Status: Im Test (Entwurfs-PR).
- #185: Gemeinsame Skills aus `skills_quelle` bleiben nur aus, wenn der Blueprint einen gleichnamigen Skill im Projekt
  anlegt; Hinweis bei fehlendem `BLUEPRINT_SKILLS_TOKEN`. Status: Im Test (Entwurfs-PR).
- #190: `release.py` zählt offene Issues im Meilenstein selbst statt `open_issues` von GitHub. Status: Im Test
  (Entwurfs-PR).
- #191 (`release.py set` führt package-lock.json nach), #192 (`ordner` je Paket), #193 (`[[variablen]]` nachführen,
  geheime Namen abgelehnt), #194 (Konformität: Jobs ohne `timeout-minutes`), #195 (nur gelesener Abschnitt,
  peerDependencies bleiben – Entscheid KI, änderbar): auf Markus' Wunsch gleich mit umgesetzt. Status: Im Test
  (Entwurfs-PR #196).
- Nach dem Merge alle Issues des Meilensteins 0.14.0 auf `_3 Beta-Test` setzen (Wunsch Markus). Status: Offen.
- Finale 0.14.0 erst nach Test und ausdrücklicher Freigabe. Status: Offen.

## Nachtrag 17.12.2026 (18:15) – Pakete aus Releases und npm (#188)

- `paket_releases.py` erkennt neu auch Pakete der Liste, die über npm bezogen werden (`angabe_lesen`, `neue_angabe`,
  `auf_npm`); `apply.py` nimmt sie im npm-Block von Dependabot aus. Status: Im Test (Entwurfs-PR).
- Anlass: `@eduksx/ui` liegt auf npm (EduKSX-UI #223). EduKSX-Registry PR 374 und EduKSX-Glossary PR 710 warten auf
  den Update-PR mit diesem Stand. Status: Offen.
- Neue Blueprint-Version dafür: nur nach Freigabe der projektverantwortlichen Person. Status: Offen.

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

Schliessen erst nach abgehakter Testliste. Finale 0.13.0 nur nach ausdrücklicher Freigabe.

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
