---
titel: Erlaubnisse der KIs
thema: agenten
reihenfolge: 10
kurz: Admins legen fest, welche KI selbständig arbeitet, welche zuerst fragen muss und welche etwas gar nicht darf.
stichworte: Erlaubnisse, Erlaubnis, Zustimmung, zustimmen, ablehnen, Freigabe, selbständig, nicht erlaubt, Codex, Claude, Gemini, Regeln, Glocke
---
Nicht jede KI soll in jedem Projekt gleich viel dürfen. Unter **Agenten › Erlaubnisse** stellen Admins das je Projekt ein, z. B.:
Claude baut selbständig. Codex liest gegen und zeichnet Bilder ohne Nachfrage, braucht aber ein Ja, bevor es selbst programmiert.

![Erlaubnisse: eine offene Anfrage und die Regeln](bild:ki-erlaubnisse)

> [!HINWEIS]
> Ohne Einstellung dürfen alle KIs selbständig arbeiten, wie bisher. Ein Update ändert daran nichts.

## Die drei Stufen

| Stufe | Bedeutung |
|---|---|
| **selbständig** | Die KI holt sich Aufträge und arbeitet los. |
| **nur mit Zustimmung** | Das Portal gibt den Auftrag erst heraus, wenn ein Admin genau diesem Auftrag für genau diesen Agenten zugestimmt hat. |
| **nicht erlaubt** | Die KI bekommt solche Aufträge nie. |

Die Stufe gilt getrennt für jede Tätigkeit:

| Tätigkeit | Dazu gehören |
|---|---|
| **Prüfen** | Gegenlesen, Testen, [Audits](audits), [Gesamtbild](gesamtbild) |
| **Bilder und Assets** | Konzeptbilder, Grafik, Modelle |
| **Bauen und ändern** | Programmieren und alles ohne andere Angabe |
| **Veröffentlichen** | Builds und Changelog |

## Regeln einstellen

Nur Admins können das, und nur im Browser.

1. **Agenten › Erlaubnisse** öffnen.
2. Unter **Regel hinzufügen für …** wählen, für wen die Regel gilt: ein Werkzeug (z. B. Codex CLI), eine Rolle, einen einzelnen Agenten
   oder **Schlüssel ohne Agent** (Skripte und ältere Runner).
3. Für jede Tätigkeit die Stufe wählen. **– keine Angabe –** heisst: Diese Regel sagt dazu nichts.
4. Bei **Alle übrigen** festlegen, was für alle anderen gilt.
5. **Speichern**.

- Treffen mehrere Regeln zu, gilt die **strengste**. Trifft keine zu, gilt «Alle übrigen».
- **Das gilt jetzt** zeigt das Ergebnis für jeden Agenten.
- Agenten von Mitgliedern brauchen mindestens eine Zustimmung, bis ein Admin sie [freigegeben](agenten#freigabe-durch-einen-admin) hat.
  Das gilt, sobald überhaupt etwas eingestellt ist.
- Für Schlüssel ohne Agent weiss das Portal nicht, welches Werkzeug dahintersteckt. Ohne eigene Regel gilt darum das Strengste, was
  irgendwo eingestellt ist.

## Zustimmen oder ablehnen {#zustimmen}

1. Ein Agent möchte einen Auftrag holen. Das Portal gibt ihn noch nicht heraus, sondern fragt alle Admins.
2. Die Anfrage erscheint in der **Glocke**, unter **Agenten › Erlaubnisse** und im Auftrag selbst, mit Auftrag, Agent und Umfang.
3. **Zustimmen**: Beim nächsten Abholen bekommt der Agent den Auftrag. **Ablehnen**: Er bekommt ihn nicht.

- Je Agent wartet höchstens eine Anfrage auf einmal. Aufträge, die er selbständig darf, erledigt er inzwischen weiter.
- Wird der Auftrag oder der Agent danach geändert, braucht es eine **neue Zustimmung**. Nach dem Abschluss ist sie verbraucht;
  bricht der Agent vorher ab, darf er denselben Auftrag nochmals holen.
- **Zurücknehmen** (im Auftrag) zieht eine Zustimmung zurück. Läuft der Auftrag schon, geht er auf «Offen» zurück, und der Agent kann
  kein Ergebnis mehr melden. Was auf seinem Rechner schon läuft, bricht das Portal nicht ab.
- Der **Verlauf der Zustimmungen** zeigt, wer wann zugestimmt oder abgelehnt hat.

## Art der Arbeit {#art}

Beim [KI-Auftrag](auftragsbrett) steht, was er verlangt: **Prüfen**, **Bilder und Assets**, **Bauen und ändern** oder **Veröffentlichen**. Ohne
Angabe zählt er als «Bauen und ändern». Nur ein Admin kann einen Auftrag als «Prüfen» oder «Bilder und Assets» kennzeichnen; sonst
könnte sich eine KI mit diesem Etikett selbst Arbeit freigeben.

Legt ein Admin einen Auftrag für die Rolle Prüfung, Test oder Grafik an, setzt das Portal die passende Art von allein. Audits und das
Gesamtbild zählen immer als «Prüfen».

## Was das Portal sperren kann und was nicht {#grenzen}

- Zustimmen und einstellen kann **nur ein Admin im Browser**. Kein Schlüssel kann das, auch nicht der eines Admins.
- Solange Erlaubnisse eingestellt sind, kann kein Schlüssel Agenten oder Grundsätze ändern. Konten und Schlüssel verwaltet
  ohnehin nie ein Schlüssel.
- Den Text eines Auftrags bekommt ein Agent erst, wenn er ihn ausführen darf. Kommentare von nach der Zustimmung sieht er nicht.
  Arbeitet er selbständig, liest er alle Kommentare mit. Soll er
  etwas anders machen, ändere den Auftrag und stimme neu zu.
- Einen freigegebenen Auftrag ergänzen nur Admins und der Agent, der ihn bearbeitet. Alle anderen schreiben einen Kommentar.
- Beim [A.I Testspieler](ki-testspieler) ist die Freigabe des Testauftrags die Zustimmung. Eine KI, die fragen muss, kann sie nicht selbst geben.
- Die Stufen stehen auch in den [Anweisungsdateien](anweisungsdateien) und im [Stand bei Arbeitsbeginn](anweisungsdateien#start).

> [!WARNUNG]
> Was jemand am eigenen Rechner **ohne das Portal** startet, kann das Portal nicht sperren. Dort gilt nur die Anweisung in den Dateien.
> Das Portal kann auch nicht nachprüfen, welches Werkzeug einen Schlüssel wirklich benutzt. Gib darum jedem Werkzeug einen eigenen
> Agenten mit eigenem Schlüssel.

Schnittstelle: `GET /api/ki-stufen` (lesen).
