<!-- Abgelegt am 18.12.2026 aus den Projektdateien. Originalbericht unverändert, danach der Stand der Umsetzung. -->

# CI-Verbrauch EduKSX – Messung und Sparvorschlag (Stand 18.12.2026)

Nur gelesen, nichts geändert. Zeitraum 04.–18.12.2026 (14 Tage), alle 10 Repos.

## 1. Wichtigster Befund

- 9 von 10 Repos sind **öffentlich**: Standard-Läufe auf GitHub kosten dort **keine Minuten**. Nur `MarKusSX-Operation` ist privat (rund 480 gemessene Minuten, mit Windows-Faktor 2 etwa 700 abgerechnete – deutlich unter dem Monatskontingent der Gratis-Stufe von 2000).
- Das Sparen bringt heute also **kein Geld**, sondern kürzere Wartezeiten, weniger Rauschen und weniger Last (Limite: 20 gleichzeitige Jobs in der Gratis-Stufe).
- Gemessen werden Minuten als Zeit vom Start bis zum Ende des Laufs (inkl. Wartezeit, Obergrenze). Die Abrechnungs-API ist für diese Sitzung gesperrt.

## 2. Zahlen (ohne 13 Ausreisser mit über 90 Min, die auf festhängende Läufe zurückgehen)

| Repo                                             | Läufe      | Minuten    |
| ------------------------------------------------ | ---------- | ---------- |
| EduKSX-Registry                                  | 2727       | 4009       |
| EduKSX-Core                                      | 1959       | 2544       |
| EduKSX-UI                                        | 1281       | 1851       |
| EduKSX-Glossary                                  | 1219       | 1517       |
| my-github-blueprint (nur die letzten 1000 Läufe) | 1000       | 627        |
| MarKusSX-Operation                               | 898        | 477        |
| EduKSX-Architektur                               | 756        | 309        |
| EduKSX-Connectors                                | 623        | 298        |
| EduKSX-Ident                                     | 598        | 259        |
| EduKSX-Connectors-Client                         | 33         | 12         |
| **Summe**                                        | **11 094** | **11 903** |

Je Auslöser: push 4197 Läufe / 5462 Min · pull_request 4210 / 4982 · schedule 150 / 400 · repository_dispatch 74 / 297 · workflow_dispatch 251 / 276 · Dependabot 324 / 359 · issues + issue_comment 1874 / 198.
Je Ergebnis (alle Läufe): 8858 grün, 781 rot, 277 abgebrochen, 1076 übersprungen, 105 «startup_failure» (alle in Ident, 0 Min, vermutlich Konfigurationsfehler im Workflow).
Entwurfs-PR: das Feld «Entwurf» war in der Läufe-Liste nicht enthalten, deshalb nicht getrennt gemessen.

## 3. Teure Teile (typische Jobdauer aus je 8 Läufen)

| Teil                               | Befund                                                                                                                                |
| ---------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| Registry `ci`                      | 1082 Läufe, 2399 Min. Jobs: postgres 3.6, ci 3.2, barrierefreiheit 2.9 Min                                                            |
| Registry `image`                   | 159 Läufe, 756 Min: führt `ci` (3 Jobs) **noch einmal** aus, obwohl es auf demselben Stand schon lief                                 |
| Core `tests`                       | 788 Läufe, 1499 Min (tests 2.5, postgres-17 1.5, mutation-pr 0.3)                                                                     |
| Core `tests-nacht`                 | 19 Läufe, 459 Min, davon Mutationstest 34 Min je Nacht – gut platziert                                                                |
| CodeQL (alle Repos)                | 1936 Läufe, 2091 Min, je Lauf 2–3 Min, bei jedem PR und jedem Push                                                                    |
| UI                                 | `pruefungen`, `testseite`, `bildvergleich`, `DEV-Abbild` und CodeQL laufen alle bei jedem PR (5 Workflows je PR)                      |
| Doppelte Läufe push + pull_request | Push auf Nicht-main-Branch: Registry 546 Läufe / 1198 Min, Core 339 / 633, Glossary 120 / 206, Ident 73 / 55 – zusammen rund 2100 Min |
| Abgebrochen                        | 277 Läufe, vor allem Registry (154, 258 Min): concurrency ist dort schon teilweise da                                                 |
| Operation                          | `pruefungen` rechnet auf Windows und Linux; `infra-plan` hat einen 997-Min-Lauf (wartete vermutlich auf Freigabe)                     |

