"""Cross-check the stored files. The Knolo CLI performs actual receipt replay."""
import hashlib
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROOF = ROOT / "proof"
DIGEST = "4ce0a9a15414ca7d88895da9d61fbafeae9165b230a2331e73dd5fa52d55104a"
STATE = "sha256-b7d51b5ec736238073664a372572516bbe7ac4595c5385925cac3ad021a25083"


def read(name):
    return json.loads((PROOF / name).read_bytes())


class ProofChecks(unittest.TestCase):
    def test_source_and_pin(self):
        image = (PROOF / "skills.v5").read_bytes()
        self.assertEqual(hashlib.sha256(image).hexdigest(), DIGEST)
        self.assertEqual(read("pin.json")["sha256"], DIGEST)
        self.assertEqual(read("pin.json")["stateRoot"], STATE)
        self.assertEqual(read("image-verify.json")["stateRoot"], STATE)
        sources = list((ROOT / "skills").glob("*/SKILL.md"))
        self.assertEqual(len(sources), 4)
        for path in sources:
            self.assertIn(path.read_bytes().rstrip(), image)

    def test_receipt_links_and_hit_order(self):
        anchors = read("retrieval.json")
        queries = {
            "fees": ("net settlement fee", ["NETMINOR"]),
            "time": ("unearned advance cutoff", ["NETMINOR", "WINDOWEDGE"]),
            "refund": ("orphan refunds", ["LINKBACK"]),
            "duplicate": ("callbacks disagree", ["REPLAYKEY"]),
        }
        queries.update({key: (key, [key]) for key in anchors})
        self.assertEqual(len(queries), 8)
        for key, (question, expected) in queries.items():
            with self.subTest(key=key):
                raw = (PROOF / f"{key}.receipt.json").read_bytes()
                bundle = json.loads(raw)
                receipt = bundle["receipt"]
                verification = read(f"{key}.verify.json")
                citation = read(f"{key}.cite.txt")
                self.assertTrue(verification["ok"])
                self.assertTrue(verification["redactedCaller"])
                self.assertNotIn("caller", receipt)
                self.assertEqual(receipt["query"], question)
                self.assertEqual(verification["receiptId"], receipt["receiptId"])
                self.assertEqual(citation["bundleSha256"], "sha256-" + hashlib.sha256(raw).hexdigest())
                for item in (bundle["pack"], citation["pack"], verification, receipt):
                    self.assertEqual(item["byteSha256"], DIGEST)
                    self.assertEqual(item["stateRoot"], STATE)
                ids = [anchors[k]["objectId"] for k in expected]
                self.assertEqual(receipt["hitCount"], len(ids))
                self.assertEqual([r["objectId"] for r in receipt["returned"]], ids)
