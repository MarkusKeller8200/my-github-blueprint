# Changelog – my-github-blueprint

Änderungen am Blueprint selbst. Format angelehnt an [Keep a Changelog](https://keepachangelog.com/de/), Versionen
nach [Semantic Versioning](https://semver.org/lang/de/). Die Version steht in `.github/blueprint/VERSION`; Projekte
vermerken dort, mit welchem Stand sie eingerichtet bzw. aktualisiert wurden.

## [Unveröffentlicht]

## [0.18.0] – 2027-01-01

**In Kürze:** Update-PRs des Blueprints mergen sich bei grünen Prüfungen selbst, erledigte Branches und überholte Pull
Requests verschwinden, und die Projekte-Übersicht zeigt gescheiterte Meldungen, ausbleibende Updates und ablaufende Tokens.
Beim Update prüfen: Wer Update-PRs weiter von Hand mergen will, setzt `[aktualisieren] auto_merge = false`. Eigene
Pages-Startseiten brauchen die Marken `blueprint:neuerungen`.

### Hinzugefügt

- **Probe-Modul in der CI (#254):** Der Workflow `probe-modul.yml` erzeugt jeden Dienstag und auf Wunsch ein neues Modul aus
  Laravel, `eduksx/core` und dem Blueprint und prüft es mit Konformitätstest, PHPStan, Pint und dem Profil `eduksx-modul`.
  So fällt auf, wenn die drei nicht mehr zusammenpassen. Das Probe-Modul wird nicht veröffentlicht; der Workflow gehört nur
  zum Blueprint. Vorabversion 0.18.0-beta.1.
- **Version und Neuerungen auf der Pages-Startseite (#261):** Beim Veröffentlichen setzt «pages» die neueste Version mit
  Datum und Neuerungen aus dem CHANGELOG in die Startseite ein. Eine eigene Startseite braucht dafür die Marken
  `<!-- blueprint:neuerungen --><!-- /blueprint:neuerungen -->`. Private Projekte zeigen nur Version und Datum. Abschalten:
  `[pages] neuerungen = false`. Vorabversion 0.18.0-beta.2.
- **Lange offene Pull Requests in der Projekte-Übersicht (#262):** Issue und Webseite zeigen je Projekt, wie viele Pull
  Requests länger als 14 Tage offen sind. Für private Projekte braucht `BLUEPRINT_LESE_TOKEN` zusätzlich «Pull requests:
  Read»; sie erscheinen nur als Summe. Vorabversion 0.18.0-beta.2.
- **Kleine Dependabot-Updates selbst mergen (#263):** `dependabot-mergen.yml` mergt täglich Updates ohne Hauptversion, wenn
  alle Prüfungen grün sind. Ab Werk aus, einschalten mit `[dependabot] auto_merge = true`; Dependabot schlägt
  Hauptversionen dann einzeln vor. Nicht dabei: eigene Pakete, 0.x-Sprünge und neue Docker-Versionen. Braucht
  `BLUEPRINT_ADMIN_TOKEN`. Vorabversion 0.18.0-beta.2.
- **Update-PRs selbst mergen (#269):** `blueprint-mergen.yml` mergt den Update-PR des Blueprints, wenn alle Prüfungen grün
  sind und nichts von Hand zu klären ist. Ab Werk ein, abschalten mit `[aktualisieren] auto_merge = false`. Nur finale
  Versionen; ohne eigene Prüfungen des Projekts bleibt der PR offen. Braucht `BLUEPRINT_ADMIN_TOKEN`. Vorabversion
  0.18.0-beta.2.
- **Gescheiterte Meldungen sichtbar (#265):** Kommt die Meldung eines Projekts nicht beim Blueprint an, zeigt «Konformität
  prüfen» eine Warnung, und die Projekte-Übersicht nennt das Projekt. Vorabversion 0.18.0-beta.2.
- **Ausbleibende Update-PRs sichtbar (#266):** Die Projekte-Übersicht nennt Projekte mit älterem Stand und ohne offenen
  Update-PR, mit dem Grund. Wer Updates von Hand macht, setzt `[aktualisieren] workflow = false`. Private Projekte
  erscheinen nur als Anzahl. Vorabversion 0.18.0-beta.2.
- **Warnung vor dem Ablauf der Tokens (#267):** Ab 60 Tagen vor dem Ablauf warnen «Konformität prüfen» und die
  Projekte-Übersicht. Gilt `BLUEPRINT_LESE_TOKEN` nicht mehr, wird der Lauf der Übersicht rot. Vorabversion 0.18.0-beta.2.

### Geändert

- **Branches geschlossener Pull Requests aufräumen (#259):** `branch-aufraeumen.yml` löscht sonntags auch Branches, deren Pull
  Request seit 7 Tagen ohne Merge geschlossen ist, und solche, deren Stand unter einem anderen Namen gemergt wurde. Mit
  neuen Commits oder ohne Pull Request bleibt ein Branch. Vorabversion 0.18.0-beta.2.
- **Überholte Update-PRs schliessen (#260):** «Blueprint aktualisieren» schliesst ältere Update-PRs mit einem Kommentar, wenn es
  einen neueren gibt oder das Projekt den Stand schon hat. Vorabversion 0.18.0-beta.2.

### Behoben

- **Issues doppelt angelegt (#255):** «Einstellungen anwenden» erkennt das Datenschutz-Issue und die Issues aus dem
  Steckbrief auch in Projekten mit mehr als 100 Issues und Pull Requests. Scheitert die Abfrage, entsteht kein Issue.
  Vorabversion 0.18.0-beta.1.
- **Dependabot übersah spätere Ökosysteme (#256):** Kommt `composer.json`, `package.json` oder `Dockerfile` erst nach der
  Einrichtung dazu, trägt das Update das Ökosystem in eine unveränderte `dependabot.yml` ein. Eine angepasste Datei bleibt.
  Vorabversion 0.18.0-beta.1.
- **`--aufraeumen` meldete eigene Actions (#257):** Dateien unter `.github/actions/` und `waechter/` gelten nur noch als
  Ballast, wenn sie unverändert aus dem Blueprint stammen. Vorabversion 0.18.0-beta.1.
- **Erzeugte Python-Dateien eingecheckt (#268):** `.github/blueprint/__pycache__` wird in Projekten ignoriert, und das Update
  entfernt dort bereits eingecheckte Dateien. Vorabversion 0.18.0-beta.2.

## [0.17.0] – 2026-12-28

**In Kürze:** Korrekturen aus dem Update der Projekte auf 0.16.0 (API-Limit, Projektname in gemeinsamen Skills, Pages,
geschützte Pfade) und Neues für lokales Docker, Composer in der CI, Dependabot in Unterordnern und Meilensteine je Modul.
Beim Update prüfen: npm- und Composer-Projekte in Unterordnern brauchen ihren Eintrag in `[dependabot] oekosysteme`.

### Hinzugefügt

- **Einheitlicher Einstieg für lokales Docker (#246):** `docker/lokal.sh` baut den ausgecheckten Stand und ersetzt den
  lokalen Container, in jedem Projekt mit demselben Aufruf und Vertrag (`docs/GITHUB-ABLAUF.md` §6), ohne Tests und
  Rückfragen. Vorlage und Label `dev-pc` kommen mit `[lokal] aktiv = true`; eine vorhandene Datei bleibt. «Konformität
  prüfen» weist auf einen fehlenden oder unvollständigen Einstieg hin, ohne ihn als Fehler zu werten. Vorabversion
  0.17.0-beta.3.

- **Wächter für den Entwicklungsrechner (#247):** `waechter/` rollt neue Stände der Module ohne Zutun im lokalen Docker
  aus, ohne Lauf auf GitHub. Standard ist `main`, ein PR mit dem Label `dev-pc` übernimmt den Container; die Daten von
  `main` werden davor gesichert und danach zurückgeholt. Gehört nur zum Blueprint und kommt nicht in Projekte.
  Vorabversion 0.17.0-beta.4.

- **Composer-Baustein für die CI (#245):** Die Action `.github/actions/composer` wiederholt Composer-Befehle bei
  gedrosselten Downloads (HTTP 429) höchstens dreimal und speichert die Archive auf Wunsch zwischen. Projekte rufen sie per
  Referenz auf, ohne Kopie; ohne Angabe eines Namens gibt es keinen gemeinsamen Zwischenspeicher. Beschrieben in
  `docs/GITHUB-ABLAUF.md` §6. Vorabversion 0.17.0-beta.5.

- **Dependabot in Unterordnern (#241):** Liegt eine Paketdatei nicht im Hauptordner, sondern z. B. in
  `oberflaeche/package.json`, nennt `dependabot.yml` diesen Ordner. Projekte mit der Paketdatei im Hauptordner bleiben
  gleich, eine unveränderte `dependabot.yml` wird beim Update nachgeführt. Vorabversion 0.17.0-beta.5.

### Behoben

- **Prüfung der geschützten Pfade startete nicht (#233):** GitHub blockiert den Auslöser `pull_request_target` in
  öffentlichen Repositorys seit dem 2.12.2026; jeder Lauf endete mit `startup_failure`. Der neue Workflow
  `geschuetzte-pfade-start.yml` meldet die Änderung, geprüft wird weiterhin mit dem Stand des Hauptzweigs. Die Bestätigung
  bleibt ab Werk aus. Vorabversion 0.17.0-beta.5.
- **Pages: «No artifacts named github-pages» (#240):** Hochladen und Veröffentlichen sind zwei Jobs. Scheitert das
  Veröffentlichen, genügt «Re-run failed jobs». Ein unveränderter `pages.yml` wird beim Update ersetzt. Vorabversion
  0.17.0-beta.5.
- **Meilensteine je Modul (#244):** «Escola-API 1.20.0» gilt als Versions-Meilenstein; ein so abgeschlossenes Issue bleibt
  geschlossen. `/milestone move` bleibt beim selben Modul. Vorabversion 0.17.0-beta.5.

- **«Einstellungen anwenden» scheiterte am API-Limit (#237):** Ist das Limit des Kontos erreicht, wartet der Lauf bis zu
  5 Minuten auf die Freigabe und holt die Einstellungen nach. Dauert es länger, endet er rot und nennt Grund, Zeitpunkt
  und wie er sich nachholen lässt; das gilt auch, wenn das Limit erst unterwegs erreicht wird. Hat sich nach einem Push
  keine Einstellung geändert, fragt der Lauf nichts ab. Von Hand gestartet und nach einem Blueprint-Update prüft er alles.
  Vorabversion 0.17.0-beta.1.
- **«Projekte-Übersicht» verbrauchte das API-Limit (#242):** Jede Datei eines Projekts wird pro Lauf nur noch einmal
  abgefragt. Meldungen der Projekte werden gebündelt: Die Prüfung startet, wenn 10 Minuten lang keine weitere Meldung
  eingetroffen ist. Die Seite «Projekte» ist darum etwas später nachgeführt. Vorabversion 0.17.0-beta.2.
- **Gemeinsame Skills nannten das Quell-Projekt (#238):** Skills aus `[agenten] skills_quelle` nennen in Name und
  Beschreibung das eigene Projekt, und die Projektwerte im Datenschutz-Skill stammen aus der eigenen Konfiguration. Schon
  übernommene Skills korrigiert der nächste Update-PR. Vorabversion 0.17.0-beta.1.

## [0.16.0] – 2026-12-22

**In Kürze:** Projekte erhalten Regeln für KI-Agenten, und die Ablauf-Doku kommt beim Update mit. Das Ausrollen auf
Test meldet Fehler verlässlich, und Renovate entfällt zugunsten von Dependabot. Die Bestätigung für geschützte Pfade
ist gebaut, aber ab Werk ausgeschaltet. Beim Update prüfen: Einträge in `eigene_dateien`, die unnötig geworden sind,
und Konflikte bei `docs/GITHUB-ABLAUF.md`.

### Hinzugefügt

- **Regeln für KI-Agenten und Schutz der Steuerdateien (#219):** Umsetzung von KW1–KW9 und KW15–KW17 aus dem Konzept
  «Eigene KI-Werkzeuge absichern» (EduKSX-Architektur). Vorabversion 0.16.0-beta.3.
  - `AGENTS.md` erhält den Abschnitt «KI-Agenten: Sicherheit», `CLAUDE.md` und die Copilot-Hinweise verweisen darauf
  - Neuer Workflow `geschuetzte-pfade.yml` (`[geschuetzte_pfade]`, **Vorgabe aus**): Eingeschaltet gilt: Ändert ein Pull Request Workflows, Blueprint-Dateien,
    Agentenregeln oder Werkzeug-Einstellungen, listet ein Kommentar die Dateien auf. Die Prüfung «Geschützte Pfade» wird
    erst grün, wenn die verantwortliche Person selbst auf GitHub `/geprueft <Code>` kommentiert; Kommentare eines Agenten
    zählen nicht
  - Wer `aktiv = true` setzt, erhält mit `pflicht = true` über «Einstellungen anwenden» ein eigenes Ruleset ohne Ausnahme
    für Admins. Direkte Pushes auf den Hauptzweig lehnt GitHub danach ab, und auch Update- und Dependabot-PRs für Actions
    brauchen die Bestätigung. Ausgeschaltet kommen Workflow, Skript und Ruleset nicht ins Projekt
  - «Konformität prüfen»: Workflows mit Modellaufruf starten nur von Hand, mit eigenen `permissions` und Zeitlimit;
    MCP-Server stehen mit fester Version in `.github/blueprint/werkzeuge.toml` oder `[agenten] werkzeuge_zusatz`; das
    Ruleset für geschützte Pfade ist aktiv, wenn die Bestätigung eingeschaltet ist

- **Eigene Pakete in Dependabot (#227):** Mit `[dependabot] eigene_pakete`, z. B. `["eduksx/core"]`, kommen neue Versionen
  dieser Pakete ohne Wartezeit und als eigener Pull Request. Eine unveränderte `dependabot.yml` führt `apply.py` nach, eine
  angepasste bleibt stehen. Ohne Eintrag ändert sich nichts. Vorabversion 0.16.0-beta.6.

### Entfernt

- **Renovate (#223):** Der Abschnitt `[renovate]` (#129), die Erzeugung von `renovate.json`, die Ausnahme in
  `dependabot.yml`, die Konformitätsprüfung und der Punkt «Renovate-App» entfallen. Dependabot schlägt auch interne Pakete
  aus einem Paketregister vor. Das Update entfernt den leeren Abschnitt aus `.github/blueprint.toml`; nennt er noch
  Pakete, meldet ihn «Konformität prüfen». Eine vom Blueprint erzeugte `renovate.json` gilt als Ballast. Vorabversion
  0.16.0-beta.4.

### Behoben

- **Test ausrollen scheiterte mit HTTP 403 (#222):** `test-ausrollen.yml` ruft Komodo neu mit der Kennung
  `github-blueprint-test-ausrollen` auf. Die Standard-Kennung von Python weist Cloudflare ab. Kommt eine Absage von
  Cloudflare, nennt das Protokoll die Fehlernummer (z. B. 1010), nie den Antworttext. Vorabversion 0.16.0-beta.2.
- **Weiterleitung beim Test-Ausrollen galt als Erfolg (#230):** `test-ausrollen.yml` folgt keiner Weiterleitung mehr. Eine
  Antwort 3xx macht den Job rot, das Protokoll nennt die Nummer. Vorabversion 0.16.0-beta.5.
- **Angehobene Action galt als Anpassung (#220):** Hebt Dependabot in einem Blueprint-Workflow nur den Action-Stand an
  (`uses: …@SHA # vX`), wird die Datei beim Update ersetzt, ohne Konflikt. Eine neuere Action im Projekt bleibt und steht
  im Update-PR als Hinweis. Die Prüfsummen in `.github/blueprint/DATEIEN` entstehen bei Workflows neu ohne Action-Stände;
  bisherige Prüfsummen gehen über die Historie des Blueprints ohne Konflikt über. Eine andere Action, ein Tag statt des
  Commit-SHA oder geänderter Text bleibt ein Konflikt. Das Update nennt Einträge in `eigene_dateien`, die unnötig geworden
  sind. Vorabversion 0.16.0-beta.2.
- **Pages hätte interne Doku veröffentlicht (#221):** Mit `[pages] ordner = "docs"` oder dem Wurzelordner richtet
  `apply.py` keine Seite ein und meldet den Grund; «Konformität prüfen» wertet es als nicht bestanden. Updates stellen die
  frühere Vorgabe «docs» auf «site», solange Pages aus ist. Fehlt `ordner`, gilt überall «site». Wer bewusst keine Seite
  will, begründet es in `[konformitaet] abweichungen { "pages.aktiv" = "…" }`. Vorabversion 0.16.0-beta.2.
- **Ablauf-Doku kommt beim Update mit (#217):** `docs/GITHUB-ABLAUF.md` und der Skill `github-ablauf` entstanden bisher
  nur beim ersten Anwenden; jeder spätere Update-PR nannte die Abweichung bloss als Hinweis. Neu führt
  `apply.py --aktualisieren` beide wie die Laufzeitdateien nach, mit Prüfsumme in `.github/blueprint/DATEIEN`: Hat das
  Projekt die Datei nicht angepasst, wird sie ersetzt. Hat es sie angepasst, bleibt sie stehen und steht im Update-PR als
  Konflikt, bis sie zusammengeführt und in `[aktualisieren] eigene_dateien` eingetragen ist. Projekte ohne Prüfsumme:
  Verglichen wird mit allen früheren Ständen der Vorlage. Vorabversion 0.16.0-beta.1.

## [0.15.0] – 2026-12-20

**In Kürze:** CI-Läufe sind deutlich sparsamer, ohne dass vor dem Merge weniger geprüft wird. Die Regeln zum Abschluss
von Version, Issue und Thread stehen an einem Ort und werden zum grossen Teil automatisch geprüft. Sicherheitslücken in
Abhängigkeiten werden täglich gesucht, mit der Regel «kritisch und erreichbar: innert 24 Stunden».

### Hinzugefügt

- **Eilweg für Sicherheitsupdates (#208):** Neuer Workflow «Abhängigkeiten prüfen» (`abhaengigkeiten-pruefen.yml`,
  Skript `audit.py`): täglich und bei geänderter Sperrdatei `composer audit`, `npm audit` und `pip-audit` (fest
  2.10.1). Ab `[sicherheit] audit_schwelle` (Standard `high`) wird der Lauf rot, GitHub meldet den Zeitlauf per Mail.
  Das Protokoll nennt nur Zahlen je Schweregrad, Einzelheiten zeigt Security → Dependabot oder lokal `audit.py
--details`. Kommt ins Projekt, sobald `[dependabot] oekosysteme` Composer, npm oder pip nennt; aus mit
  `[sicherheit] audit = false`. Regel in `docs/GITHUB-ABLAUF.md` §6: kritisch und erreichbar heisst innert 24 Stunden
  ausgerollt oder vom Netz; Sicherheitsupdates von Dependabot kommen ohne Wartefrist. Vorabversion 0.15.0-beta.7.
- **Abschlussregeln automatisch prüfen (#211):** Die Regeln aus #210 hängen nicht mehr nur am Gedächtnis.
  - `issue-status.yml` (I3): Ein als erledigt geschlossenes Issue ohne Versions-Meilenstein («X.Y.Z – …») öffnet der
    Workflow mit Kommentar wieder; «Nicht geplant» und «Duplikat» bleiben geschlossen, vom Workflow geführte Issues
    (Markierung `<!-- blueprint:…`/`<!-- codeql:…`) sind ausgenommen. Aus mit `versionierung.meilenstein_pflicht = false`
  - `issue_status.py --bereinigen` (I2, einmalig): geschlossene Issues, die noch ein Status-Label tragen; ohne
    `--ausfuehren` nur Probelauf
  - «Konformität prüfen» (M2, M7): offene Release-Meilensteine ohne Kurztext «X.Y.Z – Hauptfokus» gelten als nicht
    bestanden; der Release-Workflow erinnert beim Anlegen des Nachfolgers daran
  - Release-Workflow und `release.py regel-pruefen` (M8, M9): Hinweis auf offene Pull Requests ohne
    Nachfolge-Meilenstein und Branches mit nicht gemergten Commits ohne Pull Request, ohne das Release aufzuhalten;
    neu `release.py aufraeumen-pruefen` für die Hinweise allein
  - Release-Workflow und `meilenstein-abschliessen` (M10): Nach jeder finalen Version startet `pages.yml`, wenn
    `[pages] aktiv` ist. Bisher zog die Seite erst beim Monatslauf nach. Eigene Release-Workflows brauchen dafür
    `actions: write`
  - Profil `eduksx-modul` (MV8): «Konformität prüfen» nennt fehlende Pflichtseiten W1–W8 eines Moduls mit Oberfläche
    als Hinweis (EduKSX-Architektur `docs/KONZEPT-MODULVORLAGE.md` §4.7). Gesucht werden öffentliche Routen mit den
    empfohlenen oder üblichen Pfaden; Ausnahme mit Begründung in `[konformitaet] abweichungen` (`pflichtseiten` bzw.
    `pflichtseite_w1` … `pflichtseite_w8`)
  - `docs/GITHUB-ABLAUF.md` §7 «Automatische Prüfung» und Skill `github-ablauf` sagen, welche Regel wer prüft.
    Vorabversion 0.15.0-beta.6.
- **Abschlussregeln für Version, Issue und Thread (#210):** Neuer Abschnitt 7 in `docs/GITHUB-ABLAUF.md` mit den
  Regeln M1–M10 (Version abschliessen), I1–I4 (Issue schliessen), T1–T5 (Chat oder Thread abschliessen) und der Ablage
  von MD-Dateien aus Chats unter `docs/plan/`, `docs/berichte/`, `docs/entscheide/`, `docs/pruefung/`. Abhaklisten in
  den Skills `github-ablauf` und `doku-nachfuehren`, Leitplanken in der AGENTS-Vorlage, Thread-Regeln im Abschnitt
  «Arbeitsweise» (`arbeitsweise_section()`), feste Felder in `docs/UEBERGABE.md` und in der PR-Vorlage. Entscheide
  K1–K4 vom 20.12.2026: Sammlungen bleiben als Vorrat (Versions-Meilenstein nur beim Schliessen als erledigt), Stamm von
  `docs/` bleibt für feste Dokumente, Thread schliessen ist erlaubt, wenn jeder offene Punkt ein Issue ist (ersetzt
  «Bleibt etwas offen, bleibt er offen»), keine repo-übergreifenden Issues und PRs (ausgenommen Update-PRs). Die
  Herleitung und Entscheide liegen in `docs/entscheide/ENTSCHEIDE-ABSCHLUSSREGELN-2026-12.md`. Automatik dazu (Release-Prüfung, Issue-Prüfung, Pages) folgt in #211. Vorabversion 0.15.0-beta.5.
- **CI sparsam, Stufe 3 (#203):** `[ci] betriebssysteme_pr` prüft Pull Requests nur auf diesen Systemen (z. B. ohne
  Windows); auf `main`, von Hand und wenn eine Datei nach `[ci] alle_systeme_bei` geändert ist (z. B. Skripte), laufen
  alle. Der Konformitäts-Hinweis «Push auf allen Branches» wertet `paths` unter `push` nicht mehr als Branch-Muster
- **Register der Datenschutz-Auflagen (#199):** Ab Personendaten (`[datenschutz] daten`) legt der Blueprint
  `docs/DATENSCHUTZ-AUFLAGEN.md` an: Tabellen «Prüfungen» und «Auflagen» mit Nummer, Prüfung, Schwere, Kurztext,
  Fundstelle und Status (Offen, In Arbeit, Im Test, 🟢 Erledigt), nach dem Register in EduKSX-Glossary. Ab «besonders
  schützenswert» steht die Beta-Regel darin (mergen als Beta nur mit Auflagen «vor dem Echtbetrieb» offen; vor dem
  Echtbetrieb alle Einwände erneut aufnehmen). Führt `docs/DATENSCHUTZ.md` schon einen Abschnitt «Register der
  Datenschutz-Auflagen» (z. B. Registry), bleibt das Register dort und keine zweite Datei entsteht; Pfad wählbar mit
  `[datenschutz] register`. `privacy-reviewer` und Skill `idg-zh-datenschutz` nennen das Register; Regel in
  `docs/GITHUB-ABLAUF.md` (Entscheid EduKSX-Architektur #137, gestuft). Vorabversion 0.15.0-beta.3.
- **Konformität: «Sitemap vorhanden» im Profil `eduksx-modul` (#198):** Neu `[konformitaet] profil` («auto»:
  `eduksx-modul`, wenn `[agenten] architektur_repo` auf EduKSX-Architektur zeigt). Im Profil verlangt die Prüfung bei
  Modulen mit Oberfläche (`routes/web.php`) die Seite `/sitemap` in `routes/*.php` (S1) und einen Vollständigkeitstest
  unter `tests/` mit «sitemap» im Dateinamen, der alle GET-Routen durchgeht (S7). Module ohne `routes/web.php` (z. B.
  Core) sind ausgenommen, sonst Ausnahme mit Begründung in `[konformitaet] abweichungen { sitemap = "…" }`. Regel S1–S7
  in EduKSX-Architektur `docs/KONZEPT-MODULVORLAGE.md` §4.5 (beschlossen 18.12.2026)
- **CI-Verbrauch, Vollbericht (#201):** `CI-VERBRAUCH.md` legt die Messung vom 04.–18.12.2026 und den Sparplan S1–S9 mit dem Stand der Umsetzung ab (nur im Blueprint, Manifest-Eintrag `blueprint`). Vorabversion 0.15.0-beta.2.
- **CI sparsam, Stufe 1 (#201):** Gleiche Prüfungen vor dem Merge, aber keine doppelten oder überholten Läufe
  (Messung 04.–18.12.2026 in EduKSX: rund 11 900 Minuten in 14 Tagen).
  - Entwurfs-PRs prüfen nur schnell: `pruefungen` nur auf dem ersten Betriebssystem bzw. mit `[ci] befehl_entwurf`,
    «CodeQL erweitert» erst bei «Bereit zur Prüfung» (`ready_for_review` als Auslöser). Schalter
    `[ci] entwurf_schnell`, `[codeql] entwurf_ueberspringen`. Hört ein Workflow nicht auf `ready_for_review`, prüft
    `ci_plan.py` auch Entwürfe vollständig, damit vor dem Merge nie ein eingeschränkter Lauf stehen bleibt
  - Baustein `ci_plan.py nur-doku` gibt zusätzlich `entwurf` und `voll` aus: eigene Test-Workflows (z. B. Registry
    `ci`, Core `tests`) lassen langsame Jobs mit `if: needs.plan.outputs.voll == 'true'` im Entwurf weg
  - «CodeQL erweitert» analysiert im PR nur, wenn Code oder Workflows geändert sind (`[codeql] nur_bei_code`), dazu
    weiter auf `main` und wöchentlich; ein neuer Push bricht den laufenden PR-Lauf ab (`concurrency`)
  - «Konformität prüfen» nennt Workflows mit Push auf allen Branches und Pull-Request-Workflows ohne `concurrency`
    als Hinweis
  - Regeln mit Beispiel in `docs/GITHUB-ABLAUF.md` §6

### Geändert

- **Release-Regel und issue-status (#207):** Nur offene Issues auf `_3 Beta-Test` halten eine Version an; ein
  geschlossenes Issue gilt nie als im Test. `issue_status.py` läuft weiter, wenn ein Label schon entfernt ist (HTTP
  404), statt abzubrechen.
- **Wertliste «vermarkten» (#199):** `third_party.py` führt `frei`, `bedingungen` und `klaeren` (dazu `nein` für
  ausgeschlossene Nutzung); `docs/LIZENZEN.md` zeigt «✅ frei», «🔶 mit Bedingungen», «❔ klären». Frühere Werte `ja`
  und `prüfen` werden weiter gelesen und als `frei` bzw. `klaeren` geführt. Bestehende Lizenzübersichten gelten danach
  als veraltet und werden mit `third_party.py --lizenzen` neu erzeugt (Entscheid EduKSX-Architektur #139)

## [0.14.0] – 2026-12-17

### Hinzugefügt

- **Status-Label nach dem Merge automatisch nachführen (#187):** `issue-status.yml` reagiert neu auch auf Pull
  Requests aus demselben Repository. Wird ein Pull Request mit `Refs #n` geöffnet, wechselt ein offenes Issue mit
  `_1 bereit` auf `_2 in Arbeit`; wird er in den Standard-Branch gemergt, wechselt `_2 in Arbeit` auf `_3 Beta-Test`.
  Issues mit `triage` bleiben unverändert (Freigabe bei der projektverantwortlichen Person). Teil-PRs eines Vorhabens
  tragen `Teil von #n`: Das Issue bleibt nach dem Merge auf `_2 in Arbeit`. Geschlossene, nicht gemergte Pull
  Requests und Pull Requests aus Forks ändern nichts. Aus dem PR-Text werden nur Issue-Nummern gelesen; das Skript
  stammt aus dem Ziel-Branch, nie aus dem Pull Request
- **Repository-Variablen über `blueprint.toml` nachführen (#193):** «Einstellungen anwenden» legt `[[variablen]]` nicht
  nur an, sondern führt bei geändertem Wert auch nach (Bereich `actions` oder `umgebung:<name>`), etwa einen Schalter
  wie `NPM_VEROEFFENTLICHEN`. Namen nach üblichem Geheimnis-Muster (TOKEN, KEY, SECRET, PASSWORD …) und `GITHUB_…`
  werden abgelehnt; nicht gelistete Variablen bleiben unberührt. Token-Recht: «Variables» bzw. «Environments»: Read
  and write (ANLEITUNG-EINSTELLUNGEN.md)
- **Konformität: Jobs ohne Zeitlimit (#194):** «Konformität prüfen» nennt Jobs in `.github/workflows/` ohne
  `timeout-minutes` als Hinweis (Datei und Job), Aufrufe wiederverwendbarer Workflows ausgenommen. Ohne Zeitlimit
  bricht GitHub einen hängenden Schritt erst nach 6 Stunden ab. Alle Workflows und Vorlagen des Blueprints haben ein
  Zeitlimit je Job (Test dazu); Regel in `docs/GITHUB-ABLAUF.md`
- **«Pakete aus Releases» in Unterordnern (#192):** Jeder Eintrag in `[paket_releases] pakete` kennt ein optionales
  `ordner` (z. B. `"testplattform-dev"`). package.json und package-lock.json werden dort gelesen und nachgeführt, die
  Suche nach Kennungen bleibt auf den Ordner beschränkt; Branch und PR-Titel nennen den Ordner. Ohne `ordner` bleibt
  alles wie bisher. Dependabot nimmt die Pakete wie bisher im npm-Block aus

- **«Pakete aus Releases» erkennt auch den Bezug über npm (#188):** Steht ein Paket aus `[paket_releases] pakete` als
  einfache Versionsangabe in `package.json` (`1.2.3`, `^1.2.3`, `~1.2.3`), vergleicht der Workflow die Version aus
  `package-lock.json` mit dem neuesten Release des Repositorys und schlägt die neuere wie bisher als Pull Request vor:
  CHANGELOG-Einträge seit der eigenen Version, «Übernahme nötig» obenauf. Vorgeschlagen wird eine Version erst, wenn
  sie auf npm abrufbar ist. Die Form mit Release-Adresse bleibt unverändert. Dependabot lässt die Pakete dieser Liste
  im npm-Block aus (`ignore`), damit kein zweiter Pull Request entsteht

### Behoben

- **Gemeinsame Skills mit dem Namen eines Team-Skills (#185):** Skills aus `[agenten] skills_quelle` bleiben nur noch
  aus, wenn der Blueprint im Projekt tatsächlich einen gleichnamigen Skill anlegt (`github-ablauf` immer, Team-Skills
  nur mit `agenten.team = true` und nicht in `ohne_rollen`). Ohne Entwicklungsteam kommen so `user-story`,
  `db-standards` usw. aus der Quelle an. Fehlt beim ersten Update noch `BLUEPRINT_SKILLS_TOKEN`, weil im Projekt das
  bisherige `aktualisieren.py` läuft, sagt der Hinweis, dass die Skills mit dem nächsten Update-Lauf kommen
- **`release.py set` führt package-lock.json nach (#191):** Ist `package.json` die Versionsdatei, setzt `set` die
  Version auch in `package-lock.json` (oberste `version` und `packages[""].version`); `check` meldet eine Abweichung
  zwischen beiden Dateien
- **Pakete aus Releases ändern nur den gelesenen Abschnitt (#195):** Der PR hebt die Angabe nur im Abschnitt an, aus
  dem sie gelesen wurde (`dependencies`, `devDependencies` oder `optionalDependencies`). `peerDependencies` bleiben
  unverändert, weil sie bewusst einen Verträglichkeitsbereich nennen
- **Release trotz veraltetem Meilenstein-Zähler (#190):** `release.py` zählt die offenen Issues des Release-Meilensteins
  selbst (ohne Pull Requests) statt dem Zähler `open_issues` von GitHub zu vertrauen, der nach dem Schliessen
  veralten kann. Weicht der Zähler ab, erscheint ein Hinweis im Lauf; die Gründe gegen ein Release nennen die offenen
  Issues mit Nummer

## [0.13.0] – 2026-12-17

### Hinzugefügt

- **Vorlage für signierte Images und gemeinsames Basis-Image (#166):** Neu `[container]`. Der Workflow
  `container.yml` baut je Modul ein Image (`images`), pusht es nach ghcr.io, signiert es mit cosign ohne Schlüssel
  (OIDC/Sigstore) und hängt einen Herkunftsnachweis an; Pull Requests bauen nur. Jeder Lauf prüft, dass das Image
  nicht als root läuft. Mit `basis = true` legt `apply.py` das gemeinsame Basis-Image `docker/basis/` an: eigener
  Benutzer «app», Healthcheck (Web über `HEALTH_URL`, Worker und Scheduler über eine Herzschlag-Datei) und ein
  Entrypoint für die Rollen web, worker und scheduler (`WEB_BEFEHL`, `WORKER_BEFEHL`, `SCHEDULER_BEFEHL`). Das Konzept
  «ein Image je Modul» bleibt; die Module bauen mit `FROM …-basis@sha256:…` darauf auf
- **Abschnitt «Arbeitsweise» in CLAUDE.md (#176):** Neu `[agenten] arbeitsweise` (Standard `true`). CLAUDE.md erhält
  zwischen den Marken `blueprint:arbeitsweise` die Grundsätze in fester Reihenfolge (Konzepte, Datenschutz,
  Bedienbarkeit, Geschwindigkeit, Wartbarkeit) und die Regeln zur Zusammenarbeit: Schweizer Schreibweise, Tokenkosten
  mitdenken, Fragen und Entscheide als Kachel mit Empfehlung und der Option «Eigener Text» (auch für Mergen, Abhaken
  im Test und Schliessen), Issues und PRs in Kacheln immer mit Link, neue Issues mit `triage`, Dokumente mit Status je Punkt (Offen, In Arbeit, Im Test, Erledigt). Mit `architektur_repo` nennt der Abschnitt das
  Architektur-Repository. `apply.py` bzw. der Update-PR führt den Abschnitt auch in bestehenden, angepassten
  CLAUDE.md nach; der übrige Text bleibt. Der Blueprint selbst hat neu eine `CLAUDE.md`
- **Workflows als Referenz statt Kopie (#165):** Neu `[aktualisieren] workflows_als = "referenz"`. Statt der Kopien
  erhält das Projekt je Workflow einen kurzen Aufruf (`workflow_call`), gepinnt auf den Commit des Blueprints, mit
  denselben Auslösern und Rechten; der aufgerufene Workflow holt die Skripte aus demselben Commit. Der Update-PR ändert
  danach nur noch den Commit. Betrifft Release, Issues, Meilensteine, Konformität, Einstellungen, CodeQL,
  Fremdkomponenten, Aufräumen und Pakete aus Releases; `pruefungen.yml` und `blueprint-aktualisieren.yml` bleiben
  Kopien. Für eigene Workflows stellt die Action `.github/actions/blueprint-skripte` die Skripte im gepinnten Stand
  bereit. Die Konformität prüft neu «Workflows als Referenz auf dem Blueprint-Stand». Standard bleibt «kopie»
- **Pages-Unterseite «Repository-Einstellungen» (#169):** Jedes Projekt mit GitHub Pages erhält `einstellungen.html`,
  erzeugt von `konformitaet.py --seite` bei jedem Deploy (`pages.yml`), nach Änderungen an `blueprint.toml` bzw. einem
  Update und monatlich. Zuerst die Abweichungen: offene Befunde, bewusste Ausnahmen mit Begründung und weitere
  Abweichungen von der Vorgabe; danach die wichtigsten Einstellungen (Vorgabe des Blueprints und Wert im Projekt) und
  alle geprüften Regeln. Neu `[konformitaet] abweichungen = { kennung = "Begründung" }` für bewusste Ausnahmen, auch
  für Schalter «von Hand» (z. B. `release_immutability`), die dann nicht mehr als offen gelten. Die Projektseite
  verlinkt die Unterseite (bei unveränderter Blueprint-Startseite auch nachträglich). Ein unverändert erzeugter
  `pages.yml` wird beim Update ersetzt (`templates/frueher/`). Ausschalten: `[pages] einstellungen = false`. Die Seite
  ist öffentlich, auch bei privaten Repositorys

### Behoben

- **Kein neues `BLUEPRINT_ADMIN_TOKEN` beim Einrichten jedes Repositorys (#168):** `apply.py` prüft als
  Eigentümer:in, ob das Secret im Projekt steht (nur Namen, nie Werte). Steht es dort, kommt kein Hinweis zum Token,
  nur «Workflow starten»; fehlt es, nennt `apply.py` den direkten Link und verlangt das bestehende Token, kein neues.
  Ist die Umgebungsvariable `BLUEPRINT_ADMIN_TOKEN` bzw. `BLUEPRINT_MELDE_TOKEN` gesetzt, trägt `apply.py` das
  fehlende Secret selbst ein (`gh secret set`, Wert nur über die Standardeingabe). Hinweise in «Einstellungen
  anwenden» und «Konformität prüfen», CHECKLISTE.md, ANLEITUNG-EINSTELLUNGEN.md (Teil A nur einmal, Token im
  Passwortmanager ablegen) und die KI-Anweisungen entsprechend angepasst

### Geändert

- **AGENTS.md-Block gekürzt, Abläufe im Skill `github-ablauf` (#167):** Der Abschnitt «GitHub-Ablauf und Releases»
  enthält nur noch die Leitplanken. Die Abläufe (Issue anlegen, Meilensteine, Release, Einstellungen, Blueprint-Update,
  Abschluss) stehen im neuen Skill `.claude/skills/github-ablauf/SKILL.md`, den jedes Projekt erhält, auch ohne
  Entwicklungsteam. Neu `[agenten] architektur_repo = "owner/name"`: Abweichungen vom Konzept laufen dann immer über
  das Architektur-Repository (Regel in AGENTS.md und Punkt in der PR-Vorlage). Neu `[agenten] skills_quelle` und
  `skills_gemeinsam`: gemeinsame Skills aus einem anderen Repository (z. B. einer Registry) übernimmt `apply.py` bzw.
  der Update-PR nach `.claude/skills/`
- **Abschluss eines Chats oder Threads (#163):** Ist alles erledigt, führt der Agent die Übergabedatei
  `docs/UEBERGABE.md` nach (Stand, offene Punkte, Entscheide) und schliesst den Chat bzw. Thread danach; bleibt etwas
  offen, bleibt er offen. Steht in der AGENTS.md-Vorlage, in `docs/UEBERGABE.md`, im Skill `doku-nachfuehren`, in
  `docs/GITHUB-ABLAUF.md` und als Schlussschritt in den KI-Anweisungen der Webseite

## [0.12.0] – 2026-12-16

### Hinzugefügt

- **Reine Doku-Änderungen auch in eigenen Test-Workflows überspringen (#157):** `ci_plan.py nur-doku` liefert mit
  denselben Mustern wie `[ci]` die Ausgabe `nur_doku`; eigene Workflows (z. B. `tests.yml` bei `[ci] aktiv = false`)
  überspringen damit die Tests, der Pflicht-Job bleibt grün, ohne `paths-ignore`. Beispiel in `docs/GITHUB-ABLAUF.md`
  §6. `ci_plan.py` kommt deshalb in jedes Projekt. Der Pages-Ordner (`[pages] ordner`, z. B. `site/**`) zählt als
  Doku, auch für «pruefungen» und «CodeQL erweitert». «Konformität prüfen» gibt einen Hinweis (nie «nicht
  bestanden»), wenn ein eigener Test-Workflow mit Pflichtprüfung den Schritt nicht hat
- **Stufe zur Laufzeit für ein befördertes Image (#154):** `release.py build-info --laufzeit` liefert `APP_VERSION`
  (DEV), `APP_VERSION_RELEASE` und `APP_COMMIT`; der Stack setzt `APP_STUFE` je Umgebung.
  `release.py stufe-pruefen --stufe beta|rc|stabil` prüft vor dem Ausrollen, ob Stufe und Version zusammenpassen. Die Anzeige je Stufe steht in
  `docs/GITHUB-ABLAUF.md` («Stufe in der Anwendung anzeigen», zwei Varianten) und als Vorgabe in
  `release.laufzeit_anzeige`
- **Optionaler Baustein «Test-Stacks sofort ausrollen» (#155):** `[test_ausrollen]` bringt den wiederverwendbaren
  Workflow `test-ausrollen.yml` (Umgebung «test», `permissions: {}`, nur Standardbibliothek), der den Komodo-Webhook
  der Test-Stacks signiert aufruft. `apply.py` legt die Umgebung «test» (nur `main`) und die Variablen `KOMODO_URL`,
  `KOMODO_TEST_STACKS`, `KOMODO_BRANCH` an; das Secret `KOMODO_WEBHOOK_SECRET` nur von Hand (kein Platzhalter). Ohne
  Secret grün mit Hinweis, nur Stacks mit «-test» im Namen. Anleitung in ANLEITUNG-EINSTELLUNGEN.md (C3)
- **`/milestone move NUMMER [ZIEL]`:** verschiebt die offenen Issues eines Meilensteins in den Zielmeilenstein bzw.
  ohne Ziel in den nächsten offenen Meilenstein mit höherer Version. Pull Requests und Issues mit `_3 Beta-Test`
  bleiben, damit sie zur Version getestet und geschlossen werden. Erleichtert das Aufräumen vor einem Release
  (Wunsch aus dem Pilot EduKSX-Glossary)

### Geändert

- **Entwicklungsteam: Skills statt Spezialagenten (`agenten.team`, #152):** Wissen und Abläufe liegen jetzt als Skills
  nach dem offenen Standard Agent Skills in `.claude/skills/`: `user-story`, `idg-zh-datenschutz`, `db-standards`,
  `ui-richtlinien` und `doku-nachfuehren`. Als Subagents bleiben nur Rollen, die einen eigenen Kontext, eingeschränkte
  Rechte oder einen unabhängigen Blick brauchen: `architect`, `database-designer`, `tester`, `reviewer` und
  `privacy-reviewer`. `privacy-reviewer` und `database-designer` laden ihren Skill beim Start (`skills:`). Den Code
  schreibt der Hauptchat; der Abschnitt «Entwicklungsteam» in CLAUDE.md beschreibt den neuen Ablauf. Subagents
  verweisen Rückfragen an die Teamleitung, da sie einander nicht aufrufen können
- `developer`, `product-owner`, `doc-writer` und `ui-designer` entfallen. `apply.py --aufraeumen` meldet ihre Dateien
  aus früheren Versionen als Ballast und entfernt sie nach Rückfrage; eigene Fassungen bleiben. Alte Namen in
  `agenten.ohne_rollen` gelten für den passenden Skill weiter
- Version 0.12.0-beta.2 (Vorabversion; Meilenstein 0.12.0)
- Version 0.12.0-beta.3 (Vorabversion; Meilenstein 0.12.0)

## [0.11.1] – 2026-12-11

### Behoben

- **Schema-Prüfung kennt `meilensteine.zuordnung` (#148):** Die Vorlage nennt den Schlüssel, den
  `issue_milestone.py` liest, jetzt auskommentiert. Projekte mit eigener Zuordnung (z. B. ein Meilenstein je
  Teilprojekt) bekommen dafür keine Warnung von `apply.py` und keine offene Regel in der Konformität mehr.
  `setup-node` in `pruefungen.yml` und in der Vorlage `installer.yml` auf v7.2.0, wie Dependabot es in den Projekten
  setzt
- Version 0.11.1-beta.1 (Vorabversion; Meilenstein 0.11.1)
- **Umgebung «entwicklung» ohne Prüfer (#145):** `advanced.py` schickt `prevent_self_review` nur noch mit, wenn die
  Umgebung Prüfer hat. GitHub lehnte neue Umgebungen ohne Prüfer bisher ab
- **Vorlagen bestehen `prettier --check` auch mit älteren Versionen (#146):** Stern in `KONZEPT-*.md`
  (`docs/UEBERGABE.md`) und `installer-*` (`docs/PROJEKTSTART.md`) im Code, Leerzeile nach `Refs #` in der PR-Vorlage.
  Der Selbsttest prüft die erzeugten Dateien zusätzlich mit Prettier 3.8.1
- **Konformität: interne Pakete ohne Paket-Ökosystem (#147):** Hat `dependabot.yml` nur `github-actions` (Paketdatei
  fehlt noch), gilt die Regel «Dependabot nimmt interne Pakete aus» als nicht anwendbar statt als nicht bestanden
- Version 0.11.1-beta.2 (Vorabversion; Meilenstein 0.11.1)

## [0.11.0] – 2026-12-10

### Neu

- **Eigener Release-Workflow (#124):** `versionierung.release_workflow` nennt den Workflow, der Tag und Release
  anlegt. Standard ist `"release.yml"` des Blueprints. Mit einem eigenen Workflow (z. B. `"installer.yml"` eines
  Desktop-Projekts, der das Release selbst erstellt) kommt `release.yml` nicht ins Projekt (vorhanden = Ballast), und
  `release.py github-release` tut nichts mehr, damit kein zweites Release versucht wird (bisher rot, sobald der
  eigene Workflow schneller war). Für die Release-Regel ruft der eigene Workflow neu `release.py regel-pruefen X.Y.Z`
  (Exit 1 mit Gründen) vor und `release.py meilenstein-abschliessen X.Y.Z` nach dem Release auf. Konformität,
  Release-Gate, AGENTS.md und GITHUB-ABLAUF.md nennen den eigenen Workflow
- **Renovate für interne Pakete (#129):** Neuer Abschnitt `[renovate]` mit `pakete` (z. B. `["eduksx/core"]`) und
  `intervall`. Daraus entsteht `renovate.json` (nur diese Pakete, Label `abhaengigkeiten`, kein Automerge,
  `rangeStrategy: bump`, ohne Dependency Dashboard), und `.github/dependabot.yml` nimmt sie per `ignore` aus. Eine
  unverändert erzeugte `dependabot.yml` wird dabei auch beim Aktualisieren nachgeführt. Die Konformität prüft beides,
  «Von Hand» nennt die Installation der Renovate-App (Kennung `renovate_app`). Ohne `[renovate]` ändert sich nichts
- **Start-Checkliste für bestehende Repositorys (#130):** Drei neue Fragen (nur bei «bestehend»): eigene CI, eigener
  Release-Workflow und Befehl zum Setzen der Version. `start.py` schlägt die vorhandenen Workflows unter
  `.github/workflows/` vor (Workflows aus dem Blueprint ausgenommen) und findet Release-Skripte wie
  `packaging/release.py`. Mit eigener CI bleibt `pruefungen` aus (`[ci] aktiv = false`), `release_nach` und
  `pflicht_pruefungen` nennen diesen Workflow bzw. seine Jobs; mit eigenem Release-Workflow setzt sie
  `release_workflow`, `release_befehl` und lässt `release_dateien` leer. Neue Repositorys: wie bisher
- **Webseite einmal ausliefern (#133):** «Projekte-Übersicht» baut die Webseite nur noch neu, wenn sich die Daten
  der Übersicht (ohne Prüfzeit) geändert haben (`konformitaet.py --uebersicht-vergleich`). «blueprint-site»
  wiederholt den Deploy einmal nach 45 Sekunden, wenn GitHub das Artefakt noch nicht findet
- **Markdown wie Prettier (#134):** `start.py --markdown` schreibt die Start-Checkliste prettier-konform (Stern
  maskiert, Einzug ab Frage 10). Die Markdown-Dateien im Wurzelordner sind formatiert, und der Selbsttest prüft sie
  mit `prettier --check`
- **Prüfsummen der Blueprint-Dateien (#139):** `apply.py` schreibt im Projekt `.github/blueprint/DATEIEN` mit
  Prüfsumme (SHA-256, Zeilenenden LF) und Status je Blueprint-Datei: `ok`, `offen` (Konflikt oder Workflow ohne Recht
  nicht übernommen) oder `eigen`. `--aktualisieren` erkennt angepasste Dateien damit ohne Git-Historie des Blueprints;
  ohne Eintrag gilt wie bisher der Commit in VERSION bzw. jeder frühere Stand (#138). Neue Regel der Konformität
  «Blueprint-Dateien vollständig übernommen»: mit offenen Dateien gilt das Projekt als teilweise aktualisiert, auch
  wenn VERSION schon den neuen Stand nennt (Review REV-001, REV-003). Neu `[aktualisieren] eigene_dateien` für
  bewusst selbst gepflegte Dateien: Updates ersetzen sie nicht und zählen sie nicht als offen. Der Update-PR führt
  Konflikte und offene Dateien gemeinsam auf
- **Schema-Prüfung der Konfiguration (#143):** `apply.py` meldet unbekannte Abschnitte und Schlüssel in
  `.github/blueprint.toml` (mit Vorschlag bei Tippfehlern, z. B. «gemeint aktualisieren.kanal?») und falsche Typen
  gegenüber der Vorlage. Die Konformität hat dafür die Regel «Konfiguration ohne unbekannte Einstellungen» (geprüft
  vom Blueprint aus, also in der Projekte-Übersicht). Bisher wurde ein falsch geschriebener Schlüssel still ignoriert
- **Updates nur aus Releases (#143):** «Blueprint aktualisieren» wählt den neuen Stand aus den veröffentlichten
  Releases des Blueprints (ohne Entwürfe, Vorabversionen nur im Kanal beta), nicht mehr aus den Tags. Die Tags bleiben
  Rückfall, wenn die API nicht erreichbar ist (Review REV-007)
- **Release fortsetzbar, SBOM Pflicht (#143):** Gibt es den Tag schon, aber kein Release, legt
  `release.py github-release` das Release zum Tag nach (Prüfungen und Dateien des Tag-Commits). Ist `release_dateien.sbom`
  eingeschaltet und die SBOM nicht verfügbar, entsteht kein Release mehr ohne sie: der Lauf scheitert mit Hinweis
  auf den Abhängigkeitsgraphen; danach holt der nächste Lauf das Release nach (Review REV-010)

### Geändert

- **Ohne Secret kein Update-PR (#136):** «Blueprint aktualisieren» und «Pakete aus Releases» legen ohne
  `BLUEPRINT_ADMIN_TOKEN` keinen Pull Request mehr mit dem `GITHUB_TOKEN` an, sondern nennen den neuen Stand als
  Hinweis und bleiben grün. Bisher scheiterten sie dann immer, weil der Blueprint «Allow GitHub Actions to create and
  approve pull requests» bewusst ausschaltet
- **Release-Regel im eigenen Workflow prüfen (#136):** Mit `versionierung.release_workflow` meldet die Konformität
  «Release-Regel im eigenen Workflow» als nicht bestanden, wenn der Workflow `release.py regel-pruefen` oder
  `meilenstein-abschliessen` nicht aufruft (nicht bei `meilenstein_pflicht = false`)
- **Doku nachgeführt (#136):** Token-Aussage in README und Webseite, Anzahl Fragen der Start-Checkliste, Renovate in
  README, CHECKLISTE, GITHUB-ABLAUF und Liste «Von Hand» (Renovate-App), Release-Regel, DEV/Beta/Stempel und eigener
  Release-Workflow in der CHECKLISTE, alle Workflows in GITHUB-ABLAUF Abschnitt 6, `--ziel` in den KI-Anweisungen,
  Stufe `rc` in der Hilfe von `release.py`. Label `abhaengigkeiten` beschreibt auch Renovate und Pakete aus Releases

### Behoben

- **Anpassungen bei unbekanntem Stand schützen (#138):** Kennt `apply.py --aktualisieren` den früheren Blueprint-Stand
  des Projekts nicht (VERSION ohne Commit, Commit nicht mehr im Blueprint), ersetzt es eine abweichende Laufzeitdatei
  nur noch, wenn sie einem früheren Stand des Blueprints entspricht (Git-Historie, Zeilenenden egal). Sonst meldet es
  einen Konflikt wie bei #54. `--ueberschreiben` ersetzt weiterhin
- **Beta-Testprojekte in der Übersicht (#138):** Während einer Beta-Phase gilt in der Projekte-Übersicht, auf der
  Seite «Projekte» und bei `apply.py --pruefen` neben dem letzten finalen Stand auch die aktuelle Vorabversion als
  aktuell. Ein Testprojekt mit `[aktualisieren] kanal = "beta"` erscheint dort nicht mehr als veraltet
- **Update-PR nachholen (#138):** Gibt es den Branch `blueprint/X.Y.Z` schon, aber keinen Pull Request dazu (Push
  gelang, PR nicht), legt «Blueprint aktualisieren» den PR beim nächsten Lauf an. Mit PR, auch geschlossenem, bleibt
  es beim Hinweis
- **`triage` beim Schliessen entfernen (#138):** `issue_status.py` räumt beim Schliessen auch `triage` ab, etwa bei
  einer Meldung, die in der Triage als «Nicht geplant» oder Duplikat geschlossen wird. Die Liste der Status-Labels
  entspricht der von `apply.py`
- **Vorlage `blueprint.toml`:** Der Kommentar zu `[pages]` nennt die Ausnahme bei Schutzbedarf vertraulich/geheim (#94)

## [0.10.0] – 2026-12-10

### Neu

- **Release-Regel (#120):** Eine finale Version `X.Y.Z` entsteht nur, wenn ihr Release-Meilenstein «X.Y.Z – …»
  existiert, alle Issues darin geschlossen sind und keines mehr auf `_3 Beta-Test` steht. Sonst legt `release.yml`
  kein Tag an und nennt den Grund; der nächste Push holt es nach. Nach dem finalen Release schliesst der Workflow den
  Meilenstein und legt den nächsten an («X.Y+1.0», falls noch kein höherer offen ist). Braucht `issues: write` in
  `release.yml`; ausschalten mit `versionierung.meilenstein_pflicht = false`
- **Drei Stufen:** DEV-Versionen `X.Y.Z-dev.N+JJJJMMTT.HHMM` (neu `release.py dev-version`, künftige Version aus dem
  offenen Meilenstein, `--docker` für Image-Tags) gehen nur auf DEV und bekommen nie Tag oder Release. Vorabversionen
  `X.Y.Z-beta.N` (Pre-Release) gehen nur auf TEST bzw. in den Kanal «Beta». PROD bekommt nur finale Versionen. Doku
  in GITHUB-ABLAUF.md, AGENTS.md und den Umgebungs-/Kanaltexten nachgeführt
- **Beta-Kanal für Blueprint-Updates:** `[aktualisieren] kanal = "beta"` bringt einem Testprojekt auch Vorabversionen
  des Blueprints als Update-PR; alle anderen bekommen weiterhin nur finale Versionen. Projekte-Übersicht und
  Webseite vergleichen bzw. zeigen bei einer Vorabversion den letzten finalen Stand
- **Beta-Stempel (#114):** `release.py build-info --stufe dev|beta|rc|stabil` liefert `APP_VERSION`, `APP_STUFE` und
  `APP_COMMIT` für den Build (direkt für `$GITHUB_ENV`). `stabil` verlangt eine finale Version, `beta`/`rc` eine
  Vorabversion. GITHUB-ABLAUF.md beschreibt die Anzeige: Stempel hinter der Version auf DEV und TEST, auf PROD keiner;
  ohne `APP_STUFE` gilt `dev`

### Geändert

- **Blueprint-Version:** Vorabversionen `X.Y.Z-beta.N` sind erlaubt (Einträge unter «Unveröffentlicht», Abschnitt
  erst mit der finalen Version), DEV-Versionen nie

## [0.9.0] – 2026-12-10

### Neu

- **Pakete aus GitHub-Releases aktuell halten:** Neuer Workflow «Pakete aus Releases» (`paket-releases.yml`,
  `paket_releases.py`) für Pakete, die ein Projekt als Datei aus einem GitHub-Release bezieht
  (`…/releases/download/vX.Y.Z/…tgz` in `package.json`) und die Dependabot nicht erkennt. Täglich: neuestes Release
  prüfen, bei neuerer Version PR «<Paket> X.Y.Z übernehmen» mit Adresse, Lockfile und den CHANGELOG-Einträgen seit
  der eigenen Version; Einträge mit «**Übernahme nötig**» als Liste zum Abhaken oben, mit `kennung` (z. B. `EDX-UI`)
  hervorgehoben, was das Projekt laut Kennungen im Code nutzt. Eingerichtet nur mit `[paket_releases] pakete`
  (Anlass: EduKSX-UI #197, DS36)
- **Status-Labels beim Schliessen abräumen (#113):** Neuer Workflow `issue-status.yml` (immer dabei). Wird ein Issue
  als erledigt geschlossen und ist die Testliste vollständig abgehakt, entfernt er `_1 bereit`, `_2 in Arbeit` und
  `_3 Beta-Test`; «geschlossen» ist der Status «erledigt». Ist noch ein Kästchen `- [ ]` offen (Codeblöcke zählen
  nicht), öffnet er das Issue wieder und schreibt einen Kommentar. Als «Nicht geplant» oder Duplikat geschlossene
  Issues verlieren nur das Status-Label. Bereits geschlossene Issues mit Status-Label einmalig von Hand bereinigen

## [0.8.2] – 2026-12-08

### Behoben

- **Projekte-Übersicht bei API-Limit (#115):** Melden sich mehrere Projekte kurz nacheinander, kann das Kontingent von
  `BLUEPRINT_LESE_TOKEN` erschöpft sein. Bisher galten dann alle danach geprüften Repositorys als «nicht mit dem
  Blueprint eingerichtet» und verschwanden von der Seite «Projekte». Jetzt gilt ein Repository nur als nicht
  eingerichtet, wenn die Dateien nachweislich fehlen (HTTP 404); jeder andere Lesefehler oder ein erschöpftes Limit
  bricht die Übersicht mit einer Warnung ab. Issue «Projekte: Übersicht» und Seite bleiben dann unverändert, der
  nächste Lauf holt es nach

## [0.8.1] – 2026-12-07

### Behoben

- **Bestehende Rulesets werden ergänzt (#111):** «Einstellungen anwenden» bzw. `apply.py` legte das Ruleset
  «Standard-Branch schützen» nur an, wenn es fehlte; später hinzugekommene Regeln wie die Pflicht-Prüfungen aus
  `[repository] pflicht_pruefungen` kamen in älteren Projekten nie an (Konformität «Pflicht-Prüfungen vor dem Merge»
  nicht bestanden). Fehlende Regeln und Pflicht-Prüfungen werden jetzt ergänzt; vorhandene bleiben, nichts wird entfernt
- **paths-ignore nur bei Pflicht-Jobs (#111):** Die Regel «Pflichtprüfungen ohne paths-ignore» zählt nur noch Workflows,
  die einen Job aus `pflicht_pruefungen` enthalten. `paths-ignore` in anderen Workflows (z. B. einer eigenen `ci.yml`)
  blockiert keinen Merge

## [0.8.0] – 2026-12-07

### Neu

- **Projekte melden sich beim Blueprint (#109):** Der Workflow «Konformität prüfen» läuft auch nach dem Merge eines
  Update-PRs (Änderung an `.github/blueprint/VERSION`) und meldet danach das Ergebnis per `repository_dispatch`
  («projekt-gemeldet») an my-github-blueprint. Dort startet «Projekte-Übersicht», prüft alle Projekte mit dem eigenen
  Lese-Token (aus der Meldung wird nichts ungeprüft übernommen), schreibt das Issue «Projekte: Übersicht» und baut die
  Seite «Projekte» neu. Issue und Seite zeigen je Projekt neu die letzte Meldung (Zeit und Anlass, z. B.
  «Blueprint-Stand übernommen»). Private Repositorys melden ohne Namen und erscheinen weiterhin nur als Anzahl. Token:
  Secret `BLUEPRINT_MELDE_TOKEN` (nur Blueprint, «Contents: Read and write») oder `BLUEPRINT_ADMIN_TOKEN` mit Zugriff
  auf den Blueprint; ohne Zugriff nur ein Hinweis. Ausschalten: `[konformitaet] melden = false`

## [0.7.4] – 2026-12-07

### Behoben

- **CodeQL erweitert legt akzeptierte Funde nicht mehr neu an:** `codeql_issues.py` liest alle CodeQL-Issues (offen und
  geschlossen) und überspringt Funde, deren Issue als «Nicht geplant» geschlossen ist. Bisher kamen verworfene Funde
  nach jedem Lauf auf `main` als neue Issues zurück, weil die SARIF-Datei die Verwerfung im Security-Tab nicht kennt.
  Als «erledigt» geschlossene Funde, die wieder auftauchen, werden weiterhin neu angelegt

## [0.7.3] – 2026-12-07

### Geändert

- **Issue «Projekte: Übersicht» nur bei Befunden (#105):** Der Workflow «Projekte-Übersicht» hält das Issue nur offen,
  solange mindestens ein Projekt Pflichtregeln nicht besteht; sind alle in Ordnung, wird es aktualisiert und
  geschlossen. Die Seite «Projekte» wird bei jeder Prüfung neu gebaut und liest die Daten auch aus dem geschlossenen
  Issue. Auf der Seite startet ein Knopf die Prüfung über GitHub (#103)

## [0.7.2] – 2026-12-06

### Neu

- **Projekte-Übersicht auf der Webseite (#101):** Die neue Seite «Projekte» der Blueprint-Webseite zeigt für jedes
  Projekt den Blueprint-Stand, bestandene und nicht bestandene Pflichtregeln und die offenen Regeln. Der Workflow
  «Projekte-Übersicht» läuft neu zusätzlich dienstags und baut nach jeder Prüfung die Webseite neu; die Daten stehen
  als unsichtbarer Kommentar im Issue «Projekte: Übersicht». Private Repositorys erscheinen wie im Issue nur als
  Anzahl, ohne Namen und Befunde
- **Lizenzübersicht mit eigenem Text (#93):** `third_party.py --lizenzen` ersetzt in `docs/LIZENZEN.md` nur noch den
  markierten Block `<!-- third-party:liste -->`; von Hand geschriebene Einschätzungen bleiben, fehlt der Block, wird
  er angefügt. Die Prüfung «veraltet» vergleicht nur diesen Block. Das Feld `vermarkten` darf auch ein Objekt
  `{"stufe": "frei|bedingungen|klaeren|nein", "hinweis": "…"}` sein; der Hinweis steht in der Tabelle, und ein
  Lizenzwechsel bei «frei» bzw. «mit Bedingungen» verlangt eine neue Prüfung
- **Umgebungsvariablen für die Prüfungen (#92):** `[ci] umgebung = { NAME = "wert" }` gilt für «Vorbereiten» und
  «Prüfen», z. B. damit Desktop-Tests keinen echten Schlüsselbund abfragen

### Behoben

- **CodeQL erweitert neben dem Standard-Setup (#90):** Der Job `plan` erkennt das eingeschaltete Standard-Setup auch
  ohne Administrationsrecht: mit dem Secret `BLUEPRINT_ADMIN_TOKEN`, sonst anhand der letzten Analysen. Ist es nicht
  feststellbar, gibt es eine Warnung statt der stillen Annahme «aus»
- **Formatierer-konforme Dateien (#91):** Markdown und JSON, die `start.py`, `apply.py`, `release.py` und
  `third_party.py` schreiben (u. a. docs/\*.md, SECURITY.md, docs/third-party.json), bestehen `prettier --check`:
  Tabellen werden nach dem Einsetzen der Werte ausgerichtet, JSON mit 2 Leerzeichen. Der Selbsttest prüft das an einem
  Beispielprojekt (Web und Desktop)
- **Erstes Einrichten bestehender Projekte (#92):** «Einstellungen anwenden» bricht bei `admin_issue = 0` nicht mehr ab;
  `apply.py` findet ein schon angelegtes Admin-Issue, statt ein zweites anzulegen, und meldet die Nummer zum Eintragen.
  SHA-Pinning wird nicht eingeschaltet, solange Workflows Actions ohne Commit-SHA nutzen (Warnung nennt die Stellen).
  Liegt ein eigener CodeQL-Workflow im Repository, bleibt das Standard-Setup aus. Nach `--nur-dateien` sagt `apply.py`,
  dass der GitHub-Teil noch fehlt

## [0.7.1] – 2026-12-06

### Geändert

- Herkunft und Beispiele anonymisiert: Webseite und README nennen statt des Schulprojekts eine «Schul-Webanwendung»,
  der Beispielname in Start-Checkliste, `start.py` und `blueprint.toml` heisst «Schul-Intranet» (#99)

## [0.7.0] – 2026-12-06

### Neu

- **Ausnahmen mit Begründung (#94):** Bei proprietärer Lizenz (`projekt.lizenz = "proprietär"`, neu als Antwort in der
  Start-Checkliste) entfallen FUNDING.yml, docs/UNTERSTUETZEN.md und die Unterstützungsknöpfe; LICENSE wird als kurzer
  Text «Alle Rechte vorbehalten» mit Inhaber angelegt. Ab Schutzbedarf «vertraulich» ist GitHub Pages freiwillig, weil
  die Seite auch bei privaten Repositorys öffentlich ist. Die Konformität zeigt beides als «nicht anwendbar»

### Geändert

- Blueprint-Webseite zeigt den Stand seit 0.3: Aktualisieren per Pull Request, Projekte-Übersicht, Ausnahmen, Pins,
  Release-Texte und Prettier; beim Anwenden ist das Secret `BLUEPRINT_ADMIN_TOKEN` ein eigener Schritt (#95)

## [0.6.1] – 2026-12-06

### Behoben

- **Workflows Prettier-konform (#88):** Alle Workflows und Workflow-Vorlagen, die der Blueprint in Projekte bringt,
  bestehen `prettier --check`; Web-Projekte mit Prettier-Prüfung (z. B. markussxch) scheitern am Update-PR nicht mehr.
  Der Selbsttest prüft das mit einem eigenen Job «prettier»

## [0.6.0] – 2026-12-06

### Geändert

- **Sichtbarkeit von GitHub übernehmen (#78):** Fehlt `repository.sichtbarkeit` bzw. legt `apply.py` die Konfiguration
  neu an, gilt die Sichtbarkeit auf GitHub (statt «privat» aus der Vorlage); nur ein ausdrücklich konfigurierter
  Widerspruch führt weiter zu ✗ Sichtbarkeit

### Behoben

- Unter Windows zeigen Meldungen Pfade einheitlich mit `/` (#79)
- Deploy-Key: sauberer Dateiname aus dem Titel, z. B. `~/.ssh/server-pull` statt `server-–-pull` (#80)
- Der Probelauf mit `--aktualisieren` prüft die ergänzte Konfiguration und meldet eine fehlende Start-Checkliste wie
  der echte Lauf (#83)

## [0.5.0] – 2026-12-06

### Neu

- **Aktualisieren per Pull Request im Projekt (#54):** Der Workflow «Blueprint aktualisieren» (montags und von Hand,
  `[aktualisieren] workflow`) vergleicht `.github/blueprint/VERSION` mit dem neuesten Release des Blueprints und schlägt
  einen neueren Stand als Pull Request «Blueprint X.Y.Z übernehmen» vor: Änderungen, Release-Notes seit dem eigenen
  Stand, Hinweise von apply.py und Konflikte. Mit dem Secret `BLUEPRINT_ADMIN_TOKEN` (zusätzlich «Contents», «Pull
  requests», «Workflows»: Read and write) kommen auch Workflow-Dateien mit und die Prüfungen laufen im PR; mit dem
  `GITHUB_TOKEN` allein ohne Workflow-Dateien. Repository-Einstellungen bleiben bei «Einstellungen anwenden»

### Geändert

- **Eigene Anpassungen bleiben (#54):** `apply.py --aktualisieren` ersetzt eine Laufzeitdatei nicht mehr, wenn sie im
  Projekt gegenüber dem früheren Blueprint-Stand (Commit in `.github/blueprint/VERSION`) angepasst wurde, sondern
  meldet einen Konflikt; `--ueberschreiben` ersetzt weiterhin. In bestehenden Workflow-Vorlagen werden mit
  `--aktualisieren` die Action-Stände nachgeführt, eigene Anpassungen bleiben (#51)
- Probelauf und echter Lauf enden mit einer einzigen Zusammenfassung (#81)
- Der Blueprint folgt seinem Meilensteinkonzept: Der Job «Blueprint-Version» verlangt zu jeder neuen Version einen
  Release-Meilenstein «X.Y.Z – …»; die Meilensteine 0.2.1 bis 0.5.0 sind nachgetragen

## [0.4.0] – 2026-12-06

### Neu

- **Übersicht über alle Projekte (#53):** `konformitaet.py --alle OWNER` zeigt je Repository den Blueprint-Stand (⚠ wenn
  nicht aktuell), die Zahl der bestandenen und nicht bestandenen Pflichtregeln und die offenen Regeln; archivierte
  Repositorys, Forks und der Blueprint selbst fehlen. Der monatliche Workflow «Projekte-Übersicht» im Blueprint schreibt
  sie in das Issue «Projekte: Übersicht» (Label `uebersicht`). Lesen braucht das Secret `BLUEPRINT_LESE_TOKEN`
  (fein abgestuftes Token, nur lesen); ohne Secret gibt es nur einen Hinweis. Weil der Blueprint öffentlich ist,
  erscheinen private Repositorys dort nur als Anzahl (`--private anzahl`); die volle Liste gibt es lokal
  Repositorys, die nie mit dem Blueprint eingerichtet wurden, werden nur aufgezählt, nicht geprüft

## [0.3.0] – 2026-12-06

### Neu

- **Release-Texte aus dem CHANGELOG nachführen (#52):** Der Workflow «release» gleicht bei jedem Push die Texte
  bestehender Releases mit ihrem CHANGELOG-Abschnitt ab und führt sie nach; angehängte Dateien und der Zusatz nach
  «---» (Prüfsummen, SBOM, VirusTotal) bleiben. Umbrochene Zeilen werden für GitHub zusammengezogen

### Geändert

- **Actions in Workflow-Vorlagen immer aktuell (#51):** `apply.py` setzt beim Anwenden in jeder Workflow-Vorlage den
  Stand ein, den Dependabot in den Workflows des Blueprints hält; Vorlagen müssen nicht mehr von Hand nachgezogen
  werden. Actions, die nur in Vorlagen vorkommen, stehen in `vorlagen-pins.yml` (Job läuft nie). Projekte erhalten
  neue Stände mit `apply.py --aktualisieren`

## [0.2.1] – 2026-12-06

### Neu

- **Webseite mit Version und Release-Notes:** Die Blueprint-Seite zeigt die aktuelle Version und die Neuerungen; die
  Seite `versionen.html` listet alle Versionen mit den Notes aus diesem CHANGELOG. `site_bauen.py` baut beides, der
  Workflow «blueprint-site» läuft auch bei Änderungen an VERSION und CHANGELOG. In Projekte kommt davon nichts

### Geändert

- CHANGELOG 0.2.0: doppelter Abschnitt «Neu» zusammengeführt

## [0.2.0] – 2026-12-06

### Neu

- **Jede Änderung bekommt eine Version:** Ändert ein Pull Request etwas, das in Projekte kommt oder sie einrichtet,
  verlangt der Selbsttest (Job «Blueprint-Version», `versionspruefung.py`) eine höhere `.github/blueprint/VERSION` und
  einen CHANGELOG-Abschnitt dafür; nach dem Merge entsteht das Release. Projekte vermerken den übernommenen Stand
  weiterhin in ihrer `.github/blueprint/VERSION` (Version und Commit), die Konformität vergleicht ihn
- **Lizenzübersicht (#66):** `docs/LIZENZEN.md` aus der Liste der Fremdkomponenten (`third_party.py --lizenzen`), mit
  Feld «vermarkten» (ja, nein, prüfen); die monatliche Prüfung meldet eine veraltete Übersicht und verlangt bei einem
  Lizenzwechsel einer vermarktbaren Komponente eine neue Prüfung
- **Fremde Vorlagen (#65):** Regel für Web-Projekte (nie unter `public/`, Auslieferung über Allowlist hinter der
  Anmeldung) und `vorlagen_bereinigen.py` entfernt Autor, Firma usw. aus docx/xlsx/pptx (`--pruefen` meldet nur)
- **Testdaten (#64):** Regel in AGENTS.md: nur erfundene Daten, `.example`-Adressen, keine zufälligen Personennamen in
  Feldern, die auf Personendaten geprüft werden
- **Kein paths-ignore bei Pflichtprüfungen (#63):** Regel in AGENTS.md; die Konformität meldet `paths-ignore` in
  Workflows, sobald Pflichtprüfungen gesetzt sind
- **Lizenz (#56):** Öffentlich Pflicht, privat empfohlen. Die Konformität prüft die Lizenz, die GitHub in der
  Seitenleiste erkennt (`license.spdx_id`), privat ohne Lizenz nur mit Hinweis; `apply.py --sichtbarkeit` bricht ab,
  wenn ein Repository ohne Lizenz öffentlich gestellt werden soll; die Start-Checkliste führt «keine» als nicht
  empfohlen. Der Blueprint selbst steht jetzt unter der MIT-Lizenz
- **About ist zwingend (#55):** `apply.py` bricht ab (ausser im Probelauf), solange die Beschreibung fehlt oder weniger
  als drei Topics gesetzt sind; die Website fällt auf «auto» zurück. «Include in the home page» gilt 14 Tage nach
  `[start] datum` ohne Bestätigung als «nicht bestanden», die Konformität legt dann ein Issue an
- **Releases immer führen (#58):** Die Konformität meldet «nicht bestanden», wenn eine im CHANGELOG freigegebene
  Version oder ein geschlossener Release-Meilenstein kein Release `vX.Y.Z` hat oder ein Projekt nach 60 Tagen noch
  gar kein Release hat
- **GitHub-Pages-Seite in jedem Projekt (#57):** `[pages] aktiv = true` und Ordner `site` als Vorgabe, auch privat;
  fehlt `site/index.html`, legt `apply.py` eine einfache Projektseite an (Name, Zweck, Releases, Doku, Issues, Knöpfe
  «Unterstützen»), eine eigene Seite bleibt unberührt. «About» zeigt die Pages-Adresse; die Konformität prüft, ob die
  Seite eingeschaltet und erreichbar ist. Bewusst nicht `docs/`: Übergabe, Projektstand und Datenschutz würden sonst
  öffentlich
- **Sponsor-Seite in jedem Projekt (#59):** `.github/FUNDING.yml` und `docs/UNTERSTUETZEN.md` entstehen auch in
  privaten Repositorys; Vorgabe GitHub Sponsors `MarkusKeller8200` und Ko-fi `markussxch`, die Start-Checkliste fragt
  danach (mindestens ein Weg). Die Knöpfe `docs/unterstuetzen-*.svg` stehen in `docs/UNTERSTUETZEN.md` (neu mit
  «Unterstützt von») und im README neuer Projekte; die Konformität prüft beide Dateien, öffentlich ist der Schalter
  «Sponsorships» ein Punkt «Von Hand» zum Erledigen. Der Blueprint zeigt jetzt auch GitHub Sponsors
- **Branch-Schutz (#60):** `branch_schutz = false` nur noch mit Begründung (`branch_schutz_ohne`), sonst «nicht
  bestanden»; ohne Admin-Rechte meldet `apply.py` den fehlenden Schutz als «fehlgeschlagen» mit Anleitung
- **CodeQL bei reinen Doku-Änderungen überspringen:** «CodeQL erweitert» analysiert keine Pull Requests bzw. Pushes
  mehr, die nur Dokumentation ändern (`[codeql] nur_doku_ueberspringen`, `doku_muster`; Vorgabe wie `[ci]`). Der Job
  `plan` bleibt grün, die Analyse-Jobs werden übersprungen – ohne `paths-ignore`, damit Pflichtprüfungen den Merge nie
  blockieren. Der wöchentliche Lauf prüft weiter alles. Regel in `docs/GITHUB-ABLAUF.md` §6
- **Einstellungen von Hand für den eingebauten Browser:** `von_hand.py` führt jeden Schalter ohne API mit Kennung,
  Seite, Schalter-Text und Sollwert (`--json` für Agenten). Ein KI-Agent setzt sie im eingebauten Browser nur mit
  Zustimmung der verantwortlichen Person und trägt die Kennung in `[konformitaet] von_hand_erledigt` ein; die
  Konformität zeigt die Gruppe «Von Hand» (ANLEITUNG-EINSTELLUNGEN Teil D, Regel in AGENTS.md)
- **Branch aufräumen:** Workflow «Branch aufräumen» nach dem Vorbild von EduKSX-Glossary: zusätzlich sonntags und von Hand (Probelauf
  voreingestellt) für liegengebliebene Branches; gelöscht wird nur, was gemergt ist und seither keinen neuen Commit hat,
  nie Branches mit offenem Pull Request. Gilt für PRs auf jeden Ziel-Branch, nicht nur main

### Entfernt

- **Ordner `sponsoring/`** (Texte und Bilder für die Profile auf GitHub Sponsors und Ko-fi): gehört zum
  Internetauftritt und liegt neu im privaten Repo `markussxch-medien` unter `markussxch/ko-fi-sponsors/`. Im Blueprint
  bleiben `FUNDING.yml`, die Vorlage `docs/UNTERSTUETZEN.md` und die Knöpfe, die jedes Projekt bekommt

### Behoben

- «Einstellungen anwenden» im Probelauf: Die Actions-Richtlinie meldete einen Fehler (409), solange «ausgewählte
  Actions» noch nicht gesetzt war; jetzt wird sie nur geplant
- Konformität prüft jetzt den **Branch- und Tag-Schutz** (Gruppe «Schutz»: Ruleset für den Standard-Branch, Versions-Tags
  `v*`, Pflicht-Prüfungen). Bisher blieb ein fehlendes Secret `BLUEPRINT_ADMIN_TOKEN` unbemerkt: «Einstellungen
  anwenden» endete grün mit einem Hinweis, GitHub zeigte weiter «Your main branch isn't protected»
- «Branch aufräumen» lief nach jedem Merge rot, wenn GitHub den Branch schon selbst gelöscht hatte
  («Automatically delete head branches»): die 404-Antwort gilt jetzt als erledigt

## [0.1.0] – 2026-11-29

### Neu

- Start-Checkliste vor dem Einrichten und vor dem Grundgerüst, mit Antworten zum Anklicken; Zielgruppe, öffentliche
  Organe, Schutzbedarf, Topics, Website und Umgebungen (DEV/TEST/PROD)
- Ziel-Repository ohne Ballast: nur die Dateien der eingeschalteten Funktionen (Manifest), `--aufraeumen` (#4)
- Blueprint-Version im Projekt und `apply.py --aktualisieren` (#15); Migration älterer Konfigurationen, Konflikte (#24)
- Pflichtregeln für alle Projekte und Konformitätsprüfung: `apply.py --pruefen`, `konformitaet.py --alle`, Workflow
  «Konformität prüfen» mit Issue (#25)
- Datenschutz-Vorlagen je nach Schutzbedarf (#22); SBOM und Herkunftsnachweis für Releases (#23)
- Entwicklungsteam als Claude-Subagents, Schalter `agenten.team` (#28)
- Issue- und Meilensteinkonzept im Blueprint selbst: Formulare, Sammlungen, Release-Meilensteine, Admin-Issue
- Workflows «Einstellungen anwenden» (#36) und «Branch aufräumen»; Anleitung dazu und Liste «Von Hand» mit Empfehlung (#41)
- Marke bzw. CI-Farben im Vorschaubild (#30)

### Geändert

- Release-Gate: kein Release ohne vorausgehende Prüfung, Pflichtprüfungen auf vorhandene Workflows abgestimmt (#20, #21)
- Actions auf Commit-SHA gepinnt (#9), Dependabot für den Blueprint (#8), Selbsttests (#7)
- Desktop-Vorgaben in der Start-Checkliste vervollständigt (#12), keine Platzhalter-Secrets (#11)
- Meldungen von milestone_admin.py auf Deutsch (#14), Kommentare in blueprint.toml bleiben ausgerichtet (#13)
- README als kurzer Einstieg (#16); Befunde aus dem ersten Praxistest umgesetzt (#27)

### Behoben

- Beispielwerte für das Deployment wurden in jedes Projekt übernommen (#5)
- Desktop: `release_nach` nannte den Workflow «installer», den es nicht gab (#6)
- milestone-admin funktionierte nicht in Repositorys von Organisationen (#10)
- release.yml schlug im Blueprint fehl, solange keine Versionsdatei existierte (#18)
- apply.py unter Windows: Ausgabe von gh und git als UTF-8 lesen (#37)
