#!/usr/bin/env python3
"""Gildwerk-Portal starten, stoppen, sichern – mit einem kleinen Fenster statt mit Befehlen. Nur Standardbibliothek.

Gestartet wird es per Doppelklick: «Gildwerk-starten.cmd» (Windows), «Gildwerk-starten.command» (Mac), «gildwerk-starten.sh» (Linux).

  python gildwerk_portal.py            Fenster; startet das Portal und oeffnet den Browser
  python gildwerk_portal.py --text     ohne Fenster (Server ohne Bildschirm), laeuft bis Strg+C
  python gildwerk_portal.py --dienst   nur das Portal im Hintergrund (Autostart)

Start the portal with a small window instead of commands. Settings: <data folder>/start/start.json
"""
import json
import os
import queue
import re
import shutil
import socket
import sqlite3
import subprocess
import sys
import tempfile
import threading
import time
import urllib.request
import webbrowser
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
WURZEL = os.path.dirname(HIER)
sys.path.insert(0, os.path.join(WURZEL, "tools"))
import gildwerk_helfer as gh  # noqa: E402
from gildwerk_config import t  # noqa: E402

Fehler = gh.Fehler
PORT = 8090
AUFGABE = "Gildwerk-Portal" if gh.WIN else "ch.gildwerk.portal" if gh.MAC else "gildwerk-portal"
PFAD = "\\Gildwerk-Portal\\"  # eigener Ordner: das Entfernen der Werkzeuge laesst das Portal in Ruhe


# ---------------------------------------------------------------- Einstellungen
def alte_startdatei():
    """Wer start.bat bzw. start.sh angepasst hat, behaelt Adresse, Port, Name und vor allem den Datenordner."""
    try:
        with open(os.path.join(HIER, "start.bat" if gh.WIN else "start.sh"), encoding="utf-8", errors="replace") as f:
            text = f.read()
    except OSError:
        return {}
    muster = r"(?mi)^\s*set\s+\"?K9_(NAME|PORT|URL|DATA)=([^\"\r\n]*)" if gh.WIN else r"(?m)^\s*export K9_(NAME|PORT|URL|DATA)=\"?(?:\$\{K9_\w+:-)?([^\"}\r\n]*)"
    x = {k.upper(): v.strip() for k, v in re.findall(muster, text)}
    port, ort = x.get("PORT", ""), x.get("DATA", "")
    for a, b in (("%~dp0", HIER + os.sep), ("$HERE", HIER)):
        ort = ort.replace(a, b)
    url = x.get("URL", "").replace("%K9_PORT%", port).replace("$K9_PORT", port)
    return {"NAME": x.get("NAME", ""), "PORT": port if port.isdigit() else "", "URL": url if re.match(r"https?://[^%$\s]+$", url) else "",
            "DATA": ort if ort and not re.search(r"[%$]", ort) else ""}


ALT = alte_startdatei()
DATEN = os.path.abspath(os.environ.get("K9_DATA") or ALT.get("DATA") or os.path.join(HIER, "data"))
START = os.path.join(DATEN, "start")


def lokal(url):
    return bool(re.match(r"https?://(localhost|127\.|\[::1\])", url or ""))


def lesen(name, vorgabe):
    try:
        with open(name, encoding="utf-8") as f:
            v = json.load(f)
        return v if isinstance(v, type(vorgabe)) else vorgabe
    except (OSError, ValueError):
        return vorgabe


def laden():
    """{port, netz, adresse}. adresse: eigene Adresse (z. B. https://…), leer = selbst bestimmen."""
    c = lesen(os.path.join(START, "start.json"), {})
    if not c:
        url = os.environ.get("K9_URL") or ALT.get("URL") or ""
        wahl = lesen(os.path.join(DATEN, "einrichtung.json"), {}).get("netz")
        c = {"port": int(os.environ.get("K9_PORT") or ALT.get("PORT") or PORT), "adresse": "" if lokal(url) else url.rstrip("/"),
             "netz": wahl if isinstance(wahl, bool) else bool(url) and not lokal(url)}
    return c


