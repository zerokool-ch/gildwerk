# Werkzeug: Runner (Agenten erledigen Aufträge)

**Wofür:** Der Runner holt den nächsten offenen Auftrag deiner Rolle vom **Auftragsbrett**, gibt den Auftragstext deinem
KI-Werkzeug (z. B. Claude Code) und meldet dessen Antwort als Ergebnis zurück (Status «prüfen»). So arbeitet ein Agent auf
deinem Rechner, in deinem Spiel-Repo, mit deinem KI-Abo – auch wenn du nicht davorsitzt.

**Am einfachsten:** im [Gildwerk-Fenster](https://wikigw.zerokool.ch/de/agenten.html#fenster) den Haken **KI-Aufträge selbständig erledigen** setzen und auf **Übernehmen** klicken.
Die Einstellungen und Befehle hier sind für Fortgeschrittene.

**Wer braucht es:** jeder Entwickler, der Agenten arbeiten lässt. Mehrere Entwickler: jeder seinen eigenen Runner, siehe
[Mehrere Entwickler](../ANLEITUNG-WERKZEUGE.md).

**Gut zu wissen:** Der Runner läuft, bis du ihn beendest (Ctrl+C). Er holt jede Minute offene Aufträge deiner Rolle und lässt deine KI
sie ausführen; das verbraucht dein Abo oder Guthaben. Mit `--once` erledigt er nur einen einzigen Auftrag.

**Zustimmung:** Haben Admins unter Agenten › Erlaubnisse «nur mit Zustimmung» eingestellt, meldet der Runner «Wartet auf die Zustimmung»
und holt den Auftrag, sobald ein Admin zugestimmt hat. Verwende dafür den eigenen Schlüssel des Agenten.

## Voraussetzungen

- Werkzeuge installiert ([Anleitung](../ANLEITUNG-WERKZEUGE.md), Schritte 1 bis 5).
- Dein KI-Werkzeug ist installiert und angemeldet. Test im Terminal: `claude -p "Sag Hallo"` antwortet mit einem Gruss.
- Dein Spiel-Repo liegt auf dem Rechner (dort arbeitet der Agent).
- Einmal im Spiel-Repo die Anweisungsdateien holen: `python ~/.gildwerk/werkzeuge/gildwerk.py instructions` (legt AGENTS.md, CLAUDE.md … an, eigener Text darin bleibt; oder den [Memory-Abgleich](WERKZEUG-MEMORY.md) laufen lassen).

## Einrichten

Im Installer bei «Runner einrichten?» `j` antworten:

| Frage | Beispiel | Bedeutung |
|---|---|---|
| Ordner deines Spiel-Repos | `C:\Spiele\MeinSpiel` | dort startet der KI-Befehl |
| Rolle der Aufträge | `entwickler` | nur Aufträge dieser Rolle (leer = alle). Rollen stehen auf der Seite Agenten. |
| KI-Befehl | `claude -p --permission-mode acceptEdits` | bekommt den Auftrag als Eingabe, schreibt das Ergebnis als Ausgabe |

Beispiele für den KI-Befehl:

- Claude Code: `claude -p --permission-mode acceptEdits` (darf Dateien im Repo ändern; ohne die Option fragt Claude nach und kann im Runner nicht weitermachen)
- Codex: `codex exec -` (liest den Auftrag von der Eingabe; Optionen je nach Fassung, siehe `codex exec --help`)
- Lokales Modell: `ollama run llama3` (nur Text, ändert keine Dateien)

Was dein Agent darf, entscheidest du mit den Optionen deines KI-Werkzeugs. Gib ihm nur die Rechte, die er braucht.

## Starten

- Von Hand: `start-runner` im Ordner `<Benutzerordner>/.gildwerk` (Fenster offen lassen).
- Nur einen Auftrag erledigen und aufhören: `start-runner -- --once`.
- Arbeitszeit und Modell: Der Runner meldet je Auftrag die Zeit unter Statistik › KI-Nutzung. Das Modell liest er aus dem
  Befehl (`--model …` bzw. `-m …`), sonst aus `GILDWERK_MODEL` oder den Einstellungen des Agenten; ausdrücklich geht es mit
  `start-runner -- --model <Name>`. Fehlt es überall, steht dort «Modell nicht gemeldet».
- Automatisch: im Installer «automatisch starten» mit `j` beantworten (Windows-Aufgabenplanung, Linux systemd, Mac launchd).

## So siehst du, dass es läuft

1. Im Portal auf dem **Auftragsbrett** einen Auftrag mit deiner Rolle anlegen, z. B. «README um einen Satz ergänzen».
2. Innerhalb einer Minute wechselt er auf **«in Arbeit»**, mit deinem Namen als Bearbeiter.
3. Wenn der Agent fertig ist, steht er auf **«prüfen»**, im Auftrag steht die Zusammenfassung des Agenten.
4. Im Protokoll `logs/runner.log` stehen «Uebernommen: #…» und «Gemeldet: #… -> pruefen».

## Einstellungen

Ändern mit `python ~/.gildwerk/werkzeuge/gildwerk_config.py setzen runner.<feld> "<wert>"`:

| Feld | Vorgabe | Bedeutung |
|---|---|---|
| `runner.ordner` | – | Arbeitsordner (Spiel-Repo) |
| `runner.role` | alle | Rolle der Aufträge |
| `runner.cmd` | – | KI-Befehl |
| `runner.worker` | dein Name | Name als Bearbeiter im Auftragsbrett |
| `runner.interval` | 60 | Sekunden zwischen zwei Blicken aufs Auftragsbrett |
| `runner.timeout` | 3600 | so lange darf ein Auftrag höchstens dauern (Sekunden) |

## Fehlerhilfe

| Was du siehst | Was tun |
|---|---|
| Auftrag bleibt «offen» | Läuft der Runner (Fenster bzw. Aufgabe)? Stimmt die Rolle? Ist der Auftrag im richtigen Projekt? |
| Auftrag springt zwischen «übernimmt» und «offen», «Befehl konnte nicht gestartet werden» oder «KI-Programm nicht gefunden» | Das KI-Programm fehlt; die Claude-App allein genügt nicht. Gildwerk-Fenster öffnen, **Installieren** und danach **Anmelden** klicken. Ab 1.3.0 holt der Runner in diesem Fall gar keinen Auftrag mehr. |
| «Der Agent ist mit Code 1 beendet» | KI-Werkzeug nicht angemeldet oder Kontingent aufgebraucht. Im Gildwerk-Fenster auf **Anmelden** klicken. Der Auftrag ist wieder «offen»; der Runner wartet nach jedem Fehler länger, bis er es neu versucht (30 Sekunden bis 15 Minuten). |
| Agent wartet auf eine Erlaubnis | Im Runner kann niemand «Ja» klicken: Option wie `--permission-mode acceptEdits` ergänzen. |
| «Zeitlimit … überschritten» | Grosser Auftrag: `runner.timeout` erhöhen oder den Auftrag aufteilen. |
| Zwei Agenten machen dasselbe | Kann nicht passieren: Ein Auftrag wird nur einmal übernommen. Gleiche Rolle = Arbeit wird geteilt. |

[Zurück zur Übersicht](../ANLEITUNG-WERKZEUGE.md)
