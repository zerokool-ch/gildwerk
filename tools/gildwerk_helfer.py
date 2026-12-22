#!/usr/bin/env python3
"""Gildwerk-Helfer: kleines Fenster, das deinen Rechner per Klick mit einem Projekt verbindet (ohne Zusatzpakete).

Gestartet wird es von der Startdatei aus dem Portal («Meinen Agenten verbinden») oder ueber die Verknuepfung «Gildwerk».
Es holt den Schluessel erst nach der Bestaetigung im Browser und legt ihn nur in ~/.gildwerk ab, nie im Spielordner.
Anweisungsdateien (CLAUDE.md, AGENTS.md …) passt es nur im gewaehlten Ordner dieses Projekts an.

  python gildwerk_helfer.py            Fenster oeffnen
  python gildwerk_helfer.py --text     ohne Fenster, Fragen in der Konsole

Gildwerk helper: a small window that connects your computer to a project with a click.
"""
import json
import os
import queue
import re
import shutil
import socket
import subprocess
import sys
import threading
import time
import urllib.error
import urllib.request
import webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gildwerk_config as gc  # noqa: E402
from gildwerk_config import t  # noqa: E402

WIN, MAC = os.name == "nt", sys.platform == "darwin"
STILL = {"creationflags": 0x08000000} if WIN else {}  # kein schwarzes Fenster fuer Hilfsprogramme
# Werkzeug: (Programm, Name, Auftraege erledigen – darf Dateien im Spielordner aendern, nur antworten, Anmeldung pruefen, anmelden)
KI = {"claude-code": ("claude", "Claude Code", "-p --permission-mode acceptEdits", "-p", ("auth", "status"), ("auth", "login")),
      "codex": ("codex", "Codex", "exec --sandbox workspace-write --skip-git-repo-check -", "exec --skip-git-repo-check -", ("login", "status"), ("login",)),
      "gemini": ("gemini", "Gemini CLI", "--approval-mode auto_edit", "", None, ())}
KI_SEITE = {"codex": "https://developers.openai.com/codex/cli", "gemini": "https://geminicli.com/docs/get-started/"}
DIENSTE = ("anweisungen", "runner", "ki-verbrauch", "memory", "bruecke", "gesamtbild", "testspieler")
ALTE_BEFEHLE = ("claude -p", "codex exec -", "gemini")  # fruehere Vorgaben ohne Schreibrecht: beim Einrichten ersetzen
BRAUCHT_KI = ("runner", "bruecke", "gesamtbild")
SHIM = '''#!/usr/bin/env python3
# Gildwerk: ruft das auf diesem Rechner installierte Werkzeug auf. Kein Schluessel in dieser Datei. / Calls the installed tool, no key in here.
import os
import runpy
import sys

weg = os.path.join(os.path.expanduser("~"), ".gildwerk", "werkzeuge", "gildwerk.py")
if not os.path.isfile(weg):
    sys.exit("Gildwerk ist auf diesem Rechner noch nicht eingerichtet: im Portal «Meinen Agenten verbinden». / Not set up yet: «Connect my agent» in the portal.")
runpy.run_path(weg, run_name="__main__")
'''


class Fehler(Exception):
    pass


class Frage(Exception):
    """Der Ordner gehoert zu etwas anderem: zuerst den Menschen fragen. schalter: Zusatz fuer gildwerk.py."""

    def __init__(self, text, schalter):
        super().__init__(text)
        self.schalter = schalter


# ---------------------------------------------------------------- Portal
def senden(url, projekt, pfad, body):
    req = urllib.request.Request(url + "/api/" + pfad, method="POST", data=json.dumps(body).encode("utf-8"),
                                 headers={"Content-Type": "application/json", "X-K9": "1", "X-K9-Project": projekt, "User-Agent": "Gildwerk-Helfer"})
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return json.loads(r.read())
    except urllib.error.HTTPError as e:
        try:
            text = json.loads(e.read()).get("error")
        except Exception:
            text = ""
        raise Fehler(text or t("Das Portal antwortet mit Fehler %d.", "The portal answers with error %d.") % e.code)


def rechnername():
    return socket.gethostname()[:60] or "?"


def verbinden(url, code, projekt, zeigen, abbruch=lambda: False):
    """Meldet diesen Rechner und wartet auf das Ja im Browser. zeigen(zahl, agent, portal). Rueckgabe: Profil."""
    x = senden(url, projekt, "pc/melden", {"code": code, "rechner": rechnername()})
    zeigen(x["zahl"], x["agent"], x["portal"])
    fehler = 0
    while not abbruch():
        time.sleep(2)
        try:
            r = senden(url, projekt, "pc/holen", {"geheim": x["geheim"]})
            fehler = 0
        except (urllib.error.URLError, OSError, ValueError):
            fehler += 1
            if fehler > 30:
                raise Fehler(t("Das Portal ist nicht erreichbar.", "The portal cannot be reached."))
            continue
        if r["stand"] == "fertig":
            return merken(r)
        if r["stand"] == "abgelehnt":
            raise Fehler(t("Im Browser abgelehnt. Es wurde nichts verbunden.", "Declined in the browser. Nothing was connected."))
        if r["stand"] == "abgelaufen":
            raise Fehler(t("Die Startdatei ist abgelaufen. Hol dir im Portal eine neue.", "The start file has expired. Get a new one in the portal."))
    raise Fehler(t("Abgebrochen.", "Cancelled."))


def merken(r):
    """Verbindung speichern. Andere Projekte auf diesem Rechner behalten ihre eigene.

    Ersetzt wird nur der Schluessel eines Agenten (gwa_…). Ein persoenlicher oder Admin-Schluessel des Installers bleibt."""
    alle, url, projekt = gc.profile(), r["url"].rstrip("/"), "" if r["projekt"] == "main" else r["projekt"]
    profil = next((n for n, c in alle.items() if str(c["url"]).rstrip("/") == url and (c.get("project") or "") == projekt
                   and str(c["key"]).startswith("gwa_")), None)
    if profil is None:
        profil, n = ("" if not alle else r["projekt"]), 2
        while profil in alle:
            profil, n = "%s-%d" % (r["projekt"], n), n + 1
    os.environ["GILDWERK_PROFILE"] = profil
    c = gc.load()
    c.update(url=url, key=r["key"], project=projekt, sprache=gc.lang(), agent=r["agent"], projekt_name=r["projekt_name"], mcp=r["mcp"])
    gc.save(c)
    return profil


