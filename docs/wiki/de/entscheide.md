---
titel: Entscheide
thema: agenten
reihenfolge: 9
kurz: Was für das Projekt gilt und was überholt ist – damit jede KI und jeder Mensch nach demselben Stand arbeitet.
stichworte: Entscheide, Entscheid, Beschluss, gilt, überholt, ersetzt, veraltet, Regel, Stand, Claude, Codex, Gemini
---
Viele Fehler von KI-Agenten haben denselben Grund: Sie halten sich an etwas, das längst anders beschlossen wurde. Die Seite
**Entscheide** (Menü **Agenten** oben rechts) hält fest, was gilt und was überholt ist. Jede KI bekommt diese Liste, egal ob
Claude, Codex, Gemini oder eine andere.

![Geltende und überholte Entscheide](bild:entscheide)

## Einen Entscheid eintragen

Nur Admins können das.

1. **Entscheid eintragen** klicken.
2. **Wortlaut** kurz und eindeutig schreiben (höchstens 400 Zeichen), z. B. «Figuren entstehen in Blender, nicht mehr im Editor.»
3. **Datum** prüfen und bei Bedarf einen **Bezug** angeben (Sitzung, KI-Auftrag, Bug).
4. Löst der Entscheid einen älteren ab? Dann unter **Ersetzt diese Entscheide** anwählen.
5. **Speichern**.

## Gilt oder überholt

| Status | Bedeutung |
|---|---|
| **gilt** | Alle halten sich daran. |
| **überholt durch E4** | Gilt nicht mehr. An seine Stelle trat der Entscheid mit der Nummer E4. |

- **Überholt durch …** setzt einen bestehenden Entscheid nachträglich auf überholt.
- **Gilt wieder** nimmt das zurück.
- **Bearbeiten** ist für Tippfehler und Ergänzungen. Hat sich die Sache geändert, trage besser einen neuen Entscheid ein, der
  den alten ersetzt. Frühere Wortlaute bleiben gespeichert.
- Gelöscht wird nichts. So bleibt nachvollziehbar, was wann galt.

## Wie die KIs davon erfahren

- Geltende und zuletzt überholte Entscheide stehen kurz in den [Anweisungsdateien](anweisungsdateien).
- Bei Arbeitsbeginn holt jede KI den aktuellen Stand, siehe [Der erste Schritt jeder KI](anweisungsdateien#start).
- Die ganze Liste zeigt die [Chef-CLI](chef-cli):

```
python gildwerk.py entscheide
python gildwerk.py entscheide --alle
```

> [!HINWEIS]
> Eintragen und ändern geht nur als Admin im Browser. Ein Schlüssel darf nur lesen, auch der Schlüssel eines Admins. So kann keine
> KI sich selbst oder den anderen neue Regeln geben. Sehen können die Liste alle, die die Seite **KI-Aufträge** sehen.

Schnittstelle: `GET /api/decisions` (lesen).