def speichern(c):
    os.makedirs(START, exist_ok=True)
    ziel = os.path.join(START, "start.json")
    with open(ziel + ".neu", "w", encoding="utf-8") as f:
        json.dump(c, f, ensure_ascii=False, indent=1)
    os.replace(ziel + ".neu", ziel)


def netzadresse():
    """Adresse dieses Rechners im Heimnetz. Es wird nichts verschickt, nur die Route bestimmt."""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1))
        return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()


def adresse(c):
    """Adresse fuer die anderen: steht in Einladungen und Startdateien."""
    return c.get("adresse") or ("http://%s:%d" % (netzadresse(), c["port"]) if c.get("netz") else "http://localhost:%d" % c["port"])


# ---------------------------------------------------------------- Laeuft es?
def antwortet(port):
    """'gildwerk', 'fremd' (anderes Programm) oder '' (frei)."""
    try:
        with socket.create_connection(("127.0.0.1", port), timeout=1):
            pass
    except OSError:
        return ""
    try:
        q = urllib.request.Request("http://127.0.0.1:%d/api/branding" % port, headers={"User-Agent": "Gildwerk-Start"})
        with urllib.request.urlopen(q, timeout=5) as r:
            return "gildwerk" if isinstance(json.loads(r.read()), dict) else "fremd"
    except Exception:
        return "fremd"


def dienst_laeuft():
    """Port des eigenen Portals, solange es sich meldet, sonst 0."""
    p = os.path.join(START, "laeuft.json")
    try:
        if abs(time.time() - os.path.getmtime(p)) < 10:
            return int(lesen(p, {}).get("port") or 0)
    except OSError:
        pass
    return 0


def einmalig():
    """Nur ein Portal je Datenordner. Gibt die offene Sperre zurueck oder None."""
    os.makedirs(START, exist_ok=True)
    f = open(os.path.join(START, "sperre"), "a+")
    try:
        if gh.WIN:
            import msvcrt
            f.seek(0)
            msvcrt.locking(f.fileno(), msvcrt.LK_NBLCK, 1)
        else:
            import fcntl
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        return f
    except OSError:
        f.close()
        return None


def freier_port(c):
    """Belegt ein anderes Programm den Port, wird der naechste freie genommen und gemerkt."""
    for p in range(c["port"], c["port"] + 20):
        if not antwortet(p):
            if p != c["port"]:
                c["port"] = p
                speichern(c)
            return c
    raise Fehler(t("Kein freier Port gefunden.", "No free port found."))


# ---------------------------------------------------------------- Portal im Hintergrund
def dienst(sagen=None):
    """Startet server.py und haelt es am Laufen, bis jemand stoppt (Datei «stopp»)."""
    sperre = einmalig()
    if not sperre:
        return 0
    import gildwerk_start as gs
    gemeinsam = gs.zusammen_beenden()  # endet dieser Prozess, endet auch das Portal
    stopp, puls = os.path.join(START, "stopp"), os.path.join(START, "laeuft.json")
    if os.path.exists(stopp):
        os.remove(stopp)
    log, kurz = gs.Log(os.path.join(START, "portal.log")), 0
    try:
        while True:
            c = freier_port(laden())
            url = adresse(c)
            env = dict(os.environ, K9_DATA=DATEN, K9_PORT=str(c["port"]), K9_URL=url, K9_HOST="0.0.0.0" if c.get("netz") else "127.0.0.1",
                       K9_NAME=os.environ.get("K9_NAME") or ALT.get("NAME") or "Mein Projekt", K9_RESTART_LOOP="1", K9_FENSTER="1", PYTHONIOENCODING="utf-8")
            log.say("Start: Port %d, %s" % (c["port"], url))
            beginn, gemeldet = time.time(), False
            p = subprocess.Popen([gh.konsole_python(), "-u", os.path.join(WURZEL, "server.py")], cwd=WURZEL, env=env, stdin=subprocess.DEVNULL,
                                 stdout=log.fh, stderr=subprocess.STDOUT, **gh.STILL)
            try:
                while p.poll() is None:
                    with open(puls, "w", encoding="utf-8") as f:
                        json.dump({"port": c["port"], "url": url}, f)
                    if sagen and not gemeldet and antwortet(c["port"]) == "gildwerk":
                        gemeldet = True
                        sagen(c)
                    if os.path.exists(stopp):
                        os.remove(stopp)
                        log.say("Gestoppt.")
                        return 0
                    time.sleep(1)
            finally:
                if p.poll() is None:
                    p.terminate()
                    try:
                        p.wait(10)
                    except subprocess.TimeoutExpired:
                        p.kill()
                        p.wait(10)
            log.say("Ende mit Code %s" % p.returncode)
            if p.returncode == 75:  # Update im Portal: gleich mit der neuen Fassung weiter
                continue
            kurz = kurz + 1 if time.time() - beginn < 30 else 0
            if kurz >= 3:
                return 1
            time.sleep(3)
    finally:
        log.fh.close()
        if os.path.exists(puls):
            os.remove(puls)
        sperre.close()
        del gemeinsam


