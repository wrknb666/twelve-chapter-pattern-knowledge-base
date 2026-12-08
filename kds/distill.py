from __future__ import annotations

import csv
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from .core import ROOT, read_table


REQUIRED_ITEM_FIELDS = (
    "candidate_id",
    "entity_type",
    "entity_name",
    "claim_text",
    "source_span",
    "original_quote",
    "claim_type",
)


def prepare_prompt(source_id: str, input_path: Path, output_path: Path, root: Path = ROOT) -> Path:
    sources = {row["source_id"]: row for row in read_table("sources.csv", root)}
    if source_id not in sources:
        raise ValueError(f"Unknown source_id: {source_id}")
    source = sources[source_id]
    source_text = input_path.read_text(encoding="utf-8-sig")
    template_path = root / "kds" / "prompts" / "distill_source.md"
    template = template_path.read_text(encoding="utf-8")
    rendered = (
        template.replace("{{SOURCE_ID}}", source_id)
        .replace("{{SOURCE_TITLE}}", source["title"])
        .replace("{{SOURCE_URL}}", source["url"])
        .replace("{{SOURCE_TEXT}}", source_text)
    )
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(rendered, encoding="utf-8")
    return output_path


def import_batch(input_path: Path, root: Path = ROOT) -> list[dict[str, Any]]:
    payload = json.loads(input_path.read_text(encoding="utf-8-sig"))
    if not isinstance(payload, dict) or not isinstance(payload.get("items"), list):
        raise ValueError("Batch JSON must be an object containing an items array.")
    source_ids = {row["source_id"] for row in read_table("sources.csv", root)}
    source_id = str(payload.get("source_id", "")).strip()
    if source_id not in source_ids:
        raise ValueError(f"Unknown source_id in batch: {source_id}")

    taxonomy_path = root / "kds" / "rules" / "taxonomy.json"
    taxonomy = json.loads(taxonomy_path.read_text(encoding="utf-8"))
    allowed_types = {item["value"] for item in taxonomy["entity_types"]}
    inbox = root / "processing" / "candidates.jsonl"
    inbox.parent.mkdir(parents=True, exist_ok=True)
    existing_ids: set[str] = set()
    if inbox.exists():
        for line in inbox.read_text(encoding="utf-8").splitlines():
            if line.strip():
                existing_ids.add(json.loads(line).get("candidate_id", ""))

    imported: list[dict[str, Any]] = []
    now = datetime.now(timezone.utc).isoformat(timespec="seconds")
    for index, item in enumerate(payload["items"], start=1):
        if not isinstance(item, dict):
            raise ValueError(f"Item {index} must be an object.")
        missing = [field for field in REQUIRED_ITEM_FIELDS if not str(item.get(field, "")).strip()]
        if missing:
            raise ValueError(f"Item {index} is missing required fields: {', '.join(missing)}")
        if item["entity_type"] not in allowed_types:
            raise ValueError(f"Item {index} has unsupported entity_type: {item['entity_type']}")
        if item["candidate_id"] in existing_ids:
            raise ValueError(f"Duplicate candidate_id: {item['candidate_id']}")
        record = {
            **item,
            "source_id": source_id,
            "batch_id": payload.get("batch_id", input_path.stem),
            "review_status": "pending_human_review",
            "imported_at": now,
        }
        imported.append(record)
        existing_ids.add(item["candidate_id"])

    with inbox.open("a", encoding="utf-8") as handle:
        for record in imported:
            handle.write(json.dumps(record, ensure_ascii=False) + "\n")
    return imported


def record_review(
    candidate_id: str, decision: str, reviewer: str, note: str, root: Path = ROOT
) -> Path:
    allowed = {"approved", "rejected", "needs_revision"}
    if decision not in allowed:
        raise ValueError(f"Decision must be one of: {', '.join(sorted(allowed))}")
    inbox = root / "processing" / "candidates.jsonl"
    if not inbox.exists():
        raise FileNotFoundError("No candidate inbox exists. Import a batch first.")
    candidates = [
        json.loads(line) for line in inbox.read_text(encoding="utf-8").splitlines() if line.strip()
    ]
    if not any(row.get("candidate_id") == candidate_id for row in candidates):
        raise ValueError(f"Candidate not found: {candidate_id}")

    log_path = root / "processing" / "review_log.csv"
    log_path.parent.mkdir(parents=True, exist_ok=True)
    is_new = not log_path.exists()
    with log_path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=["reviewed_at", "candidate_id", "decision", "reviewer", "note"],
        )
        if is_new:
            writer.writeheader()
        writer.writerow({
            "reviewed_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "candidate_id": candidate_id,
            "decision": decision,
            "reviewer": reviewer,
            "note": note,
        })
    return log_path
