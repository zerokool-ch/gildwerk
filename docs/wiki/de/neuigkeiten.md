---
titel: Was ist neu?
thema: hilfe
reihenfolge: 4
kurz: Alle Versionen von Gildwerk mit ihren Neuerungen, Verbesserungen und behobenen Fehlern – die neuste zuoberst.
stichworte: Was ist neu, Neuigkeiten, Changelog, Änderungen, Version, Versionen, Update, Release, Neuerungen, behoben
---
Hier steht, was sich in **Gildwerk** selbst geändert hat, die neuste Version zuoberst. Welche Version dein Portal hat, siehst
du als Admin unten in der Seitenleiste mit einem Klick auf **Updates**. Wie du aktualisierst, steht unter
[Sichern und aktualisieren](sichern-aktualisieren#aktualisieren).

> [!HINWEIS]
> Was sich in **deinem Spiel** geändert hat, steht im Portal unter [Changelog](changelog-uebergaben).

## 1.4.0 – 23. Dezember 2026 {#v1-4-0}

**Checkliste:** Viele Dinge zu prüfen? Jetzt hakst du jeden Punkt einzeln ab.

![Die Checkliste: jeder Punkt lässt sich einzeln abhaken](bild:aufgaben-checkliste)

- **Neu:** Der Reiter [Checkliste](aufgaben#checkliste) in den Aufgaben zeigt alles, was zu prüfen ist, auf einer Seite. Jeder Haken ist sofort gespeichert.
- **Neu:** Die Liste wächst weiter: Neue Punkte kommen dazu, deine Haken bleiben.
- **Neu:** Mit **Geht nicht** meldest du bei einem Punkt gleich, was nicht stimmt.
- **Neu:** Die KIs sehen, was geprüft ist, was nicht geht und was noch offen ist. Abhaken können nur Menschen.
- **Neu:** Ältere Prüf-Aufgaben mit einer Liste im Text machst du mit **Einzeln abhaken** zur Checkliste.

## 1.3.0 – 22. Dezember 2026 {#v1-3-0}

**Eine Quelle für alle KIs:** Claude, Codex, Gemini und andere arbeiten jetzt nach demselben Stand aus dem Portal.

![Entscheide: was gilt und was überholt ist](bild:entscheide)

- **Neu:** [Gildwerk per Doppelklick installieren](installation-lokal): Herunterladen, entpacken, **Gildwerk-starten** doppelklicken. Im [Fenster](installation-lokal#fenster) startest, stoppst und sicherst du das Portal und wählst, wer es öffnen darf.
- **Neu:** [Alle Werkzeuge per Haken](werkzeuge): auch A.I Memory, Storybauer, Gesamtbild, A.I Testspieler, Testrechner und Übergaben.
- **Neu:** Das [Gildwerk-Fenster](agenten#fenster) prüft, ob dein KI-Programm da und angemeldet ist, und installiert Claude Code auf Klick.
- **Verbessert:** Überall im Portal stehen Knöpfe statt Befehle, zum Beispiel [Testmeldung senden](spiel-anbinden). Befehle gibt es noch eingeklappt.
- **Behoben:** Fehlt das KI-Programm, holt der [Runner](werkzeug-runner) keine Aufträge mehr. Vorher sprang ein Auftrag endlos zwischen «übernimmt» und «offen».
- **Neu:** [Agenten verbinden ohne Befehle](agenten#verbinden): Datei doppelklicken, im Portal bestätigen, Spielordner wählen. Dateien, Claude Code und Autostart richtet das [Gildwerk-Fenster](agenten#fenster) ein.
- **Neu:** Die [Anweisungsdateien](anweisungsdateien) bleiben auf Wunsch von selbst aktuell, und zwar nur im gewählten Projektordner.
- **Neu:** Unter **Agenten › Team** zeigen drei Schritte, was als Nächstes zu tun ist.
- **Verbessert:** Der [Generator](rollen-generator) braucht nur noch drei Angaben und einen Klick. Rollen und Regeln im Detail sind freiwillig.
- **Neu:** [Entscheide](entscheide): Admins halten fest, was gilt und was überholt ist. Jede KI bekommt die Liste.
- **Neu:** [Erlaubnisse](ki-erlaubnisse): Admins legen fest, welche KI selbständig baut, welche zuerst fragen muss und welche etwas nicht darf. Zustimmen geht direkt in der Glocke. Ohne Einstellung bleibt alles wie bisher.
- **Neu:** [Anweisungsdateien für weitere Werkzeuge](anweisungsdateien#werkzeuge) wie Gemini, Cursor und GitHub Copilot, alle mit demselben Inhalt.
- **Neu:** [Ein Befehl bei Arbeitsbeginn](anweisungsdateien#start) zeigt jeder KI kurz Stand, Sperren, letzte Übergabe und Entscheide: `python gildwerk.py start`.
- **Neu:** Bei jedem Agenten siehst du, ob er die [neusten Anweisungen](agenten#fassung) hat.
- **Verbessert:** Beim Erneuern der Dateien [bleibt dein eigener Text erhalten](anweisungsdateien#eigener-text). Mit `--probelauf` siehst du vorher, was sich ändert.
- **Verbessert:** Der Runner startet nur noch, wenn du es willst.
- **Sicherheit:** Deinen eigenen Text in den Anweisungsdateien ändern in [A.I Memory](ki-memory) nur noch Admins. Unsichtbare Zeichen in Namen und Notizen werden entfernt.
- **Behoben:** Die Regeln für parallele Sitzungen fehlten in den englischen Anweisungen.

> [!HINWEIS]
> **Nach dem Update:** Klicke im Portal auf **Meinen Agenten verbinden** und wähle den Ordner deines Spiels. Damit kommen die neuen Werkzeuge und
> Anweisungsdateien auf deinen Rechner. Bis dahin funktioniert alles wie bisher.

## 1.2.5 – 20. Dezember 2026 {#v1-2-5}

- **Neu:** Die [Statistik](statistik#automatisch-aktuell) aktualisiert sich jede Minute von selbst. Die Uhrzeit neben dem Zeitraum zeigt, von wann die Zahlen sind.
- **Verbessert:** Der **Rechenwert der Tokens** steht in der Statistik jetzt in deiner eigenen Währung; der Originalbetrag steht klein darunter.
- **Behoben:** Übersicht, Reiter, Cockpit und CSV-Dateien der Statistik zeigen jetzt für denselben Zeitraum dieselben Werte – bei Zeit, Spielzeit, Ausgaben und KI.
- **Behoben:** Beträge sehen überall nur noch Admins und Konten mit dem Zusatzrecht **Finanzen**.
- **Behoben:** Beim Jahresdiagramm in Cockpit und Statistik erscheinen keine Scrollbalken mehr, wenn das ganze Jahr Platz hat.

## 1.2.4 – 20. Dezember 2026 {#v1-2-4}

- **Verbessert:** Das Jahresdiagramm im Cockpit und in der Statistik füllt jetzt den ganzen Platz und sitzt mittig.
- **Behoben:** In der Statistik lief der Betrag **Bezahlt für KI** ins Nachbarfeld, wenn er aus einer anderen Währung umgerechnet war.

## 1.2.3 – 20. Dezember 2026 {#v1-2-3}

- **Verbessert:** Konten, Einladungen, Passwörter und Schlüssel verwaltest du jetzt nur noch im Browser. Wir empfehlen das Update allen.

## 1.2.2 – 19. Dezember 2026 {#v1-2-2}

- **Neu:** Diese Seite. Der Link **Was ist neu?** im Update-Hinweis des Portals führt jetzt hierher.

## 1.2.1 – 19. Dezember 2026 {#v1-2-1}

- **Verbessert:** Auswahlfelder: Der Text sitzt überall mittig, ein feiner Pfeil ersetzt das Dreieck, und das Häkchen in der offenen Liste steht rechts.
- **Behoben:** Am Handy war der Projektname oben kaum lesbar.
- **Behoben:** Im Anruf zeigt der grüne Ring jetzt auch kurze Laute an.

## 1.2.0 – 19. Dezember 2026 {#v1-2-0}

![Das neue Chatfenster](bild:chat-fenster)

- **Neu:** Ein [Chatfenster](chat-erwaehnungen#das-chatfenster), das über allen Seiten offen bleibt.
- **Neu:** [Direktnachrichten](chat-erwaehnungen#direktnachrichten) von Person zu Person.
- **Neu:** [Anrufe](chat-erwaehnungen#anrufe) zu zweit oder in der Gruppe, direkt im Browser.
- **Geändert:** «Team-Aufgaben» heissen jetzt [Aufgaben](aufgaben). Die Antworten einer Auswahl trennst du mit Komma.
- **Behoben:** Oben links an der Kopfzeile war beim Scrollen ein Strich zu sehen.

## 1.1.10 – 19. Dezember 2026 {#v1-1-10}

> [!WARNUNG]
> Diese Version schliesst Sicherheitslücken. Wer eine ältere hat, sollte aktualisieren.

- **Sicherheit:** Rechte werden an mehreren Stellen genauer geprüft, zum Beispiel bei Anhängen, Querverweisen und KI-Aufträgen. Mehr dazu unter [Sicherheit und Rechte](sicherheit-rechte).
- **Sicherheit:** Ein neues Passwort meldet dich in allen anderen Browsern ab, und offene Passwort-Links gelten nicht mehr.
- **Verbessert:** Lange Listen laden schneller, Texte haben mehr Kontrast, und Felder sind besser beschriftet.
- **Behoben:** Ungültige Zahlen führen zu einer klaren Meldung statt zu einem Serverfehler.

## 1.1.9 – 18. Dezember 2026 {#v1-1-9}

- **Neu:** Jede Person wählt ihr [Land](konto-profil) und sieht alle Beträge in ihrer Währung, umgerechnet zum aktuellen Kurs. Siehe [Ausgaben und Budget](ausgaben-budget).

## 1.1.7 und 1.1.8 – 18. Dezember 2026 {#v1-1-8}

- **Neu:** **An KI delegiert** in der [Statistik](statistik) und im [Braingraph](braingraph): wie lange du der KI Anweisungen schreibst und wie lange sie dafür arbeitet.
- **Neu:** Das Werkzeug [KI-Verbrauch](werkzeug-ki-verbrauch) kann einzelne Ordner auslassen, und du wählst selbst, welche Quelle zählt.

## 1.1.3 bis 1.1.6 – 18. Dezember 2026 {#v1-1-6}

- **Neu:** Der [Braingraph](braingraph) zeigt als lebendiges Netz, wer mit wem arbeitet – mit Bereichen, einer Figur in der Mitte und Stimme.
- **Neu:** [Sperren und Zuständigkeiten](sperren), damit mehrere KI-Sitzungen gleichzeitig arbeiten, ohne sich zu stören.
- **Verbessert:** Die Kopfzeile bleibt beim Scrollen stehen.

## 1.1.1 und 1.1.2 – 18. Dezember 2026 {#v1-1-2}

- **Neu:** Einladungen per Mail auf Deutsch oder Englisch. Siehe [Team](team).
- **Neu:** Der laufende [Testrechner](testrechner) erscheint auch als Reiter in der [Statistik](statistik).
- **Behoben:** Mehrere Darstellungsfehler am Handy.

## 1.1.0 – 18. Dezember 2026 {#v1-1-0}

- **Neu:** Das Portal merkt selbst, wenn es eine neue Version gibt. Wo es möglich ist, installierst du sie mit einem Klick. Siehe [Aktualisieren](sichern-aktualisieren#aktualisieren).
- **Neu:** Jede Fassung hat ab jetzt eine Versionsnummer.

## Davor – 11. bis 18. Dezember 2026 {#davor}

Die Grundlage von Gildwerk, noch ohne Versionsnummern:

- Bugs, Ideen, Story, Builds, Umfragen und Testberichte, auf Deutsch und Englisch
- mehrere [Projekte](projekte), [Teamrollen](teamrollen) und der [Einrichtungs-Assistent](einrichtungs-assistent)
- eigene [KI-Agenten](agenten), [KI-Aufträge](auftragsbrett) und die [KI-Anbindung](ki-anbindung)
- [Statistik](statistik), [Asset-Werkstatt](asset-werkstatt) und Vorlagen für Unreal, Unity und Godot
- Installation [lokal](installation-lokal), mit [Docker](installation-docker) oder auf [Unraid](installation-unraid)