def starten(anderes=False):
    """Portal im Hintergrund starten und warten, bis es antwortet. Rueckgabe: Port."""
    port = dienst_laeuft()
    if not port or not antwortet(port):
        if sys.version_info < (3, 10):
            raise Fehler(t("Gildwerk braucht Python 3.10 oder neuer.", "Gildwerk needs Python 3.10 or newer."))
        p = laden()["port"]
        if not port and not anderes and os.path.isfile(os.path.join(DATEN, "portal.db")) and antwortet(p) == "gildwerk":
            raise gh.Frage(t("Auf Port %d läuft schon ein Gildwerk.\n\nIst es dieses hier, zum Beispiel aus start.bat? Dann antworte mit Nein, schliess jenes Fenster und klick nochmals auf «Portal starten».\n\nIst es ein anderes Portal? Mit Ja startet dieses hier auf einem eigenen Port.",
                             "A Gildwerk is already running on port %d.\n\nIs it this one, for example from start.bat? Then answer No, close that window and click «Start portal» again.\n\nIs it a different portal? With Yes, this one starts on its own port.") % p, "anderes")
        argv = [gh.fenster_python(), os.path.abspath(__file__), "--dienst"]
        kw = {"creationflags": 0x00000008 | 0x00000200} if gh.WIN else {"start_new_session": True}  # vom Fenster geloest
        subprocess.Popen(argv, cwd=HIER, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **kw)
    for _ in range(90):
        port = dienst_laeuft()
        if port and antwortet(port) == "gildwerk":
            return port
        time.sleep(0.5)
    raise Fehler(t("Das Portal startet nicht. Der Grund steht in: %s", "The portal does not start. The reason is in: %s") % os.path.join(START, "portal.log"))


def stoppen():
    if not dienst_laeuft():
        return
    with open(os.path.join(START, "stopp"), "w"):
        pass
    for _ in range(60):
        if not dienst_laeuft():
            return
        time.sleep(0.5)
    raise Fehler(t("Das Portal liess sich nicht stoppen.", "The portal could not be stopped."))


def einstieg(port):
    """Beim ersten Mal der Einrichtungslink, sonst das Portal."""
    try:
        with open(os.path.join(DATEN, "ERSTER-ADMIN.txt"), encoding="utf-8") as f:
            m = re.search(r"/#/einladung/[A-Za-z0-9_\-]+", f.read())
    except OSError:
        m = None
    return "http://localhost:%d%s" % (port, m.group(0) if m else "/"), bool(m)


# ---------------------------------------------------------------- Autostart
def autostart(an):
    if an:
        gh.aufgabe_an(AUFGABE, [os.path.abspath(__file__), "--dienst"], pfad=PFAD, dauernd=False)
        return
    lief = dienst_laeuft()
    gh.aufgabe_aus(AUFGABE, pfad=PFAD)
    time.sleep(2)
    if lief and not antwortet(lief):  # die Aufgabe hat das laufende Portal mitgenommen
        starten()


# ---------------------------------------------------------------- Sichern und zurueckspielen
OHNE = ("start/", "updates/", "ERSTER-ADMIN.txt")