# ---------------------------------------------------------------- Hilfsprogramme
def lauf(argv, cwd=None, eingabe=None, env=None, timeout=90):
    try:
        p = subprocess.run(argv, cwd=cwd, input=eingabe, env=env, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout, **STILL)
    except (OSError, subprocess.TimeoutExpired) as e:
        return 127, str(e)
    return p.returncode, ((p.stdout or "") + (p.stderr or "")).strip()


def konsole_python():
    """python.exe statt pythonw.exe: sonst fehlt den Werkzeugen die Ausgabe."""
    p = sys.executable
    return os.path.join(os.path.dirname(p), "python.exe") if WIN and os.path.basename(p).lower() == "pythonw.exe" else p


def werkzeug(profil, *args):
    env = {k: v for k, v in os.environ.items() if k not in ("GILDWERK_URL", "GILDWERK_KEY", "GILDWERK_PROJECT")}
    env.update(GILDWERK_PROFILE=profil, PYTHONIOENCODING="utf-8")
    return lauf([konsole_python(), os.path.join(HERE, "gildwerk.py")] + list(args), env=env)


def powershell(skript, **werte):
    """Werte kommen als Umgebungsvariablen, nie in den Befehlstext."""
    return lauf(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", "$ErrorActionPreference='Stop'; " + skript],
                env=dict(os.environ, **{"GW_" + k: str(v) for k, v in werte.items()}))


# ---------------------------------------------------------------- Einrichten
def dateien(profil, ordner, schalter=()):
    code, text = werkzeug(profil, "instructions", "--dir", ordner, *schalter)
    if code == 3:
        raise Frage(t("Die Anweisungsdateien in diesem Ordner gehören zu einem anderen Projekt.\n\nIst der Ordner richtig und soll er ab jetzt zu diesem Projekt gehören?",
                      "The instruction files in this folder belong to another project.\n\nIs this the right folder, and should it belong to this project from now on?"), "--anderes-projekt")
    if code == 4:
        raise Frage(t("Hier liegt eine Anweisungsdatei eines älteren Gildwerk. Sie wird ganz ersetzt, die alte Fassung wird gesichert (Ordner .gildwerk).\n\nErsetzen?",
                      "There is an instruction file from an older Gildwerk. It will be replaced completely, the old version is backed up (folder .gildwerk).\n\nReplace it?"), "--alt-ersetzen")
    if code:
        zeilen = [z for z in text.splitlines() if z.strip()]
        raise Fehler("\n".join(zeilen[-3:]) or "Code %d" % code)
    return [os.path.relpath(m, ordner) for m in re.findall(r"(?m)^(?:Geschrieben|Unveraendert): (.+?)(?: \(vorherige Fassung: .*\))?$", text)]


def kurzwerkzeug(ordner):
    """gildwerk.py im Spielordner: nur ein Verweis auf das installierte Werkzeug, damit «python gildwerk.py start» ueberall geht."""
    ziel = os.path.join(ordner, "gildwerk.py")
    if os.path.islink(ziel):
        return  # zeigt woanders hin: nie ausserhalb des Spielordners schreiben
    try:
        with open(ziel, encoding="utf-8", errors="replace") as f:
            kopf = f.read(400)
        if "Gildwerk: ruft das auf" in kopf or "Gildwerk Chef-CLI" not in kopf:
            return  # schon da, oder eine fremde Datei: nicht anfassen
    except FileNotFoundError:
        pass
    with open(ziel, "w", encoding="utf-8", newline="\n") as f:
        f.write(SHIM)


def ki_art(c):
    return KI.get((c.get("agent") or {}).get("werkzeug"))


def ki_finden(name):
    """Pfad des KI-Programms, auch wenn es (noch) nicht im PATH steht. Die Kopie in der Claude-App zaehlt nicht: ihr Ordner wechselt mit jedem Update."""
    da = shutil.which(name)
    if da:
        return da
    heim = os.path.expanduser("~")
    orte = [os.path.join(heim, ".local", "bin")]
    orte += [os.path.join(os.environ.get("APPDATA") or heim, "npm")] if WIN else ["/usr/local/bin", "/opt/homebrew/bin", os.path.join(heim, ".npm-global", "bin")]
    for ort in orte:
        for endung in (".exe", ".cmd") if WIN else ("",):
            pfad = os.path.join(ort, name + endung)
            if os.path.isfile(pfad):
                return pfad
    return None


def ki_stand(c):
    """'' (dieser Agent braucht kein Programm), 'fehlt', 'abgemeldet' oder 'bereit'."""
    art = ki_art(c)
    if not art:
        return ""
    exe = ki_finden(art[0])
    if not exe:
        return "fehlt"
    return "abgemeldet" if art[4] and lauf([exe] + list(art[4]), timeout=30)[0] else "bereit"


def ki_befehl(c, lesen=False):
    """Befehl fuer Dienste, mit vollem Pfad: Geplante Aufgaben kennen einen frisch ergaenzten PATH noch nicht."""
    art = ki_art(c)
    exe = ki_finden(art[0]) if art else None
    return ('"%s" %s' % (exe, art[3 if lesen else 2])).strip() if exe else ""


def ki_installieren(c):
    """Claude Code mit dem offiziellen Installer; bei den anderen die Anleitung des Herstellers oeffnen."""
    art = ki_art(c)
    if art[0] != "claude":
        webbrowser.open(KI_SEITE[art[0]])
        return t("Die Anleitung von %s ist im Browser offen. Danach hier auf «Nochmals prüfen» klicken.", "The instructions for %s are open in the browser. Then click «Check again» here.") % art[1]
    if WIN:
        code, text = lauf(["powershell", "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", "irm https://claude.ai/install.ps1 | iex"], timeout=900)
    else:
        code, text = lauf(["sh", "-c", "curl -fsSL https://claude.ai/install.sh | bash"], timeout=900)
    if not ki_finden("claude"):
        raise Fehler(t("Claude Code liess sich nicht installieren: %s", "Claude Code could not be installed: %s") % (text[-300:] or "Code %d" % code))
    return t("Claude Code ist installiert.", "Claude Code is installed.")


