#!/usr/bin/env python3
"""Statistik: Uebersicht, Reiter, Kennzahlen und CSV muessen dieselben Zahlen zeigen. Nur Python-Standardbibliothek.

  python -m unittest tests/test_statistik.py -v

Startet ein eigenes Portal mit leerem Datenordner auf einem freien Port (nur 127.0.0.1) und fuellt es mit erfundenen Zahlen.
"""
import csv
import glob
import io
import os
import sqlite3
import sys
import unittest
from datetime import datetime, timedelta, timezone

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import test_sicherheit as basis  # noqa: E402  (Portal starten, Konten anlegen, Client)

HEUTE = datetime.now(timezone.utc).strftime("%Y-%m-%d")


def tag(n):
    """Tag vor n Tagen."""
    return (datetime.now(timezone.utc) - timedelta(days=n)).strftime("%Y-%m-%d")


class Statistik(unittest.TestCase):
    tearDownClass = basis.Sicherheit.__dict__["tearDownClass"]

    @classmethod
    def setUpClass(cls):
        basis.Sicherheit.__dict__["setUpClass"].__func__(cls)
        a = cls.admin
        u1, u2 = cls.uid_m_all, cls.uid_m_all2
        ok = cls.ok
        # Zeit: Ueberschneidungen (Portal + Stoppuhr), Umbenennung, Name ohne Konto, zwei Agenten, «weitere KI».
        d = tag(3)
        zeit = lambda key, **kw: dict({"kind": "zeit", "actor": "mitarbeiter", "day": d, "ext_key": key, "source": "portal", "category": "portal"}, **kw)
        ok(a.req("POST", "stats/import", {"entries": [
            zeit("z1", who="m_all", user_id=u1, started_at=d + "T10:00:00Z", ended_at=d + "T11:00:00Z"),
            zeit("z2", who="alter Name", user_id=u1, started_at=d + "T10:30:00Z", ended_at=d + "T11:30:00Z", source="stoppuhr", category="testen"),
            zeit("z3", who="m_all2", user_id=u2, started_at=d + "T10:00:00Z", ended_at=d + "T11:00:00Z"),
            zeit("z4", who="m_all2", user_id=u2, minutes=15, source="manuell", category="assets"),
            zeit("z5", who="Freiwillige", minutes=20, source="manuell", category="story"),
            zeit("z6", who="Claude Code", actor="agent", user_id=u1, started_at=d + "T10:00:00Z", ended_at=d + "T11:00:00Z", source="ki-log", category="entwickeln"),
            zeit("z7", who="Claude Code", actor="agent", user_id=u1, started_at=d + "T10:30:00Z", ended_at=d + "T11:30:00Z", source="ki-log", category="entwickeln"),
            zeit("z8", who="Andere KI", actor="ki", minutes=40, source="import", category="entwickeln"),
            {"kind": "verbrauch", "actor": "ki", "who": "BuildBot", "unit": "Tokens Eingabe", "amount": 20000, "day": d, "ext_key": "v1", "source": "import"},
            {"kind": "verbrauch", "actor": "ki", "who": "Codex-Abo · Woche bis %s · Anna" % tag(5), "unit": "% Kontingent", "amount": 70, "day": tag(6), "ext_key": "q0", "source": "import"},
            {"kind": "verbrauch", "actor": "ki", "who": "Codex-Abo · Woche bis %s · Anna" % tag(-2), "unit": "% Kontingent", "amount": 30, "day": tag(2), "ext_key": "q1", "source": "import"},
            {"kind": "verbrauch", "actor": "ki", "who": "Codex-Abo · Woche bis %s · Anna" % tag(-2), "unit": "% Kontingent", "amount": 50, "day": tag(1), "ext_key": "q2", "source": "import"},
            {"kind": "verbrauch", "actor": "ki", "who": "Codex-Abo · Woche bis %s · Ben" % tag(-2), "unit": "% Kontingent", "amount": 90, "day": tag(1), "ext_key": "q3", "source": "import"},
        ]}))
        # Rechenwert in einer dritten Waehrung, API-Kosten (automatische Ausgabe), Abo jeden Monat.
        ok(cls.c(cls, "m_all").req("POST", "stats/ki", {"entries": [
            {"provider": "codex", "model": "m1", "day": d, "ext_key": "k1", "tokens": 1000, "tokens_in": 800, "tokens_out": 200, "minutes": 30, "cost": 50, "currency": "GBP", "billing": "abo"},
            {"provider": "claude-api", "model": "m2", "day": d, "ext_key": "k2", "tokens_in": 500, "cost": 12.5, "currency": "USD", "billing": "api"}]}))
        ok(a.req("POST", "stats/expenses", {"category": "ki", "who": "Claude", "amount": 20, "currency": "CHF", "day": tag(95), "recurring": "monat"}))
        ok(a.req("POST", "stats/expenses", {"category": "server", "who": "Hosting", "amount": 9.9, "currency": "CHF", "day": d}))
        # Spiel: alte Partien ohne Sitzungen, danach Sitzungen mit Build und Plattform, eine Probe.
        db = cls.db()
        con = sqlite3.connect(db)
        for i in range(10):
            con.execute("INSERT INTO matches (user_id, build, duration, data, created_at) VALUES (?,?,?,?,?)", (u1, "alt", 1800, '{"stats": {"gebaut": 2}}', tag(40) + "T1%d:00:00Z" % i))
        con.execute("INSERT INTO matches (user_id, build, duration, data, created_at) VALUES (?,?,?,?,?)", (u1, "A", 1200, "{}", d + "T12:30:00Z"))
        for key, uid, pl, build, plat, sec, test in (("s1", u1, "Drache", "A", "windows", 3600, 0), ("s2", u2, "Drache", "B", "linux", 7200, 0), ("s3", u1, "Drache", "A", "windows", 1800, 1)):
            con.execute("INSERT INTO game_sessions (session, user_id, player, build, platform, day, started_at, last_at, seconds, open_seconds, state, test) "
                        "VALUES (?,?,?,?,?,?,?,?,?,?,'beendet',?)", (key, uid, pl, build, plat, d, d + "T12:00:00Z", d + "T13:00:00Z", sec, sec, test))
        con.commit()
        con.close()

    @staticmethod
    def ok(res):
        assert res[0] == 200, res[:2]
        return res[1]

    def c(self, name):
        return basis.Client(self.base).login(name)

    @classmethod
    def db(cls):
        for p in sorted(glob.glob(os.path.join(cls.data, "**", "*.db"), recursive=True) + glob.glob(os.path.join(cls.data, "**", "*.sqlite*"), recursive=True)):
            con = sqlite3.connect(p)
            try:
                if con.execute("SELECT COUNT(*) FROM sqlite_master WHERE name='ledger'").fetchone()[0]:
                    return p
            except sqlite3.Error:
                pass
            finally:
                con.close()
        raise AssertionError("Datenbank nicht gefunden")

    def alle(self, q="", wer=None):
        c = wer or self.admin
        g = lambda p, extra="": self.ok(c.req("GET", "stats" + p + ("?" + "&".join(x for x in (q, extra) if x) if q or extra else "")))
        return {"o": g(""), "team": g("/team"), "ki": g("/ki"), "spiel": g("/game"), "geld": g("/finance")}

    def zeilen(self, what, q=""):
        t = self.ok(self.admin.req("GET", "stats/export?what=" + what + ("&" + q if q else "")))["csv"]
        return list(csv.DictReader(io.StringIO(t.lstrip("\ufeff")), delimiter=";"))

    ZEITRAEUME = ("", "from=%s&to=%s" % (tag(6), HEUTE), "from=%s&to=%s" % (tag(70), tag(20)))

    def test_01_menschliche_zeit_ueberall_gleich(self):
        for q in self.ZEITRAEUME:
            with self.subTest(q=q):
                d = self.alle(q)
                t = d["o"]["time"]
                mensch = t["actors"].get("entwickler", 0) + t["actors"].get("mitarbeiter", 0)
                self.assertAlmostEqual(mensch, d["team"]["total"], delta=0.3)
                self.assertAlmostEqual(sum(p["minutes"] for p in d["team"]["people"]), d["team"]["total"], delta=0.3)
                self.assertAlmostEqual(sum(x["entwickler"] + x["mitarbeiter"] for x in t["days"]), mensch, delta=0.3)
                self.assertAlmostEqual(sum(x["minutes"] for x in t["categories"]), sum(t["actors"].values()), delta=0.3)
                self.assertAlmostEqual(sum(p["minutes"] for p in t["people"]), sum(t["actors"].values()), delta=0.3)
                for p in d["team"]["people"]:
                    self.assertAlmostEqual(p["portal"] + p["stoppuhr"] + p["spiel"] + p["hand"], p["minutes"], delta=0.3)
        # 90 (Portal und Stoppuhr ueberschneiden sich) + 60 + 15 + 20 ohne Konto
        self.assertAlmostEqual(self.alle(self.ZEITRAEUME[1])["team"]["total"], 185, delta=0.3)

    def test_02_ki_zeit_ueberall_gleich(self):
        d = self.alle(self.ZEITRAEUME[1])
        soll = 90 + 40 + 30
        a = d["o"]["time"]["actors"]
        self.assertAlmostEqual(a.get("agent", 0) + a.get("ki", 0), soll, delta=0.3)
        self.assertAlmostEqual(d["team"]["ki_total"], soll, delta=0.3)
        self.assertAlmostEqual(d["ki"]["total"]["minutes"], soll, delta=0.3)
        k = self.ok(self.admin.req("GET", "stats/kpi"))
        self.assertAlmostEqual(k["team"]["ki_week"], soll, delta=0.3)
        self.assertAlmostEqual(k["ki"]["minutes"], soll, delta=0.3)
        tu = self.ok(self.admin.req("GET", "team/usage?" + self.ZEITRAEUME[1]))["rows"]
        self.assertAlmostEqual(sum(r["minutes"] for r in tu), soll, delta=0.3)

    def test_03_ausgaben_ueberall_gleich(self):
        for q in self.ZEITRAEUME:
            with self.subTest(q=q):
                d = self.alle(q)
                summe = {}
                for s in d["o"]["spend"]:
                    summe[s["currency"]] = round(summe.get(s["currency"], 0) + s["amount"], 2)
                self.assertEqual(summe, d["geld"]["totals"])
                ki = next((c["amount"] for c in d["geld"]["categories"] if c["category"] == "ki"), {})
                self.assertEqual(d["ki"]["paid"], ki)
                self.assertEqual(d["o"]["ki"]["paid"], ki)
                z = {}
                for r in self.zeilen("ausgaben", q):
                    z[r["Währung"]] = round(z.get(r["Währung"], 0) + float(r["Betrag"]), 2)
                self.assertEqual(z, d["geld"]["totals"])
        self.assertEqual(self.alle(self.ZEITRAEUME[1])["geld"]["totals"].get("USD"), 12.5)

    def test_04_tokens_und_rechenwert(self):
        d = self.alle(self.ZEITRAEUME[1])
        self.assertEqual(d["o"]["ki"]["total"], d["ki"]["total"])
        self.assertEqual(d["o"]["ki"]["providers"], d["ki"]["providers"])
        self.assertEqual(d["ki"]["total"]["tokens"], 20000 + 1000 + 500)  # Gesamtzahl und Bestandteile nicht doppelt
        self.assertEqual(d["o"]["ki"]["total"]["value"], {"GBP": 50, "USD": 12.5})

    def test_05_kontingente_neuster_stand_je_person(self):
        d = self.alle()
        for qs in (d["ki"]["quotas"], d["o"]["ki"]["quotas"]):
            self.assertEqual(sorted((q["person"], q["percent"]) for q in qs), [("Anna", 50), ("Ben", 90)])

    def test_06_spielzeit(self):
        for q in self.ZEITRAEUME:
            with self.subTest(q=q):
                d = self.alle(q)
                self.assertEqual(d["o"]["play"]["total"], d["spiel"]["total"])
                self.assertEqual(sum(b["seconds"] for b in d["spiel"]["builds"]), d["spiel"]["total"]["seconds"])
                self.assertEqual(sum(float(r["Gespielt (s)"]) for r in self.zeilen("spiel", q)), d["spiel"]["total"]["seconds"])
        alt, neu, alles = (self.alle(q)["spiel"]["total"]["seconds"] for q in ("from=%s&to=%s" % (tag(50), tag(30)), self.ZEITRAEUME[1], ""))
        self.assertEqual((alt, neu, alles), (18000, 10800, 28800))  # alte Partien verschwinden nicht, sobald es Sitzungen gibt
        self.assertEqual(self.alle(self.ZEITRAEUME[1])["spiel"]["total"]["players"], 2)
        self.assertEqual(len(self.alle(self.ZEITRAEUME[1])["spiel"]["players"]), 2)
        k = self.ok(self.admin.req("GET", "stats/kpi"))
        self.assertEqual(k["game"]["seconds"], 10800)

    def test_07_spiel_filter_gelten_auch_fuer_csv(self):
        q = self.ZEITRAEUME[1] + "&build=A&platform=windows"
        d = self.ok(self.admin.req("GET", "stats/game?" + q))
        self.assertEqual(d["total"]["seconds"], 3600)
        self.assertEqual([r["Build"] for r in self.zeilen("spiel", q)], ["A"])
        self.assertEqual(sorted(d["options"]["builds"]), ["A", "B"])  # Auswahl bleibt vollstaendig
        self.assertEqual(sorted(d["options"]["platforms"]), ["linux", "windows"])

    def test_08_personenfilter_behaelt_alle_zur_auswahl(self):
        d = self.ok(self.admin.req("GET", "stats/team?user=%d" % self.uid_m_all))
        self.assertEqual([p["id"] for p in d["people"]], [self.uid_m_all])
        self.assertIn(self.uid_m_all2, [p["id"] for p in d["all_people"]])

    def test_09_agenten_zeitraum(self):
        r = self.ok(self.admin.req("GET", "team/usage?from=%s&to=%s" % (tag(70), tag(20))))["rows"]
        self.assertEqual(r, [])
        a = self.admin
        self.ok(a.req("POST", "stats/import", {"entries": [{"kind": "zeit", "actor": "agent", "who": "Grenze", "minutes": 7, "day": tag(7), "ext_key": "grenze", "source": "import"}]}))
        self.assertNotIn("Grenze", [x["agent"] for x in self.ok(a.req("GET", "team/usage?days=7"))["rows"]])  # 7 Tage = heute und 6 davor
        self.assertIn("Grenze", [x["agent"] for x in self.ok(a.req("GET", "team/usage?days=8"))["rows"]])

    def test_10_geaenderte_dauer_wirkt(self):
        a, d = self.admin, tag(400)
        e = {"kind": "zeit", "actor": "mitarbeiter", "user_id": self.uid_m_none, "who": "m_none", "day": d, "started_at": d + "T08:00:00Z", "ended_at": d + "T09:00:00Z"}
        i = self.ok(a.req("POST", "stats/entries", e))["id"]
        self.ok(a.req("PATCH", "stats/entries/%d" % i, {"minutes": 30, "kind": "zeit"}))
        q = "from=%s&to=%s" % (d, d)
        self.assertAlmostEqual(self.ok(a.req("GET", "stats?" + q))["time"]["actors"]["mitarbeiter"], 30, delta=0.1)
        self.assertAlmostEqual(self.ok(a.req("GET", "stats/team?" + q))["total"], 30, delta=0.1)

    def test_11_von_hand_fuer_andere_erfasst(self):
        a, d = self.admin, tag(410)
        self.ok(a.req("POST", "stats/entries", {"kind": "zeit", "actor": "mitarbeiter", "who": "m_bugs", "day": d, "minutes": 25}))
        self.ok(a.req("POST", "stats/entries", {"kind": "zeit", "actor": "entwickler", "who": "Jemand anders", "day": d, "minutes": 5}))
        t = self.ok(a.req("GET", "stats/team?from=%s&to=%s" % (d, d)))
        self.assertEqual({p["name"]: p["minutes"] for p in t["people"] if p["minutes"]}, {"m_bugs": 25, "Jemand anders": 5})

    def test_12_ohne_finanzrecht_keine_betraege(self):
        c = self.c("m_all")
        o, k = self.ok(c.req("GET", "stats")), self.ok(c.req("GET", "stats/ki"))
        self.assertNotIn("GBP", str(o) + str(k))
        self.assertEqual((o["spend"], o["ki"].get("paid")), ([], None))
        self.assertNotIn("GBP", self.ok(c.req("GET", "stats/export?what=ki"))["csv"])

    def test_13_eintraege_csv_vollstaendig(self):
        a, d = self.admin, tag(500)
        for teil in range(2):
            self.ok(a.req("POST", "stats/import", {"entries": [{"kind": "zeit", "actor": "mitarbeiter", "who": "Viele", "minutes": 0.5, "day": d, "ext_key": "viele%d-%d" % (teil, i),
                                                                "source": "import"} for i in range(1100)]}))
        q = "from=%s&to=%s" % (d, d)
        o = self.ok(a.req("GET", "stats?" + q))
        self.assertEqual((len(o["entries"]), o["entry_count"]), (2000, 2200))
        self.assertEqual(len(self.zeilen("eintraege", q)), 2200)
        self.assertEqual(len(self.zeilen("eintraege", q + "&filter=verbrauch")), 0)

    def test_14_spielmeldung_geht_nie_zurueck(self):
        c = self.c("m_bugs")
        for sec in (3600, 1800):
            self.ok(c.req("POST", "game/session", {"session": "rueck", "state": "beat", "seconds": sec, "open_seconds": 4000}))
        con = sqlite3.connect(self.db())
        m, d1 = con.execute("SELECT minutes, day FROM ledger WHERE source='spiel' AND ext_key=?", ("%d:rueck" % self.uid_m_bugs,)).fetchone()
        s, d2 = con.execute("SELECT seconds, day FROM game_sessions WHERE session='rueck'").fetchone()
        con.execute("DELETE FROM ledger WHERE source='spiel'")
        con.execute("DELETE FROM game_sessions WHERE session='rueck'")
        con.commit()
        con.close()
        self.assertEqual((m, s, d1), (60, 3600, d2))

    def test_15_stempel_aendert_sich_nur_bei_neuen_zahlen(self):
        a = self.admin
        s1 = self.ok(a.req("GET", "stats/stamp"))["stamp"]
        self.assertEqual(s1, self.ok(a.req("GET", "stats/stamp"))["stamp"])
        for p in ("stats", "stats/team", "stats/ki", "stats/game", "stats/finance", "stats/kpi"):
            self.assertEqual(self.ok(a.req("GET", p))["stamp"], s1, p)
        i = self.ok(a.req("POST", "stats/entries", {"kind": "zeit", "day": tag(600), "minutes": 1}))["id"]
        s2 = self.ok(a.req("GET", "stats/stamp"))["stamp"]
        self.ok(a.req("PATCH", "stats/entries/%d" % i, {"minutes": 2}))
        s3 = self.ok(a.req("GET", "stats/stamp"))["stamp"]
        self.ok(a.req("DELETE", "stats/entries/%d" % i))
        s4 = self.ok(a.req("GET", "stats/stamp"))["stamp"]
        self.assertEqual(len({s1, s2, s3, s4}), 4)

    def test_16_ungueltiges_datum(self):
        s, _, _ = self.admin.req("POST", "stats/expenses", {"category": "server", "who": "x", "amount": 1, "day": "2026-99-01", "recurring": "monat"})
        self.assertEqual(s, 400)
        self.assertEqual(self.admin.req("GET", "stats/finance")[0], 200)

    def test_17_stoppuhr_korrektur_bleibt_abgleichbar(self):
        c = self.c("m_ideen")
        self.ok(c.req("POST", "stats/timer", {"action": "start", "category": "testen"}))
        self.ok(c.req("POST", "stats/timer", {"action": "stop", "adjust": 30}))
        con = sqlite3.connect(self.db())
        m, a, b = con.execute("SELECT minutes, started_at, ended_at FROM ledger WHERE user_id=? AND source='stoppuhr'", (self.uid_m_ideen,)).fetchone()
        con.execute("DELETE FROM ledger WHERE user_id=? AND source='stoppuhr'", (self.uid_m_ideen,))
        con.commit()
        con.close()
        self.assertAlmostEqual(m, 30, delta=0.2)
        self.assertTrue(a and b)

    def sql(self, *schritte):
        con = sqlite3.connect(self.db(), timeout=20)
        try:
            out = [con.execute(q, v).fetchall() for q, v in schritte]
            con.commit()
            return out
        finally:
            con.close()

    def nur_lesen(self, name, uid):
        """Konto, das die Statistik nur lesen darf (sieht nur eigene Zahlen)."""
        self.ok(self.admin.req("PATCH", "users/%d" % uid, {"pages": ["statistik:r"]}))
        return self.c(name)

    def test_18_ohne_vollsicht_keine_fremden_zeilen(self):
        u, v, d = self.uid_m_auftrag, self.uid_m_all2, tag(700)
        q = "from=%s&to=%s" % (d, d)
        self.sql(("INSERT INTO agents (name, role, owner_id, created_at, updated_at) VALUES ('Wechselbot', 'programmierer', ?, ?, ?)", (u, d, d)))
        ag = self.sql(("SELECT id FROM agents WHERE name='Wechselbot'", ()))[0][0][0]
        for uid, m, who in ((v, 50, "GEHEIM-B"), (u, 10, "Mein Bot"), (None, 5, "Ohne Konto")):
            self.sql(("INSERT INTO ledger (kind, actor, who, user_id, agent_id, day, minutes, note, created_at) VALUES ('zeit','agent',?,?,?,?,?,?,?)",
                      (who, uid, ag, d, m, who, d + "T00:00:00Z")))
        self.sql(("INSERT INTO game_sessions (session, user_id, player, build, day, started_at, last_at, seconds) VALUES ('fremd', ?, 'GEHEIM-S', 'geheimbuild', ?, ?, ?, 600)",
                  (v, d, d + "T10:00:00Z", d + "T10:10:00Z")))
        c = self.nur_lesen("m_auftrag", u)
        o = self.ok(c.req("GET", "stats?" + q))
        self.assertEqual(o["time"]["actors"], {"agent": 15})
        self.assertEqual(sum(x["minutes"] for x in o["team_agents"]), 15)
        self.assertEqual((o["ki"]["total"]["minutes"], sum(x["minutes"] for x in o["ki"]["people"])), (15, 15))
        self.assertEqual(o["agents"], [])
        g = self.ok(c.req("GET", "stats/game?" + q))
        self.assertEqual((g["recent"], g["players"], g["total"]["seconds"]), ([], [], 600))
        alles = str(o) + str(g)
        for w in ("eintraege", "agenten", "ki", "spiel", "team"):
            alles += self.ok(c.req("GET", "stats/export?what=%s&%s" % (w, q)))["csv"]
        self.assertNotIn("GEHEIM", alles)
        self.assertNotIn("m_all2", alles)

    def test_19_umstellung_auf_sitzungen_verliert_nichts(self):
        u1, u2, d = self.uid_m_all, self.uid_m_all2, tag(800)
        q = "from=%s&to=%s" % (d, d)
        match = "INSERT INTO matches (user_id, build, duration, data, created_at) VALUES (?,?,?,'{}',?)"
        buch = "INSERT INTO ledger (kind, actor, who, user_id, source, ext_key, ref, day, started_at, ended_at, minutes, created_at) VALUES ('zeit','mitarbeiter','x',?,'spiel',?,?,?,?,?,?,?)"
        self.sql((match, (u1, "alt", 3600, d + "T09:00:00Z")),                                                        # Partie vor der Sitzungsmessung: zaehlt
                 (buch, (u1, "%d:frueh" % u1, "A", d, d + "T11:00:00Z", d + "T11:30:00Z", 30, d)),                    # gebuchte Spielzeit: zaehlt
                 (match, (u1, "A", 1200, d + "T11:25:00Z")),                                                          # steckt in der Buchung
                 (match, (u1, "B", 2700, d + "T14:00:00Z")),                                                          # eigene Partie am selben Tag: zaehlt
                 ("INSERT INTO game_sessions (session, user_id, build, day, started_at, last_at, seconds, open_seconds) VALUES ('neu',?,'C',?,?,?,1800,1800)",
                  (u2, d, d + "T16:00:00Z", d + "T16:30:00Z")),
                 (match, (u1, "B", 900, d + "T11:40:00Z")),                                                           # gleich nach der Buchung, anderer Build: zaehlt
                 (match, (u2, "C", 600, d + "T20:00:00Z")),                                                           # Build meldet schon Sitzungen: nicht doppelt
                 (match, (u2, "alt", 600, d + "T21:00:00Z")),                                                         # aelterer Build ohne Sitzungen: zaehlt
                 (buch, (u2, "%d:neu" % u2, "C", d, d + "T16:00:00Z", d + "T16:30:00Z", 30, d)))                      # dieselbe Sitzung im Buch
        g = self.ok(self.admin.req("GET", "stats/game?" + q))["total"]
        self.assertEqual((g["seconds"], g["open_seconds"]), ((60 + 30 + 45 + 15 + 10 + 30) * 60,) * 2)
        self.assertEqual(self.ok(self.admin.req("GET", "stats/game?build=B&" + q))["total"]["seconds"], 3600)
        self.assertEqual(self.ok(self.admin.req("GET", "stats?" + q))["play"]["total"]["seconds"], g["seconds"])

    def test_20_praezisierte_tokenmeldung_zaehlt_einmal(self):
        c, d = self.c("m_all"), tag(810)
        for x in ({"tokens": 1000}, {"tokens": 1000, "tokens_in": 800, "tokens_out": 200}, {"tokens": 1000, "tokens_in": 1000, "tokens_out": 0}):
            self.ok(c.req("POST", "stats/ki", {"entries": [dict(x, provider="codex", day=d, ext_key="genau")]}))
            self.assertEqual(self.ok(self.admin.req("GET", "stats/ki?from=%s&to=%s" % (d, d)))["total"]["tokens"], 1000)

    def test_21_ein_tag_hat_in_jedem_zeitraum_denselben_wert(self):
        a, d1, d2 = self.admin, tag(821), tag(820)
        for day, s, e in ((d1, d1 + "T23:30:00Z", d2 + "T00:30:00Z"), (d2, d2 + "T00:00:00Z", d2 + "T01:00:00Z")):
            self.ok(a.req("POST", "stats/entries", {"kind": "zeit", "actor": "mitarbeiter", "user_id": self.uid_m_all, "day": day, "started_at": s, "ended_at": e}))
        wert = lambda lo, hi: {x["day"]: x["total"] for x in self.ok(a.req("GET", "stats/team?from=%s&to=%s" % (lo, hi)))["days"]}
        self.assertEqual(wert(d1, d2)[d2], wert(d2, d2)[d2])

    def test_22_taetigkeiten_folgen_dem_personenfilter(self):
        d = self.ok(self.admin.req("GET", "stats/team?user=%d&from=%s&to=%s" % (self.uid_m_all2, tag(3), tag(3))))
        self.assertAlmostEqual(sum(c["minutes"] for c in d["categories"]), d["total"], delta=0.2)

    def test_23_kontingente_gleicher_name_und_neuster_stand(self):
        d = tag(830)
        wer = "Codex-Abo · Woche bis %s · Doppelt" % tag(828)
        zeile = "INSERT INTO ledger (kind, actor, who, user_id, category, day, amount, unit, created_at, updated_at) VALUES ('verbrauch','ki',?,?,'ki',?,?,'% Kontingent',?,?)"
        self.sql((zeile, (wer, self.uid_m_all, d, 25, d + "T08:00:00Z", d + "T20:00:00Z")), (zeile, (wer, self.uid_m_all, d, 10, d + "T09:00:00Z", None)),
                 (zeile, (wer, self.uid_m_all2, d, 80, d + "T09:00:00Z", None)))
        k = self.ok(self.admin.req("GET", "stats/ki?from=%s&to=%s" % (d, d)))["quotas"]
        self.assertEqual(sorted(x["percent"] for x in k), [25, 80])

    def test_24_korrigierte_portalzeit_bleibt(self):
        c = self.c("m_ideen")
        self.ok(c.req("POST", "stats/beat", {"v": 3, "seconds": 60}))
        i = self.sql(("SELECT id FROM ledger WHERE source='portal' AND user_id=? ORDER BY id DESC LIMIT 1", (self.uid_m_ideen,)))[0][0][0]
        self.ok(c.req("PATCH", "stats/entries/%d" % i, {"kind": "zeit", "minutes": 0.5}))
        self.ok(c.req("POST", "stats/beat", {"v": 3, "seconds": 60}))
        r = self.sql(("SELECT id, minutes FROM ledger WHERE source='portal' AND user_id=? ORDER BY id", (self.uid_m_ideen,)), ("DELETE FROM ledger WHERE source='portal' AND user_id=?", (self.uid_m_ideen,)))[0]
        self.assertEqual((len(r), r[0][1]), (2, 0.5))

    def test_27_nur_die_bemerkung_geaendert(self):
        a, d = self.admin, tag(850)
        self.sql(("INSERT INTO ledger (kind, actor, who, user_id, source, category, day, started_at, ended_at, minutes, created_at) VALUES ('zeit','mitarbeiter','x',?,'spiel','spielen',?,?,?,30.4,?)",
                  (self.uid_m_all, d, d + "T10:00:00Z", d + "T11:00:00Z", d)))
        i = self.sql(("SELECT id FROM ledger WHERE day=?", (d,)))[0][0][0]
        self.ok(a.req("PATCH", "stats/entries/%d" % i, {"kind": "zeit", "note": "neu"}))
        self.assertEqual(self.sql(("SELECT minutes, ended_at, note FROM ledger WHERE id=?", (i,)))[0][0], (30.4, d + "T11:00:00Z", "neu"))

    def test_28_verspaetete_meldung_behaelt_offene_zeit(self):
        c = self.c("m_bugs")
        for x in ({"seconds": 3600, "open_seconds": 7200, "matches": 5}, {"seconds": 1800, "open_seconds": 2000, "matches": 2}, {"seconds": 1800}):
            self.ok(c.req("POST", "game/session", dict(x, session="spaet", state="beat")))
        n = self.sql(("SELECT note FROM ledger WHERE ext_key=?", ("%d:spaet" % self.uid_m_bugs,)), ("DELETE FROM ledger WHERE source='spiel' AND user_id=?", (self.uid_m_bugs,)),
                     ("DELETE FROM game_sessions WHERE session='spaet'", ()))[0][0][0]
        self.assertEqual(n, "gespielt 1:00 · offen 2:00 · 5 Partien")

    def test_25_kein_filter_der_liste_bleibt_leer(self):
        a, d = self.admin, tag(840)
        self.sql(*[("INSERT INTO ledger (kind, actor, who, day, amount, unit, created_at) VALUES ('ausgabe','ki','Alt',?,1,'CHF',?)", (d, d)) for _ in range(5)])
        for teil in range(3):
            self.ok(a.req("POST", "stats/import", {"entries": [{"kind": "zeit", "actor": "mitarbeiter", "who": "Viele", "minutes": 0.5, "day": tag(839), "ext_key": "voll%d-%d" % (teil, i),
                                                                "source": "import"} for i in range(800)]}))
        o = self.ok(a.req("GET", "stats?from=%s&to=%s" % (d, tag(839))))
        self.assertEqual((sum(1 for e in o["entries"] if e["kind"] == "ausgabe"), o["entry_counts"]["ausgabe"]), (5, 5))
        self.assertEqual(len(o["entries"]), 2005)

    def test_26_stempel_kennt_namen_und_rollen(self):
        a = self.admin
        s1 = self.ok(a.req("GET", "stats/stamp"))["stamp"]
        self.ok(a.req("PATCH", "users/%d" % self.uid_m_none, {"display_name": "Neuer Name"}))
        self.assertNotEqual(s1, self.ok(a.req("GET", "stats/stamp"))["stamp"])


if __name__ == "__main__":
    unittest.main()