## 4. Sparvorschläge

| Nr. | Massnahme                                                                                                                           | Geschätzte Einsparung (Min / 14 Tage)               | Qualität                                                       | Status |
| --- | ----------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------- | -------------------------------------------------------------- | ------ |
| S1  | `concurrency` mit `cancel-in-progress` je Branch und Workflow (nicht auf main und nicht bei Release/Deploy)                         | 300–600                                             | unverändert                                                    | Offen  |
| S2  | Push-Trigger nur für `main`; Feature-Branches laufen über `pull_request`                                                            | rund 2100                                           | unverändert (derselbe Stand wird geprüft)                      | Offen  |
| S3  | `paths-ignore` für reine Doku-Änderungen (`docs/**`, `*.md`), Pflichtprüfungen bleiben über einen schnellen «plan»-Job grün         | 500–1000                                            | unverändert, Datenschutz-Doku-Prüfung bleibt                   | Offen  |
| S4  | Registry `image` und Glossary `image` übernehmen das Ergebnis von `ci` statt es zu wiederholen                                      | rund 700                                            | unverändert                                                    | Offen  |
| S5  | Entwurfs-PRs: nur schnelle Tests; PostgreSQL, Barrierefreiheit, Bildvergleich, Mutation beim Wechsel auf «bereit» und vor dem Merge | 800–1200 (Schätzung, Entwurfsanteil nicht gemessen) | Vor dem Merge laufen alle Prüfungen                            | Offen  |
| S6  | CodeQL: bei PR nur, wenn Code oder Workflows betroffen sind; zusätzlich auf main und wöchentlich                                    | 1200–1500                                           | Sicherheitsprüfung bleibt vor dem Merge, wo Code geändert wird | Offen  |
| S7  | Operation: Windows aus der PR-Matrix, nur nachts oder bei Skript-Änderungen                                                         | rund 100 abgerechnet                                | geringer Verlust                                               | Offen  |
| S8  | Ident: `startup_failure` beheben (105 Läufe)                                                                                        | 0 Min, aber weniger Rauschen                        | besser                                                         | Offen  |
| S9  | Regeln zentral als wiederverwendbare Workflows aus my-github-blueprint verteilen                                                    | Voraussetzung für S1–S6 in allen Repos              | einheitlich                                                    | Offen  |

Gesamt: rund **5000–7000 von 11 900 Min (40–55 %)**, ohne Prüfungen vor dem Merge zu streichen. Weil die Schätzungen sich überschneiden, sind sie nicht einfach zu addieren.

## 5. Eigener Runner auf dem Windows-PC

**Machbar.** Läuft als Linux-Runner in WSL2 (Ubuntu) oder als Docker-Container.

- **Aufwand:** etwa ein Tag für Einrichtung und Test. Ein Runner gehört bei einem persönlichen Konto immer **einem einzelnen Repo**, nicht dem Konto. Für 10 Repos braucht es also 10 Runner (Container, je ein Repo) und ein Aktualisieren der Registrierungs-Tokens.
- **Einsparung:** in Geld heute rund null, weil die Repos öffentlich sind. Nutzen: keine Warteschlange, keine Limite, schneller bei grossen Läufen (Mutationstest 34 Min nachts). Für das private Operation-Repo: spart die Minuten aus dem Kontingent.
- **Verfügbarkeit:** nur, wenn der PC an ist und das Netz steht. Schläft der PC, bleibt ein Job bis zu 24 Stunden «in Warteschlange».
- **Risiko bei öffentlichen Repos:** GitHub rät davon ab. Ein PR von Fremden könnte beliebigen Code auf dem PC ausführen (Dateien, Netz, gespeicherte Anmeldungen). Gegenmassnahmen: Fremde PRs **immer** auf GitHub-Runnern (Bedingung `head.repo.full_name == github.repository`), «Genehmigung für alle externen Mitwirkenden verlangen», kurzlebige Runner (`--ephemeral`) im Container ohne Zugriff auf das Heimnetz, keine Geheimnisse und keine Deploy-Jobs lokal.
- **Hinweis:** GitHub hatte eine Plattformgebühr für selbst betriebene Runner angekündigt und dann zurückgestellt. Vor dem Start prüfen, ob sie gilt.

