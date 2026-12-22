#!/usr/bin/env python3
"""Tests zum Portal-Fenster (Doppelklick-Start): starten, stoppen, Port, Netz, sichern, zurueckspielen. Nur Standardbibliothek.

  python -m unittest tests/test_portalstart.py -v

Eigener leerer Datenordner und eigener Benutzerordner; es oeffnet sich kein Fenster und kein Browser.
"""
import contextlib
import importlib.util
import json
import os
import re
import shutil
import socket
import sqlite3
import sys
import tempfile
import time
import unittest
import zipfile
from unittest import mock

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))


def frei():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


@contextlib.contextmanager
def portal(basis, **env):
    """gildwerk_portal.py mit eigenem Datenordner laden; am Ende immer stoppen."""
    alt = {k: v for k, v in os.environ.items() if not k.startswith(("K9_", "GILDWERK"))}
    alt.update({"USERPROFILE": basis, "HOME": basis, "K9_DATA": os.path.join(basis, "data"), "K9_PORT": str(frei())}, **env)
    with mock.patch.dict(os.environ, alt, clear=True):
        spec = importlib.util.spec_from_file_location("gildwerk_portal", os.path.join(ROOT, "standalone", "gildwerk_portal.py"))
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        try:
            yield m
        finally:
            m.stoppen()
            time.sleep(1)


