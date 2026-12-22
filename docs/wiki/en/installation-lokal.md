---
titel: Installing on your own computer
thema: start
reihenfolge: 2
kurz: Install Gildwerk on Windows, macOS or Linux with a double-click – no commands.
stichworte: double-click, Gildwerk-starten, window, autostart, install, Windows, Mac, Linux, Python, start.bat, local, port, systemd
---
Download, double-click, done: you do not need any commands.

## Step by step

1. **Download:** get [Gildwerk as a ZIP](https://github.com/zerokool-ch/gildwerk/archive/refs/heads/main.zip) and **unzip it completely**, for example to `C:\Gildwerk`
   (Windows: right-click the file, **Extract All**).
2. **Double-click** in the unzipped folder:
   - Windows: **Gildwerk-starten.cmd** (Windows often shows only "Gildwerk-starten")
   - Mac: **Gildwerk-starten.command**
   - Linux: **gildwerk-starten.sh**
3. The **Gildwerk portal** window opens, the portal starts, and your browser opens the setup.
4. The [setup wizard](erster-start) guides you through the admin account, name, logo and color.

![The Gildwerk portal window](bild:portal-fenster)

The portal keeps running in the background, even when you close the window. Double-click the same file to open it again.

> [!NOTE]
> **Python is missing?** Gildwerk needs Python 3.10 or newer. On Windows the start file offers to install it; you just say yes.
> On Mac and Linux it tells you what is missing.
>
> **Windows warns about the file?** This is normal for downloaded files: **More info**, then **Run anyway**.
> **Mac:** the first time, right-click the file and choose **Open**.

## What you can do in the window {#fenster}

| Button or box | What happens |
|---|---|
| **Open portal**, **Stop**, **Start portal** | Opens the portal in the browser, stops it or starts it |
| **Only me, on this computer** / **Others on the same network too** | Decides who can reach the portal. The window shows the address for the others |
| **Start the portal by itself after I sign in to this computer** | Autostart on or off |
| **Save backup …**, **Restore …** | Save all data to one file or restore it from there (see [Backing up](sichern-aktualisieren)) |
| **Own address …** | For example `https://portal.example.com` when a reverse proxy is in front of it. The invitation links are built from it |
| **Create icon** | Shortcut on the desktop |

## Allowing others on the network

In the window, choose **Others on the same network too**. Gildwerk restarts and shows the address you pass on, for example
`http://192.168.1.20:8090`. If the Windows firewall asks, allow access for **private networks**.

> [!WARNING]
> The portal itself only speaks HTTP. If it should be reachable from the **internet**, put a reverse proxy with HTTPS in front of it
> (e.g. Caddy, Nginx Proxy Manager or a tunnel). More on this under [Security and permissions](sicherheit-rechte).

## Advanced: without the window {#ohne-fenster}

On a server without a screen, start the portal with `sh standalone/start.sh`, or on Windows with `standalone\start.bat`. Both still
exist. You then find the setup link in the start window and in `standalone/data/ERSTER-ADMIN.txt`. If you have used `start.bat` so far,
the new window takes over your data and address: close `start.bat`, double-click **Gildwerk-starten**.

![Reachability in the portal wizard](bild:portal-erreichbarkeit)

### Keeping it running permanently (Linux with systemd)

Create the file `/etc/systemd/system/gildwerk.service`:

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

Then run `sudo systemctl enable --now gildwerk`. `journalctl -u gildwerk` shows the setup link.

## Settings at startup {#einstellungen-beim-start}

| Variable | Meaning | Default |
|---|---|---|
| `K9_URL` | Address for your people, without a trailing slash | `http://localhost:8090` |
| `K9_PORT` | Port the portal listens on | `8090` |
| `K9_HOST` | Address the portal binds to: `127.0.0.1` = only this machine (e.g. behind a reverse proxy), `0.0.0.0` = reachable on the network. Takes precedence over the choice in the portal wizard | `127.0.0.1`; `0.0.0.0` if `K9_URL` points to another machine, and in a container |
| `K9_DATA` | Data folder (database, images, builds) | `data` next to `server.py` |
| `K9_NAME` | Name of the portal, as long as none is set in the portal | `Mein Projekt` |
| `K9_BUILDS` | Separate folder for build packages | `<data>/builds` |
| `K9_SENDMAIL` | Path to `sendmail` for invitations by email (optional) | – |
