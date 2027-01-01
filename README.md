# my-github-blueprint

Vorlage für GitHub-Projekte: Meldungen als Issues mit Freigabe, Status-Labels, Meilensteine, Versionierung und
Releases. Entstanden aus **TagStudio** (Desktop-Anwendung) und einer **Schul-Webanwendung** und für
beide Arten gedacht.

Der Blueprint bleibt hier. Ins Projekt kommt **nur, was es braucht**: die Workflows und Skripte der eingeschalteten
Funktionen und die daraus erzeugten Dateien. Werkzeuge für die Einrichtung, Vorlagen, Checklisten und diese
Webseite bleiben im Blueprint. Was wohin gehört, legt [manifest.toml](.github/blueprint/manifest.toml) fest. Ein
Selbsttest prüft das bei jeder Änderung.

Überblick über alle Funktionen auf einer Seite: [Zusammenfassung](.github/blueprint-site/zusammenfassung.md).

## In fünf Schritten zum Projekt

```bash
git clone https://github.com/MarkusKeller8200/my-github-blueprint.git
git clone https://github.com/OWNER/mein-projekt.git          # leeres Repository, neben dem Blueprint
cd my-github-blueprint
python3 .github/blueprint/start.py --ziel ../mein-projekt             # 1. Start-Checkliste (bis 39 Fragen)
python3 .github/blueprint/apply.py --ziel ../mein-projekt --probelauf # 2. zeigen, was passiert
gh auth login && python3 .github/blueprint/apply.py --ziel ../mein-projekt   # 3. anwenden
git -C ../mein-projekt add -A && git -C ../mein-projekt commit -m "GitHub-Blueprint angewendet"   # 4. prüfen, committen
git -C ../mein-projekt push                                           # 5. pushen
```