def ki_anmelden(c):
    """Oeffnet die Anmeldung des KI-Programms (im Browser des Herstellers) und wartet, bis sie fertig ist."""
    art = ki_art(c)
    argv = [ki_finden(art[0])] + list(art[5])
    try:
        subprocess.run(argv, timeout=900, **({"creationflags": 0x00000010} if WIN else {}))  # eigenes Fenster: dort steht der Link, falls der Browser nicht aufgeht
    except (OSError, subprocess.TimeoutExpired) as e:
        raise Fehler(str(e))
    if ki_stand(c) != "bereit":
        raise Fehler(t("%s ist noch nicht angemeldet.", "%s is not signed in yet.") % art[1])
    return t("%s ist angemeldet.", "%s is signed in.") % art[1]


def claude_verbinden(c, ordner):
    exe = ki_finden("claude")
    if not exe:
        raise Fehler(t("Claude Code wurde auf diesem Rechner nicht gefunden.", "Claude Code was not found on this computer."))
    lauf([exe, "mcp", "remove", "--scope", "local", "gildwerk"], cwd=ordner)
    argv = [exe, "mcp", "add", "--scope", "local", "--transport", "http", "gildwerk", c.get("mcp") or c["url"] + "/api/mcp", "--header", "X-Api-Key: " + c["key"]]
    if c.get("project"):
        argv += ["--header", "X-K9-Project: " + c["project"]]
    code, text = lauf(argv, cwd=ordner)
    if code:
        raise Fehler(text.replace(c["key"], "…")[-300:] or "Code %d" % code)


def handoff_mod(c, ordner):
    """Handoff-Mod nur fuer diesen Spielordner einschalten (Claude Code, Bereich «local»)."""
    import io
    import zipfile
    exe, ziel = ki_finden("claude"), os.path.join(gc.HOME, "erweiterungen")
    req = urllib.request.Request(c["url"] + "/api/werkzeuge/handoff-mod.zip", headers={"X-Api-Key": c["key"], "User-Agent": "Gildwerk-Helfer"})
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            zipfile.ZipFile(io.BytesIO(r.read())).extractall(ziel)
    except (urllib.error.URLError, OSError, zipfile.BadZipFile) as e:
        raise Fehler(str(e))
    for argv in (["marketplace", "add", "--scope", "local", os.path.join(ziel, "handoff-mod")], ["install", "--scope", "local", "handoff@handoff-mod"]):
        code, text = lauf([exe, "plugin"] + argv, cwd=ordner)
        if code and "already" not in text.lower():
            raise Fehler(text[-300:])


def nicht_hochgeladen(ordner):
    """Anzahl Commits, die nur auf diesem Rechner liegen; 0 ohne git oder ohne Gegenstelle."""
    code, text = lauf(["git", "-C", ordner, "rev-list", "--count", "@{upstream}..HEAD"], timeout=15) if shutil.which("git") else (1, "")
    return int(text) if not code and text.strip().isdigit() else 0


def programm_befehl(pfad):
    """Ausgewaehlte Datei als Befehl; Python-Dateien ueber Python."""
    return ('"%s" "%s"' % (konsole_python(), pfad)) if pfad.lower().endswith(".py") else '"%s"' % pfad


def testlauf(profil):
    """Testrechner: das gewaehlte Spiel einmal starten und live melden. Laeuft fuer sich weiter."""
    argv = [fenster_python(), os.path.join(HERE, "gildwerk_start.py"), "testrechner", "--protokoll", "auto"] + (["--profil", profil] if profil else [])
    subprocess.Popen(argv, cwd=HERE, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, **STILL)
    return True, t("Testlauf gestartet. Du siehst ihn live im Portal unter «Testrechner».", "Test run started. Watch it live in the portal under «Test rig».")


def verknuepfung(name="Gildwerk", ich=None):
    """Symbol auf dem Schreibtisch: oeffnet dieses Fenster (oder ich) wieder."""
    ich = ich or os.path.join(HERE, "gildwerk_helfer.py")
    if WIN:
        code, text = powershell("$w=New-Object -ComObject WScript.Shell; $l=$w.CreateShortcut((Join-Path ([Environment]::GetFolderPath('Desktop')) ($env:GW_name+'.lnk'))); "
                                "$l.TargetPath=$env:GW_exe; $l.Arguments='\"'+$env:GW_ich+'\"'; $l.WorkingDirectory=$env:GW_dir; $l.Save()", exe=fenster_python(), ich=ich, dir=os.path.dirname(ich), name=name)
        if code:
            raise Fehler(text[-200:])
        return
    if MAC:
        ziel, inhalt = os.path.expanduser("~/Desktop/%s.command" % name), '#!/bin/sh\nexec "%s" "%s"\n' % (sys.executable, ich)
    else:
        ziel, inhalt = os.path.expanduser("~/.local/share/applications/%s.desktop" % name.lower()), '[Desktop Entry]\nType=Application\nName=%s\nExec="%s" "%s"\n' % (name, sys.executable, ich)
    os.makedirs(os.path.dirname(ziel), exist_ok=True)
    with open(ziel, "w", encoding="utf-8") as f:
        f.write(inhalt)
    os.chmod(ziel, 0o755)


def fenster_python():
    w = os.path.join(os.path.dirname(sys.executable), "pythonw.exe")
    return w if os.path.isfile(w) else sys.executable


# ---------------------------------------------------------------- Von selbst laufen (gleiche Namen wie der Installer, damit «uninstall» sie findet)
def dienst_name(tool, profil):
    return "Gildwerk %s%s" % (tool, " (%s)" % profil if profil else "") if WIN else ("ch.gildwerk.%s%s" if MAC else "gildwerk-%s%s") % (tool, "-" + profil if profil else "")


