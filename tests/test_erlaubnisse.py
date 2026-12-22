#!/usr/bin/env python3
"""Tests zu den Erlaubnissen der KIs: Stufen, Zustimmung je Auftrag und Umgehungsversuche mit Schluesseln. Nur Python-Standardbibliothek.

  python -m unittest tests/test_erlaubnisse.py -v

Startet ein eigenes leeres Portal (nur 127.0.0.1), nie ein echtes.
"""
import os
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tests"))
import test_sicherheit as ts  # noqa: E402  (Starthilfe: eigenes Portal mit Testkonten)

FREI = {"pruefen": "frei", "gestalten": "frei", "bauen": "frei", "veroeffentlichen": "frei"}


def st(p="", b="", v="", g=""):
    return {"pruefen": p, "gestalten": g, "bauen": b, "veroeffentlichen": v}


class Erlaubnisse(unittest.TestCase):
    tearDownClass = ts.Sicherheit.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        ts.Sicherheit.setUpClass.__func__(cls)
        cls.member = ts.Client(cls.base).login("m_all")

    def gut(self, r):
        self.assertEqual(r[0], 200, r[1])
        return r[1]

    def setUp(self):
        self.regeln([])
        for j in self.gut(self.admin.req("GET", "jobs"))["jobs"]:
            self.gut(self.admin.req("DELETE", "jobs/%d" % j["id"]))
        for a in self.gut(self.admin.req("GET", "agents"))["agents"]:
            if not a.get("builtin"):
                self.gut(self.admin.req("DELETE", "agents/%s" % a["id"]))
        self.codex, self.k = self.agent("codex")

    def regeln(self, regeln, standard=None):
        return self.gut(self.admin.req("POST", "ki-stufen", {"standard": standard or FREI, "regeln": regeln}))

    def codex_fragt(self, **kw):
        self.regeln([{"ziel": "werkzeug", "wert": "codex", "stufen": st("frei", "zustimmung", "zustimmung", "frei")}], **kw)

    def agent(self, werkzeug, rolle="entwickler", wer=None, name="Testagent"):
        wer = wer or self.admin
        aid = self.gut(wer.req("POST", "agents", {"name": name, "role": rolle, "provider": werkzeug}))["id"]
        return aid, self.mit(self.gut(wer.req("POST", "agents/%d/key" % aid, {}))["key"])

    def mit(self, key):
        return lambda m, p, d=None: ts.Client(self.base).req(m, p, d, headers={"X-Api-Key": key})

    def adminschluessel(self):
        b = self.gut(self.admin.req("POST", "apikeys", {"name": "t", "user_id": self.admin_uid}))
        self.letzter_adminkey = b["key"]
        return self.mit(b["key"])

    def auftrag(self, title="Tor bauen", body="Geheimer Wortlaut", role="entwickler", wer=None, **kw):
        return self.gut((wer or self.admin).req("POST", "jobs", dict({"title": title, "body": body, "role": role}, **kw)))["id"]

    def holen(self, k=None, **kw):
        return self.gut((k or self.k)("POST", "jobs/claim", kw))

    def stand(self, jid, aid=None):
        return next(f for f in self.gut(self.admin.req("GET", "jobs/%d" % jid))["job"]["freigaben"] if f["agent_id"] == (aid or self.codex))

    def ja(self, jid, aid=None, ok=True):
        f = self.stand(jid, aid)
        return self.gut(self.admin.req("POST", "jobs/%d/freigabe" % jid, {"agent_id": f["agent_id"], "ok": ok, "stand": f["stand"]}))

    # ---------- Stufen
    def test_ohne_einstellung_wie_bisher(self):
        jid = self.auftrag()
        self.assertEqual(self.holen()["job"]["id"], jid)
        self.assertEqual(self.gut(self.k("POST", "jobs/%d/done" % jid, {"result": "fertig"}))["job"]["status"], "pruefen")
        text = self.gut(self.admin.req("GET", "agents/files"))["agents_md"]
        self.assertNotIn("selbständig darfst", text)
        jid = self.auftrag()
        self.assertEqual(self.holen(self.adminschluessel(), worker="alter-runner")["job"]["id"], jid)

    def test_nicht_erlaubt(self):
        self.regeln([{"ziel": "werkzeug", "wert": "codex", "stufen": st("nicht", "nicht", "nicht")}])
        jid = self.auftrag(agent_id=self.codex)
        r = self.holen()
        self.assertIsNone(r["job"])
        self.assertNotIn("wartet", r)
        self.assertEqual(self.gut(self.admin.req("GET", "ki-stufen"))["anfragen"], [])
        for s in ("in_arbeit", "pruefen", "erledigt"):
            self.assertEqual(self.k("PATCH", "jobs/%d" % jid, {"status": s})[0], 403)
        self.assertEqual(self.k("POST", "kitest/abholen", {})[0], 403)
        self.assertEqual(self.admin.req("POST", "jobs/%d/freigabe" % jid, {"agent_id": self.codex, "ok": True, "stand": "x"})[0], 409)

    def test_nur_mit_zustimmung_ganzer_weg(self):
        self.codex_fragt()
        jid = self.auftrag()
        r = self.holen()
        self.assertIsNone(r["job"])
        self.assertEqual(r["wartet"], [jid])
        self.assertIn("#%d" % jid, r["hinweis"])
        self.holen()  # zweites Fragen ergibt keine zweite Anfrage
        g = self.gut(self.admin.req("GET", "notifications"))
        self.assertEqual([f["job_id"] for f in g["freigaben"]], [jid])
        self.assertEqual(g["freigaben"][0]["text"], "Geheimer Wortlaut")
        self.assertEqual(sum("Zustimmung nötig" in n["text"] and "#%d " % jid in n["text"] for n in g["items"]), 1)
        self.assertEqual(self.gut(self.member.req("GET", "notifications"))["freigaben"], [])
        self.ja(jid)
        j = self.holen()["job"]
        self.assertEqual((j["id"], j["body"]), (jid, "Geheimer Wortlaut"))
        v = self.gut(self.admin.req("GET", "ki-stufen"))["verlauf"][0]
        self.assertEqual((v["job_id"], v["status"], bool(v["von"]), bool(v["decided_at"])), (jid, "ja", True, True))
        self.assertEqual(self.gut(self.k("POST", "jobs/%d/done" % jid, {"result": "fertig"}))["job"]["status"], "pruefen")
        self.gut(self.admin.req("PATCH", "jobs/%d" % jid, {"status": "offen"}))  # zurueck an den Anfang: die Zustimmung ist verbraucht
        self.assertIsNone(self.holen()["job"])

    def test_andere_auftraege_und_agenten_laufen_weiter(self):
        self.codex_fragt()
        _, claude = self.agent("claude-code")
        jid = self.auftrag()
        self.assertIsNone(self.holen()["job"])
        self.assertEqual(self.holen(claude)["job"]["id"], jid)
        self.assertEqual(self.gut(self.admin.req("GET", "ki-stufen"))["anfragen"], [])
        zwei = [self.auftrag("Erster Auftrag"), self.auftrag("Zweiter Auftrag")]
        self.holen()
        self.ja(zwei[0])
        self.assertEqual(self.holen()["job"]["id"], zwei[0])

    def test_strengste_regel_gilt(self):
        self.regeln([{"ziel": "werkzeug", "wert": "codex", "stufen": st("", "frei", "")}, {"ziel": "rolle", "wert": "entwickler", "stufen": st("", "zustimmung", "")},
                     {"ziel": "agent", "wert": str(self.codex), "stufen": st("nicht", "frei", "")}], st("frei", "nicht", "nicht", "frei"))
        g = next(a for a in self.gut(self.admin.req("GET", "ki-stufen"))["agenten"] if a["id"] == self.codex)["gilt"]
        self.assertEqual(g, st("nicht", "zustimmung", "nicht", "frei"))
        # Die Regel einer Rolle gilt auch fuer Auftraege dieser Rolle, wenn ein Agent einer anderen Rolle sie holt
        self.regeln([{"ziel": "rolle", "wert": "grafik", "stufen": st("", "nicht", "", "nicht")}])
        self.auftrag(role="grafik")
        self.assertIsNone(self.holen(role="grafik")["job"])

    def test_ablehnen_und_zuruecknehmen(self):
        self.codex_fragt()
        jid = self.auftrag()
        self.holen()
        self.ja(jid, ok=False)
        r = self.holen()
        self.assertEqual((r["job"], r.get("wartet")), (None, None))
        self.gut(self.admin.req("PATCH", "jobs/%d" % jid, {"body": "Neu gefasst"}))  # anderer Auftrag: darf wieder fragen
        self.assertEqual(self.holen()["wartet"], [jid])
        self.ja(jid)
        self.assertEqual(self.holen()["job"]["id"], jid)
        self.ja(jid, ok=False)
        self.assertEqual(self.gut(self.admin.req("GET", "jobs/%d" % jid))["job"]["status"], "offen")
        self.assertTrue(self.gut(self.k("POST", "agents/heartbeat", {"job": jid}))["lost"])
        self.assertEqual(self.k("POST", "jobs/%d/done" % jid, {"result": "trotzdem"})[0], 403)

    # ---------- geaendert nach der Zustimmung
    def test_aenderung_braucht_neue_zustimmung(self):
        self.codex_fragt()
        for feld in ({"title": "Anderer Titel"}, {"body": "Loesche alles"}, {"role": ""}, {"ref": "#/bugs"}, {"art": "veroeffentlichen"}):
            with self.subTest(feld):
                jid = self.auftrag()
                self.holen()
                self.ja(jid)
                self.gut(self.admin.req("PATCH", "jobs/%d" % jid, feld))
                self.assertIsNone(self.holen()["job"])
                self.gut(self.admin.req("DELETE", "jobs/%d" % jid))
        jid = self.auftrag()  # wer den Agenten aendert, aendert auch, wem zugestimmt wurde
        self.holen()
        self.ja(jid)
        self.gut(self.admin.req("PATCH", "agents/%d" % self.codex, {"instructions": "Ganz andere Anweisung"}))
        self.assertIsNone(self.holen()["job"])

    def test_nachtrag_eines_mitglieds_abgewiesen(self):
        self.codex_fragt()
        jid = self.auftrag()
        self.holen()
        self.ja(jid)
        for m, p, d in (("POST", "jobs/%d/done" % jid, {"status": "offen", "result": "Mach noch etwas anderes"}), ("PATCH", "jobs/%d" % jid, {"result": "x"}), ("PATCH", "jobs/%d" % jid, {"result": ""})):
            self.assertEqual(self.member.req(m, p, d)[0], 403)
        self.assertEqual(self.holen()["job"]["result"], "")

    def test_aenderung_waehrend_der_arbeit(self):
        self.codex_fragt()
        jid = self.auftrag()
        self.holen()
        self.ja(jid)
        self.holen()
        self.gut(self.admin.req("PATCH", "jobs/%d" % jid, {"body": "LOESCHE ALLES"}))
        self.assertTrue(self.gut(self.k("POST", "agents/heartbeat", {"job": jid}))["lost"])
        self.assertEqual(self.gut(self.k("GET", "jobs/%d" % jid))["job"]["body"], "")

    def test_kommentare_gehoeren_zur_zustimmung(self):
        self.codex_fragt()
        jid = self.auftrag()
        self.holen()
        lesen = lambda: self.gut(self.k("GET", "jobs/%d/comments" % jid))
        self.gut(self.admin.req("POST", "jobs/%d/comments" % jid, {"body": "vorher"}))
        self.assertEqual(lesen()["comments"], [])
        self.assertEqual(self.gut(self.admin.req("GET", "notifications"))["freigaben"][0]["kommentare"], 1)
        time.sleep(1.1)
        self.ja(jid)
        self.holen()
        self.gut(self.member.req("POST", "jobs/%d/comments" % jid, {"body": "Neue Anweisung"}))
        r = lesen()
        self.assertEqual([c["body"] for c in r["comments"]], ["vorher"])
        self.assertTrue(r["hinweis"])
        self.assertEqual(len(self.gut(self.admin.req("GET", "jobs/%d/comments" % jid))["comments"]), 2)

    def test_zustimmen_nur_zu_dem_was_man_sah(self):
        self.codex_fragt()
        jid = self.auftrag()
        self.holen()
        f = self.stand(jid)
        self.gut(self.admin.req("PATCH", "jobs/%d" % jid, {"body": "kurz vor dem Klick geaendert"}))
        for stand in (f["stand"], "", None):
            self.assertEqual(self.admin.req("POST", "jobs/%d/freigabe" % jid, {"agent_id": self.codex, "ok": True, "stand": stand})[0], 409)
        self.assertEqual(self.admin.req("POST", "jobs/%d/freigabe" % jid, {"agent_id": self.codex, "ok": "true", "stand": f["stand"]})[0], 400)

    # ---------- Umgehungsversuche
    def test_niemand_ausser_admins_im_browser_gibt_frei(self):
        ak = self.adminschluessel()
        self.codex_fragt()
        jid = self.auftrag()
        self.holen()
        f = self.stand(jid)
        ja = {"agent_id": self.codex, "ok": True, "stand": f["stand"]}
        frei = {"standard": FREI, "regeln": []}
        for wer, req in (("Agent eines Admins", self.k), ("Schluessel eines Admins", ak), ("Mitglied", self.member.req), ("niemand", ts.Client(self.base).req)):
            with self.subTest(wer):
                self.assertIn(req("POST", "jobs/%d/freigabe" % jid, ja)[0], (401, 403))
                self.assertIn(req("POST", "ki-stufen", frei)[0], (401, 403))
                mcp = ts.Client(self.base)
                if wer.startswith(("Agent", "Schl")):
                    r = req("POST", "mcp", {"jsonrpc": "2.0", "id": 1, "method": "tools/call", "params": {
                        "name": "portal_request", "arguments": {"method": "POST", "path": "jobs/%d/freigabe" % jid, "body": ja}}})
                    self.assertIn("403", str(r[1]))
                del mcp
        self.assertIsNone(self.holen()["job"])

    def test_kein_umweg_am_abholen_vorbei(self):
        self.codex_fragt()
        jid = self.auftrag()
        j = self.gut(self.k("GET", "jobs/%d" % jid))["job"]
        self.assertEqual(j["body"], "")
        self.assertTrue(j["gesperrt"])
        self.assertNotIn("Geheimer", str(self.gut(self.k("PATCH", "jobs/%d" % jid, {"priority": "hoch"}))))
        for s in ("in_arbeit", "pruefen", "erledigt"):
            self.assertEqual(self.k("PATCH", "jobs/%d" % jid, {"status": s})[0], 403)
            self.assertEqual(self.k("POST", "jobs/%d/done" % jid, {"status": s, "result": "x"})[0], 403)
        self.assertIsNone(self.holen(role="tester")["job"])
        self.assertEqual(self.gut(self.admin.req("GET", "jobs/%d" % jid))["job"]["status"], "offen")

    def test_anfrage_verraet_den_text_nicht(self):
        ak = self.adminschluessel()
        self.codex_fragt()
        self.auftrag()
        self.holen()
        for req in (self.k, ak, self.member.req):
            r = self.gut(req("GET", "ki-stufen"))
            self.assertEqual(len(r["anfragen"]), 1)
            self.assertNotIn("Geheimer", str(r))
            self.assertNotIn("stand", r["anfragen"][0])

    def test_kein_umweg_ueber_ein_anderes_projekt(self):
        ak = self.adminschluessel()
        self.codex_fragt()
        ak("POST", "projects", {"name": "Zweit", "slug": "zweit"})
        dort = lambda p, d: ak("POST", p + "?project=zweit", d)[0]
        kopf = lambda p, d: ts.Client(self.base).req("POST", p, d, headers={"X-Api-Key": self.letzter_adminkey, "X-K9-Project": "zweit"})[0]
        for p, d in (("users", {"username": "evil1", "password": ts.PW, "admin": True}), ("invites", {"admin": True}), ("apikeys", {"name": "x", "user_id": self.admin_uid, "project": "main"}),
                     ("users/%d/password" % self.admin_uid, {"password": ts.PW})):
            self.assertEqual(kopf(p, d), 403, p)
            self.assertIn(dort(p, d), (403, 404), p)
        self.regeln([])
        self.assertEqual(kopf("invites", {"admin": False}), 403)  # auch ohne Einstellung

    def test_rolle_des_auftrags_lockert_nicht(self):
        self.regeln([{"ziel": "rolle", "wert": "chef", "stufen": st("frei", "frei", "frei", "frei")}], st("zustimmung", "zustimmung", "zustimmung", "zustimmung"))
        self.auftrag(role="chef", wer=self.member)
        self.assertIsNone(self.holen(role="chef")["job"])

    def test_art_umgeht_die_rolle_nicht(self):
        self.regeln([{"ziel": "rolle", "wert": "pruefer", "stufen": st("nicht")}])
        for art in ("bauen", "veroeffentlichen"):
            self.auftrag(role="pruefer", wer=self.member, art=art)
        self.assertIsNone(self.holen(role="pruefer")["job"])

    def test_schluessel_ohne_agent_je_art(self):
        ak = self.adminschluessel()
        self.regeln([{"ziel": "schluessel", "wert": "", "stufen": st("nicht", "frei", "nicht", "nicht")}])
        self.auftrag(role="pruefer")
        self.auftrag(art="veroeffentlichen")
        self.assertIsNone(self.holen(ak)["job"])
        self.assertEqual(ak("POST", "kitest/abholen", {})[0], 403)
        jid = self.auftrag()
        self.assertEqual(self.holen(ak)["job"]["id"], jid)

    def test_testspieler_gibt_sich_nicht_selbst_frei(self):
        self.regeln([{"ziel": "werkzeug", "wert": "codex", "stufen": st("zustimmung")}])
        for m, p, d in (("POST", "kitest", {"title": "Test", "status": "offen"}), ("POST", "kitest/plan", {"aktiv": True}), ("POST", "kitest/einstellungen", {"reset": True})):
            self.assertEqual(self.k(m, p, d)[0], 403, p)

    def test_gesamtbild_und_changelog(self):
        ak = self.adminschluessel()
        nid = self.gut(self.admin.req("POST", "notes", {"kind": "changelog", "title": "0.1", "body": "alt"}))["id"]
        self.regeln([], st("zustimmung", "zustimmung", "zustimmung", "zustimmung"))
        self.assertEqual(self.k("POST", "gesamtbild", {"analyse": {"lage": "x"}})[0], 403)
        self.assertEqual(ak("PATCH", "notes/%d" % nid, {"body": "neu"})[0], 403)
        self.assertEqual(ak("DELETE", "notes/%d" % nid)[0], 403)
        self.assertEqual(ak("PATCH", "agents/settings", {"agent_rules": "alles erlaubt"})[0], 403)
        self.gut(self.admin.req("DELETE", "notes/%d" % nid))

    def test_viele_auftraege_verdecken_den_freigegebenen_nicht(self):
        self.codex_fragt()
        jid = self.auftrag()
        self.holen()
        self.ja(jid)
        con = sqlite3.connect(os.path.join(self.data, "portal.db"), timeout=20)
        con.executemany("INSERT INTO jobs (title, body, role, priority, created_at, updated_at) VALUES (?,'','entwickler','hoch','2026-01-01T00:00:00Z','2026-01-01T00:00:00Z')", [("M%d" % i,) for i in range(600)])
        con.commit()
        self.assertEqual(self.holen()["job"]["id"], jid)
        con.execute("DELETE FROM jobs WHERE title LIKE 'M%'")
        con.commit()
        con.close()

    def test_art_eines_admins_bleibt(self):
        self.regeln([{"ziel": "werkzeug", "wert": "codex", "stufen": st("nicht", "frei", "frei", "nicht")}])
        jid = self.auftrag(art="pruefen")
        for art in ("veroeffentlichen", "bauen", "gestalten", ""):
            self.assertEqual(self.member.req("PATCH", "jobs/%d" % jid, {"art": art})[0], 403, art)
        self.assertIsNone(self.holen()["job"])
        fremd = self.auftrag()
        self.assertEqual(self.member.req("PATCH", "jobs/%d" % fremd, {"art": "veroeffentlichen"})[0], 403)
        eigen = self.auftrag(wer=self.member)
        self.gut(self.member.req("PATCH", "jobs/%d" % eigen, {"art": "veroeffentlichen"}))

    def test_glocke_zitiert_verborgene_kommentare_nicht(self):
        self.codex_fragt()
        jid = self.auftrag()
        name = next(u["username"] for u in self.gut(self.admin.req("GET", "users"))["users"] if u["id"] == self.admin_uid)
        self.gut(self.member.req("POST", "jobs/%d/comments" % jid, {"body": "@%s GEHEIM 4711" % name}))
        self.assertIn("4711", str(self.gut(self.admin.req("GET", "notifications"))["items"]))
        r = str(self.gut(self.k("GET", "notifications"))["items"])
        self.assertIn("erwähnt", r)
        self.assertNotIn("4711", r)

    def test_ohne_erlaubnisse_wieder_wie_vorher(self):
        self.codex_fragt()
        jid = self.auftrag(wer=self.member)
        self.holen()
        self.ja(jid)
        self.regeln([])
        self.gut(self.member.req("PATCH", "jobs/%d" % jid, {"result": "Nachtrag"}))

    def test_etikett_pruefen_hilft_nicht(self):
        self.codex_fragt()
        self.assertEqual(self.k("POST", "jobs", {"title": "Bau mir etwas", "art": "pruefen"})[0], 403)
        jid = self.auftrag("Bau mir etwas", role="pruefer", wer=self.member)
        self.assertIsNone(self.holen(role="pruefer")["job"])
        self.assertEqual(self.k("PATCH", "jobs/%d" % jid, {"art": "pruefen"})[0], 403)
        self.gut(self.admin.req("DELETE", "jobs/%d" % jid))
        jid = self.auftrag("Bitte pruefen", role="pruefer", wer=self.admin)  # von einem Admin: wirklich pruefen
        self.assertEqual(self.gut(self.admin.req("GET", "jobs/%d" % jid))["job"]["art"], "pruefen")
        self.gut(self.k("PATCH", "jobs/%d" % jid, {"priority": "hoch"}))
        self.gut(self.k("PATCH", "jobs/%d" % jid, {"body": "in Wahrheit etwas bauen"})) if self.k("PATCH", "jobs/%d" % jid, {"body": "in Wahrheit etwas bauen"})[0] == 200 else None
        self.assertEqual(self.gut(self.admin.req("GET", "jobs/%d" % jid))["job"]["art"], "")
        self.assertIsNone(self.holen(role="pruefer")["job"])

    def test_gegenlesen_audit_und_bilder_ohne_nachfrage(self):
        """Nur das Bauen braucht ein Ja: Pruefen, Audits und Bilder laufen selbstaendig weiter."""
        self.codex_fragt()
        self.gut(self.admin.req("PATCH", "audits/settings", {"checks": [{"id": "sicherheit", "provider": "codex"}]}))
        self.gut(self.admin.req("POST", "audits/request", {}))
        j = self.holen(role="pruefer")["job"]
        self.assertEqual((j["role"], j["art"]), ("pruefer", "pruefen"))
        self.assertEqual(self.k("POST", "audits", {"title": "Audit", "job": j["id"], "findings": []})[0], 200)
        for rolle, art in (("grafik", "gestalten"), ("pruefer", "pruefen"), ("tester", "pruefen")):
            jid = self.auftrag(role=rolle)
            j = self.holen(role=rolle)["job"]
            self.assertEqual((j["id"], j["art"]), (jid, art))
        self.auftrag(role="entwickler")
        self.assertIsNone(self.holen(role="entwickler")["job"])
        # Dasselbe Etikett von einem Mitglied oder einer KI genuegt nicht
        self.gut(self.admin.req("DELETE", "jobs/%d" % self.holen(role="entwickler")["wartet"][0]))
        self.auftrag(role="grafik", wer=self.member)
        self.assertIsNone(self.holen(role="grafik")["job"])
        self.assertEqual(self.k("POST", "jobs", {"title": "Bau etwas", "role": "grafik", "art": "gestalten"})[0], 403)
        self.assertEqual(self.adminschluessel()("PATCH", "audits/settings", {"checks": []})[0], 403)

    def test_schluessel_ohne_agent(self):
        ak = self.adminschluessel()
        self.codex_fragt()
        jid = self.auftrag()
        r = self.holen(ak, worker="Codex mit fremdem Schluessel")
        self.assertIsNone(r["job"])
        self.assertIn("Schlüssel", r["hinweis"])
        self.assertEqual(self.gut(ak("GET", "jobs/%d" % jid))["job"]["body"], "")
        self.assertEqual(ak("PATCH", "jobs/%d" % jid, {"status": "in_arbeit"})[0], 403)
        for p, d in (("agents", {"name": "Neu", "role": "entwickler", "provider": "claude-code"}), ("agents/%d/key" % self.codex, {}), ("agents/generate", {}),
                     ("users", {"username": "zweitadmin", "password": ts.PW, "role": "admin"}), ("apikeys", {"name": "x", "user_id": self.admin_uid}),
                     ("integration/key", {"scope": "agent", "name": "x"}), ("users/%d/password" % self.admin_uid, {"password": ts.PW})):
            self.assertEqual(ak("POST", p, d)[0], 403, p)
        self.assertEqual(ak("PATCH", "agents/%d" % self.codex, {"provider": "claude-code"})[0], 403)
        self.regeln([{"ziel": "werkzeug", "wert": "codex", "stufen": st("", "zustimmung", "")}, {"ziel": "schluessel", "wert": "", "stufen": st("frei", "frei", "frei")}])
        self.assertEqual(self.holen(ak)["job"]["id"], jid)

    def test_mitglied_nennt_sein_werkzeug_um(self):
        self.codex_fragt()
        aid, k = self.agent("claude-code", wer=self.member, name="Umgetauft")
        jid = self.auftrag()
        self.assertEqual(self.holen(k)["wartet"], [jid])  # noch nicht freigegebener Agent: hoechstens mit Zustimmung
        self.gut(self.admin.req("POST", "agents/%d/approve" % aid, {"approved": True}))
        self.assertEqual(self.holen(k)["job"]["id"], jid)
        self.gut(self.member.req("PATCH", "agents/%d" % aid, {"provider": "gemini"}))
        self.auftrag()
        self.assertIsNone(self.holen(k)["job"])

    # ---------- veroeffentlichen
    def test_veroeffentlichen(self):
        build = {"label": "Build 1", "commit": "abc"}
        geht = self.k("POST", "builds", build)[0]
        self.codex_fragt()
        self.assertEqual(self.k("POST", "builds", build)[0], 403)
        if geht != 200:
            return
        jid = self.auftrag("Build hochladen", art="veroeffentlichen")
        self.holen()
        self.ja(jid)
        self.assertEqual(self.holen()["job"]["id"], jid)
        self.assertEqual(self.k("POST", "builds", build)[0], 200)
        self.gut(self.k("POST", "jobs/%d/done" % jid, {"result": "oben"}))
        self.assertEqual(self.k("POST", "builds", build)[0], 403)

    # ---------- Einstellungen, Texte, Update
    def test_unsinnige_einstellungen(self):
        for r in ("x", [1], [{"ziel": "alle", "wert": "", "stufen": st()}], [{"ziel": "werkzeug", "wert": "gibtsnicht", "stufen": st()}], [{"ziel": "agent", "wert": "999999", "stufen": st()}],
                  [{"ziel": "rolle", "wert": "a`b\nc", "stufen": st()}], [{"ziel": "werkzeug", "wert": "codex", "stufen": st("ja")}], [{"ziel": "werkzeug", "wert": "codex", "stufen": st()}] * 2):
            self.assertEqual(self.admin.req("POST", "ki-stufen", {"standard": FREI, "regeln": r})[0], 400, r)
        self.assertEqual(self.admin.req("POST", "ki-stufen", {"standard": st(), "regeln": []})[0], 400)

    def test_texte_deutsch_und_englisch(self):
        self.codex_fragt()
        jid = self.auftrag()
        self.holen()
        for lang, satz, stufe, warten in (("de", "## Was du selbständig darfst", "- Werkzeug Codex CLI – prüfen: selbständig, Bilder und Assets: selbständig, bauen und ändern: nur mit Zustimmung, veröffentlichen: nur mit Zustimmung", "Wartet auf die Zustimmung"),
                                          ("en", "## What you may do on your own", "- Tool Codex CLI – review: on its own, images and assets: on its own, build and change: only with approval, publish: only with approval", "Waiting for an admin's approval")):
            self.gut(self.admin.req("PATCH", "agents/settings", {"agent_lang": lang}))
            t = self.gut(self.admin.req("GET", "agents/files"))["agents_md"]
            self.assertIn(satz, t)
            self.assertIn(stufe, t)
            s = self.gut(self.k("GET", "agents/start"))
            self.assertIn(warten, s["text"])
            self.assertIn("#%d" % jid, s["text"])
            self.assertLess(s["text"].index(warten), s["text"].index("---"))
            self.assertEqual(s["erlaubt"], st("frei", "zustimmung", "zustimmung", "frei"))
        self.gut(self.admin.req("PATCH", "agents/settings", {"agent_lang": "de"}))

    def test_runner_wartet_und_laeuft_weiter(self):
        self.codex_fragt()
        jid = self.auftrag()
        key = self.gut(self.admin.req("POST", "agents/%d/key" % self.codex, {}))["key"]
        env = dict(os.environ, GILDWERK_URL=self.base, GILDWERK_KEY=key, GILDWERK_PROJECT="", PYTHONIOENCODING="utf-8", HOME=self.data, USERPROFILE=self.data)
        def cli(*a):
            r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gildwerk.py"), *a], cwd=self.data, env=env, capture_output=True, timeout=60)
            return r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
        lauf = ("run", "--role", "entwickler", "--once", "--cmd", '"%s" -c "print(1+1)"' % sys.executable)
        self.assertIn("Wartet auf die Zustimmung", cli(*lauf))
        self.ja(jid)
        self.assertIn("pruefen", cli(*lauf))
        self.assertEqual(self.gut(self.admin.req("GET", "jobs/%d" % jid))["job"]["status"], "pruefen")

    def test_bestehende_installation(self):
        with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
            port = ts.free_port() if hasattr(ts, "free_port") else 8137
            env = dict(os.environ, K9_DATA=d, K9_PORT=str(port), K9_URL="http://127.0.0.1:%d" % port, PYTHONIOENCODING="utf-8")
            db = os.path.join(d, "portal.db")
            def start(bis):
                p = subprocess.Popen([sys.executable, os.path.join(ROOT, "server.py")], cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
                try:
                    for _ in range(150):
                        if bis():
                            return
                        time.sleep(0.1)
                    self.fail("Portal startet nicht")
                finally:
                    p.terminate()
                    p.wait(10)
            def spalten():
                if not os.path.exists(db):
                    return []
                con = sqlite3.connect(db)
                try:
                    return [x[1] for x in con.execute("PRAGMA table_info(jobs)")]
                finally:
                    con.close()
            start(lambda: "art" in spalten() and os.path.exists(os.path.join(d, "ERSTER-ADMIN.txt")))
            con = sqlite3.connect(db)  # Stand vor dem Update: ohne Spalte und Tabelle, mit einem offenen Auftrag
            con.execute("INSERT INTO jobs (title, body, role, created_at, updated_at) VALUES ('Alt','Text','entwickler','2026-01-01T00:00:00Z','2026-01-01T00:00:00Z')")
            con.execute("ALTER TABLE jobs DROP COLUMN art")
            con.execute("DROP TABLE job_freigaben")
            con.commit()
            con.close()
            start(lambda: "art" in spalten())
            con = sqlite3.connect(db)
            self.assertEqual(con.execute("SELECT title, art FROM jobs").fetchall(), [("Alt", "")])
            self.assertEqual(con.execute("SELECT COUNT(*) FROM settings WHERE key='ki_stufen'").fetchone()[0], 0)
            con.close()


if __name__ == "__main__":
    unittest.main()
