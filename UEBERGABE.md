# Übergabe an einen neuen Chat – my-github-blueprint

Stand: **2027-01-01** – finale Version 0.18.0 (Auftrag Markus 01.01.2027): alle Issues im Meilenstein umgesetzt, abgehakt
und geschlossen. Offen sind im Blueprint #271 (`triage`, 0.19.0) und #82 (führt der Workflow selbst).
Am Ende jedes Chats bzw. Threads nachführen, in dem alles erledigt ist; danach wird er geschlossen.

## Version 0.18.0 (01.01.2027)

| Punkt                                                                                                                                                                                                        | Status   |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | -------- |
| #254–#257, #259–#263, #265–#269 umgesetzt und geschlossen, finale Version                                                                                                                                    | Erledigt |
| Praxistest in EduKSX-Registry: Update-PR, Meldung, Probeläufe Branches und Dependabot                                                                                                                        | Erledigt |
| Update auf 0.18.0 in allen 26 Projekten gemergt (nur bei grünen Prüfungen)                                                                                                                                   | Erledigt |
| Lücken in PHP- und npm-Paketen behoben: EduKSX-Glossary#969, EduKSX-Sign#40, EduKSX-Intranet#50, EduKSX-Finance#46                                                                                           | Erledigt |
| Privates Projekt: eigener Test hielt `statuses: read` für eine Action, korrigiert                                                                                                                            | Erledigt |
| markussxch-musicx-streaming#294: DJ-Session-Test wartet, bis der Sender wieder sendet (vorher zeitabhängig «Broken pipe»)                                                                                    | Erledigt |
| markussxch-musicx-legacy und markussxch-tagstudio: Token ersetzt, `docs/GITHUB-ABLAUF.md` ohne eigene Texte auf die Vorlage gebracht; tagstudio: Test mit festem Datum korrigiert (markussxch-tagstudio#498) | Erledigt |
| Auto-Merge von Dependabot (#263) in einem Projekt einschalten: Probelauf, dann `auto_merge = true` (Entscheid Markus 01.01.2027)                                                                             | Offen    |
| `BLUEPRINT_MELDE_TOKEN` vor dem 07.03.2027 erneuern; ab Februar nennt die Übersicht die betroffenen Projekte (#267)                                                                                          | Offen    |
| Eingecheckte `__pycache__` (EduKSX-Codex#83 und vier weitere): mit dem Update auf 0.18.0 entfernt (#268)                                                                                                     | Erledigt |

- #268: Die Dateien stammen aus einem lokalen Lauf der Skripte; der Laravel-Vorlage fehlt `__pycache__/` in `.gitignore`.
- #269: Der Update-PR auf 0.18.0 bringt den Auto-Merge erst mit. Er wirkt also ab der nächsten finalen Version.
- Hinweis: Scheitert der Push im Update, nennt die Meldung fehlende Rechte (#271); ein ungültiges Token zeigt erst der Workflow
  «Einstellungen anwenden» als Probelauf («Bad credentials»).
- Neue Lücken in Abhängigkeiten machen auch Update-PRs rot und halten den Auto-Merge an. Dann zuerst die Pakete aktualisieren.
- Wird der Branch eines Update-PR mit «Update branch» nachgeführt, gilt er als von Hand ergänzt und mergt nicht mehr
  automatisch.
- EduKSX-Finance: Der Test des Docker-Images scheiterte einmal mit «database is locked» (SQLite), die Wiederholung war grün.
- #254: Im Profil `eduksx-modul` muss beim Probe-Modul genau die Sitemap offen sein, weil es noch keine Oberfläche hat.
  Wird der Lauf rot, liegt es meist an einer neuen Version von Laravel oder `eduksx/core`; dann dort ein Issue anlegen.

## Webseite und Zusammenfassung auf 0.18.0 (01.01.2027)

- Startseite und KI-Anweisungen nachgeführt (#273), live geprüft. Status: Erledigt.
- `.github/blueprint-site/zusammenfassung.md` und das gleichlautende Claude-Dokument nachgeführt (#274). Status: Erledigt.
- Entscheid Markus 01.01.2027: Beide Fassungen werden gepflegt. Bei einer neuen finalen Version Startseite (Kacheln «Neu
  seit»), KI-Anweisungen, Zusammenfassung und Claude-Dokument zusammen nachführen.

## Version 0.17.0 (28.12.2026)

| Punkt                                                                                                                                                 | Status   |
| ----------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| #233, #237, #238, #240–#242, #244–#247 umgesetzt und geschlossen, finale Version                                                                      | Erledigt |
| Update-PR auf 0.17.0 in den Projekten prüfen und mergen, nacheinander (API-Limit). Er korrigiert auch die gemeinsamen Skills (#238)                   | Offen    |
| EduKSX-Suite: `npm` in `[dependabot] oekosysteme` ergänzen; dann nennt `dependabot.yml` den Ordner `/oberflaeche` (#241)                              | Offen    |
| EduKSX-Connectors: nach dem Update ein Issue im Meilenstein einer API schliessen, es muss geschlossen bleiben (#244)                                  | Offen    |
| Glossary, Registry, Ident, Connectors: Baustein `composer` übernehmen (#245); in EduKSX-Core erledigt (EduKSX-Core#639)                               | Offen    |
| Ident (EduKSX-Ident#222) und Connectors (EduKSX-Connectors#346) erhalten den Einstieg `docker/lokal.sh`, danach im Wächter eintragen (beide `triage`) | Offen    |

- #233: GitHub blockiert `pull_request_target` in öffentlichen Repositorys seit dem 2.12.2026. Neue Workflows nutzen diesen
  Auslöser nicht mehr. Die Bestätigung selbst ist nur mit automatischen Tests geprüft; vor dem Einschalten einmal mit einem
  echten Pull Request erproben.
- #237: Das Warten beim API-Limit ist getestet, im Betrieb aber noch nicht aufgetreten.
- Befund zu #237: Ein Lauf braucht rund 20 Abfragen, das Limit liegt bei mindestens 5000 je Stunde und Konto. Die neun Läufe allein
  erklären das erreichte Limit nicht; es zählt alles mit, was über dasselbe Konto läuft, auch die Arbeit der
  Agenten. Projekte darum weiterhin nacheinander aktualisieren.

## Version 0.16.0 (22.12.2026)

| Punkt                                                                                                                                                                                                                                                                                               | Status   |
| --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| #217, #219–#223, #227, #230 getestet und geschlossen, finale Version freigegeben                                                                                                                                                                                                                    | Erledigt |
| Update auf 0.16.0 in markussxch                                                                                                                                                                                                                                                                     | Erledigt |
| Update auf 0.16.0 in Architektur, Connectors, Connectors-Client, Core, Glossary, Ident, Operation, Registry, UI (je Repository ein Thread). Bei Konflikt in `docs/GITHUB-ABLAUF.md` zuerst prüfen, ob die Datei eigene Texte enthält; sonst löschen und `apply.py --aktualisieren` erneut ausführen | Erledigt |
| Bestätigung der geschützten Pfade (#233): Start behoben in 0.17.0, Entscheid 28.12.: bleibt überall aus                                                                                                                                                                                             | Erledigt |

## Nachtrag 22.12.2026 – KI-Regeln und geschützte Pfade (#219)

Vorabversion 0.16.0-beta.3. Plan mit Status je Punkt: [`docs/plan/PLAN-219-KI-REGELN.md`](docs/plan/PLAN-219-KI-REGELN.md).

- Bestätigung der geschützten Pfade ist gebaut, aber ab Werk **aus** (Wunsch Markus 22.12.: Mehraufwand). Einschalten je
  Repository mit `[geschuetzte_pfade] aktiv = true`; Entscheid in #233 (28.12.): bleibt aus. Status: Erledigt.
- Regeln in `AGENTS.md`, Workflow «geschuetzte-pfade», Ruleset, zwei Konformitätsprüfungen. Status: Erledigt (Bestätigung aus, #233).
- Update in einem Projekt ausprobieren (Core, Registry). Status: Erledigt.
- Nur falls eingeschaltet: Ruleset im Blueprint selbst anlegen (`apply.py --config .github/blueprint-repo.toml --nur-github`, nur nach Freigabe),
  sobald die Bestätigung einmal echt funktioniert hat. Status: Offen.
- Connectors im Claude-Konto einmal von Hand gegen KW8 durchsehen (Markus, 22.12.). Status: Erledigt.

## Nachtrag 22.12.2026 – Drei Fehler für 0.16.0 (#220, #221, #222)

Vorabversion 0.16.0-beta.2; die Projekte erhalten die Korrekturen mit der finalen 0.16.0 (Kanal «stabil»).

| Issue | Inhalt                                                                                                                                                                                                | Status   |
| ----- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------- |
| #222  | `test-ausrollen.yml` mit eigener Kennung. Beleg: Glossary ruft denselben Server mit Kennung auf (HTTP 200, 20.12.), Registry seit dem Baustein ohne (403). Nach dem Update in Registry am 22.12. grün | Erledigt |
| #220  | Angehobene Action ist keine Anpassung mehr. Probelauf mit dem Stand vor dem Update auf 0.15.0: kein Konflikt bei `codeql-erweitert.yml` in Architektur, Connectors, Glossary, Ident, Registry         | Erledigt |
| #220  | Eintrag `codeql-erweitert.yml` in `eigene_dateien` entfernen (Architektur, Connectors, Glossary), zusammen mit dem Update auf 0.16.0; Core und Registry erledigt                                      | Erledigt |
| #221  | «docs» und Wurzelordner werden nie veröffentlicht, alte Vorgabe wird umgestellt, begründete Ausnahme                                                                                                  | Erledigt |

- #223 (0.16.0-beta.4): Renovate entfernt; am 22.12. nennt kein Projekt mehr Pakete in `[renovate]`, die
  Renovate-App ist deinstalliert. Status: Erledigt.
- #227 (0.16.0-beta.6): `[dependabot] eigene_pakete` für Pakete ohne Wartezeit und als eigener Pull Request. Ident, Glossary
  und Registry haben dieselben Einträge von Hand; ihre angepasste `dependabot.yml` bleibt stehen. Status: Erledigt.

## Nachtrag 22.12.2026 – Ablauf-Doku beim Update (#217)

- Ursache: Vorlagen entstanden nur beim ersten Anwenden, Updates meldeten Abweichungen bloss als Hinweis. Behoben für
  `docs/GITHUB-ABLAUF.md` und den Skill `github-ablauf` in 0.16.0-beta.1, geprüft in Architektur. Status: Erledigt.
- Die Projekte erhalten die Korrektur mit der finalen Version 0.16.0. Probelauf vom 22.12.: Die Datei
  wird ersetzt in Architektur, Ident und UI; Konflikt wegen eigener Projekttexte in Connectors, Connectors-Client,
  Core, Glossary, Registry, Operation und markussxch. Core und Registry sind zusammengeführt; in markussxch
  war es nur eine alte Fassung der Vorlage. Status: Offen.

## Nachtrag 20.12.2026 – Version 0.15.0

- Inhalt (alle Status: Erledigt): CI sparsam Stufe 1–3 (#201–#203), Auflagen-Register und «vermarkten» (#199),
  Sitemap-Prüfung (#198), Abschlussregeln M1–M10, I1–I4, T1–T5 (#210, Entscheide in
  `docs/entscheide/ENTSCHEIDE-ABSCHLUSSREGELN-2026-12.md`), automatische Prüfung A1–A6 (#211), Release-Regel nur
  offene Beta-Issues (#207), Eilweg Sicherheitsupdates mit `abhaengigkeiten-pruefen.yml` (#208).
- Einmalig am 20.12. erledigt: 160 alte Status-Labels auf geschlossenen Issues in 9 EduKSX-Repos entfernt
  (`issue_status.py --bereinigen --ausfuehren`). Status: Erledigt.
- Nach dem Update-PR meldet «Konformität prüfen» offene Release-Meilensteine ohne Kurztext als nicht bestanden; in den
  Projekten die Meilensteine umbenennen. Status: Offen.
- Ohne Pull Request liegen noch die Branches `claude/project-thread-8uzg91`, `-gfj3iq`, `-vlbuym` mit nicht gemergten
  Commits (M9: nur nach Rückfrage löschen). Status: Offen.
- #208 «in einem Modul erprobt» wirkt erst mit dem Update-PR in Registry bzw. Glossary. Status: Offen.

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

- Entscheid 2026-12-28 (Kachel, #233): Bestätigung für geschützte Pfade bleibt überall ausgeschaltet.
- Entscheid 2026-12-25 (Kacheln, #247): Wächter auf dem Rechner statt Runner; Auslöser `main` und PR-Label `dev-pc`. Vor einem PR
  wird die Datenbank von `main` gesichert und danach zurückgeholt; Windows-Hinweis nach jedem Build, dazu Protokoll.
- Entscheid 2026-12-22 (Kacheln, #219): KW-E2 = Weg B (Pflichtprüfung mit Bestätigung); KW-E3 = Grundliste der Werkzeuge
  zentral im Blueprint, mit begründeten Zusätzen je Repository.
- Entscheid 2026-12-22 (Kachel, #221): Pages darf mit Begründung in jedem Repository ausbleiben, auch in öffentlichen.
- Entscheid 2026-12-20 (Kacheln K1–K6, #210/#211): Abschlussregeln wie in
  `docs/entscheide/ENTSCHEIDE-ABSCHLUSSREGELN-2026-12.md`; Sammlungen bleiben Vorrat, als erledigt nur mit
  Versions-Meilenstein; keine repo-übergreifenden Issues und PRs. #207 und #208 in 0.15.0 aufgenommen (Kachel).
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