def dienst_an(tool, profil):
    name, einmal = dienst_name(tool, profil), tool == "ki-verbrauch"
    args = [os.path.join(HERE, "gildwerk_start.py"), tool, "--protokoll", "auto"] + (["--profil", profil] if profil else []) + ([] if einmal else ["--waechter"])
    aufgabe_an(name, args, einmal)


def aufgabe_an(name, args, einmal=False, pfad="\\Gildwerk\\", dauernd=True):
    """Python-Programm bei der Anmeldung starten (einmal: jede Stunde). dauernd: nach dem Ende neu starten (nur Mac)."""
    if WIN:
        code, text = powershell(
            "$a=New-ScheduledTaskAction -Execute $env:GW_exe -Argument $env:GW_args -WorkingDirectory $env:GW_dir; $ich=\"$env:USERDOMAIN\\$env:USERNAME\"; "
            "if ($env:GW_einmal -eq '1') { $t=New-ScheduledTaskTrigger -Once -At (Get-Date).AddMinutes(2) -RepetitionInterval (New-TimeSpan -Hours 1) } else { $t=New-ScheduledTaskTrigger -AtLogOn -User $ich }; "
            "$s=New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -ExecutionTimeLimit ([TimeSpan]::Zero) -MultipleInstances IgnoreNew; "
            "$p=New-ScheduledTaskPrincipal -UserId $ich -LogonType Interactive -RunLevel Limited; "
            "try { Stop-ScheduledTask -TaskPath $env:GW_pfad -TaskName $env:GW_name } catch { }; "
            "Register-ScheduledTask -TaskName $env:GW_name -TaskPath $env:GW_pfad -Action $a -Trigger $t -Settings $s -Principal $p -Description 'Gildwerk-Helfer' -Force | Out-Null; "
            "Start-ScheduledTask -TaskPath $env:GW_pfad -TaskName $env:GW_name",
            exe=fenster_python(), args=subprocess.list2cmdline(args), dir=os.path.dirname(args[0]), einmal=int(einmal), name=name, pfad=pfad)
        if code:
            raise Fehler(text[-300:])
        return
    argv = [sys.executable] + args
    if MAC:
        from xml.sax.saxutils import escape
        ziel = os.path.expanduser("~/Library/LaunchAgents/%s.plist" % name)
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        with open(ziel, "w", encoding="utf-8") as f:
            f.write('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">\n'
                    '<plist version="1.0"><dict><key>Label</key><string>%s</string><key>ProgramArguments</key><array>%s</array><key>RunAtLoad</key><true/>%s</dict></plist>\n'
                    % (escape(name), "".join("<string>%s</string>" % escape(x) for x in argv),
                       "<key>StartInterval</key><integer>3600</integer>" if einmal else "<key>KeepAlive</key><true/>" if dauernd else ""))
        lauf(["launchctl", "bootout", "gui/%d" % os.getuid(), ziel])
        code, text = lauf(["launchctl", "bootstrap", "gui/%d" % os.getuid(), ziel])
    else:
        if not shutil.which("systemctl"):
            raise Fehler(t("Automatisches Starten geht hier nicht (systemd fehlt).", "Automatic start is not possible here (systemd is missing)."))
        ordner = os.path.expanduser("~/.config/systemd/user")
        os.makedirs(ordner, exist_ok=True)
        zeile = " ".join('"%s"' % x.replace("\\", "\\\\").replace('"', '\\"').replace("%", "%%") for x in argv)
        with open(os.path.join(ordner, name + ".service"), "w", encoding="utf-8") as f:
            f.write("[Unit]\nDescription=%s\n\n[Service]\n%sExecStart=%s\n" % (name, "Type=oneshot\n" if einmal else "Restart=on-failure\nRestartSec=60\n", zeile)
                    + ("" if einmal else "\n[Install]\nWantedBy=default.target\n"))
        if einmal:
            with open(os.path.join(ordner, name + ".timer"), "w", encoding="utf-8") as f:
                f.write("[Unit]\nDescription=%s\n\n[Timer]\nOnBootSec=5min\nOnUnitActiveSec=1h\nOnActiveSec=1min\n\n[Install]\nWantedBy=timers.target\n" % name)
        lauf(["systemctl", "--user", "daemon-reload"])
        code, text = lauf(["systemctl", "--user", "enable", "--now", name + (".timer" if einmal else ".service")])
        if not code and not einmal:
            code, text = lauf(["systemctl", "--user", "restart", name + ".service"])
    if code:
        raise Fehler(text[-300:])


def dienst_aus(tool, profil):
    aufgabe_aus(dienst_name(tool, profil))


def aufgabe_aus(name, pfad="\\Gildwerk\\"):
    if WIN:
        code, text = powershell("$x=@(Get-ScheduledTask -TaskPath $env:GW_pfad -ErrorAction SilentlyContinue | Where-Object TaskName -eq $env:GW_name); "
                                "if ($x.Count) { Stop-ScheduledTask -InputObject $x[0]; Unregister-ScheduledTask -InputObject $x[0] -Confirm:$false }", name=name, pfad=pfad)
        if code:
            raise Fehler(text[-300:])
    elif MAC:
        ziel = os.path.expanduser("~/Library/LaunchAgents/%s.plist" % name)
        lauf(["launchctl", "bootout", "gui/%d" % os.getuid(), ziel])
        if os.path.exists(ziel):
            os.remove(ziel)
    else:
        for art in (".timer", ".service"):
            ziel = os.path.expanduser("~/.config/systemd/user/%s%s" % (name, art))
            if os.path.exists(ziel):
                lauf(["systemctl", "--user", "disable", "--now", name + art])
                os.remove(ziel)


