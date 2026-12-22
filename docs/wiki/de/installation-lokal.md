---
titel: Installation auf dem eigenen Rechner
thema: start
reihenfolge: 2
kurz: Gildwerk auf Windows, macOS oder Linux mit einem Doppelklick installieren – ohne Befehle.
stichworte: installieren, Doppelklick, Gildwerk-starten, Fenster, Autostart, Windows, Mac, Linux, Python, start.bat, lokal, Port, systemd
---
Herunterladen, doppelklicken, fertig: Befehle brauchst du dafür keine.

## Schritt für Schritt

1. **Herunterladen:** [Gildwerk als ZIP](https://github.com/zerokool-ch/gildwerk/archive/refs/heads/main.zip) laden und **ganz entpacken**, zum Beispiel nach `C:\Gildwerk`
   (Windows: Rechtsklick auf die Datei, **Alle extrahieren**).
2. **Doppelklicken** im entpackten Ordner:
   - Windows: **Gildwerk-starten.cmd** (Windows zeigt oft nur «Gildwerk-starten»)
   - Mac: **Gildwerk-starten.command**
   - Linux: **gildwerk-starten.sh**
3. Das Fenster **Gildwerk-Portal** geht auf, das Portal startet, und dein Browser öffnet die Einrichtung.
4. Der [Einrichtungs-Assistent](erster-start) führt dich durch Admin-Konto, Name, Logo und Farbe.

![Das Fenster Gildwerk-Portal](bild:portal-fenster)

Das Portal läuft im Hintergrund weiter, auch wenn du das Fenster schliesst. Ein Doppelklick auf dieselbe Datei öffnet es wieder.

> [!HINWEIS]
> **Fehlt Python?** Gildwerk braucht Python 3.10 oder neuer. Unter Windows bietet die Startdatei an, es zu installieren; du sagst nur Ja.
> Auf Mac und Linux sagt sie dir, was fehlt.
>
> **Windows warnt vor der Datei?** Das ist bei heruntergeladenen Dateien normal: **Weitere Informationen**, dann **Trotzdem ausführen**.
> **Mac:** beim ersten Mal Rechtsklick auf die Datei, dann **Öffnen**.

## Was du im Fenster tun kannst {#fenster}

| Knopf oder Haken | Was passiert |
|---|---|
| **Portal öffnen**, **Stoppen**, **Portal starten** | Öffnet das Portal im Browser, hält es an oder startet es |
| **Nur ich, auf diesem Rechner** / **Auch andere im gleichen Netz** | Bestimmt, wer das Portal erreicht. Das Fenster zeigt die Adresse für die anderen |
| **Portal nach dem Anmelden am Rechner von selbst starten** | Autostart ein oder aus |
| **Sicherung speichern …**, **Zurückspielen …** | Alle Daten in eine Datei sichern oder daraus wiederherstellen (siehe [Sichern](sichern-aktualisieren)) |
| **Eigene Adresse …** | Zum Beispiel `https://portal.beispiel.ch`, wenn ein Reverse-Proxy davor steht. Daraus entstehen die Einladungslinks |
| **Symbol anlegen** | Verknüpfung auf dem Schreibtisch |

## Andere im Netz zulassen

Wähle im Fenster **Auch andere im gleichen Netz**. Gildwerk startet neu und zeigt die Adresse, die du weitergibst, zum Beispiel
`http://192.168.1.20:8090`. Fragt die Windows-Firewall nach, erlaube den Zugriff für **private Netzwerke**.

> [!WARNUNG]
> Das Portal spricht selbst nur HTTP. Soll es aus dem **Internet** erreichbar sein, gehört ein Reverse-Proxy mit HTTPS davor
> (z. B. Caddy, Nginx Proxy Manager oder ein Tunnel). Mehr dazu unter [Sicherheit und Rechte](sicherheit-rechte).

## Für Fortgeschrittene: ohne Fenster {#ohne-fenster}

Auf einem Server ohne Bildschirm startest du das Portal mit `sh standalone/start.sh` oder unter Windows mit `standalone\start.bat`. Beide
gibt es weiterhin. Den Einrichtungslink findest du dann im Startfenster und in `standalone/data/ERSTER-ADMIN.txt`. Hast du bisher `start.bat`
benutzt, übernimmt das neue Fenster deine Daten und die Adresse: `start.bat` schliessen, **Gildwerk-starten** doppelklicken.

![Erreichbarkeit im Portal-Assistenten](bild:portal-erreichbarkeit)

### Dauerhaft laufen lassen (Linux mit systemd)

Lege die Datei `/etc/systemd/system/gildwerk.service` an:

```
[Unit]
Description=Gildwerk
After=network.target

[Service]
User=portal
WorkingDirectory=/opt/gildwerk
Environment=K9_URL=http://192.168.1.20:8090
Environment=K9_DATA=/var/lib/gildwerk
ExecStart=/usr/bin/python3 /opt/gildwerk/server.py
Restart=on-failure

[Install]
WantedBy=multi-user.target
```

Danach `sudo systemctl enable --now gildwerk`. Den Einrichtungslink zeigt `journalctl -u gildwerk`.

## Einstellungen beim Start

| Variable | Bedeutung | Vorgabe |
|---|---|---|
| `K9_URL` | Adresse für die Leute, ohne Schrägstrich am Ende | `http://localhost:8090` |
| `K9_PORT` | Port, auf dem das Portal lauscht | `8090` |
| `K9_HOST` | Adresse, an die sich das Portal bindet: `127.0.0.1` = nur dieser Rechner (z. B. hinter einem Reverse-Proxy), `0.0.0.0` = im Netz erreichbar. Hat Vorrang vor der Wahl im Portal-Assistenten | `127.0.0.1`; `0.0.0.0`, wenn `K9_URL` auf einen anderen Rechner zeigt, und im Container |
| `K9_DATA` | Datenordner (Datenbank, Bilder, Builds) | `data` neben `server.py` |
| `K9_NAME` | Name des Portals, solange im Portal keiner eingestellt ist | `Mein Projekt` |
| `K9_BUILDS` | Eigener Ordner für Build-Pakete | `<Daten>/builds` |
| `K9_SENDMAIL` | Pfad zu `sendmail` für Einladungen per E-Mail (freiwillig) | – |