def sichern(ziel):
    """Alle Daten als ZIP, auch im laufenden Betrieb: Datenbanken kommen ueber die SQLite-Sicherung hinein."""
    if not os.path.isfile(os.path.join(DATEN, "portal.db")):
        raise Fehler(t("Es gibt noch keine Daten zum Sichern.", "There is no data to back up yet."))
    ziel, tmp = os.path.abspath(ziel), tempfile.mkdtemp(prefix="gildwerk-")
    teil = ziel + ".teil"
    try:
        with zipfile.ZipFile(teil, "w", zipfile.ZIP_DEFLATED) as z:
            for ort, _d, namen in os.walk(DATEN):
                for n in sorted(namen):
                    pfad = os.path.join(ort, n)
                    rel = os.path.relpath(pfad, DATEN).replace(os.sep, "/")
                    if rel.startswith(OHNE) or n.endswith(("-wal", "-shm", "-journal")) or os.path.abspath(pfad) in (ziel, teil):
                        continue
                    if n.endswith(".db"):
                        kopie = os.path.join(tmp, "kopie.db")
                        von, nach = sqlite3.connect(pfad, timeout=30), sqlite3.connect(kopie)
                        try:
                            von.backup(nach)
                        finally:
                            von.close()
                            nach.close()
                        z.write(kopie, rel)
                        os.remove(kopie)
                    else:
                        z.write(pfad, rel)
        os.replace(teil, ziel)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
        if os.path.exists(teil):
            os.remove(teil)
    return ziel


def zurueckspielen(paket):
    """Ersetzt die Daten durch eine Sicherung. Die bisherigen Daten bleiben daneben liegen; Rueckgabe: deren Ordner."""
    alt = DATEN + time.strftime("-vorher-%Y%m%d-%H%M%S")
    os.makedirs(os.path.dirname(DATEN), exist_ok=True)
    neu = tempfile.mkdtemp(prefix=os.path.basename(DATEN) + "-neu-", dir=os.path.dirname(DATEN))
    try:
        with zipfile.ZipFile(paket) as z:
            if "portal.db" not in z.namelist():
                raise Fehler(t("Das ist keine Gildwerk-Sicherung. Es wurde nichts geändert.", "This is not a Gildwerk backup. Nothing was changed."))
            z.extractall(neu)
        con = sqlite3.connect(os.path.join(neu, "portal.db"))
        try:
            gut = con.execute("PRAGMA quick_check").fetchone()[0] == "ok"
            con.execute("SELECT COUNT(*) FROM users")
        finally:
            con.close()
        if not gut:
            raise Fehler(t("Die Sicherung ist beschädigt. Es wurde nichts geändert.", "The backup is damaged. Nothing was changed."))
        stoppen()
        c = laden()
        time.sleep(1)
        if os.path.isdir(DATEN):
            os.rename(DATEN, alt)
        try:
            os.rename(neu, DATEN)
        except OSError:
            if os.path.isdir(alt):
                os.rename(alt, DATEN)
            raise
        speichern(c)
    except (zipfile.BadZipFile, sqlite3.Error):
        raise Fehler(t("Das ist keine lesbare Gildwerk-Sicherung. Es wurde nichts geändert.", "This is not a readable Gildwerk backup. Nothing was changed."))
    finally:
        shutil.rmtree(neu, ignore_errors=True)
    return alt