def einrichten(profil, ordner, wahl, sagen, schalter=(), programme=None):
    """Alles in einem Zug. wahl: {claude, handoff, verknuepfung, <Dienst>: bool}. programme: {testspieler, testrechner: Datei}. sagen(ok, text)."""
    os.environ["GILDWERK_PROFILE"] = profil
    ordner = os.path.abspath(os.path.expanduser(ordner.strip()))
    if not ordner or not os.path.isdir(ordner):
        raise Fehler(t("Diesen Ordner gibt es nicht: %s", "This folder does not exist: %s") % ordner)
    c = gc.load()
    programme = {k: v for k, v in (programme or {}).items() if v}
    if any(wahl.get(k) for k in BRAUCHT_KI) and ki_stand(c) != "bereit":
        raise Fehler(t("Dafür muss das KI-Programm dieses Agenten auf dem Rechner installiert und angemeldet sein.",
                       "For this, the AI program of this agent must be installed and signed in on this computer."))
    if wahl.get("testspieler") and "testspieler" not in programme:
        raise Fehler(t("Wähle beim A.I Testspieler zuerst das Programm, das einen Durchlauf spielt.", "For the A.I test player, first choose the program that plays one run."))
    namen = dateien(profil, ordner, schalter)
    sagen(True, t("Angepasst, nur in diesem Ordner: %s", "Updated, only in this folder: %s") % ", ".join(namen))
    kurzwerkzeug(ordner)
    werkzeuge, bisher = c.setdefault("werkzeuge", {}), c.get("helfer") or {}
    werkzeuge["anweisungen"] = {"ordner": ordner}
    # Abgewaehltes bleibt, wie es ist: der Installer kann es eingerichtet haben. Selbst gewaehlte Befehle bleiben auch.
    def mit_ki(tool, feld, befehl, **mehr):
        alt = werkzeuge.get(tool) or {}
        eigen = bool(alt.get(feld)) and not alt.get("helfer") and alt[feld] not in ALTE_BEFEHLE
        werkzeuge[tool] = dict(alt, ordner=ordner, helfer=not eigen, **dict(mehr, **{feld: alt[feld] if eigen else befehl}))
    if wahl.get("runner"):
        mit_ki("runner", "cmd", ki_befehl(c), role=(c.get("agent") or {}).get("rolle", ""))
    if wahl.get("bruecke"):
        mit_ki("bruecke", "bots", ["%s=%s" % (ki_art(c)[0], ki_befehl(c, True))])
    if wahl.get("gesamtbild"):
        mit_ki("gesamtbild", "cmd", ki_befehl(c, True))
    if wahl.get("ki-verbrauch"):
        werkzeuge["ki-verbrauch"] = dict(werkzeuge.get("ki-verbrauch") or {"ohne": [], "quelle": "alle"}, repo=[ordner])
    if wahl.get("memory"):
        werkzeuge["memory"] = dict(werkzeuge.get("memory") or {}, repo=ordner)
    for tool, datei in programme.items():
        if tool == "testspieler" and not wahl.get(tool):
            continue
        werkzeuge[tool] = dict(werkzeuge.get(tool) or {}, cmd=programm_befehl(datei), ordner=os.path.dirname(datei), datei=datei)
    c.update(spielordner=ordner, helfer={k: bool(wahl.get(k)) for k in ("claude", "handoff") + DIENSTE})
    gc.save(c)
    gut = True

    def schritt(text, tun, *args):
        nonlocal gut
        try:
            tun(*args)
            if text:
                sagen(True, text)
        except (Fehler, OSError) as e:
            gut = False
            sagen(False, "%s: %s" % (text or t("Automatik", "Automation"), e))

    if wahl.get("claude"):
        schritt(t("Claude Code ist in diesem Ordner mit dem Portal verbunden", "Claude Code is connected to the portal in this folder"), claude_verbinden, c, ordner)
    if wahl.get("handoff") and not bisher.get("handoff"):
        schritt(t("Claude Code schreibt in diesem Ordner Übergaben (Handoff-Mod)", "Claude Code writes handovers in this folder (handoff mod)"), handoff_mod, c, ordner)
    n = nicht_hochgeladen(ordner)
    if n:
        sagen(True, t("Hinweis: %d Commits dieses Ordners sind noch nicht hochgeladen (git push). KIs auf anderen Rechnern kennen sie noch nicht.",
                      "Note: %d commits in this folder are not uploaded yet (git push). AIs on other computers do not know them yet.") % n)
    texte = {"anweisungen": t("Anweisungsdateien bleiben von selbst aktuell", "Instruction files stay up to date by themselves"),
             "runner": t("KI-Aufträge werden selbständig erledigt", "AI jobs are worked on automatically"),
             "ki-verbrauch": t("KI-Verbrauch wird stündlich gemeldet", "AI usage is reported every hour"),
             "memory": t("A.I Memory wird abgeglichen", "A.I memory is kept in sync"),
             "bruecke": t("Der Storybauer antwortet, solange dieser Rechner läuft", "The story builder answers while this computer is on"),
             "gesamtbild": t("Das Gesamtbild wird auf Wunsch erstellt", "The overall picture is created on request"),
             "testspieler": t("A.I Testspieler holt Durchläufe ab", "A.I test player picks up runs")}
    for tool in DIENSTE:
        if wahl.get(tool):
            schritt(texte[tool], dienst_an, tool, profil)
        elif bisher.get(tool):  # nur Eigenes abschalten, nicht was der Installer eingerichtet hat
            schritt("", dienst_aus, tool, profil)
    if wahl.get("verknuepfung"):
        schritt(t("Verknüpfung «Gildwerk» angelegt", "Shortcut «Gildwerk» created"), verknuepfung)
    return gut


def pruefen(profil):
    os.environ["GILDWERK_PROFILE"] = profil
    c = gc.load()
    for k in ("GILDWERK_URL", "GILDWERK_KEY", "GILDWERK_PROJECT"):
        os.environ.pop(k, None)
    try:
        gc.request("GET", "agents/start", timeout=20)
    except gc.GildwerkError as e:
        return False, str(e)
    return True, t("Verbindung steht: %s arbeitet im Projekt %s.", "Connected: %s works in the project %s.") % ((c.get("agent") or {}).get("name", "?"), c.get("projekt_name") or "?")


