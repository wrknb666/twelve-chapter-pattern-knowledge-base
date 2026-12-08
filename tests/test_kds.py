import json
import tempfile
import unittest
from pathlib import Path

from kds.core import ROOT, load_dataset, validate_dataset
from kds.graph import build_graph


class KdsBaselineTests(unittest.TestCase):
    def test_current_dataset_counts(self):
        data = load_dataset(ROOT)
        self.assertEqual(len(data["sources"]), 16)
        self.assertEqual(len(data["entities"]), 76)
        self.assertEqual(len(data["relations"]), 104)
        self.assertEqual(len(data["configurations"]), 5)
        self.assertEqual(len(data["claims"]), 104)
        self.assertEqual(len(data["evidence"]), 274)

    def test_mechanical_validation(self):
        result = validate_dataset(ROOT)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["counts"]["evidence_pending"], 274)

    def test_strict_gate_reports_unverified_evidence(self):
        result = validate_dataset(ROOT, strict_evidence=True)
        self.assertTrue(any("Strict evidence gate failed" in item for item in result["errors"]))

    def test_graph_export(self):
        with tempfile.TemporaryDirectory() as temp:
            graph = build_graph(ROOT, Path(temp))
            self.assertEqual(graph["counts"], {"nodes": 76, "edges": 104})
            self.assertTrue((Path(temp) / "graph.json").exists())
            self.assertTrue((Path(temp) / "graph.html").exists())
            saved = json.loads((Path(temp) / "graph.json").read_text(encoding="utf-8"))
            self.assertEqual(len(saved["nodes"]), 76)
            self.assertEqual(len(saved["edges"]), 104)


if __name__ == "__main__":
    unittest.main()
