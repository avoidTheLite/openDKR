import unittest
from copy import deepcopy
from pathlib import Path

from dkr.knowledge.compare import compare
from dkr.knowledge.model import read


class Comparison(unittest.TestCase):
    def setUp(self):
        examples = Path(__file__).resolve().parents[1] / "examples"
        self.left = read(examples / "atlas/knowledge.json")
        self.right = read(examples / "history/knowledge.json")
        self.diary = next(r for r in self.right["records"] if r["id"] == "diary")

    def shared(self):
        matches = compare(self.left, self.right)["shared_locators"]
        self.assertEqual(len(matches), 1)
        return matches[0]

    def test_match_keeps_domains_and_roles(self):
        before = deepcopy([self.left, self.right])
        hit = self.shared()
        self.assertEqual(hit["left"][0]["id"], "journal")
        self.assertEqual(hit["right"][0]["id"], "diary")
        uses = hit["right"][0]["incoming"]
        self.assertEqual({u["status"] for u in uses}, {"disputed", "supported"})
        self.assertEqual({u["context"]["role"] for u in uses}, {"primary", "secondary"})
        self.assertEqual(len(hit["matching_coordinates"]), 1)
        self.assertEqual(before, [self.left, self.right])

    def test_revision_or_selector_distinguishes_views(self):
        for change in [{"revision": "new"}, {"selector": "chapter=1"}]:
            self.diary["content"] = dict(ref="https://archive.example.org/journal",
                                         revision="demo-1")
            self.diary["content"].update(change)
            self.assertEqual(self.shared()["matching_coordinates"], [])

    def test_unknown_revision_is_only_a_lead(self):
        self.diary["content"]["revision"] = "unversioned"
        self.left["records"][-1]["content"]["revision"] = "unversioned"
        self.assertEqual(self.shared()["matching_coordinates"], [])

    def test_same_label_does_not_join(self):
        self.diary["title"] = "Digitized journal"
        self.diary["content"]["ref"] = "https://archive.example.org/other"
        self.assertEqual(compare(self.left, self.right)["shared_locators"], [])

    def test_broken_input_fails_before_comparison(self):
        self.right["links"][0]["to"] = "missing"
        with self.assertRaises(ValueError):
            compare(self.left, self.right)
