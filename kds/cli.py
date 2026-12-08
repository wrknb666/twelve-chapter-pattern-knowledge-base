from __future__ import annotations

import argparse
import json
from pathlib import Path

from .core import ROOT, load_dataset, validate_dataset
from .distill import import_batch, prepare_prompt, record_review
from .graph import build_graph


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="python -m kds",
        description="十二章纹知识蒸馏系统：AI语义提取、人审证据、脚本校验与图谱生成。",
    )
    commands = parser.add_subparsers(dest="command", required=True)

    validate_parser = commands.add_parser("validate", help="检查实体、关系、来源和证据表")
    validate_parser.add_argument("--strict-evidence", action="store_true",
                                 help="要求每条证据都有原文定位、引文和人工核验")

    commands.add_parser("stats", help="统计知识库数据规模")
    commands.add_parser("graph", help="从CSV重建graph.json和交互式graph.html")

    prepare_parser = commands.add_parser("prepare", help="生成供AI阅读的文献蒸馏提示包")
    prepare_parser.add_argument("--source-id", required=True)
    prepare_parser.add_argument("--input", required=True, type=Path, help="已获准使用的文献文本")
    prepare_parser.add_argument("--output", required=True, type=Path)

    import_parser = commands.add_parser("import-batch", help="导入AI生成的候选JSON，不自动写入正式知识库")
    import_parser.add_argument("--input", required=True, type=Path)

    review_parser = commands.add_parser("review", help="记录候选知识元的人工审核决定")
    review_parser.add_argument("--candidate-id", required=True)
    review_parser.add_argument("--decision", required=True,
                               choices=["approved", "rejected", "needs_revision"])
    review_parser.add_argument("--reviewer", required=True)
    review_parser.add_argument("--note", default="")

    args = parser.parse_args()

    try:
        if args.command == "validate":
            result = validate_dataset(ROOT, strict_evidence=args.strict_evidence)
            print(json.dumps(result["counts"], ensure_ascii=False, indent=2))
            for warning in result["warnings"]:
                print("WARNING:", warning)
            for error in result["errors"]:
                print("ERROR:", error)
            if not result["errors"]:
                print("PASS: mechanical validation completed.")
                return 0
            print(f"FAIL: {len(result['errors'])} error(s).")
            return 1

        if args.command == "stats":
            data = load_dataset(ROOT)
            print(json.dumps({
                "sources": len(data["sources"]),
                "entities": len(data["entities"]),
                "relations": len(data["relations"]),
                "configurations": len(data["configurations"]),
                "claims": len(data["claims"]),
                "evidence_records": len(data["evidence"]),
                "evidence_pending": sum(
                    row.get("review_status") != "verified" for row in data["evidence"]
                ),
            }, ensure_ascii=False, indent=2))
            return 0

        if args.command == "graph":
            graph = build_graph(ROOT)
            print(f"Generated graphs/graph.json and graphs/graph.html: "
                  f"{graph['counts']['nodes']} nodes, {graph['counts']['edges']} edges.")
            return 0

        if args.command == "prepare":
            output = prepare_prompt(args.source_id, args.input, args.output, ROOT)
            print(f"Prompt package written to: {output}")
            return 0

        if args.command == "import-batch":
            records = import_batch(args.input, ROOT)
            print(f"Imported {len(records)} candidate(s) into processing/candidates.jsonl.")
            print("All candidates remain pending human review; canonical data was not changed.")
            return 0

        if args.command == "review":
            path = record_review(args.candidate_id, args.decision, args.reviewer, args.note, ROOT)
            print(f"Review decision appended to: {path}")
            print("This records a decision; it does not automatically promote a candidate to canonical data.")
            return 0

    except (OSError, ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}")
        return 2

    return 2