class Portalstart(unittest.TestCase):
    def setUp(self):
        self.basis = tempfile.mkdtemp(prefix="gw-start-")
        self.addCleanup(shutil.rmtree, self.basis, True)

    def test_01_starten_link_stoppen(self):
        with portal(self.basis) as m:
            port = m.starten()
            self.assertEqual(m.starten(), port, "zweites Starten nimmt das laufende Portal")
            url, erst = m.einstieg(port)
            self.assertTrue(erst)
            self.assertRegex(url, r"^http://localhost:%d/#/einladung/\S+$" % port)
            self.assertIsNone(m.einmalig(), "nur ein Portal je Datenordner")
            m.stoppen()
            self.assertEqual((m.dienst_laeuft(), m.antwortet(port)), (0, ""))

    def test_02_belegter_port(self):
        with socket.socket() as fremd:
            fremd.bind(("127.0.0.1", 0))
            fremd.listen()
            p = fremd.getsockname()[1]
            with portal(self.basis, K9_PORT=str(p)) as m:
                c = m.freier_port(m.laden())
                self.assertGreater(c["port"], p)
                self.assertEqual(m.laden()["port"], c["port"], "gemerkt")

    def test_03_adresse_und_netz(self):
        with portal(self.basis, K9_PORT="8090") as m:
            self.assertEqual(m.adresse(m.laden()), "http://localhost:8090")
            self.assertRegex(m.adresse({"port": 8090, "netz": True}), r"^http://\d+\.\d+\.\d+\.\d+:8090$")
            self.assertEqual(m.adresse({"port": 8090, "netz": False, "adresse": "https://portal.example.com"}), "https://portal.example.com")
        with portal(self.basis, K9_URL="http://192.168.1.20:8090") as m:
            self.assertEqual((m.laden()["netz"], m.adresse(m.laden())), (True, "http://192.168.1.20:8090"), "bisherige Einstellung gilt weiter")

    def test_04_alte_startdatei(self):
        """Wer start.bat/start.sh angepasst hat, findet seine Daten wieder."""
        with portal(self.basis) as m:
            m.HIER = self.basis
            bat = "@echo off\r\nset K9_NAME=Unser Spiel\r\nset K9_PORT=9001\r\nset K9_URL=http://10.0.0.5:%K9_PORT%\r\nset K9_DATA=D:\\Spieldaten\r\nrem set K9_HOST=0.0.0.0\r\n"
            sh = 'export K9_NAME="${K9_NAME:-Unser Spiel}"\nexport K9_PORT="${K9_PORT:-9001}"\nexport K9_URL="${K9_URL:-http://10.0.0.5:$K9_PORT}"\nexport K9_DATA="${K9_DATA:-/srv/spiel}"\n'
            for win, name, text, ort in ((True, "start.bat", bat, "D:\\Spieldaten"), (False, "start.sh", sh, "/srv/spiel")):
                with open(os.path.join(self.basis, name), "w", newline="") as f:
                    f.write(text)
                with mock.patch.object(m.gh, "WIN", win):
                    self.assertEqual(m.alte_startdatei(), {"NAME": "Unser Spiel", "PORT": "9001", "URL": "http://10.0.0.5:9001", "DATA": ort})

    def test_05_mitgelieferte_startdatei_ist_neutral(self):
        with portal(self.basis) as m:
            for win in (True, False):
                with mock.patch.object(m.gh, "WIN", win):
                    a = m.alte_startdatei()
                    self.assertEqual((a["PORT"], a["URL"], os.path.normpath(a["DATA"])), ("8090", "http://localhost:8090", os.path.join(ROOT, "standalone", "data")))

    def test_06_sichern_und_zurueckspielen(self):
        with portal(self.basis) as m:
            m.starten()
            db = os.path.join(m.DATEN, "portal.db")

            def name(neu=None):
                con = sqlite3.connect(db, timeout=20)
                try:
                    if neu:
                        con.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('probe', ?)", (neu,))
                        con.commit()
                    return con.execute("SELECT value FROM settings WHERE key='probe'").fetchone()[0]
                finally:
                    con.close()
            name("vorher")
            zip_ = m.sichern(os.path.join(self.basis, "s.zip"))  # im laufenden Betrieb
            namen = zipfile.ZipFile(zip_).namelist()
            self.assertIn("portal.db", namen)
            self.assertFalse([n for n in namen if n.startswith("start/") or n.endswith(("-wal", "-shm")) or n == "ERSTER-ADMIN.txt"])
            name("nachher")
            alt = m.zurueckspielen(zip_)
            self.assertEqual(name(), "vorher")
            self.assertTrue(os.path.isfile(os.path.join(alt, "portal.db")), "bisherige Daten bleiben erhalten")
            self.assertTrue(m.antwortet(m.starten()))

    def test_07_falsche_sicherung_aendert_nichts(self):
        with portal(self.basis) as m:
            port = m.starten()
            vorher = sorted(os.listdir(self.basis))
            for inhalt in ({"bild.png": b"x"}, {"portal.db": b"keine Datenbank"}):
                p = os.path.join(self.basis, "f.zip")
                with zipfile.ZipFile(p, "w") as z:
                    for k, v in inhalt.items():
                        z.writestr(k, v)
                self.assertRaises(m.Fehler, m.zurueckspielen, p)
                os.remove(p)
            with open(p, "wb") as f:
                f.write(b"kein zip")
            self.assertRaises(m.Fehler, m.zurueckspielen, p)
            os.remove(p)
            self.assertEqual((sorted(os.listdir(self.basis)), m.dienst_laeuft()), (vorher, port))

    def test_08_portal_kennt_das_fenster(self):
        with portal(self.basis) as m:
            m.speichern(dict(m.laden(), netz=False))
            m.starten()
            with open(os.path.join(m.START, "portal.log"), encoding="utf-8") as f:
                self.assertRegex(f.read(), r"nur auf diesem Rechner")
            self.assertEqual(json.load(open(os.path.join(m.START, "start.json"), encoding="utf-8"))["netz"], False)

    def test_09_startdateien_im_update_und_quelltext(self):
        with open(os.path.join(ROOT, "server.py"), encoding="utf-8") as f:
            zeile = re.search(r"(?m)^STARTDATEIEN = \((.*?)\)", f.read()).group(1)
        for n in re.findall(r'"([^"]+)"', zeile):
            self.assertTrue(os.path.isfile(os.path.join(ROOT, n)), n)


if __name__ == "__main__":
    unittest.main()