## 6. Automatisch lokal oder GitHub wählen

Wunsch von Markus: automatisch, lokal wenn erreichbar, sonst GitHub.

**Weg A (empfohlen): Vorab-Job mit Runner-Prüfung.** Der bestehende, 0.1 Min kurze Job `plan` läuft auf `ubuntu-latest` und fragt per API ab, ob ein Runner mit Label `lokal` **online und nicht beschäftigt** ist. Er gibt `runs-on` als Ausgabe weiter (`lokal` oder `ubuntu-latest`). Die Folge-Jobs nutzen `runs-on: ${{ fromJSON(needs.plan.outputs.runner) }}`.

- Dafür braucht es ein Token mit Leserecht auf die Runner (`GITHUB_TOKEN` genügt nicht): fein abgestuftes Token oder GitHub-App, je Repo als Secret.
- Übersteuern: Repo-Variable `RUNNER` mit `auto` (Standard), `github` oder `lokal`; zusätzlich Auswahl bei `workflow_dispatch`.
- Fremde PRs und Deploy-Jobs: immer GitHub.
- **Grenze:** Geht der PC in den 1–2 Minuten nach der Prüfung aus, bleibt der Job hängen. Dann hilft nur Abbrechen und neu starten (oder Weg B).

**Weg B: Ausweichen nach Zeitüberschreitung.** Ein Wächter-Job auf GitHub prüft nach 2–3 Minuten, ob der lokale Job gestartet ist. Falls nicht, bricht er ihn ab und startet dieselben Jobs auf GitHub. Fängt auch den Fall «PC ausgegangen» ab, ist aber komplexer (zwei Läufe, mehr Fehlerquellen, Rechte zum Abbrechen).

**Weg C: PR-Label** (`ci:github` / `ci:lokal`) oder reine Variable: einfach und verlässlich, aber nicht automatisch.

Empfehlung: A mit Variable und Auswahl bei `workflow_dispatch`; B erst, wenn A in der Praxis zu oft hängt. Verteilung über my-github-blueprint (S9).

## 7. Reihenfolge, wenn freigegeben

1. Blueprint: wiederverwendbare Workflows (concurrency, Pfadfilter, Entwurf, CodeQL-Plan).
2. Pilot in Registry und Core (die grössten), Messung nach 3 Tagen.
3. Rest der Repos.
4. Runner-Pilot nur für Operation und Nachtläufe (Core `tests-nacht`), danach Entscheid.

Jede Änderung läuft als eigenes Issue mit `triage` und braucht deine Freigabe; Prüfungen von Datenschutz und Sicherheit vor dem Merge bleiben Pflicht.

---

# Stand der Umsetzung (Prüfung 18.12.2026)

## Prüfung: ci-verbrauch/ci-verbrauch-vorschlag.md

Stand der Prüfung: 18.12.2026 (origin/main; Blueprint, UI per `gh api`). Nur gelesen.

## Einstufung