# ---------------------------------------------------------------- Fenster
def fenster(start):
    import tkinter as tk
    from tkinter import filedialog, messagebox, ttk
    if WIN:
        try:
            import ctypes
            ctypes.windll.shcore.SetProcessDpiAwareness(1)
        except Exception:
            pass
    root = tk.Tk()
    root.title("Gildwerk")
    root.minsize(600, 0)
    rahmen = ttk.Frame(root, padding=22)
    rahmen.pack(fill="both", expand=True)
    post, zu = queue.Queue(), threading.Event()
    basis = root.tk.call("font", "actual", "TkDefaultFont", "-family")

    def leeren():
        for w in rahmen.winfo_children():
            w.destroy()

    def text(inhalt, groesse=10, fett=False, **kw):
        w = ttk.Label(rahmen, text=inhalt, font=(basis, groesse, "bold" if fett else "normal"), wraplength=560, justify="left", **kw)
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

    def neben(tun, fertig):
        """tun() laeuft nebenher, fertig(ergebnis, fehler) wieder im Fenster."""
        def los():
            try:
                r, e = tun(), None
            except Exception as x:
                r, e = None, x
            post.put((fertig, (r, e)))
        threading.Thread(target=los, daemon=True).start()

    def schluss(titel, inhalt):
        leeren()
        text(titel, 15, True)
        text(inhalt)
        ttk.Button(rahmen, text=t("Schliessen", "Close"), command=root.destroy).pack(anchor="e", pady=(10, 0))

    def warten():
        leeren()
        text(t("Rechner verbinden", "Connect this computer"), 15, True)
        stand = text(t("Melde diesen Rechner beim Portal …", "Announcing this computer to the portal …"))

        def zeigen(zahl, agent, portal):
            stand.configure(text=t("Geh zurück in den Browser. Dort steht dieselbe Zahl. Klick dort auf «Ja, verbinden».",
                                   "Go back to the browser. It shows the same number. Click «Yes, connect» there."))
            text(zahl, 34, True)
            text("%s · %s · %s" % (portal, agent, rechnername()))

        def fertig(profil, e):
            if e:
                schluss(t("Nicht verbunden", "Not connected"), str(e) if isinstance(e, Fehler) else t("Das Portal ist nicht erreichbar.", "The portal cannot be reached."))
            else:
                haupt(profil)
        neben(lambda: verbinden(start["url"], start["code"], start["projekt"], lambda *a: post.put((zeigen, a)), zu.is_set), fertig)

    def haupt(profil):
        leeren()
        alle = gc.profile()
        os.environ["GILDWERK_PROFILE"] = profil
        c = gc.load()
        agent, bisher = c.get("agent") or {}, c.get("helfer") or {}
        if len(alle) > 1:
            namen = {n: "%s (%s)" % (x.get("projekt_name") or n or "Gildwerk", x["url"]) for n, x in alle.items()}
            wahl_p = ttk.Combobox(rahmen, state="readonly", values=list(namen.values()), width=60)
            wahl_p.set(namen[profil])
            wahl_p.pack(anchor="w", pady=(0, 10))
            wahl_p.bind("<<ComboboxSelected>>", lambda _e: haupt(list(namen)[wahl_p.current()]))
        text(c.get("projekt_name") or "Gildwerk", 15, True)
        text(t("✓ Verbunden als %s", "✓ Connected as %s") % agent.get("name", "?"))

        text(t("1. In welchem Ordner liegt dein Spiel?", "1. Which folder is your game in?"), 11, True)
        zeile = ttk.Frame(rahmen)
        zeile.pack(fill="x", pady=(0, 4))
        ordner = tk.StringVar(value=c.get("spielordner") or "")
        ttk.Entry(zeile, textvariable=ordner).pack(side="left", fill="x", expand=True)
        ttk.Button(zeile, text=t("Auswählen …", "Choose …"),
                   command=lambda: ordner.set(filedialog.askdirectory(initialdir=ordner.get() or os.path.expanduser("~")) or ordner.get())).pack(side="left", padx=(8, 0))
        text(t("Nur in diesem Ordner werden CLAUDE.md, AGENTS.md usw. angepasst. Dein eigener Text darin bleibt, die alte Fassung wird gesichert.",
               "CLAUDE.md, AGENTS.md etc. are only updated in this folder. Your own text stays, the old version is backed up."), 9)

        art, wahl, programme = ki_art(c), {}, {}
        if art:
            text(t("2. Ist %s bereit?", "2. Is %s ready?") % art[1], 11, True)
            kz = ttk.Frame(rahmen)
            kz.pack(fill="x", pady=(0, 6))
            klage = ttk.Label(kz, text=t("Prüfe …", "Checking …"), wraplength=400, justify="left")
            klage.pack(side="left")
            kknopf = ttk.Button(kz)
            nochmals = ttk.Button(kz, text=t("Nochmals prüfen", "Check again"), command=lambda: ki_pruefen())

            def ki_zeigen(stand):
                if not kz.winfo_exists():
                    return
                nochmals.pack_forget()
                kknopf.pack_forget()
                if stand == "bereit":
                    klage.configure(text=t("✓ Installiert und angemeldet", "✓ Installed and signed in") if art[4] else t("✓ Installiert", "✓ Installed"))
                elif stand == "fehlt":
                    klage.configure(text=t("✗ %s fehlt noch auf diesem Rechner.", "✗ %s is not installed on this computer yet.") % art[1]
                                    + (t(" Die Claude-App allein genügt nicht.", " The Claude app alone is not enough.") if art[0] == "claude" else ""))
                    kknopf.configure(text=t("Installieren", "Install"), command=lambda: ki_tun(ki_installieren, t("Lade %s vom Hersteller, das dauert ein paar Minuten …", "Downloading %s from its maker, this takes a few minutes …")))
                    nochmals.pack(side="right", padx=(8, 0))
                    kknopf.pack(side="right", padx=(8, 0))
                else:
                    klage.configure(text=t("✗ %s ist installiert, aber noch nicht angemeldet.", "✗ %s is installed but not signed in yet.") % art[1])
                    kknopf.configure(text=t("Anmelden", "Sign in"), command=lambda: ki_tun(ki_anmelden, t("Melde dich im Browser bei %s an …", "Sign in to %s in the browser …")))
                    nochmals.pack(side="right", padx=(8, 0))
                    kknopf.pack(side="right", padx=(8, 0))
                for name, k in ki_haken.items():
                    k.configure(state="normal" if stand == "bereit" or (name in ("claude", "handoff") and stand == "abgemeldet") else "disabled")
                    if stand == "fehlt":
                        wahl[name].set(False)
                    elif name == "claude" and gefehlt:
                        wahl[name].set(True)
                gefehlt[:] = [1] if stand == "fehlt" else []

            def ki_pruefen():
                neben(lambda: ki_stand(c), lambda stand, e: ki_zeigen(stand or "fehlt"))

            def ki_tun(tun, wort):
                klage.configure(text=wort % art[1])
                kknopf.pack_forget()
                nochmals.pack_forget()

                def fertig(r, e):
                    if kz.winfo_exists():
                        sagen(not e, str(e) if e else r)
                        ki_pruefen()
                neben(lambda: tun(c), fertig)

        ki_haken, gefehlt = {}, []
        text(t("%d. Was soll von selbst laufen?", "%d. What should run by itself?") % (3 if art else 2), 11, True)

        def haken(name, beschriftung, vorgabe, ort=rahmen, ki=False):
            wahl[name] = tk.BooleanVar(value=bool(bisher.get(name, vorgabe)))
            k = ttk.Checkbutton(ort, text=beschriftung, variable=wahl[name])
            k.pack(anchor="w", pady=2)
            if ki:
                ki_haken[name] = k
            return k
        claude = agent.get("werkzeug") == "claude-code"
        if claude:
            haken("claude", t("Claude Code in diesem Ordner mit dem Portal verbinden", "Connect Claude Code to the portal in this folder"), True, ki=True)
        haken("anweisungen", t("Anweisungsdateien aktuell halten (alle 10 Minuten)", "Keep instruction files up to date (every 10 minutes)"), True)
        if art:
            haken("runner", t("KI-Aufträge selbständig erledigen – darf Dateien in diesem Ordner ändern, verbraucht dein KI-Abo",
                              "Work on AI jobs automatically – may change files in this folder, uses your AI subscription"), False, ki=True)
        haken("ki-verbrauch", t("KI-Verbrauch dieses Ordners ans Portal melden (nur Mengen, keine Texte)", "Report AI usage of this folder to the portal (amounts only, no texts)"), False)
        haken("verknuepfung", t("Verknüpfung «Gildwerk» auf dem Schreibtisch", "Shortcut «Gildwerk» on the desktop"), not bisher)

        # Weitere Werkzeuge: eingeklappt, damit der Anfang einfach bleibt
        kasten = ttk.Frame(rahmen)
        weitere = ttk.Frame(kasten, padding=(18, 4, 0, 0))
        offen = tk.BooleanVar(value=any(bisher.get(k) for k in ("handoff", "memory", "bruecke", "gesamtbild", "testspieler")))

        def auf_zu():
            schalter_mehr.configure(text=("▾ " if offen.get() else "▸ ") + t("Weitere Werkzeuge", "More tools"))
            if offen.get():
                weitere.pack(fill="x")
            else:
                weitere.pack_forget()
        schalter_mehr = ttk.Button(kasten, command=lambda: (offen.set(not offen.get()), auf_zu()))
        schalter_mehr.pack(anchor="w")
        kasten.pack(fill="x", pady=(8, 0))
        if claude:
            haken("handoff", t("Übergaben: Claude Code notiert am Ende den Arbeitsstand (Handoff-Mod)", "Handovers: Claude Code notes the state of work at the end (handoff mod)"), False, weitere, True)
        haken("memory", t("A.I Memory: Wissen der KI mit dem Portal abgleichen (jede Minute)", "A.I memory: sync the AI's knowledge with the portal (every minute)"), False, weitere)
        if art:
            haken("bruecke", t("Storybauer: Fragen mit diesem KI-Abo beantworten", "Story builder: answer questions with this AI subscription"), False, weitere, True)
            haken("gesamtbild", t("Gesamtbild: Lagebild auf Wunsch mit diesem KI-Abo erstellen", "Overall picture: create it on request with this AI subscription"), False, weitere, True)
        haken("testspieler", t("A.I Testspieler: Durchläufe mit diesem Programm spielen:", "A.I test player: play runs with this program:"), False, weitere)

        def datei_zeile(tool, wort):
            z = ttk.Frame(weitere)
            z.pack(fill="x", padx=(20, 0), pady=(0, 6))
            programme[tool] = tk.StringVar(value=((c.get("werkzeuge") or {}).get(tool) or {}).get("datei") or "")
            ttk.Entry(z, textvariable=programme[tool]).pack(side="left", fill="x", expand=True)
            ttk.Button(z, text=wort, command=lambda: programme[tool].set(filedialog.askopenfilename(initialdir=ordner.get() or None) or programme[tool].get())).pack(side="left", padx=(8, 0))
            return z
        datei_zeile("testspieler", t("Auswählen …", "Choose …"))
        ttk.Label(weitere, text=t("Testrechner: Spiel starten und Messwerte live im Portal zeigen", "Test rig: start the game and show measurements live in the portal")).pack(anchor="w", pady=(4, 2))
        tz = datei_zeile("testrechner", t("Spiel auswählen …", "Choose game …"))

        def test_starten():
            datei = programme["testrechner"].get().strip()
            if not os.path.isfile(datei):
                messagebox.showinfo("Gildwerk", t("Bitte zuerst das Spiel auswählen.", "Please choose the game first."))
                return
            x = gc.load()
            x.setdefault("werkzeuge", {})["testrechner"] = dict((x.get("werkzeuge") or {}).get("testrechner") or {}, cmd=programm_befehl(datei), ordner=os.path.dirname(datei), datei=datei)
            gc.save(x)
            sagen(*testlauf(profil))
        ttk.Button(tz, text=t("Testlauf starten", "Start test run"), command=test_starten).pack(side="left", padx=(8, 0))
        auf_zu()

        ausgabe = tk.Text(rahmen, height=7, wrap="word", state="disabled", relief="flat", font=(basis, 10))

        def sagen(ok, inhalt):
            ausgabe.configure(state="normal")
            ausgabe.insert("end", ("✓ " if ok else "✗ ") + inhalt + "\n")
            ausgabe.see("end")
            ausgabe.configure(state="disabled")

        def los(schalter=()):
            if not ordner.get().strip():
                messagebox.showinfo("Gildwerk", t("Bitte zuerst den Ordner deines Spiels auswählen.", "Please choose the folder of your game first."))
                return
            knopf.configure(state="disabled")
            ausgabe.configure(state="normal")
            ausgabe.delete("1.0", "end")
            ausgabe.configure(state="disabled")
            w, o, prog = {k: v.get() for k, v in wahl.items()}, ordner.get(), {k: v.get().strip() for k, v in programme.items()}

            def tun():
                gut = einrichten(profil, o, w, lambda *a: post.put((sagen, a)), schalter, prog)
                return gut, pruefen(profil)

            def fertig(r, e):
                knopf.configure(state="normal")
                if isinstance(e, Frage):
                    if messagebox.askyesno("Gildwerk", str(e)):
                        los(tuple(schalter) + (e.schalter,))
                elif e:
                    sagen(False, str(e))
                else:
                    sagen(*r[1])
                    if r[0] and r[1][0]:
                        sagen(True, t("Fertig. Dieses Fenster kannst du schliessen.", "Done. You can close this window."))
            neben(tun, fertig)
        unten = ttk.Frame(rahmen)
        unten.pack(fill="x", pady=(14, 8))
        knopf = ttk.Button(unten, text=t("Übernehmen", "Apply") if bisher else t("Jetzt einrichten", "Set up now"), command=los)
        knopf.pack(side="left")
        ttk.Button(unten, text=t("Verbindung prüfen", "Check connection"), command=lambda: neben(lambda: pruefen(profil), lambda r, e: sagen(*(r or (False, str(e)))))).pack(side="left", padx=8)
        ttk.Button(unten, text=t("Portal öffnen", "Open portal"), command=lambda: webbrowser.open(c["url"])).pack(side="left")
        ausgabe.pack(fill="both", expand=True)
        if art:
            ki_pruefen()

    root.protocol("WM_DELETE_WINDOW", lambda: (zu.set(), root.destroy()))
    takt()
    if start.get("code"):
        warten()
    elif gc.profile():
        haupt(erstes_profil())
    else:
        schluss("Gildwerk", t("Dieser Rechner ist noch mit keinem Projekt verbunden. Öffne im Portal dein Profilbild und wähle «Meinen Agenten verbinden».",
                              "This computer is not connected to a project yet. Open your profile picture in the portal and choose «Connect my agent»."))
    root.lift()
    root.mainloop()


