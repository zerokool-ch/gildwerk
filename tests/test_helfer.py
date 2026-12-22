#!/usr/bin/env python3
"""Tests zum Verbinden per Startdatei und zum Helfer. Nur Python-Standardbibliothek.

  python -m unittest tests/test_helfer.py -v

Startet ein eigenes leeres Portal (nur 127.0.0.1) und nutzt einen eigenen Benutzerordner, nie den echten.
"""
import base64
import io
import os
import re
import sqlite3
import sys
import tempfile
import unittest
import zipfile
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_sicherheit as ts  # noqa: E402

HEIM = tempfile.mkdtemp(prefix="gw-heim-")
with mock.patch.dict(os.environ, {"USERPROFILE": HEIM, "HOME": HEIM}):
    sys.path.insert(0, os.path.join(ROOT, "tools"))
    import gildwerk_helfer as gh  # noqa: E402  (HOME wird beim Laden bestimmt)


class Helfer(unittest.TestCase):
    tearDownClass = ts.Sicherheit.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        ts.Sicherheit.setUpClass.__func__(cls)
        cls.member = ts.Client(cls.base).login("m_all")
        cls.gast = ts.Client(cls.base)

    def setUp(self):
        for f in os.listdir(gh.gc.HOME) if os.path.isdir(gh.gc.HOME) else []:
            if f.startswith("config"):
                os.remove(os.path.join(gh.gc.HOME, f))
        self.env = mock.patch.dict(os.environ, {"USERPROFILE": HEIM, "HOME": HEIM})
        self.env.start()
        for k in ("GILDWERK_CONFIG", "GILDWERK_PROFILE", "GILDWERK_URL", "GILDWERK_KEY", "GILDWERK_PROJECT"):
            os.environ.pop(k, None)

    def tearDown(self):
        self.env.stop()

    def gut(self, r):
        self.assertEqual(r[0], 200, r[1])
        return r[1]

    def agent(self, wer=None, **kw):
        return self.gut((wer or self.admin).req("POST", "agents", dict({"name": "Helfertest", "role": "entwickler", "provider": "codex"}, **kw)))["id"]

    def datei(self, aid, wer=None, system="windows"):
        r = self.gut((wer or self.admin).req("POST", "agents/%d/koppeln" % aid, {"system": system}))
        roh = base64.b64decode(r["datei"])
        if system != "windows":
            z = zipfile.ZipFile(io.BytesIO(roh))
            self.assertEqual(z.infolist()[0].external_attr >> 16 & 0o777, 0o755)
            roh = z.read(z.infolist()[0])
        text = roh.decode("utf-8")
        return r["id"], re.search(r"GW_CODE='?([\w-]{40,60})", text).group(1), text

    def test_01_ganzer_weg_und_nur_einmal(self):
        aid = self.agent()
        lid, code, text = self.datei(aid)
        self.assertNotIn("gwa_", text)
        self.assertNotIn("@", text.replace("@echo", ""))
        m = self.gut(self.gast.req("POST", "pc/melden", {"code": code, "rechner": "PC-1"}))
        self.assertEqual(self.gut(self.gast.req("POST", "pc/holen", {"geheim": m["geheim"]})), {"stand": "gemeldet"})
        st = self.gut(self.admin.req("GET", "agents/koppeln/%d" % lid))
        self.assertEqual((st["rechner"], st["zahl"]), ("PC-1", m["zahl"]))
        self.gut(self.admin.req("POST", "agents/koppeln/%d" % lid, {"ja": True, "zahl": st["zahl"]}))
        r = self.gut(self.gast.req("POST", "pc/holen", {"geheim": m["geheim"]}))
        self.assertTrue(r["key"].startswith("gwa_"))
        self.assertEqual(self.gast.req("POST", "pc/holen", {"geheim": m["geheim"]})[0], 403)
        self.assertEqual(self.gast.req("POST", "pc/melden", {"code": code, "rechner": "PC-2"})[0], 403)
        k = lambda m_, p, d=None: self.gast.req(m_, p, d, headers={"X-Api-Key": r["key"]})
        self.assertEqual(k("GET", "agents/start")[0], 200)
        self.assertEqual(k("PATCH", "settings", {"name": "x"})[0], 403)  # auch beim Admin nur Agenten-Rechte
        self.assertEqual(k("POST", "agents/%d/koppeln" % aid, {"system": "linux"})[0], 403)  # ein Schluessel macht keinen neuen

    def test_02_ohne_ja_kein_schluessel(self):
        aid = self.agent()
        lid, code, _ = self.datei(aid, system="linux")
        m = self.gut(self.gast.req("POST", "pc/melden", {"code": code, "rechner": "A"}))
        self.assertEqual(self.admin.req("POST", "agents/koppeln/%d" % lid, {"ja": True, "zahl": "x"})[0], 409)
        self.assertEqual(self.member.req("POST", "agents/koppeln/%d" % lid, {"ja": True, "zahl": m["zahl"]})[0], 404)
        self.gut(self.admin.req("POST", "agents/koppeln/%d" % lid, {"ja": False, "zahl": m["zahl"]}))
        self.assertEqual(self.gut(self.gast.req("POST", "pc/holen", {"geheim": m["geheim"]})), {"stand": "abgelehnt"})
        self.assertEqual(self.gast.req("POST", "pc/melden", {"code": code, "rechner": "A"})[0], 403)

    def test_03_zweiter_rechner_nach_dem_ja(self):
        """Meldet sich nach dem Ja ein anderer Rechner mit demselben Code, gilt das Ja nicht fuer ihn."""
        lid, code, _ = self.datei(self.agent())
        eins = self.gut(self.gast.req("POST", "pc/melden", {"code": code, "rechner": "A"}))
        self.gut(self.admin.req("POST", "agents/koppeln/%d" % lid, {"ja": True, "zahl": eins["zahl"]}))
        zwei = self.gut(self.gast.req("POST", "pc/melden", {"code": code, "rechner": "B"}))
        self.assertEqual(self.gut(self.gast.req("POST", "pc/holen", {"geheim": zwei["geheim"]})), {"stand": "gemeldet"})
        self.assertEqual(self.gast.req("POST", "pc/holen", {"geheim": eins["geheim"]})[0], 403)

    def test_04_fremde_agenten(self):
        aid = self.agent()
        self.assertEqual(self.member.req("POST", "agents/%d/koppeln" % aid, {"system": "mac"})[0], 403)
        eigen = self.agent(self.member)
        self.assertEqual(self.admin.req("POST", "agents/%d/koppeln" % eigen, {"system": "mac"})[0], 403)
        self.datei(eigen, self.member, "mac")
        self.assertEqual(self.gast.req("POST", "agents/%d/koppeln" % aid, {"system": "mac"})[0], 401)

    def test_05_ablauf_und_paket(self):
        import urllib.error
        import urllib.request
        lid, code, _ = self.datei(self.agent())
        hol = lambda c: urllib.request.urlopen(urllib.request.Request(self.base + "/api/pc/werkzeuge.zip", headers={"X-Gw-Code": c})).read()
        namen = zipfile.ZipFile(io.BytesIO(hol(code))).namelist()
        self.assertIn("gildwerk_helfer.py", namen)
        self.assertTrue(all(n.startswith("gildwerk") and n.endswith(".py") for n in namen))
        with self.assertRaises(urllib.error.HTTPError):
            hol("x" * 43)
        db = next(os.path.join(d, f) for d, _, fs in os.walk(self.data) for f in fs if f.endswith((".db", ".sqlite", ".sqlite3")))
        con = sqlite3.connect(db)
        con.execute("UPDATE pc_links SET erstellt=erstellt-3600 WHERE id=?", (lid,))
        con.commit()
        con.close()
        self.assertEqual(self.gast.req("POST", "pc/melden", {"code": code, "rechner": "A"})[0], 403)
        self.assertEqual(self.gut(self.admin.req("GET", "agents/koppeln/%d" % lid))["stand"], "abgelaufen")

    def verbinde(self, projekt="main"):
        lid, code, _ = self.datei(self.agent())

        def ja(zahl, agent, portal):
            self.gut(self.admin.req("POST", "agents/koppeln/%d" % lid, {"ja": True, "zahl": zahl}))
        with mock.patch.object(gh.time, "sleep"):
            return gh.verbinden(self.base, code, projekt, ja)

    def test_06_helfer_schreibt_nur_im_projektordner(self):
        profil = self.verbinde()
        c = gh.gc.load()
        c["url"] = self.base  # K9_URL des Testportals kann einen anderen Port nennen
        gh.gc.save(c)
        spiel = os.path.join(HEIM, "Spiele", "Mein Spiel")
        os.makedirs(spiel, exist_ok=True)
        os.makedirs(os.path.join(HEIM, ".claude"), exist_ok=True)
        allgemein = os.path.join(HEIM, ".claude", "CLAUDE.md")
        with open(allgemein, "w", encoding="utf-8") as f:
            f.write("persoenlich\n")
        with open(os.path.join(spiel, "CLAUDE.md"), "w", encoding="utf-8") as f:
            f.write("# Eigenes\nbleibt\n")
        gesagt, dienste = [], []
        with mock.patch.object(gh, "dienst_an", lambda t, p: dienste.append(("an", t))), mock.patch.object(gh, "dienst_aus", lambda t, p: dienste.append(("aus", t))):
            self.assertTrue(gh.einrichten(profil, spiel, {"anweisungen": True}, lambda ok, t: gesagt.append((ok, t))), gesagt)
            self.assertEqual(dienste, [("an", "anweisungen")])  # was der Helfer nie eingeschaltet hat, laesst er in Ruhe
            for tabu in (HEIM, os.path.join(HEIM, ".claude"), os.path.dirname(HEIM)):
                with self.assertRaises(gh.Fehler):
                    gh.einrichten(profil, tabu, {}, lambda *a: None)
        with open(os.path.join(spiel, "CLAUDE.md"), encoding="utf-8") as f:
            text = f.read()
        self.assertTrue(text.startswith("# Eigenes\nbleibt\n"))
        self.assertIn("gildwerk:anfang", text)
        with open(allgemein, encoding="utf-8") as f:
            self.assertEqual(f.read(), "persoenlich\n")
        self.assertFalse(os.path.exists(os.path.join(HEIM, "CLAUDE.md")))
        for d, _, fs in os.walk(spiel):  # Schluessel nie im Spielordner
            for f in fs:
                with open(os.path.join(d, f), encoding="utf-8") as fh:
                    self.assertNotIn(c["key"], fh.read())
        self.assertEqual(gh.gc.profil_fuer(os.path.join(spiel)), profil)

        # anderes Projekt im selben Ordner: erst fragen, nichts schreiben
        with open(os.path.join(spiel, "AGENTS.md"), encoding="utf-8") as f:
            fremd = f.read().replace("- Portal: ", "- Portal: https://anderes.example/x?p=")
        self.assertIn("anderes.example", fremd)
        for n, inhalt in (("CLAUDE.md", "nur meins\n"), ("AGENTS.md", fremd)):
            with open(os.path.join(spiel, n), "w", encoding="utf-8") as f:
                f.write(inhalt)
        with self.assertRaises(gh.Frage) as e:
            gh.dateien(profil, spiel)
        self.assertEqual(e.exception.schalter, "--anderes-projekt")
        for n, inhalt in (("CLAUDE.md", "nur meins\n"), ("AGENTS.md", fremd)):  # auch die Nachbardatei bleibt
            with open(os.path.join(spiel, n), encoding="utf-8") as f:
                self.assertEqual(f.read(), inhalt)
        self.assertIn("AGENTS.md", gh.dateien(profil, spiel, ("--anderes-projekt",)))

    def test_07_mehrere_projekte_bleiben_getrennt(self):
        r = {"url": "https://a.example", "key": "gwa_1", "projekt": "main", "projekt_name": "A", "mcp": "", "agent": {}}
        self.assertEqual(gh.merken(r), "")
        self.assertEqual(gh.merken(dict(r, key="gwa_2", projekt="zwei")), "zwei")
        self.assertEqual(gh.merken(dict(r, url="https://b.example", key="gwa_3", projekt="zwei")), "zwei-2")
        self.assertEqual(gh.merken(dict(r, key="gwa_4")), "")
        self.assertEqual({n: c["key"] for n, c in gh.gc.profile().items()}, {"": "gwa_4", "zwei": "gwa_2", "zwei-2": "gwa_3"})
        gh.os.environ["GILDWERK_PROFILE"] = "zwei"
        gh.gc.save(dict(gh.gc.load(), key="admin"))
        self.assertEqual(gh.merken(dict(r, key="gwa_5", projekt="zwei")), "zwei-3")  # Admin-Schluessel des Installers bleibt
        self.assertEqual(gh.gc.profile()["zwei"]["key"], "admin")

    def test_10_abgewaehltes_bleibt_wie_es_war(self):
        o, alt = tempfile.mkdtemp(dir=HEIM), {"cmd": "mein-befehl", "ordner": "x"}
        p = gh.merken({"url": "https://c.example", "key": "gwa_9", "projekt": "drei", "projekt_name": "C", "mcp": "", "agent": {}})
        gh.gc.save(dict(gh.gc.load(), werkzeuge={"runner": alt}))
        echt, gh.dateien = gh.dateien, lambda *a: ["AGENTS.md"]
        try:
            self.assertTrue(gh.einrichten(p, o, {}, lambda *a: None))
        finally:
            gh.dateien = echt
        self.assertEqual(gh.gc.load()["werkzeuge"]["runner"], alt)

    def test_08_fremdes_gildwerk_py_bleibt(self):
        o = tempfile.mkdtemp(dir=HEIM)
        with open(os.path.join(o, "gildwerk.py"), "w") as f:
            f.write("print('meins')\n")
        gh.kurzwerkzeug(o)
        with open(os.path.join(o, "gildwerk.py")) as f:
            self.assertEqual(f.read(), "print('meins')\n")

    @unittest.skipUnless(os.name == "nt", "nur Windows")
    def test_09_stopp_beendet_auch_das_werkzeug(self):
        """Autostart abschalten: das gestartete Werkzeug darf nicht weiterlaufen."""
        import subprocess
        import time
        tools = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "tools")
        puls = os.path.join(self.data, "puls")
        kind = "import time\nwhile 1:\n open(%r,'a').write('x'); time.sleep(.1)" % puls
        p = subprocess.Popen([sys.executable, "-c", "import sys,subprocess;sys.path.insert(0,%r);import gildwerk_start as g;assert g.zusammen_beenden();"
                                                    "subprocess.run([sys.executable,'-c',%r])" % (tools, kind)])
        try:
            for _ in range(100):
                if os.path.exists(puls):
                    break
                time.sleep(0.1)
            self.assertTrue(os.path.exists(puls))
        finally:
            p.kill()
            p.wait()
        time.sleep(0.6)
        vorher = os.path.getsize(puls)
        time.sleep(0.6)
        self.assertEqual(os.path.getsize(puls), vorher)

    # ---- Aus einem echten Fall: nur die Claude-App installiert, kein PATH, nicht angemeldet, keine Schreibrechte
    def test_10_ki_programm_finden_und_stand(self):
        c = {"agent": {"werkzeug": "claude-code"}}
        with mock.patch.object(gh.shutil, "which", return_value=None):
            self.assertEqual((gh.ki_stand(c), gh.ki_befehl(c)), ("fehlt", ""))
            ort = os.path.join(HEIM, ".local", "bin")
            os.makedirs(ort, exist_ok=True)
            exe = os.path.join(ort, "claude.exe" if gh.WIN else "claude")
            open(exe, "w").close()
            try:
                self.assertEqual(gh.ki_finden("claude"), exe, "auch ohne PATH")
                self.assertEqual(gh.ki_befehl(c), '"%s" -p --permission-mode acceptEdits' % exe, "sonst darf die KI nichts aendern")
                self.assertEqual(gh.ki_befehl(c, True), '"%s" -p' % exe, "nur antworten: ohne Schreibrecht")
                for code, stand in ((0, "bereit"), (1, "abgemeldet")):
                    with mock.patch.object(gh, "lauf", return_value=(code, "")):
                        self.assertEqual(gh.ki_stand(c), stand)
            finally:
                os.remove(exe)
        self.assertEqual(gh.ki_stand({"agent": {"werkzeug": "anderes"}}), "")

    def test_11_runner_holt_nichts_ohne_ki_programm(self):
        import gildwerk as gw
        a = mock.Mock(cmd="gibtsnicht-ki -p", worker="", role="", once=False, interval=1, timeout=5)
        with mock.patch.object(gw, "call") as call, self.assertRaises(SystemExit) as e:
            gw.run_loop(a)
        call.assert_not_called()
        self.assertIn("Claude-App allein", str(e.exception))

    def test_12_runner_wartet_nach_fehlern_immer_laenger(self):
        import gildwerk as gw
        pausen, meldungen = [], []

        class Genug(Exception):
            pass

        def schlaf(n):
            pausen.append(n)
            if len(pausen) == 7:
                raise Genug

        def call(m, pfad, body=None):
            if pfad == "jobs/claim":
                return {"job": {"id": 1, "title": "Test"}}
            meldungen.append(body)
            return {}
        p = mock.Mock(returncode=1, stdout="", stderr="Not logged in · Please run /login")
        a = mock.Mock(cmd='"%s" -p' % sys.executable, worker="", role="", once=False, interval=1, timeout=5, model="")
        with mock.patch.object(gw, "call", call), mock.patch.object(gw, "heartbeat_start"), mock.patch.object(gw, "job_prompt", return_value=""), \
                mock.patch.object(gw, "team_context", return_value=""), mock.patch.object(gw.subprocess, "run", return_value=p), mock.patch.object(gw.time, "sleep", schlaf), \
                mock.patch("builtins.print"), self.assertRaises(Genug):
            gw.run_loop(a)
        self.assertEqual(pausen, [30, 60, 120, 240, 480, 900, 900])
        self.assertIn("nicht angemeldet", meldungen[0]["result"])

    def test_13_alle_werkzeuge_einrichten(self):
        o, prog = os.path.join(self.data, "alle spiele"), os.path.join(self.data, "mein spieler.py")
        os.makedirs(o, exist_ok=True)
        open(prog, "w").close()
        os.environ["GILDWERK_PROFILE"] = ""
        gh.gc.save({"url": "http://127.0.0.1:1", "key": "gwa_x", "agent": {"id": 1, "name": "A", "rolle": "entwickler", "werkzeug": "claude-code"},
                    "werkzeuge": {"gesamtbild": {"cmd": "mein eigener Befehl"}, "runner": {"cmd": "claude -p"}}})
        w = {k: True for k in gh.DIENSTE}
        an, sag = [], []
        with mock.patch.multiple(gh, dateien=mock.Mock(return_value=["CLAUDE.md"]), dienst_an=lambda t, p: an.append(t), ki_finden=lambda n: "/x/" + n):
            with mock.patch.object(gh, "ki_stand", return_value="abgemeldet"):
                self.assertRaises(gh.Fehler, gh.einrichten, "", o, w, lambda *a: sag.append(a), (), {"testspieler": prog})
            with mock.patch.object(gh, "ki_stand", return_value="bereit"):
                self.assertRaises(gh.Fehler, gh.einrichten, "", o, w, lambda *a: sag.append(a))  # Programm fehlt
                self.assertEqual(an, [])
                self.assertTrue(gh.einrichten("", o, w, lambda *a: sag.append(a), (), {"testspieler": prog, "testrechner": prog}), sag)
        self.assertEqual(sorted(an), sorted(gh.DIENSTE))
        import gildwerk_start as gs
        for tool in gh.DIENSTE + ("testrechner",):  # der Starter versteht alles, was das Fenster speichert
            argv, _cwd = gs.build(tool)
            self.assertTrue(os.path.isfile(argv[2]), argv)
        x = gh.gc.load()["werkzeuge"]
        self.assertEqual(x["gesamtbild"]["cmd"], "mein eigener Befehl", "selbst gewaehlter Befehl bleibt")
        self.assertIn("acceptEdits", x["runner"]["cmd"], "alte Vorgabe ohne Schreibrecht wird ersetzt")
        self.assertIn("mein spieler.py", x["testspieler"]["cmd"])

    def test_14_testspieler_mit_leerzeichen_im_pfad(self):
        import gildwerk_kitest as kt
        prog = os.path.join(self.data, "mein spieler 2.py")
        with open(prog, "w") as f:
            f.write("import sys,json;json.load(sys.stdin);print('gespielt')")
        import inspect
        f = next(v for v in vars(kt).values() if inspect.isfunction(v) and "json.dumps(payload" in inspect.getsource(v))
        self.assertIn("cmd if os.name", inspect.getsource(f))
        import subprocess
        cmd = gh.programm_befehl(prog)
        r = subprocess.run(cmd if os.name == "nt" else __import__("shlex").split(cmd), input="{}", capture_output=True, text=True)
        self.assertEqual(r.stdout.strip(), "gespielt", r.stderr)


if __name__ == "__main__":
    unittest.main()
