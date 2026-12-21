import unittest
from copy import deepcopy
from pathlib import Path

from dkr.knowledge.compare import compare
from dkr.knowledge.model import RULES, pack, read


class Comparison(unittest.TestCase):
    def setUp(self):
        examples = Path(__file__).resolve().parents[1] / "examples"
        self.atlas = read(examples / "atlas/knowledge.json")
        self.history = read(examples / "history/knowledge.json")

    def test_distinct_usage_of_one_contract(self):
        result = compare(self.atlas, self.history)
        self.assertEqual(result["left"]["standalone"], 1)
        self.assertEqual(result["left"]["relations"]["contains"], 3)
        self.assertEqual(result["left"]["storage"]["db"], 2)
        self.assertEqual(result["right"]["kinds"]["assertion"], 2)
        self.assertEqual(result["right"]["link_metadata"]["role"], 2)
        self.assertEqual(result["right"]["basis"]["discovered"], 1)

    def test_task_scoped_selection(self):
        result = compare(self.atlas, self.history, ["estimate"], ["scene"])
        catalog = result["left"]["selection"]
        evidence = result["right"]["selection"]
        self.assertEqual(catalog["included"], ["estimate", "north", "units"])
        self.assertEqual(evidence["included"], ["closure", "crossing", "diary", "scene"])
        self.assertEqual(evidence["outside"], ["lead"])
        roles = [e["meta"]["role"] for e in evidence["links"] if e["to"] == "diary"]
        self.assertCountEqual(roles, ["primary", "secondary"])

    def test_id_scopes_are_independent(self):
        other = deepcopy(self.atlas)
        other["records"][-1]["content"] = {"value": "Different content"}
        result = compare(self.atlas, other, ["register"], ["loose"])
        self.assertEqual(result["left"]["selection"]["outside"], ["population"])
        self.assertEqual(result["right"]["selection"]["included"], ["loose"])
        self.assertNotEqual(result["left"]["storage"], result["right"]["storage"])

    def test_invalid_side_is_rejected(self):
        self.history["links"][0]["to"] = "missing"
        with self.assertRaises(ValueError):
            compare(self.atlas, self.history)

    def test_roots_cannot_cross_between_views(self):
        with self.assertRaises(ValueError):
            compare(self.atlas, self.history, ["scene"], ["estimate"])

    def test_lineage_only_is_task_specific(self):
        narrower = dict(RULES, follow=["derivedFrom", "requires"])
        # Keep the analysis and database selection, but references can also
        # include essential unit definitions or evidence.
        estimate = pack(self.atlas, ["estimate"], narrower)
        self.assertEqual([r["id"] for r in estimate["records"]], ["estimate", "north"])
        self.assertEqual(estimate["outside"], ["units"])
        claims = pack(self.history, ["closure", "crossing"], narrower)
        self.assertEqual(claims["outside"], ["diary"])
        self.assertEqual(len(pack(self.history, ["closure", "crossing"])["records"]), 3)
