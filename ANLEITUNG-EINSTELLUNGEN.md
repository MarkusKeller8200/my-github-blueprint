# Anleitung: Repository-Einstellungen einrichten

Schritt für Schritt nach `apply.py` – für ein neues wie für ein bestehendes Repository. Ergebnis: Die
Einstellungen aus `.github/blueprint.toml` setzt künftig der Workflow **Einstellungen anwenden** im Projekt; was
GitHub nicht per API anbietet, ist einmal von Hand erledigt.

**Voraussetzung:** `apply.py --ziel ../projekt` ist gelaufen, die Dateien sind committet und auf `main`
(darin `.github/workflows/einstellungen.yml`). In älteren Projekten holt `apply.py --ziel ../projekt --aktualisieren`
den Workflow.

> **Windows:** Bei Blueprint-Ständen vor 0.1.0 b0e4bac vor `apply.py` einmal `set PYTHONUTF8=1` setzen (sonst werden
> Meilensteine mit «–» im Titel nicht erkannt und doppelt angelegt). Neuere Stände brauchen das nicht.

## A · Token erzeugen (einmalig, gilt für mehrere Repositorys)

> **Token schon vorhanden?** Dann Teil A überspringen und nur Teil B im neuen Repository erledigen – ein neues Token
> braucht es nur, wenn noch keins existiert oder es abgelaufen ist. Gilt das Token nur für ausgewählte Repositorys,
> beim Token unter «Repository access» das neue Repository ergänzen (Token bearbeiten, nicht neu erzeugen).
> `apply.py` prüft als Eigentümer:in, ob das Secret im Projekt steht, und meldet nur dann etwas, wenn es fehlt (#168).

1. GitHub → Profilbild → **Settings** → **Developer settings** → **Personal access tokens** → **Fine-grained
   tokens** → **Generate new token** (direkt: https://github.com/settings/personal-access-tokens/new).
2. Ausfüllen:
   - **Token name:** `BLUEPRINT_ADMIN_TOKEN`
   - **Expiration:** z. B. 1 Jahr – Ablaufdatum im Kalender eintragen
   - **Resource owner:** das Konto bzw. die Organisation der Repositorys
   - **Repository access:** «Only select repositories» → die Projekte auswählen (nicht «All repositories»)
3. **Permissions → Repository permissions:**
   - **Administration:** Read and write
   - **Issues:** Read and write
   - **Pages:** Read (nur für `webseite = "auto"`; falls nicht angeboten, weglassen)
   - Für «Blueprint aktualisieren» (Update-PRs) und «Pakete aus Releases» zusätzlich **Contents**, **Pull requests**
     und **Workflows**: Read and write. Ohne Secret legen beide keinen PR an, sondern nennen den neuen Stand nur als
     Hinweis: Der Blueprint verbietet dem `GITHUB_TOKEN` bewusst, Pull Requests anzulegen und zu genehmigen.
   - «CodeQL erweitert» liest mit demselben Secret die Einstellung «Standard-Setup» (Administration: Read genügt).
   - Für Variablen aus `[[variablen]]` (#193): **Variables** (Bereich `actions`) bzw. **Environments** (Bereich
     `umgebung:<name>`): Read and write. Variablen sind nicht geheim; Secrets nie in `blueprint.toml`.
   - «Metadata: Read» setzt GitHub automatisch; alles andere bleibt «No access».
4. **Generate token** → Token **sofort kopieren** (wird nur einmal angezeigt) und im Passwortmanager ablegen –
   sonst lässt es sich in weiteren Repositorys nicht als Secret eintragen. Nie in einer Datei oder im Repository.

## B · Secret im Projekt eintragen (je Repository)

5. Projekt → **Settings** → **Secrets and variables** → **Actions** → **New repository secret**
   (`https://github.com/OWNER/PROJEKT/settings/secrets/actions`).
6. **Name:** `BLUEPRINT_ADMIN_TOKEN` (genau so) · **Secret:** Token einfügen → **Add secret**.

Persönliche Konten haben keine kontoweiten Secrets: das Secret in jedem Repository eintragen (gleiches Token,
sofern es dafür freigegeben ist). Bei Organisationen geht auch ein Organisations-Secret.

**Mit apply.py (ab 0.13.0):** Ist beim lokalen Lauf als Eigentümer:in die Umgebungsvariable `BLUEPRINT_ADMIN_TOKEN`
(bzw. `BLUEPRINT_MELDE_TOKEN`) gesetzt und fehlt das Secret im Projekt, trägt `apply.py` es selbst ein («gh secret
set», Wert nur über die Standardeingabe, nie in Ausgabe oder Datei). Fehlt das Secret und ist keine Variable gesetzt,
nennt `apply.py` den direkten Link; steht es schon im Projekt, kommt kein Hinweis.

## C · Workflow testen

7. Projekt → **Actions** → **Einstellungen anwenden** → **Run workflow** → Häkchen **«Nur anzeigen, was geändert
   würde»** → **Run workflow**.
8. Lauf öffnen → **Zusammenfassung** lesen:
   - «Zusammenfassung: 0 geplant, …, 0 Hinweis(e)» – alles gesetzt, fertig.
   - Schritte aufgeführt – stimmen sie, den Workflow **ohne** Häkchen nochmals starten.
   - «Secret … fehlt» – Teil B prüfen (Name exakt?).
   - «admin_issue = 0» oder «Start-Checkliste» – zuerst lokal `apply.py --ziel ../projekt` ausführen.
   - Fehler 403 / «Resource not accessible» – Token hat das Repository oder «Administration» nicht (Teil A).

## C2 · Meldung an den Blueprint (ab 0.8.0, freiwillig)

Nach jeder Konformitätsprüfung – auch direkt nach dem Merge eines Update-PRs – meldet das Projekt sein Ergebnis an
my-github-blueprint; der Blueprint prüft dann alle Projekte und führt die Seite «Projekte» nach. Private
Repositorys melden ohne Namen. GitHub verlangt dafür ein Token mit **Contents: Read and write** auf dem Blueprint.
Zwei Wege:

- **Eigenes Token (empfohlen):** Fine-grained PAT `BLUEPRINT_MELDE_TOKEN`, «Only select repositories» → nur
  `my-github-blueprint`, **Contents: Read and write**, sonst nichts. In jedem Projekt als Secret
  `BLUEPRINT_MELDE_TOKEN` eintragen (wie Teil B).
- **Bestehendes Token:** beim Token `BLUEPRINT_ADMIN_TOKEN` unter «Repository access» zusätzlich `my-github-blueprint`
  auswählen. Kein neues Secret nötig, das Token bekommt dann aber auch Admin-Rechte auf dem Blueprint.

Ohne Zugriff gibt der Workflow «Konformität prüfen» nur einen Hinweis; die Seite wird dann wie bisher monatlich und
dienstags nachgeführt. Ausschalten: `[konformitaet] melden = false`.

## C3 · Test-Stacks sofort ausrollen (ab 0.12.0, optional)

Mit `[test_ausrollen] aktiv = true` (Adresse `url`, Test-Stacks `stacks`) legt `apply.py` die Umgebung **test** (nur
`main`) mit den Variablen `KOMODO_URL`, `KOMODO_TEST_STACKS` und `KOMODO_BRANCH` an und bringt den Workflow
`test-ausrollen.yml`. Das Secret setzt nur die Eigentümerin bzw. der Eigentümer, nie ein Platzhalter:

1. In Komodo je Test-Stack ein Webhook-Secret festlegen (z. B. `openssl rand -hex 32`); die Webhook-Pfade
   `/listener/github/stack/…` brauchen gegebenenfalls eine Ausnahme im vorgeschalteten Zugangsschutz.
2. Projekt → **Settings** → **Environments** → **test** → **Add environment secret**: Name `KOMODO_WEBHOOK_SECRET`.
3. Den eigenen Workflow nach dem Push des Test-Images ergänzen:

   ```yaml
   ausrollen:
     needs: image
     uses: ./.github/workflows/test-ausrollen.yml
   ```

Ohne Secret endet der Job grün mit Hinweis. Erlaubt sind nur Stacks mit «-test» im Namen.

## D · Liste «von Hand» abarbeiten

Am Schluss jedes Laufs (lokal und im Workflow) steht die Liste «Offen bzw. von Hand» – dafür bietet GitHub keine
API. Empfehlung:

| Punkt                                                                      | Empfehlung                                                                                                                                                                                                                                                                  | Wo                                           |
| -------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| About → «Include in the home page»                                         | **erledigen:** Releases an, Deployments an (bei Umgebungen oder GitHub Pages), Packages nur bei veröffentlichten Paketen. Danach in `.github/blueprint.toml` `[konformitaet] von_hand_erledigt` um `startseite` ergänzen (per PR; `startseite_geprueft = true` gilt weiter) | Repo-Startseite → Zahnrad bei «About»        |
| Releases: «Enable release immutability»                                    | **erledigen**                                                                                                                                                                                                                                                               | Settings → General → Releases                |
| Pushes: «Limit how many branches and tags can be updated in a single push» | **erledigen** (öffentlich: an, 5)                                                                                                                                                                                                                                           | Settings → General → Pushes                  |
| Issues: «Auto-close issues with merged linked pull requests»               | **erledigen.** Achtung: schliesst Issues, die im PR mit «Closes/Fixes #n» verlinkt sind – Agenten schreiben darum nur «Refs #n», geschlossen wird nach dem Test                                                                                                             | Settings → General → Issues                  |
| Code review limits                                                         | **erledigen** (öffentlich)                                                                                                                                                                                                                                                  | Settings → Code review limits                |
| Branches: keine klassischen Schutzregeln                                   | **nichts tun** – der Schutz kommt aus den Rulesets                                                                                                                                                                                                                          | –                                            |
| Social Preview (1280×640)                                                  | nach Bedarf – Bild mit `social_preview.py` erzeugen, von Hand hochladen                                                                                                                                                                                                     | Settings → General → Social preview          |
| Planung: GitHub-Projekt (Board)                                            | nach Bedarf – für kleine Projekte genügen Meilensteine                                                                                                                                                                                                                      | `gh project create …`, docs/GITHUB-ABLAUF.md |
| Codespaces-Prebuilds                                                       | nach Bedarf                                                                                                                                                                                                                                                                 | Settings → Codespaces                        |
| Sponsorships                                                               | erledigen (öffentlich)                                                                                                                                                                                                                                                      | Settings → Features                          |
| Preserve (Archive Program)                                                 | nach Bedarf (öffentlich)                                                                                                                                                                                                                                                    | Settings → Archives                          |
| Interaction limits                                                         | nur vorübergehend bei Spam                                                                                                                                                                                                                                                  | Settings → Interaction limits                |
| Renovate-App (nur mit `[renovate] pakete`, Kennung `renovate_app`)         | **erledigen:** App für dieses Repository freigeben, sonst wertet niemand `renovate.json` aus                                                                                                                                                                                | https://github.com/apps/renovate → Configure |

### Mit Claude im eingebauten Browser (mit Zustimmung)

Die Punkte stehen mit **Kennung, Seite, Schalter-Text und Sollwert** in `.github/blueprint/von_hand.py`
(`python3 .github/blueprint/von_hand.py` zeigt die offenen, `--json` liefert sie für Agenten). Damit kann ein
KI-Agent sie im **eingebauten Browser** der Claude-Desktop-App setzen, in dem die verantwortliche Person bei GitHub
angemeldet ist:

1. Agent zeigt die offenen Punkte (Art «erledigen», Sollwert) und fragt um **Zustimmung** – je Punkt oder für die
   ganze Liste. Ohne ausdrückliches Ja im Chat ändert er nichts.
2. Agent öffnet die Seite, setzt genau den genannten Schalter auf den Sollwert und speichert. Verlangt GitHub eine
   Bestätigung (Passkey, Passwort, 2FA), macht das die Person selbst; der Agent gibt nie Zugangsdaten ein.
3. Agent prüft den gespeicherten Wert auf der Seite und trägt die Kennung in `.github/blueprint.toml`
   `[konformitaet] von_hand_erledigt` ein (per PR). «Konformität prüfen» zeigt danach die Gruppe «Von Hand» als
   bestanden.

Punkte «nach Bedarf» und «nichts tun» setzt der Agent nur auf ausdrücklichen Wunsch.

Soll ein Punkt bewusst **nicht** gesetzt werden (z. B. Release-Unveränderlichkeit, weil Beta-Installer ersetzt
werden), kommt er mit Begründung in `[konformitaet] abweichungen`, z. B.
`abweichungen = { release_immutability = "Beta-Installer werden ersetzt" }`. Er gilt dann nicht mehr als offen und
erscheint auf der Pages-Unterseite «Repository-Einstellungen» als bewusste Ausnahme (#169).

## E · Danach

- **Einstellungen ändern:** Wert in `.github/blueprint.toml` anpassen → PR → Merge. Der Workflow läuft beim Push auf
  `main` und setzt den Wert. KI-Agenten gehen genauso vor (nie direkt über die API).
- **Neues vom Blueprint:** Keine automatische Durchsetzung. Ob es Neues gibt, zeigen der Workflow «Konformität
  prüfen» und `apply.py --ziel ../projekt --probelauf`; übernehmen mit `--aktualisieren`, dann Teil C.
- **Token abgelaufen:** neues Token wie in Teil A, Wert in Teil B ersetzen. Ohne gültiges Token meldet der Workflow
  nur einen Hinweis und ändert nichts.
- **Abschluss prüfen:** `python3 .github/blueprint/apply.py --ziel ../projekt --pruefen` – offen bleibt höchstens
  «Include in the home page», bis `startseite` in `von_hand_erledigt` steht (bzw. `startseite_geprueft = true`).
