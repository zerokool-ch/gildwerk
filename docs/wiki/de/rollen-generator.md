---
titel: Rollen, Generator und Anweisungsdateien
thema: agenten
reihenfolge: 3
kurz: Agenten-Rollen bearbeiten, mit dem Generator ein ganzes KI-Team zusammenstellen und CLAUDE.md/AGENTS.md erzeugen.
stichworte: Rollen, Generator, Team zusammenstellen, gelernte Regeln, Grundsätze, CLAUDE.md, AGENTS.md, Anweisung, Engine, Genre
---
Auf der Seite **Agenten** gibt es drei Unterreiter: **Team**, **Rollen und Generator** (Admins) und **Grundsätze und Anweisungsdateien**.

![Die Rollen als Karten](bild:rollen)

## Rollen

Jede Rolle beschreibt eine Art Arbeit: **Chef** (plant und verteilt), **Entwicklung**, **Test**, **Prüfung**, **Story und
Texte**, **Grafik und Assets**, **Game Design**, **Animation**, **Audio**, **QA und Release**. Jede Rollen-Karte zeigt die
Kurzbeschreibung und wie viele Agenten sie hat. Mit **Bearbeiten** änderst du Name, Kennung, Werkzeug, Modell und die
Anweisung je Agent oder fügst einen Agenten dieser Rolle hinzu.

## Der Generator: ein Team zusammenstellen

![Der Generator](bild:generator)

**Team zusammenstellen** klicken, z. B. unter **Agenten › Team**. Im Normalfall sind es drei Angaben und ein Klick:

1. **Engine**, **Genre** und **Werkzeug für alle** prüfen.
2. Die Grösse wählen: **Klein** (2 Rollen), **Standard** (4 Rollen, passt meistens) oder **Gross** (9 Rollen).
3. Den grünen Knopf klicken, z. B. **4 Agenten anlegen und Regeln übernehmen**. Bestehende Agenten bleiben.

Passende Rollen und Regeln sind schon eingestellt. Danach verbindest du [deinen Agenten mit deinem Rechner](agenten#verbinden).

### Selbst anpassen (freiwillig) {#anpassen}

Darunter liegen drei zugeklappte Bereiche. Du brauchst sie nur, wenn du etwas ändern willst:

- **Rollen**: Haken = Rolle kommt ins Team. **Details** zeigt Anzahl (1–5), Werkzeug, Modell, **Schwerpunkte** und **Prüfliste**; das «?» erklärt jeden Punkt.
- **Regeln**: Was für alle Agenten gilt, in Gruppen (allgemein, Engine, Genre) mit «7 von 9 aktiv».
- **Sprache und Vorschau**: Die [Sprache der Anweisungen](anweisungsdateien#sprache) und der fertige Text, der in den Dateien steht.

## Eigene Punkte {#eigene-punkte}

![Die Regeln im Generator mit «+ Eigener Punkt»](bild:generator-regeln)

In jeder Rolle (Schwerpunkte und Prüfliste), in jeder Regelgruppe und unter **Eigene Regeln für dieses Projekt** steht
**+ Eigener Punkt**. Damit ergänzt du, was nur für dein Projekt gilt, z. B. «Speicherstände immer mit Versionsnummer».

- Eigene Punkte speichert das Portal je Projekt auf dem Server. Sie landen genauso in den Anweisungen (und damit in
  [CLAUDE.md und AGENTS.md](anweisungsdateien)) wie die vorgegebenen.
- **Ändern** und **Löschen** darf, wer den Punkt angelegt hat, und jeder Admin. Es gelten dieselben Rechte wie für den Generator.
- Punkte von Mitgliedern ohne Admin tragen **wartet auf Freigabe** und kommen erst nach **Freigeben** durch einen Admin in die Anweisungen.
- Ein Punkt hat höchstens 300 Zeichen. Steuerzeichen, HTML, Kommentare und Markdown-Auszeichnungen entfernt das Portal,
  damit ein Punkt nie andere Anweisungen überschreiben kann.

> [!TIPP]
> Die gewählten Regeln landen in den **Grundsätzen** des Projekts. Eigener Text ausserhalb des Regel-Blocks bleibt beim
> erneuten Generieren erhalten.

## Grundsätze und Anweisungsdateien

- **Grundsätze**: Regeln, die für alle Agenten gelten.
- **Projektwissen**: was jeder Agent über das Projekt wissen muss (auch unter [A.I Memory](ki-memory)).
- **Anweisungsdateien** für Claude Code, Codex, Gemini und andere, alle mit demselben Inhalt – mit Auswahl, Vorschau und Download.
  Agenten von Mitgliedern stehen darin erst nach der [Freigabe](agenten#freigabe-durch-einen-admin); ihre Anweisungen
  erscheinen als gekennzeichneter Datenblock («Angaben von …»), nicht als Befehl an andere Agenten.
  Ein Agent holt sie auch selbst mit `python gildwerk.py instructions` (siehe [Anweisungsdateien](anweisungsdateien) und [Chef-CLI](chef-cli)).