def erstes_profil():
    alle, p = gc.profile(), os.environ.get("GILDWERK_PROFILE", "")
    return p if p in alle else next(iter(alle))


# ---------------------------------------------------------------- Ohne Fenster
def konsole(start):
    try:
        if start.get("code"):
            profil = verbinden(start["url"], start["code"], start["projekt"], lambda zahl, agent, portal: print(t(
                "\n  %s\n\n  Vergleiche diese Zahl im Browser und klick dort auf «Ja, verbinden». (%s, %s)", "\n  %s\n\n  Compare this number in the browser and click «Yes, connect» there. (%s, %s)")
                % (zahl, portal, agent), flush=True))
        elif gc.profile():
            profil = erstes_profil()
        else:
            raise Fehler(t("Noch nicht verbunden. Im Portal: «Meinen Agenten verbinden».", "Not connected yet. In the portal: «Connect my agent»."))
        os.environ["GILDWERK_PROFILE"] = profil
        c = gc.load()
        print(t("\nVerbunden als %s.", "\nConnected as %s.") % (c.get("agent") or {}).get("name", "?"))
        ordner = gc.ask(t("Ordner deines Spiels", "Folder of your game"), c.get("spielordner") or "")
        wahl = {"claude": (c.get("agent") or {}).get("werkzeug") == "claude-code" and bool(ki_finden("claude")),
                "anweisungen": gc.yes(t("Anweisungsdateien aktuell halten?", "Keep instruction files up to date?"), True),
                "runner": ki_stand(c) == "bereit" and gc.yes(t("KI-Aufträge selbständig erledigen (darf Dateien in diesem Ordner ändern, verbraucht dein KI-Abo)?", "Work on AI jobs automatically (may change files in this folder, uses your AI subscription)?"), False),
                "ki-verbrauch": gc.yes(t("KI-Verbrauch dieses Ordners melden?", "Report AI usage of this folder?"), False)}
        sagen, schalter = (lambda ok, text: print(("  OK  " if ok else "  --  ") + text, flush=True)), ()
        while True:
            try:
                einrichten(profil, ordner, wahl, sagen, schalter)
                break
            except Frage as e:
                if not gc.yes(str(e), False):
                    raise Fehler(t("Nichts geändert.", "Nothing changed."))
                schalter += (e.schalter,)
        ok, text = pruefen(profil)
        sagen(ok, text)
        return 0 if ok else 1
    except (Fehler, urllib.error.URLError, OSError) as e:
        print("  --  %s" % e)
        return 1


def main():
    gc.utf8_console() if sys.stdout else None
    if "-h" in sys.argv or "--help" in sys.argv:
        print(__doc__)
        return
    env = lambda k: (os.environ.pop(k, "") or "").strip()  # Einmal-Code nicht an Hilfsprogramme weitergeben
    start = {"url": env("GW_URL").rstrip("/"), "code": env("GW_CODE"), "projekt": env("GW_PROJEKT")}
    if start["code"] and not re.match(r"https?://", start["url"]):
        start["code"] = ""
    if "--text" not in sys.argv:
        try:
            import tkinter
            tkinter.Tk().destroy()
        except Exception:  # kein Tk oder kein Bildschirm
            sys.exit(konsole(start) if sys.stdout else 1)
        return fenster(start)
    sys.exit(konsole(start))


if __name__ == "__main__":
    main()
