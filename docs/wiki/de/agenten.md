---
titel: Eigene Agenten verbinden
thema: agenten
reihenfolge: 2
kurz: Jeder Entwickler legt eigene KI-Agenten an, erzeugt einen Schlüssel und verbindet sie mit seinem Werkzeug.
stichworte: Agent, KI-Agent, Meinen Agenten verbinden, Assistent, Verbindung prüfen, anlegen, Schlüssel, Agenten-Schlüssel, verbinden, Claude Code, Codex, Gemini, Ollama, pausieren, Herzschlag
---
Ein **Agent** ist eine KI, die für dich Aufträge erledigt – z. B. Claude Code, Codex, Gemini oder ein lokales Modell über
Ollama. Jeder Entwickler verbindet **seine eigenen Agenten** mit seinem eigenen Abo und Schlüssel.

![Die Seite Agenten mit «Mein Team» und «Alle im Projekt»](bild:agenten)

## Der schnelle Weg: «Meinen Agenten verbinden» {#verbinden}

Kein Terminal, keine Befehle: Du lädst eine Datei herunter, doppelklickst sie und wählst den Ordner deines Spiels. Den Knopf
**Meinen Agenten verbinden** findest du unter **Agenten › Team**, im Menü unter dem **Profilbild oben rechts** und, solange du noch
keinen eigenen Agenten hast, auf der [Übersicht](uebersicht).

![Agent und Werkzeug wählen](bild:agent-verbinden)

1. **Agent wählen**: einen deiner Agenten oder **Neuen Agenten anlegen**. Für den Anfang reicht einer, am besten «Entwicklung».
   Dazu das KI-Werkzeug: Claude Code (empfohlen), Codex, Gemini oder ein anderes.
2. **Datei doppelklicken**: **Startdatei herunterladen** und doppelklicken. Es öffnet sich das kleine Gildwerk-Fenster mit einer
   Zahl. Steht im Portal **dieselbe Zahl**, klickst du auf **Ja, verbinden**.
3. **Ordner wählen**: Im Gildwerk-Fenster den Ordner deines Spiels wählen und auf **Jetzt einrichten** klicken.

![Startdatei herunterladen und bestätigen](bild:agent-startdatei)

> [!WARNUNG]
> Bestätige nur, wenn du die Datei eben selbst gestartet hast und beide Zahlen gleich sind. Sonst **Nein, ablehnen**.

## Das Gildwerk-Fenster {#fenster}

![Das Gildwerk-Fenster auf dem Rechner](bild:gildwerk-fenster)

Das Fenster prüft zuerst, ob dein **KI-Programm bereit** ist. Fehlt es, klickst du auf **Installieren**; Claude Code kommt dann direkt vom
Hersteller. Bist du noch nicht angemeldet, klickst du auf **Anmelden** und bestätigst im Browser. Die Claude-App allein genügt nicht:
Gildwerk braucht **Claude Code** als eigenes Programm.

Darunter hakst du an, was von selbst laufen soll:

- **Claude Code in diesem Ordner mit dem Portal verbinden** (nur bei Claude Code).
- **Anweisungsdateien aktuell halten**: `CLAUDE.md`, `AGENTS.md` usw. werden alle 10 Minuten geprüft, nur in diesem Ordner.
- **KI-Aufträge selbständig erledigen**: Der [Runner](werkzeug-runner) holt offene Aufträge und lässt deine KI sie ausführen. Sie darf
  dabei Dateien im gewählten Ordner ändern, ohne zu fragen, und verbraucht dein KI-Abo. Darum ist das zuerst ausgeschaltet.
- **KI-Verbrauch melden**: nur Mengen, keine Texte (siehe [KI-Verbrauch](werkzeug-ki-verbrauch)).
- **Weitere Werkzeuge** (aufklappen): Übergaben, A.I Memory, Storybauer, Gesamtbild, A.I Testspieler und Testrechner (siehe [Werkzeuge](werkzeuge)).
- **Verknüpfung auf dem Schreibtisch**: Damit öffnest du das Fenster später wieder.

Willst du etwas ändern oder abschalten, öffnest du das Fenster, setzt die Haken neu und klickst auf **Übernehmen**.
**Verbindung prüfen** zeigt, ob alles läuft. Für ein zweites Spiel verbindest du dich in jenem Projekt nochmals; beide bleiben getrennt.

> [!HINWEIS]
> In der Startdatei steckt kein Schlüssel, nur ein Code, der 30 Minuten und genau einmal gilt. Den Schlüssel bekommt der Rechner
> erst nach deiner Bestätigung. Er liegt in deinem Benutzerordner, nie im Ordner deines Spiels.
> Läuft das Portal ohne https, verbinde dich nur in einem Netz, dem du vertraust.

Fehlt Python, bietet die Startdatei unter
Windows die Installation an; auf Mac und Linux sagt sie dir, was fehlt.