- **Art:** Prüfbericht (Messung 04.–18.12.2026) mit Plan bzw. Sparvorschlag S1–S9, Runner-Variante und Reihenfolge.
- **Schon im Repo? Teilweise.** Vollbericht `CI-VERBRAUCH.md` liegt **nicht** auf main von my-github-blueprint (404; PR 200 ändert nur `UEBERGABE.md`; der in #201 genannte Branch ist nicht auffindbar). Die Kurzfassung steht in `UEBERGABE.md` des Blueprints (Nachtrag 18.12.2026).
- **Umsetzung in drei Stufen:** Blueprint #201 (geschlossen, PR 204, Version 0.15.0-beta.1), Pilot #202 (offen; Registry PR 391/392/393, Core PR 335/341 gemergt), Stufe 3 #203 (offen, nichts umgesetzt ausser Ident-Fix).
- Stand Blueprint-Version: Registry und Core 0.15.0-beta.1; Glossary und Architektur 0.14.0; Ident 0.12.0; Operation 0.11.1; UI 0.13.0.

## Tabelle

| Nr  | Punkt                                    | Status heute           | Beleg                                                                                                                                                             |
| --- | ---------------------------------------- | ---------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| 0   | Messung und Befund (§1–3)                | 🟢 Erledigt            | Blueprint `UEBERGABE.md` Kurzfassung «Status: Erledigt»                                                                                                           |
| S1  | `concurrency` mit cancel-in-progress     | In Arbeit              | Registry `ci`, Core `tests`, Operation `pruefungen`: nur PR bricht ab. Glossary `ci`, Ident `tests`: keine concurrency                                            |
| S2  | Push nur auf main                        | In Arbeit              | Registry/Core `push: branches [main]` (PR 391/335). Glossary `ci` läuft weiter bei Push ausser main plus PR; Ident `tests` Push auf alle Branches                 |
| S3  | Doku-Änderungen überspringen             | In Arbeit              | Registry/Core Job `aenderungen`/`plan` (`ci_plan.py nur-doku`), Glossary `paths-ignore`; übrige Repos nicht geprüft/Stufe 3                                       |
| S4  | `image` übernimmt `ci`                   | In Arbeit              | Registry `image.yml` Job `ci-abwarten` (PR 391, Fix PR 393); Glossary offen (#203); #202-Test «Release-Bild ohne zweiten ci-Lauf» nicht abgehakt                  |
| S5  | Entwurfs-PRs nur schnelle Tests          | In Arbeit              | Registry/Core `ready_for_review`-Logik im Test (PR 391/335); übrige Repos offen                                                                                   |
| S6  | CodeQL nur bei Code, main, wöchentlich   | In Arbeit              | Blueprint 0.15.0-beta.1 (`nur_bei_code`); Registry/Core haben das Update; übrige Repos noch alte Version                                                          |
| S7  | Operation: Windows aus PR-Matrix         | Offen                  | Operation `blueprint.toml`: `betriebssysteme = ["ubuntu-latest","windows-latest"]`                                                                                |
| S8  | Ident `startup_failure` beheben          | Im Test                | Ident PR 71 entfernt Laravel-Workflows, #70 geschlossen; letzter startup_failure-Lauf 18.12. 00:27, vor dem Merge. Testpunkt «eine Woche ohne» noch nicht erfüllt |
| S9  | Regeln zentral im Blueprint              | Im Test                | Blueprint PR 204 gemergt, #201 geschlossen, aber nur als Beta 0.15.0-beta.1                                                                                       |
| 10  | Eigener Runner (§5)                      | Offen (zurückgestellt) | Entscheid «vorerst nicht» in Blueprint `UEBERGABE.md`                                                                                                             |
| 11  | Automatische Runner-Wahl (§6, Weg A/B/C) | Offen (zurückgestellt) | wie 10; #201 «Nicht im Umfang»                                                                                                                                    |
| 12  | Reihenfolge 1: Blueprint-Bausteine       | Im Test                | #201 geschlossen, Testliste abgehakt                                                                                                                              |
| 13  | Reihenfolge 2: Pilot Registry und Core   | Im Test                | Registry PR 391/392, Core PR 335/341 gemergt; #202 offen, Testliste leer                                                                                          |
| 14  | Messung nach 3 Tagen                     | Offen                  | #202; Pilot erst am 18.12. gemergt                                                                                                                                |
| 15  | Reihenfolge 3: übrige Repos              | Offen                  | #203 offen                                                                                                                                                        |
| 16  | Vollbericht im Repo ablegen              | Offen                  | `CI-VERBRAUCH.md` nicht auf Blueprint-main; Verweise zeigen auf Nicht-Vorhandenes                                                                                 |

Summe (17 Punkte): 🟢 Erledigt 1 · Im Test 4 · In Arbeit 6 · Offen 6.

## Offen oder unklar

- Vollbericht fehlt im Repo (Zeile 16); Blueprint-Verweise auf `CI-VERBRAUCH.md` laufen ins Leere.
- UI, Connectors, Connectors-Client, markussxch nicht lokal geprüft (UI nur Blueprint-Version 0.13.0, Stufe 3 offen).
- Wirkung der Massnahmen ist nicht gemessen; Schätzungen (5000–7000 Min) unbestätigt.
- Ident `tests.yml` hat weiter Push plus PR ohne concurrency.