# ---------------------------------------------------------------- Fenster
def fenster():
    import tkinter as tk
    from tkinter import filedialog, messagebox, simpledialog, ttk
    if gh.WIN:
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    root = tk.Tk()
    root.title("Gildwerk-Portal")
    root.minsize(600, 0)
    r = ttk.Frame(root, padding=22)
    r.pack(fill="both", expand=True)
    post, basis, c = queue.Queue(), root.tk.call("font", "actual", "TkDefaultFont", "-family"), laden()

    def text(inhalt="", groesse=10, fett=False):
        w = ttk.Label(r, text=inhalt, font=(basis, groesse, "bold" if fett else "normal"), wraplength=580, justify="left")
        w.pack(anchor="w", pady=(0, 8))
        return w

    def takt():
        while True:
            try:
                f, args = post.get_nowait()
            except queue.Empty:
                break
            f(*args)
        root.after(100, takt)

    def neben(tun, fertig, laeuft=""):
        """tun() laeuft nebenher, fertig(ergebnis) danach wieder im Fenster."""
        for k in knoepfe:
            k.configure(state="disabled")
        meldung.configure(text=laeuft)

        def los():
            try:
                x, e = tun(), None
            except Exception as fehler:
                x, e = None, fehler
            post.put((ende, (fertig, x, e)))
        threading.Thread(target=los, daemon=True).start()

    def ende(fertig, x, e):
        for k in knoepfe:
            k.configure(state="normal")
        meldung.configure(text="" if e is None or isinstance(e, gh.Frage) else str(e))
        zeigen()
        if isinstance(e, gh.Frage):
            if messagebox.askyesno("Gildwerk-Portal", str(e)):
                neben(lambda: starten(True), oeffnen, t("Das Portal startet …", "The portal is starting …"))
        elif e is None:
            fertig(x)

    def zeigen():
        c.update(laden())
        port = dienst_laeuft()
        titel.configure(text=t("✓ Dein Portal läuft", "✓ Your portal is running") if port else t("Das Portal ist gestoppt", "The portal is stopped"))
        adr.configure(text=adresse(c) if port else "")
        hinweis.configure(text=t("Es läuft weiter, auch wenn du dieses Fenster schliesst.", "It keeps running even if you close this window.") if port else "")
        haupt.configure(text=t("Portal öffnen", "Open portal") if port else t("Portal starten", "Start portal"))
        halt.pack_forget()
        if port:
            halt.pack(side="left", padx=8)

    def oeffnen(port):
        url, erst = einstieg(port)
        webbrowser.open(url)
        if erst:
            meldung.configure(text=t("Im Browser legst du jetzt dein Admin-Konto an.", "Now create your admin account in the browser."))

    def los():
        neben(starten, oeffnen, t("Das Portal startet …", "The portal is starting …"))

    def neu_starten(danach=""):
        def tun():
            if dienst_laeuft():
                stoppen()
                time.sleep(1)
                starten()
        neben(tun, lambda _x: meldung.configure(text=danach), t("Das Portal startet neu …", "The portal is restarting …"))

    def netz_wechsel():
        c["netz"] = netz.get()
        speichern(c)
        neu_starten(t("Die anderen öffnen diese Adresse: %s\nFragt die Firewall nach, klick auf «Zulassen».",
                      "The others open this address: %s\nIf the firewall asks, click «Allow».") % adresse(c) if c["netz"] else "")

    def auto_wechsel():
        an = auto.get()

        def tun():
            try:
                autostart(an)
            except Exception:
                post.put((auto.set, (not an,)))
                raise
        neben(tun, lambda _x: speichern(dict(c, autostart=an)))

    def eigene():
        v = simpledialog.askstring("Gildwerk-Portal", t("Unter welcher Adresse öffnen die anderen das Portal?\nZum Beispiel https://portal.example.com. Leer lassen = selbst bestimmen.",
                                                       "Which address do the others use to open the portal?\nFor example https://portal.example.com. Leave empty = automatic."), initialvalue=c.get("adresse", ""), parent=root)
        if v is None:
            return
        v = v.strip().rstrip("/")
        if v and not re.fullmatch(r"https?://[A-Za-z0-9.\-\[\]:]+(/[A-Za-z0-9._~/-]*)?", v):
            messagebox.showinfo("Gildwerk-Portal", t("Die Adresse beginnt mit http:// oder https:// und enthält keine Leerzeichen.", "The address starts with http:// or https:// and has no spaces."))
            return
        c["adresse"] = v
        speichern(c)
        neu_starten()

    def sicherung():
        ziel = filedialog.asksaveasfilename(parent=root, defaultextension=".zip", filetypes=[("ZIP", "*.zip")], initialfile=time.strftime("Gildwerk-Sicherung-%Y-%m-%d.zip"))
        if ziel:
            neben(lambda: sichern(ziel), lambda z: meldung.configure(text=t("Gesichert: %s\nDarin stehen alle Daten und Konten. Bewahre die Datei gut auf.",
                                                                            "Saved: %s\nIt contains all data and accounts. Keep the file safe.") % z), t("Sichere …", "Backing up …"))

    def zurueck():
        paket = filedialog.askopenfilename(parent=root, filetypes=[("ZIP", "*.zip")])
        if not paket or not messagebox.askyesno("Gildwerk-Portal", t("Die jetzigen Daten durch diese Sicherung ersetzen?\n\n%s\n\nDie jetzigen Daten bleiben als eigener Ordner daneben erhalten.",
                                                                     "Replace the current data with this backup?\n\n%s\n\nThe current data is kept in a separate folder next to it.") % paket):
            return

        def tun():
            alt = zurueckspielen(paket)
            starten()
            return alt
        neben(tun, lambda alt: meldung.configure(text=t("Zurückgespielt. Die vorherigen Daten liegen in: %s", "Restored. The previous data is in: %s") % alt), t("Spiele zurück …", "Restoring …"))

    def symbol():
        neben(lambda: gh.verknuepfung("Gildwerk-Portal", os.path.abspath(__file__)),
              lambda _x: meldung.configure(text=t("Das Symbol «Gildwerk-Portal» ist angelegt.", "The icon «Gildwerk-Portal» has been created.")))

    titel, adr, hinweis = text("", 16, True), text("", 11), text("", 9)
    zeile = ttk.Frame(r)
    zeile.pack(fill="x", pady=(4, 12))
    haupt = ttk.Button(zeile, command=los)
    haupt.pack(side="left")
    halt = ttk.Button(zeile, text=t("Stoppen", "Stop"), command=lambda: neben(stoppen, lambda _x: None, t("Stoppe …", "Stopping …")))
    meldung = text()
    ttk.Separator(r).pack(fill="x", pady=(2, 12))
    knoepfe = [haupt, halt]
    text(t("Wer darf das Portal öffnen?", "Who can open the portal?"), 11, True)
    netz = tk.BooleanVar(value=bool(c.get("netz")))
    for wert, wort in ((False, t("Nur ich, auf diesem Rechner", "Only me, on this computer")),
                       (True, t("Auch andere im gleichen Netz (WLAN, Büro)", "Others on the same network too (Wi-Fi, office)"))):
        k = ttk.Radiobutton(r, text=wort, variable=netz, value=wert, command=netz_wechsel)
        k.pack(anchor="w", pady=1)
        knoepfe.append(k)
    text("", 4)
    auto = tk.BooleanVar(value=bool(c.get("autostart")))
    k = ttk.Checkbutton(r, text=t("Portal nach dem Anmelden am Rechner von selbst starten", "Start the portal by itself after I sign in to this computer"), variable=auto, command=auto_wechsel)
    k.pack(anchor="w")
    knoepfe.append(k)
    unten = ttk.Frame(r)
    unten.pack(fill="x", pady=(18, 0))
    for wort, tun in ((t("Sicherung speichern …", "Save backup …"), sicherung), (t("Zurückspielen …", "Restore …"), zurueck),
                      (t("Eigene Adresse …", "Own address …"), eigene), (t("Symbol anlegen", "Create icon"), symbol)):
        k = ttk.Button(unten, text=wort, command=tun)
        k.pack(side="left", padx=(0, 8))
        knoepfe.append(k)
    zeigen()
    takt()
    los()
    root.mainloop()


def ohne_fenster():
    def da(c):
        url, erst = einstieg(c["port"])
        eigen = adresse(c)
        fern = eigen + url[url.index("/#/"):] if erst else eigen
        print("\n  %s\n  %s\n\n  %s" % (t("Dein Portal läuft. Öffne im Browser:", "Your portal is running. Open in the browser:"), fern, t("Stoppen: Strg+C", "Stop: Ctrl+C")), flush=True)
        if gh.WIN or gh.MAC or os.environ.get("DISPLAY") or os.environ.get("WAYLAND_DISPLAY"):
            webbrowser.open(url)
    port = dienst_laeuft()
    if port:
        da(dict(laden(), port=port))
        return 0
    code = dienst(da)
    if code:
        print(t("Das Portal startet nicht. Der Grund steht in: %s", "The portal does not start. The reason is in: %s") % os.path.join(START, "portal.log"))
    return code


def main():
    if "--dienst" in sys.argv:
        sys.exit(dienst())
    if "--text" not in sys.argv:
        try:
            import tkinter
            tkinter.Tk().destroy()
        except Exception:
            pass
        else:
            return fenster()
    try:
        sys.exit(ohne_fenster())
    except KeyboardInterrupt:
        print()


if __name__ == "__main__":
    main()