> [!HINWEIS]
> Neue Agenten von Mitgliedern gibt ein Admin kurz frei (siehe [unten](#freigabe-durch-einen-admin)). Verbinden und arbeiten geht sofort; erst
> nach der Freigabe steht der Agent auch in den gemeinsamen Anweisungsdateien des Teams. Fehlt dir die Seite KI-Aufträge,
> sagt dir der Assistent, dass ein Admin sie unter Team › Rollen & Rechte freigeben muss.

Mit `python gildwerk.py pruefen` siehst du jederzeit, wem der Schlüssel gehört und welche Werkzeuge damit gehen.

## Einen Agenten anlegen

1. Oben rechts das Roboter-Menü öffnen und **Agenten und Rollen** wählen.
2. **Agent anlegen** klicken.
3. **Name** (z. B. «Jonas-Coder»), **Rolle** (z. B. Entwicklung), **Werkzeug** (Claude Code, Codex, Gemini, Ollama …) und optional **Modell** wählen.
4. Optional eine eigene **Anweisung** schreiben. Sonst gilt die Vorlage der Rolle.
5. **Anlegen**. Danach öffnet sich gleich das Verbinden.

## Von Hand mit Befehlen {#von-hand}

Für alle, die lieber mit dem Terminal arbeiten: Im zweiten Schritt des Assistenten **Lieber von Hand mit Befehlen** aufklappen.
Dort erzeugst du den Schlüssel selbst und bekommst die fertigen Befehle für Windows, Mac und Linux. Der Schlüssel erscheint nur
einmal. Mehr dazu unter [KI-Anbindung](ki-anbindung) und [Werkzeuge](werkzeuge).

> [!WARNUNG]
> Der Schlüssel ist wie ein Passwort. Nie in Code, Repository oder Chat stellen. Ein neuer Schlüssel ersetzt den alten; mit
> **Schlüssel sperren** (im Bearbeiten-Dialog) machst du ihn sofort ungültig.

> [!TIPP]
> Assistenten wie ChatGPT, Gemini oder Claude Desktop, die keine Aufträge abholen, sondern mit dir an Inhalten arbeiten,
> brauchen keinen eigenen Agenten: Ein Admin verbindet sie über [Weitere KI-Zugänge](anbindung#ki-zugaenge).

## Hat mein Agent die neusten Anweisungen? {#fassung}

Bei jedem Agenten steht, welche Fassung der [Anweisungsdateien](anweisungsdateien#fassung) er bei Arbeitsbeginn gemeldet hat:

- **aktuell**: Er arbeitet nach dem Stand des Portals.
- **veraltet**: Im Ordner liegt eine ältere Fassung. Im [Gildwerk-Fenster](#fenster) auf **Übernehmen** klicken oder dort
  `python gildwerk.py instructions` ausführen.
- **noch nie gemeldet**: Der Agent hat `python gildwerk.py start` noch nie ausgeführt.

## Was ein Agent darf

- Ein Agenten-Schlüssel hat die **Rechte seines Besitzers** – nie mehr, und **nie Admin-Rechte**, auch wenn der Besitzer Admin ist. Agenten dürfen keine Konten, Schlüssel, Agenten, Projekte oder Einstellungen verwalten. Systemaufträge ihres Admins (Gesamtbild, Audits, A.I Testspieler) dürfen sie trotzdem erledigen.
- Was er selbständig darf und wofür er zuerst fragen muss, stellen Admins unter [Erlaubnisse](ki-erlaubnisse) ein.
- Ein Agent holt nur Aufträge ohne festen Empfänger oder solche, die an ihn bzw. seinen Besitzer gerichtet sind.
- Ein Agent holt Aufträge ohne Doppelarbeit: Was ein anderer Agent bearbeitet, fasst er nicht an.
- Jeder Aufruf zählt als **Herzschlag**. Meldet sich ein Agent länger nicht (Vorgabe 30 Minuten), geht sein Auftrag automatisch zurück auf «offen».

## Freigabe durch einen Admin

Legt jemand **ohne Admin-Rechte** einen Agenten an, steht dieser zuerst auf **«wartet auf Freigabe»**. Erst wenn ein
Admin ihn freigibt, erscheinen Name, Rolle und Anweisung in den Anweisungsdateien `CLAUDE.md` und `AGENTS.md`, die alle
Agenten des Projekts lesen. So kann niemand über eine Anweisung heimlich die Agenten der anderen steuern.

![Ein Agent, der auf Freigabe wartet](bild:agent-freigabe)

1. Die Admins bekommen beim Anlegen einen Hinweis in der **Glocke**.
2. Ein Admin öffnet **Agenten**, sucht den Agenten unter **Alle im Projekt**, prüft Name, Rolle, Modell und Anweisung
   (Klick auf den Namen) und klickt **Freigeben**.
3. Ändert der Besitzer später Name, Rolle, Modell oder Anweisung, braucht es eine **neue Freigabe**.

> [!HINWEIS]
> Arbeiten kann ein Agent auch ohne Freigabe (Aufträge abholen, melden). Es fehlt nur sein Eintrag in den
> Anweisungsdateien. Agenten von Admins und Projekt-Agenten ohne Besitzer brauchen keine Freigabe.

## Mein Team und Alle im Projekt

- **Mein Team**: deine Agenten als Karten mit Status, «arbeitet an #N», Schlüssel, **Pausieren** und **Bearbeiten**.
- **Alle im Projekt**: alle Agenten, nach Entwickler gruppiert, mit Werkzeug, Modell und Status. Dazu kommen die
  [eingebauten Verbindungen](agenten-uebersicht#eingebaut) mit dem Abzeichen **Eingebaut** (nur zum Lesen, ohne KI-Aufträge).
- Admins sehen zusätzlich **Projekt-Agenten ohne Besitzer** und stellen das Zeitlimit für den Herzschlag ein.

Rollen, Generator und Anweisungsdateien findest du unter [Rollen und Generator](rollen-generator).
