---
name: doku-nachfuehren
description: Regeln für README, Doku, CHANGELOG und die Übergabe-Dokumente von {{name}}. Verwenden nach jeder Umsetzung, am Ende einer Sitzung und vor einem Chatwechsel.
---

# Doku nachführen

## Was nachgeführt wird

- **CHANGELOG:** Neue Einträge kommen unter «Unveröffentlicht». Pro Thema gibt es einen Eintrag: Folge-Issues
  ergänzen den bestehenden Eintrag, z. B. «Fusszeile (#102, #125)».
- **README und `docs/`:** nachführen, wenn sich Bedienung, Einrichtung oder Betrieb ändert.
- **Übergabe:** `docs/UEBERGABE.md` und `docs/PROJEKTSTAND.md` nachführen, neueste Einträge oben, Älteres ins
  Archiv, falls das Projekt eines führt.
- **Abschluss:** Ist in einem Chat oder Thread alles erledigt, zuerst die Übergabe nachführen (Stand, offene Punkte,
  Entscheide), dann den Chat bzw. Thread schliessen, sobald jeder offene Punkt ein Issue (`triage`, Meilenstein der nächsten
  Version) ist und in der Übergabe steht. Eine offene Rückfrage oder ein eigener, nicht gemergter Pull Request hält
  den Thread offen. Führt mehrere Threads im gleichen Repository, nur den eigenen Sitzungsabschnitt nachführen.
- **Ablage von MD-Dateien aus Chats:** Pläne nach `docs/plan/`, Berichte nach `docs/berichte/`, Entscheide nach
  `docs/entscheide/`, Prüfungen nach `docs/pruefung/`; der Stamm von `docs/` bleibt für feste Dokumente
  (`KONZEPT-*`, `UEBERGABE`, `PROJEKTSTAND`). Bestehendes wird nicht verschoben. Vorher aktualisieren; keine
  Einzelheiten zu Sicherheit und Datenschutz in öffentlichen Repositorys.
- **Vor dem Schliessen eines Issues:** referenzierte MD-Dateien (Konzept, Plan, Übergabe) auf den Stand nach der
  Umsetzung bringen.
- **Beim Abschluss einer Version:** `UEBERGABE.md` und `PROJEKTSTAND.md` im Release-PR nachführen; CHANGELOG und
  Versionshinweise in Einfacher Sprache (ohne Anwendung: drei Sätze «In Kürze» zuoberst im Abschnitt).

## Stil

- {{sprache_name}} in Schweizer Schreibweise (ss statt ß), sachlich und kurz.
- Texte für Nutzer (README, Hilfe, Changelog) enthalten keine internen Entscheidnummern.
- Ändert sich Text in der Oberfläche, gibt es ihn in allen Auslieferungssprachen.

## Grenzen

- Dokumentiert wird der tatsächliche Stand, keine Pläne als erledigt.
- Doku-Dateien werden nicht ohne Rückfrage gelöscht.
