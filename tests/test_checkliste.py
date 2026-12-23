#!/usr/bin/env python3
"""Tests zur Checkliste in den Aufgaben: abhaken, weiterfuehren, Rechte. Nur Python-Standardbibliothek.

  python -m unittest tests/test_checkliste.py -v

Startet ein eigenes leeres Portal (nur 127.0.0.1), nie ein echtes.
"""
import os
import sys
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_sicherheit as ts  # noqa: E402  (Starthilfe: eigenes Portal mit Testkonten)


class Checkliste(unittest.TestCase):
    tearDownClass = ts.Sicherheit.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        ts.Sicherheit.setUpClass.__func__(cls)
        k = cls.admin.req("POST", "apikeys", {"user_id": cls.admin.req("GET", "me")[1]["user"]["id"], "name": "KI"})
        assert k[0] == 200, k
        cls.key = k[1]["key"]
        cls.ki = staticmethod(lambda m, p, d=None: ts.Client(cls.base).req(m, p, d, headers={"X-Api-Key": cls.key}))

    def gut(self, r):
        self.assertEqual(r[0], 200, r[1])
        return r[1]

    def setUp(self):
        for t in self.gut(self.admin.req("GET", "tasks"))["tasks"]:
            self.gut(self.admin.req("DELETE", "tasks/%d" % t["id"]))

    def sync(self, *punkte, **kw):
        return self.gut(self.ki("POST", "tasks/sync", {"tasks": [dict({"ref": "liste", "title": "Version prüfen", "checks": list(punkte)}, **kw)]}))

    def liste(self, ref="liste"):
        return next(t for t in self.gut(self.admin.req("GET", "tasks"))["tasks"] if t["ref"] == ref)

    def haken(self, i, wer=None, **d):
        t = self.liste()
        return (wer or self.admin).req("PATCH", "tasks/%d/checks/%s" % (t["id"], t["checks"][i]["id"]), d or {"state": "ok"})

    def test_1_abhaken_und_fertig(self):
        self.sync("A", "B", "a ", options=["Ja", "Nein"], kind="frage")
        t = self.liste()
        self.assertEqual(([c["text"] for c in t["checks"]], t["kind"], t["options"], t["status"]), (["A", "B"], "pruefen", [], "offen"))
        self.assertEqual(self.gut(self.haken(0))["status"], "offen")
        c = self.liste()["checks"]
        self.assertEqual((c[0]["state"], bool(c[0]["at"]), bool(c[0]["by_name"]), c[1]["state"]), ("ok", True, True, ""))
        self.assertEqual(self.admin.req("PATCH", "tasks/%d" % t["id"], {"status": "erledigt"})[0], 400)  # nie ungeprueft fertig
        self.assertEqual(self.gut(self.haken(1, state="nein", note="Stürzt ab"))["status"], "erledigt")
        self.assertEqual(self.gut(self.haken(1, state=""))["status"], "offen")  # Haken weg = wieder offen

    def test_2_waechst_weiter(self):
        self.sync("A")
        self.gut(self.haken(0))
        self.assertEqual(self.liste()["status"], "erledigt")
        self.sync("B")
        t = self.liste()
        self.assertEqual(([(c["text"], c["state"]) for c in t["checks"]], t["status"]), ([("A", "ok"), ("B", "")], "offen"))
        self.assertEqual(self.sync("A", "B"), {"created": 0, "changed": 0})
        self.gut(self.ki("POST", "tasks/sync", {"tasks": [{"ref": "liste", "title": "Neuer Titel"}]}))  # ohne Punkte: nichts geht verloren
        self.assertEqual(len(self.liste()["checks"]), 2)
        self.assertEqual(self.gut(self.admin.req("POST", "tasks/%d/checks" % t["id"], {"checks": ["C", "B"]}))["added"], 1)
        self.gut(self.admin.req("DELETE", "tasks/%d/checks/%s" % (t["id"], self.liste()["checks"][1]["id"])))
        self.assertEqual([c["text"] for c in self.liste()["checks"]], ["A", "C"])

    def test_3_ki_sieht_stand_hakt_aber_nie_ab(self):
        self.sync("A", "B", "C")
        self.assertEqual(self.haken(0, wer=type("K", (), {"req": staticmethod(self.ki)}))[0], 403)
        self.gut(self.haken(0))
        self.gut(self.haken(1, state="nein", note="Bild fehlt"))
        d = self.gut(self.ki("GET", "tasks/checkliste"))
        self.assertEqual(([x["text"] for x in d["offen"]], [(x["text"], x["state"], x["note"]) for x in d["neu"]]), (["C"], [("A", "ok", ""), ("B", "nein", "Bild fehlt")]))
        text = self.gut(self.ki("GET", "agents/start"))["text"]
        self.assertIn("GEHT NICHT: Version prüfen – B (Bild fehlt)", text)
        self.assertGreater(text.index("GEHT NICHT"), text.index("--- "))  # Angaben von Menschen stehen unter der Trennzeile
        ki = type("K", (), {"req": staticmethod(self.ki)})
        self.gut(self.haken(0, wer=ki, processed=True))
        self.gut(self.haken(1, wer=ki, state="", note="Behoben, bitte nochmals prüfen"))
        d = self.gut(self.ki("GET", "tasks/checkliste"))
        self.assertEqual(([x["text"] for x in d["offen"]], d["neu"]), (["B", "C"], []))

    def test_4_rechte(self):
        self.sync("A", "B", assignee_user="m_none")
        eigen, fremd = ts.Client(self.base).login("m_none"), ts.Client(self.base).login("m_ideen")
        self.gut(self.haken(0, wer=eigen))  # Zustaendige duerfen abhaken, auch ohne Seitenrecht
        self.assertEqual(self.haken(1, wer=fremd)[0], 403)
        self.assertEqual(self.haken(1, wer=eigen, processed=True)[0], 403)
        t = self.liste()
        self.assertEqual(eigen.req("DELETE", "tasks/%d/checks/%s" % (t["id"], t["checks"][1]["id"]))[0], 403)
        self.assertEqual(eigen.req("POST", "tasks/%d/checks" % t["id"], {"checks": ["X"]})[0], 403)
        self.assertEqual(len(self.gut(eigen.req("GET", "tasks/checkliste"))["offen"]), 1)
        self.assertEqual(self.gut(fremd.req("GET", "tasks/checkliste"))["offen"], [])

    def test_5_grenzen(self):
        for bad in ("Text", [5], ["x" * 1001], [{"text": "x", "image": "../a.jpg"}], ["p%d" % i for i in range(301)]):
            self.assertEqual(self.ki("POST", "tasks/sync", {"tasks": [{"ref": "b", "title": "Falsch", "checks": bad}]})[0], 400, str(bad)[:40])
        self.sync("A")
        self.assertEqual(self.haken(0, state="vielleicht")[0], 400)
        self.assertEqual(self.admin.req("PATCH", "tasks/%d/checks/gibtesnicht" % self.liste()["id"], {"state": "ok"})[0], 404)


if __name__ == "__main__":
    unittest.main()
