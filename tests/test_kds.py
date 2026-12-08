import json
import tempfile
import unittest
from pathlib import Path

from kds.core import ROOT, load_dataset, validate_dataset
from kds.graph import build_graph
from kds.distill import import_batch, prepare_prompt, record_review


class KdsBaselineTests(unittest.TestCase):
    def test_current_dataset_counts(self):
        data = load_dataset(ROOT)
        self.assertEqual(len(data["sources"]), 16)
        self.assertEqual(len(data["entities"]), 81)
        self.assertEqual(len(data["relations"]), 111)
        self.assertEqual(len(data["configurations"]), 5)
        self.assertEqual(len(data["claims"]), 111)
        self.assertEqual(len(data["evidence"]), 280)

    def test_mechanical_validation(self):
        result = validate_dataset(ROOT)
        self.assertEqual(result["errors"], [])
        self.assertEqual(result["counts"]["evidence_pending"], 263)

    def test_strict_gate_reports_unverified_evidence(self):
        result = validate_dataset(ROOT, strict_evidence=True)
        self.assertTrue(any("Strict evidence gate failed" in item for item in result["errors"]))

    def test_rule_files_are_valid(self):
        taxonomy = json.loads((ROOT / "kds" / "rules" / "taxonomy.json").read_text(encoding="utf-8"))
        predicates = json.loads((ROOT / "kds" / "rules" / "predicates.json").read_text(encoding="utf-8"))
        schema = json.loads((ROOT / "kds" / "schemas" / "distillation_batch.schema.json").read_text(encoding="utf-8"))
        self.assertEqual(len(taxonomy["entity_types"]), 10)
        self.assertGreaterEqual(len(predicates["predicates"]), 13)
        self.assertIn("items", schema["properties"])

    def test_prepare_import_and_human_review_pipeline(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            (root / "data").mkdir()
            (root / "kds" / "prompts").mkdir(parents=True)
            (root / "kds" / "rules").mkdir(parents=True)
            (root / "processing").mkdir()
            newline = chr(10)
            (root / "data" / "sources.csv").write_text(
                "source_id,title,url" + newline + "S04,测试来源,https://example.org/source" + newline,
                encoding="utf-8",
            )
            (root / "kds" / "prompts" / "distill_source.md").write_text(
                "来源 {{SOURCE_ID}}：{{SOURCE_TITLE}}" + newline + "{{SOURCE_URL}}" + newline + "{{SOURCE_TEXT}}",
                encoding="utf-8",
            )
            (root / "kds" / "rules" / "taxonomy.json").write_text(
                json.dumps({"entity_types": [{"value": "核心纹样"}]}, ensure_ascii=False),
                encoding="utf-8",
            )
            source_text = root / "source.txt"
            source_text.write_text("原文示例：十二章纹。", encoding="utf-8")
            prompt = root / "processing" / "prompt.md"
            prepare_prompt("S04", source_text, prompt, root)
            self.assertIn("测试来源", prompt.read_text(encoding="utf-8"))
            batch = root / "batch.json"
            batch.write_text(json.dumps({
                "batch_id": "test-batch",
                "source_id": "S04",
                "items": [{
                    "candidate_id": "CAND-TEST-001",
                    "entity_type": "核心纹样",
                    "entity_name": "十二章纹",
                    "claim_text": "来源明确提及十二章纹。",
                    "source_span": "第1段",
                    "original_quote": "十二章纹",
                    "claim_type": "历史文本",
                    "notes": ""
                }]
            }, ensure_ascii=False), encoding="utf-8")
            imported = import_batch(batch, root)
            self.assertEqual(imported[0]["review_status"], "pending_human_review")
            log = record_review("CAND-TEST-001", "approved", "tester", "原文已核对", root)
            self.assertIn("approved", log.read_text(encoding="utf-8"))

    def test_graph_export(self):
        with tempfile.TemporaryDirectory() as temp:
            graph = build_graph(ROOT, Path(temp))
            self.assertEqual(graph["counts"], {"nodes": 81, "edges": 111})
            self.assertTrue((Path(temp) / "graph.json").exists())
            self.assertTrue((Path(temp) / "graph.html").exists())
            saved = json.loads((Path(temp) / "graph.json").read_text(encoding="utf-8"))
            self.assertEqual(len(saved["nodes"]), 81)
            self.assertEqual(len(saved["edges"]), 111)


if __name__ == "__main__":
    unittest.main()
