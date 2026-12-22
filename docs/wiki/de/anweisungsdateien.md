---
titel: Anweisungsdateien für alle KI-Werkzeuge
thema: agenten
reihenfolge: 4
kurz: Eine Quelle für Claude, Codex, Gemini und andere – was in AGENTS.md und CLAUDE.md steht, wie die Dateien in den Spielordner kommen und was mit deinem eigenen Text geschieht.
stichworte: CLAUDE.md, AGENTS.md, GEMINI.md, copilot-instructions.md, Cursor, Copilot, Gemini, Fassung, veraltet, Probelauf, eigener Text, Marken, Anweisungsdateien, instructions, gildwerk.py, dauernd, herunterladen, Spielordner, Claude Code, Codex
---
KI-Werkzeuge lesen beim Start eine Anleitungsdatei im Ordner deines Spiels, jedes unter einem anderen Namen. Damit trotzdem alle
dasselbe wissen, ist das Portal die **einzige Quelle**: Es schreibt den Text einmal aus Projekt, KI-Team, Rollen, Grundsätzen,
[eigenen Punkten](rollen-generator#eigene-punkte), [Entscheiden](entscheide), [Erlaubnissen](ki-erlaubnisse) und Projektwissen.

## Welches Werkzeug liest welche Datei {#werkzeuge}

| Datei | Wer sie liest | Inhalt |
|---|---|---|
| `AGENTS.md` | Codex, Cursor, GitHub Copilot, Antigravity, Devin (Windsurf), Zed, Cline, Junie | der ganze Text, immer dabei |
| `CLAUDE.md` | Claude Code | kurzer Verweis auf `AGENTS.md` |
| `GEMINI.md` | Gemini CLI | kurzer Verweis auf `AGENTS.md` |
| `.github/copilot-instructions.md` | GitHub Copilot im Chat auf GitHub.com | kurzer Verweis auf `AGENTS.md` |

Unter **Agenten › Grundsätze und Anweisungsdateien** wählt ein Admin, welche Dateien das Team braucht. Vorgabe ist `CLAUDE.md`;
`GEMINI.md` kommt von selbst dazu, sobald ein freigegebener Agent mit Gemini arbeitet.

![Die Dateien und wer sie liest](bild:anweisungsdateien)

## Weg A: automatisch (empfohlen)

![Der Schritt «Mein Rechner» im Einrichtungs-Assistenten](bild:assistent-dateien)

**Ohne Befehle:** [Meinen Agenten verbinden](agenten#verbinden), im Gildwerk-Fenster den Ordner deines Spiels wählen und **Jetzt einrichten**
klicken. Mit dem Haken **Anweisungsdateien aktuell halten** passt Gildwerk die Dateien danach von selbst an.

> [!HINWEIS]
> Geändert wird **nur im gewählten Projektordner**. Deine persönlichen Einstellungen, z. B. `CLAUDE.md` im Ordner `.claude` deines
> Benutzers, und andere Projekte bleiben unberührt. Gehören die Dateien im Ordner zu einem anderen Projekt, ändert Gildwerk nichts und fragt zuerst.

**Mit Befehlen:** Im Hauptordner deines Spiel-Repos ausführen:

```
python gildwerk.py instructions
```

Zuerst nur ansehen, was sich ändern würde, ohne etwas zu schreiben:

```
python gildwerk.py instructions --probelauf
```

Dauerhaft aktuell halten (alle 10 Minuten nachsehen, schreibt nur bei Änderungen; Abstand mit `--minuten`):

```
python gildwerk.py instructions --dauernd
```

Adresse und Schlüssel kommen aus `~/.gildwerk/config.json` (Installer) – siehe [Werkzeuge](werkzeuge) und [Chef-CLI](chef-cli).

## Dein eigener Text bleibt {#eigener-text}

Der Befehl ersetzt nur den Bereich zwischen den zwei Gildwerk-Marken (`gildwerk:anfang` und `gildwerk:ende`). Was du davor oder
danach schreibst, bleibt unverändert.

- **Noch keine Marken in der Datei?** Der Gildwerk-Bereich wird unten angefügt.
- **Vor jeder Änderung** legt das Werkzeug eine Sicherung unter `~/.gildwerk/anweisungen-sicherung` an und zeigt den Unterschied.
- **Nichts geändert?** Dann schreibt es auch nichts.
- **Marken fehlen, sind doppelt oder beschädigt?** Das Werkzeug bricht ab und sagt, in welcher Zeile du nachsehen sollst. Es rät nicht.
- **Im Gildwerk-Bereich selbst geändert?** Auch dann bricht es ab, damit nichts verloren geht. Verschiebe deinen Text nach aussen.

> [!HINWEIS]
> **Nach dem Update auf 1.3.0:** Dateien von früher haben noch keine Marken. Das Werkzeug lässt sie darum zuerst in Ruhe und sagt
> es dir. Sieh dir den Unterschied mit `python gildwerk.py instructions --alt-ersetzen --probelauf` an und führe den Befehl danach
> einmal ohne `--probelauf` aus.

## Weg B: von Hand

1. Im Einrichtungs-Assistenten (Schritt 3, «Mein Rechner») oder unter **Agenten › Grundsätze und Anweisungsdateien** die Dateien aus der Liste herunterladen.
2. In den Hauptordner deines Spiel-Repos legen (dort, wo auch `.git` liegt). Gibt es dort schon eine mit eigenem Text, kopierst du
   den Gildwerk-Bereich samt Marken hinein, statt sie zu ersetzen.
3. **Habe ich in den Spielordner gelegt** klicken.

Ändern sich Team, Rollen oder Regeln, lädst du sie neu herunter. Den Inhalt kannst du vorher mit **Anzeigen** prüfen.

## Der erste Schritt jeder KI {#start}

In den Dateien stehen feste Regeln und Wegweiser. Was sich laufend ändert, holt jede KI bei Arbeitsbeginn frisch aus dem Portal.
Jede Datei verlangt das als ersten Schritt:

```
python gildwerk.py start
```

Die Antwort ist kurz: woran gerade gearbeitet wird, welche [Sperren](sperren) gelten, die letzte
[Übergabe](changelog-uebergaben#handoff) sowie geltende und frisch überholte [Entscheide](entscheide). Mit MCP heisst der Aufruf `work_start`.

> [!TIPP]
> **Codex** sperrt Befehlen in der Vorgabe den Netzzugriff, dann erreicht `start` das Portal nicht. Erlaube ihn in
> `~/.codex/config.toml`: unter `[sandbox_workspace_write]` die Zeile `network_access = true`.

## Ist meine Fassung noch aktuell? {#fassung}

Oben in jeder Datei steht eine Kennung wie `k-1a2b3c4d5e`. Ändern sich Regeln, Rollen, Team, Zuständigkeiten oder Entscheide, ändert
sich auch die Kennung. `start` vergleicht sie mit dem Portal und meldet, wenn die Datei veraltet ist. Neue Notizen im Projektwissen
ändern die Kennung nicht.

Auf der Seite [Agenten](agenten) siehst du bei jedem Agenten, welche Fassung er zuletzt gemeldet hat: **aktuell**, **veraltet** oder
**noch nie gemeldet**.

## Wie lang dürfen die Dateien sein? {#laenge}

Codex liest höchstens 32 KB und schneidet den Rest ohne Meldung ab. Darum nimmt das Portal nur so viele Notizen aus dem
Projektwissen auf, dass `AGENTS.md` unter rund 24 KB bleibt, die neusten zuerst. Das ganze Projektwissen holt
`python gildwerk.py wissen`. Wird die Datei wegen langer Rollen oder Grundsätze trotzdem zu gross, steht eine Warnung bei der Liste.

## Sprache der Agenten-Anweisungen {#sprache}

![Die Sprache im Generator, Schritt 1](bild:anweisungen-sprache)

Die Anweisungen für die Agenten gibt es auf **Deutsch** oder **Englisch**. Die Einstellung gilt für das **ganze Projekt**,
nicht je Benutzer – sonst würden zwei Leute für dasselbe Repo verschiedene Dateien erzeugen. Vorgabe ist die Sprache des
Admins, der das Projekt einrichtet. Ändern kann sie ein Admin im Generator (Schritt 1 **Grundlagen**) oder im
Projekt-Assistenten (Schritt **Anweisungsdateien**).

Die Sprache gilt für alles, was das Portal für Agenten schreibt:

- alle Anweisungsdateien (Vorschau, Download, `python gildwerk.py instructions`, Abgleich unter [A.I Memory](ki-memory)),
  samt der Zeile «Antworte und schreibe Berichte auf Deutsch» bzw. «Respond and write your reports in English»,
- die Regeln und Rollen-Anweisungen aus dem [Generator](rollen-generator) und die Regel [«Übergabe»](changelog-uebergaben#handoff),
- Aufträge, die das Portal selbst anlegt (z. B. aus einem Bug, aus der [Asset-Werkstatt](asset-werkstatt), «Weitermachen ab Übergabe», Gesamtbild),
- die Prompts zum Einbauen von Meldefunktion und Spielzeit-Messung und die Prompts der Werkzeuge (Runner, Gesamtbild, Storybauer).

Beim Umstellen übersetzt das Portal die schon gespeicherten, vom Generator erzeugten Texte mit. **Eigene Punkte** und das
**Projektwissen** bleiben, wie sie geschrieben wurden. Weicht eine Zeile von der eingestellten Sprache ab, zeigt die
**Vorschau** einen Hinweis mit diesen Zeilen; anpassen musst du sie selbst. Auch die Aufträge für
[Code-Audits](audits) und den [KI-Testspieler](ki-testspieler) folgen dieser Einstellung; eigene Prüf-Anweisungen
bleiben, wie sie geschrieben wurden.

> [!HINWEIS]
> Die Sprache der Oberfläche (Profilbild › Sprache) ist davon unabhängig: Jeder sieht das Portal in seiner Sprache, die
> Agenten bekommen die Anweisungen in der Sprache des Projekts.

## Parallele Sitzungen {#parallel}

`AGENTS.md` enthält einen Abschnitt **«Parallele Sitzungen»**: Regeln, damit mehrere Sitzungen und Agenten gleichzeitig
arbeiten können, ohne sich zu stören, und die Liste der Zuständigkeiten. Dazu gehört: Jede Person und jeder Agent arbeitet auf
einem eigenen Git-Zweig, und vor dem Zusammenführen prüft jemand anderes. Sperren und Zuständigkeiten pflegst du auf der Seite
[Sperren & Zuständigkeiten](sperren).

## Woran das Portal erkennt, dass es erledigt ist

| Weg | Was das Portal speichert |
|---|---|
| Werkzeug (`instructions`) | «vom Werkzeug abgeholt», Zeitpunkt und Konto |
| Download im Browser | «heruntergeladen», Zeitpunkt und Konto |
| Knopf **Habe ich in den Spielordner gelegt** | «von Hand in den Spielordner gelegt», Zeitpunkt und Konto |

> [!HINWEIS]
> Agenten von Mitgliedern und eigene Punkte, die noch auf die Freigabe eines Admins warten, stehen noch nicht in den
> Dateien. Siehe [Agenten](agenten#freigabe-durch-einen-admin).