Danach die Liste «Von Hand» abarbeiten, die `apply.py` am Schluss ausgibt (z. B. Social Preview). Mit Claude geht das auf
Rückfrage im eingebauten Browser direkt bei GitHub (siehe [KI-Anweisungen](https://markuskeller8200.github.io/my-github-blueprint/ki-anweisungen.html)).

- **«Use this template»** geht auch. Die Kopie enthält dann zuerst den ganzen Blueprint.
  `apply.py --ziel ../mein-projekt --aufraeumen` entfernt diesen Ballast nach Rückfrage.
- **Bestehendes Repository:** gleiche Befehle. Bestehende Dateien werden nie überschrieben, Abweichungen werden gemeldet.
  Siehe Teil C der [CHECKLISTE.md](CHECKLISTE.md).
- **Mit Claude:** «Wende my-github-blueprint auf Repository X an». Claude stellt die Fragen der
  [Start-Checkliste](START-CHECKLISTE.md) in Runden mit Antworten zum Anklicken (`start.py --runde`). Danach folgt
  der Probelauf, und erst nach deiner Bestätigung wird angewendet. Das Grundgerüst entsteht erst, wenn der Steckbrief
  `docs/PROJEKTSTART.md` bestätigt ist.
  Fertige Anweisungen zum Kopieren (Einrichten und Nachziehen, ohne feste Version) stehen auf der Seite
  [KI-Anweisungen](https://markuskeller8200.github.io/my-github-blueprint/ki-anweisungen.html).

Alles läuft nur mit der Python-Standardbibliothek (3.11+) und der `gh`-CLI. Es braucht keine Pakete. Für das Einrichten
genügt die eigene `gh`-Anmeldung. Einige Workflows im Projekt brauchen danach fein abgestufte Tokens als Secrets:
`BLUEPRINT_ADMIN_TOKEN` (Einstellungen anwenden, Update-PRs, Pakete aus Releases) und `BLUEPRINT_MELDE_TOKEN` (Meldung an
die Seite «Projekte»), siehe [ANLEITUNG-EINSTELLUNGEN.md](ANLEITUNG-EINSTELLUNGEN.md). Ohne Secret melden sie nur einen
Hinweis.

## Pflichtregeln für jedes Projekt

Diese Regeln gelten in jedem Repository, das mit dem Blueprint eingerichtet ist – öffentlich wie privat. `start.py`
fragt sie ab, `apply.py` setzt sie um, und der Workflow **Konformität prüfen** kontrolliert sie monatlich im Projekt
(Abweichungen kommen in ein Issue, das sich schliesst, sobald alles erfüllt ist). Die Pages-Unterseite
**Repository-Einstellungen** (`einstellungen.html`) zeigt dasselbe öffentlich: offene Abweichungen, bewusste Ausnahmen
mit Begründung (`[konformitaet] abweichungen`) und die wichtigsten Einstellungen mit der Vorgabe des Blueprints.

| Regel                       | Umsetzung                                                                                                                                                                                                                                                                                                                                          |
| --------------------------- | -------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **About**                   | Beschreibung (aus «Zweck»), Website (`webseite = "auto"`: Pages- bzw. App-Adresse, sonst README), mindestens 3 Topics (fehlen Beschreibung oder Topics, bricht `apply.py` ab); «Include in the home page» von Hand, danach `[konformitaet] von_hand_erledigt` um `startseite` ergänzen – 14 Tage nach dem Start ohne Bestätigung «nicht bestanden» |
| **Dokumente**               | README, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT (auch privat), CHANGELOG; LICENSE öffentlich Pflicht (`apply.py --sichtbarkeit` bricht ohne ab), privat empfohlen                                                                                                                                                                                  |
| **GitHub Pages**            | Projektseite in jedem Repository, auch privat; ab Schutzbedarf «vertraulich» freiwillig, weil die Seite öffentlich wäre (Ordner `site`, einfache Startseite mit Links und Knöpfen, wenn noch keine existiert); Website bei «About» = Pages-Adresse; die Seite ist auch bei privaten Repositorys öffentlich                                         |
| **Unterstützung**           | `.github/FUNDING.yml` und `docs/UNTERSTUETZEN.md` in jedem Repository, auch privat (Vorgabe GitHub Sponsors und Ko-fi); Knöpfe als eigene SVGs in README und Pages-Seite, ohne Nachladen fremder Server                                                                                                                                            |
| **Issues und Meilensteine** | Formulare, Status-Labels `triage` → `_3 Beta-Test`, Sammlungen und Release-Meilensteine                                                                                                                                                                                                                                                            |
| **Versionierung**           | SemVer in einer Versionsdatei, CHANGELOG «Unveröffentlicht», Release nur nach grünen Prüfungen; Releases immer geführt (jede freigegebene Version und jeder geschlossene Release-Meilenstein hat ein Release, nach 60 Tagen mindestens eines); SBOM (`sbom.spdx.json`) am Release, Herkunftsnachweis der Installer (öffentlich)                    |
| **DEV / TEST / PROD**       | Web: Frage «Umgebungen» → GitHub-Umgebungen `entwicklung`, `test`, `produktion` (`[betrieb] umgebungen`); Desktop: Kanäle Entwicklung, Beta, Stabil über Versionen. Release-Regel: DEV-Versionen `X.Y.Z-dev.N` nur auf DEV, Beta `X.Y.Z-beta.N` nur auf TEST, PROD nur finale Versionen, und die erst mit leerem Meilenstein                       |
| **Übergabe an KI**          | AGENTS.md, CLAUDE.md, docs/UEBERGABE.md, docs/PROJEKTSTAND.md (mit Archiv) – in jedem Projekt                                                                                                                                                                                                                                                      |
| **KI-Agenten**              | Sicherheitsregeln in AGENTS.md; Änderungen an Workflows, Agentenregeln und Werkzeug-Einstellungen brauchen auf Wunsch die Bestätigung der verantwortlichen Person im Pull Request (`[geschuetzte_pfade]`, Vorgabe aus); Werkzeuge Dritter nur von der Liste (#219)                                                                                 |

Prüfen vom Blueprint aus:

```bash
python3 .github/blueprint/apply.py --ziel ../mein-projekt --pruefen          # ein geklontes Projekt
python3 .github/blueprint/konformitaet.py --repo OWNER/projekt               # nur über die GitHub-API
python3 .github/blueprint/konformitaet.py --alle OWNER                       # Übersicht über alle eigenen Repositorys
```

Stufen: bestanden, nicht bestanden, nicht anwendbar, nicht prüfbar. Bestehende Projekte bringt
`apply.py --ziel … --aktualisieren` auf den neuen Stand – auch die Konfiguration (neue Einstellungen mit Kommentar,
bestehende Werte bleiben). Mehrfaches Anwenden ändert nichts; angepasste Dateien zeigt `--unterschiede`, im Projekt
angepasste Laufzeitdateien meldet `--aktualisieren` als Konflikt statt sie zu ersetzen. Im Projekt schlägt der Workflow
«Blueprint aktualisieren» jeden neuen Stand montags als Pull Request vor.

## Was ins Projekt kommt

| Teil                               | Inhalt                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| ---------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| **Desktop und Web**                | `projekt.art` = `web`, `desktop` oder `beides` bestimmt die Formulare, die Zielsysteme der Prüfungen, Installer, SECURITY.md und die Regeln in AGENTS.md                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                        |
| **Issues und Labels**              | Formulare Fehler, Verbesserung, Funktion (optional Plugin, GUI, Übersetzung) · Art-Labels · Status `triage` → `_1 bereit` → `_2 in Arbeit` → `_3 Beta-Test`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                     |
| **Meilensteine**                   | Sammlungen Fehler / Verbesserungen / Funktionen (automatische Zuordnung) und Release-Meilensteine; `/milestone …` per Kommentar                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                 |
| **Workflows** (nur eingeschaltete) | `release.yml` (Tag und Release nach Freigabe) · `issue-milestone.yml` · `issue-status.yml` (Status-Label nach PR und Merge nachführen, beim Schliessen entfernen) · `milestone-admin.yml` · `pruefungen.yml` · `installer.yml` (Desktop) · `konformitaet.yml` · `einstellungen.yml` (Einstellungen anwenden) · `codeql-erweitert.yml` · `fremdkomponenten.yml` · `aufraeumen.yml` · `branch-aufraeumen.yml` (erledigte Branches löschen: nach dem Merge, sonntags auch von ohne Merge geschlossenen Pull Requests) · `dependabot-mergen.yml` (kleine Dependabot-Updates bei grünen Prüfungen mergen, ab Werk aus: `[dependabot] auto_merge`) · `pages.yml` · `paket-releases.yml` (Pakete aus GitHub-Releases oder eigene von npm als PR, `[paket_releases]`) · `blueprint-aktualisieren.yml` (neuer Blueprint-Stand montags als PR) · `blueprint-mergen.yml` (diesen PR bei grünen Prüfungen mergen, wenn nichts von Hand zu klären ist; abschalten: `[aktualisieren] auto_merge = false`). Legt ein eigener Workflow Tag und Release an (`versionierung.release_workflow`), entfällt `release.yml`. Alle Actions sind auf Commit-SHAs gepinnt |
| **Abhängigkeiten**                 | `.github/dependabot.yml` für die Ökosysteme aus `[dependabot]`, eigene Pakete auf Wunsch ohne Wartezeit und als eigener Pull Request (`eigene_pakete`); Pakete als Datei aus GitHub-Releases über `paket-releases.yml`                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          |
| **Dokumente**                      | README, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT, LICENSE, CHANGELOG, docs/GITHUB-ABLAUF.md, PR-Vorlage, AGENTS.md, CLAUDE.md, Übergabe und Projektstand, Konzeptvorlage, Steckbrief `docs/PROJEKTSTART.md`; ab Personendaten `docs/DATENSCHUTZ.md` (offene Punkte, bei Bedarf DSFA-Issue); reine Doku-Repositorys mit `tests/test_dokumente.py` (tote Links, Geheimnisse); auf Wunsch Entwicklungsteam für Claude Code: Subagents für Planung, Test und unabhängige Prüfung in `.claude/agents/`, Wissen und Abläufe als Skills in `.claude/skills/` (`agenten.team`), zusätzlich als Agent Team mit parallel arbeitenden Teammates (`agenten.agent_team`, experimentell: `.claude/settings.json` und Abschnitt «Entwicklungsteam» in CLAUDE.md)                                                                                                                                                                                                                                                                                                                                                                                                |
| **Repository-Einstellungen**       | Sichtbarkeit, Pull-Request-Profil, Rulesets, Secret Scanning, Dependabot, CodeQL, Actions-Richtlinien, Umgebungen, Variablen und Secrets für das Deployment (nur bei Auslieferung «Server»); per API – lokal mit `apply.py` oder im Projekt mit dem Workflow **Einstellungen anwenden** (Secret `BLUEPRINT_ADMIN_TOKEN`), der Rest als Liste «Von Hand»                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                         |

Mit `[lokal]` kommt `docker/lokal.sh` dazu: derselbe Einstieg in jedem Projekt, um es auf dem eigenen Rechner in Docker
zu bauen und zu starten (#246).

Mit `[container]` kommt zusätzlich `container.yml` dazu (Images nach ghcr.io, cosign-Signatur, Herkunftsnachweis,
nicht als root), auf Wunsch mit dem gemeinsamen Basis-Image `docker/basis/` (#166).

Alle Werte stehen in `.github/blueprint.toml` des Projekts. Feineinstellungen beschreibt die
[CHECKLISTE.md](CHECKLISTE.md); wie Token, Secret, Workflow «Einstellungen anwenden» und die Liste «Von Hand»
eingerichtet werden, Schritt für Schritt [ANLEITUNG-EINSTELLUNGEN.md](ANLEITUNG-EINSTELLUNGEN.md).

## Der Ablauf im Projekt

1. Meldung über ein Formular → Label `triage`, automatisch in einer Sammlung.
2. Die/der Projektverantwortliche gibt frei → `_1 bereit`.
3. Umsetzung → `_2 in Arbeit`, Commits mit `Refs #n`, CHANGELOG unter «Unveröffentlicht».
4. Ausgerollt → `_3 Beta-Test`, die Testliste «Zum Testen abhaken:» wartet.
5. Abgehakt → Issue geschlossen (Status-Labels werden entfernt; ist noch ein Kästchen offen, wird es wieder geöffnet).
   Ist der Release-Meilenstein «X.Y.Z – …» leer und nichts mehr auf `_3 Beta-Test`: Release nach Freigabe mit
   `python3 .github/blueprint/release.py set X.Y.Z --commit`. `release.yml` (bzw. der eigene Release-Workflow aus
   `versionierung.release_workflow`) legt Tag und Release an, sobald der Commit grün ist, schliesst den Meilenstein und
   legt den nächsten an. Vorabversionen `X.Y.Z-beta.N` nur für TEST,
   DEV-Versionen `X.Y.Z-dev.N` nie mit Tag.

Details: [docs/GITHUB-ABLAUF.md](.github/blueprint/templates/docs/GITHUB-ABLAUF.md) (Vorlage).

## Aktualisieren

Verbesserungen am Ablauf kommen hierher. In einem Projekt übernimmt
`python3 .github/blueprint/apply.py --ziel ../mein-projekt --aktualisieren --probelauf` (danach ohne `--probelauf`)
die neuen Laufzeitdateien. Es zeigt die Unterschiede je Datei. Welcher Stand im Projekt steckt, steht in dessen
`.github/blueprint/VERSION` («Version Commit»); die Konformität meldet, wenn er hinter dem Blueprint liegt. Je
Blueprint-Datei hält `.github/blueprint/DATEIEN` Prüfsumme (bei Workflows ohne Action-Stände, #220) und Status fest: Daran erkennt `--aktualisieren` im Projekt
angepasste Dateien, und was nicht übernommen wurde (Konflikt, Workflow ohne Recht), bleibt «offen». Die Konformität
meldet das Projekt dann als teilweise aktualisiert. Bewusst selbst gepflegte Dateien stehen in
`[aktualisieren] eigene_dateien`; Updates ersetzen sie nicht. Gleich behandelt werden `docs/GITHUB-ABLAUF.md` und der
Skill `github-ablauf` (#217); alle übrigen Vorlagen entstehen einmal und gehören danach dem Projekt.

**Workflows als Referenz statt Kopie (#165):** Mit `[aktualisieren] workflows_als = "referenz"` erhält ein Projekt statt
der Workflow-Kopien je Workflow einen kurzen Aufruf, gepinnt auf den Commit des Blueprints
(`uses: MarkusKeller8200/my-github-blueprint/.github/workflows/konformitaet.yml@<Commit>`). Der aufgerufene Workflow
holt die Skripte aus demselben Commit; der Update-PR ändert danach nur noch den Commit. Ausgenommen sind
`pruefungen.yml` (Pflichtprüfungen hängen am Job-Namen) und `blueprint-aktualisieren.yml`. Eigene Workflows holen die
Skripte über die Action `MarkusKeller8200/my-github-blueprint/.github/actions/blueprint-skripte@<Commit>`. Die
Konformität prüft, ob alle Aufrufe auf den Stand in `.github/blueprint/VERSION` zeigen. Zuerst in einem Projekt testen.

**Versionen des Blueprints:** Jede Änderung, die in Projekte kommt oder sie einrichtet, bekommt eine eigene Version
(Patch für Korrekturen, Minor für neue Regeln und Funktionen): `.github/blueprint/VERSION` erhöhen und die Einträge im
CHANGELOG unter `## [X.Y.Z] – Datum` führen. Vorabversionen `X.Y.Z-beta.N` erhöhen nur `.github/blueprint/VERSION`; ihre
Einträge bleiben unter «Unveröffentlicht», den Abschnitt `## [X.Y.Z]` bekommt erst die finale Version. Der Selbsttest prüft das bei jedem Pull Request (Dependabot ausgenommen),
nach dem Merge legt `release.yml` Tag und Release an. Anhand des CHANGELOG lässt sich je Projekt entscheiden, ob es
nachgeführt werden soll. Reine Doku des Blueprints (README, Checklisten, Webseite) braucht keine neue Version.

## Dieses Repository

- **Issues und Meilensteine:** Der Blueprint arbeitet nach demselben Ablauf wie die Projekte. Meldungen laufen über
  eigene Formulare (`.github/ISSUE_TEMPLATE/`) mit `triage` und kommen automatisch in eine Sammlung. Freigegebenes wird
  dem Release-Meilenstein der nächsten Version zugeordnet (z. B. «0.11.0 – Eigener Release-Workflow, Start-Checkliste»). Meilensteine lassen sich mit
  `/milestone …` auf dem Admin-Issue #32 verwalten. Die Skripte lesen dafür im Blueprint `.github/blueprint-repo.toml`.
- **Selbsttests:** `python3 -m unittest discover -s .github/blueprint/tests -v` (auch im Workflow
  `blueprint-selbsttest`). Eine neue Datei braucht einen Eintrag in `manifest.toml`, sonst schlägt der Test fehl.
- **Einstellungen** von my-github-blueprint selbst stehen in `.github/blueprint-repo.toml`:
  `python3 .github/blueprint/apply.py --config .github/blueprint-repo.toml --nur-github --probelauf`.
- Die Projekt-Workflows liegen hier auch, wirken aber nur, wenn die Konfiguration es verlangt. In der Vorlage
  `.github/blueprint.toml` sind die Pflicht-Workflows (Konformität, Einstellungen anwenden, Blueprint aktualisieren,
  Meilensteine, Pages) an, Prüfungen, Fremdkomponenten und Aufräumen aus.

## Unterstützen

Gefällt dir der Blueprint? Ein ⭐, Rückmeldungen über die Issues oder ein Kaffee auf
[Ko-fi](https://ko-fi.com/markussxch) helfen weiter.
