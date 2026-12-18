import random
from pathlib import Path
import unittest
from reconcile import fixture, summarize


class Cases(unittest.TestCase):
    def setUp(self):
        self.rows = fixture()
        self.s = summarize(self.rows)

    def test_totals(self):
        self.assertEqual([self.s[k] for k in ("gross","fees","refunds","net")], [53000,1690,2100,49210])

    def test_specific_exclusions(self):
        self.assertEqual(self.s["deferred"], {"demo/north/P":["invoice","EUR",7200], "demo/north/U":["advance","MYR",6000]})
        self.assertEqual(self.s["review"], {"demo/north/C":"conflict", "demo/east/R2":"orphan"})
        self.assertEqual((self.s["replays"], self.s["outside"]), (2, 2))

    def test_order_independence(self):
        rng = random.Random(420)
        for _ in range(100):
            rng.shuffle(self.rows)
            self.assertEqual(summarize(self.rows), self.s)

    def test_duplicate_payloads(self):
        self.assertEqual(summarize(self.rows * 2)["net"], self.s["net"])

    def test_quarantine_entire_refund_group(self):
        extra = dict(self.rows[0], event="R3", settled_myr_minor="41000")
        s = summarize(self.rows + [extra])
        self.assertEqual(s["refunds"], 0)
        for name in ("R1","R3"):
            self.assertEqual(s["review"]["demo/north/" + name], "refund group inconsistent")

    def test_unproven_conversion(self):
        bad = dict(self.rows[1],settled_myr_minor="")
        self.assertEqual(summarize([bad])["net"], 0)
        self.assertIn("demo/north/A",summarize([bad])["review"])

    def test_window(self):
        self.assertEqual(summarize([self.rows[1]])["net"],41800)
        self.assertEqual(summarize([self.rows[-2]])["net"],0)
        self.assertEqual(summarize([dict(self.rows[-2],when="2026-08-01T15:59:59Z")])["net"],2000)
        with self.assertRaises(ValueError):
            summarize([dict(self.rows[1],when="2026-08-01T00:00:00")])

    def test_scope_and_source_anchors(self):
        base=Path(__file__).with_name("skills")
        anchors={"settled-value":"NETMINOR","cutoff-review":"WINDOWEDGE","refund-link":"LINKBACK","replay-control":"REPLAYKEY"}
        self.assertEqual(set(p.name for p in base.iterdir()), set(anchors))
        for key, word in anchors.items():
            source=(base/key/"SKILL.md").read_text(encoding="utf8")
            self.assertIn(word,source)
        self.assertIn(f"{self.s['net']/100:.2f}",(base/"cutoff-review"/"SKILL.md").read_text(encoding="utf8"))
