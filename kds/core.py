from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]


def read_table(name: str, root: Path = ROOT) -> list[dict[str, str]]:
    path = root / "data" / name
    if not path.exists():
        raise FileNotFoundError(f"Required data file not found: {path}")
    with path.open("r", encoding="utf-8-sig", newline="") as handle:
        return list(csv.DictReader(handle))


def split_ids(value: str | None) -> list[str]:
    return [item.strip() for item in (value or "").split(";") if item.strip()]


def load_dataset(root: Path = ROOT) -> dict[str, Any]:
    return {
        "sources": read_table("sources.csv", root),
        "entities": read_table("entities.csv", root),
        "relations": read_table("relations.csv", root),
        "configurations": read_table("configurations.csv", root),
        "claims": read_table("claims.csv", root),
        "evidence": read_table("evidence.csv", root),
    }


def validate_dataset(root: Path = ROOT, strict_evidence: bool = False) -> dict[str, Any]:
    errors: list[str] = []
    warnings: list[str] = []
    try:
        data = load_dataset(root)
    except (OSError, csv.Error) as exc:
        return {"errors": [str(exc)], "warnings": [], "counts": {}}

    sources = data["sources"]
    entities = data["entities"]
    relations = data["relations"]
    configurations = data["configurations"]
    claims = data["claims"]
    evidence = data["evidence"]

    def unique(rows: list[dict[str, str]], key: str, label: str) -> set[str]:
        values = [row.get(key, "").strip() for row in rows]
        seen: set[str] = set()
        duplicates: set[str] = set()
        for value in values:
            if not value:
                errors.append(f"{label}: empty {key}")
            elif value in seen:
                duplicates.add(value)
            seen.add(value)
        if duplicates:
            errors.append(f"{label}: duplicate {key}: {', '.join(sorted(duplicates))}")
        return {value for value in values if value}

    source_ids = unique(sources, "source_id", "sources.csv")
    entity_ids = unique(entities, "entity_id", "entities.csv")
    relation_ids = unique(relations, "relation_id", "relations.csv")
    claim_ids = unique(claims, "claim_id", "claims.csv")
    unique(evidence, "evidence_id", "evidence.csv")

    required = {
        "sources.csv": (sources, ("source_id", "title", "url")),
        "entities.csv": (entities, ("entity_id", "name", "entity_type")),
        "relations.csv": (relations, ("relation_id", "source_entity_id", "relation_type", "target_entity_id", "statement")),
        "claims.csv": (claims, ("claim_id", "relation_id", "subject_id", "predicate", "object_id", "claim_text", "review_status")),
        "evidence.csv": (evidence, ("evidence_id", "claim_id", "source_id", "review_status")),
        "configurations.csv": (configurations, ("configuration_id", "period", "upper_chapters", "lower_chapters")),
    }
    for filename, (rows, columns) in required.items():
        if not rows:
            errors.append(f"{filename}: no data rows")
        for row_number, row in enumerate(rows, start=2):
            for column in columns:
                if column not in row:
                    errors.append(f"{filename}: missing column {column}")
                    break
                if not row.get(column, "").strip():
                    errors.append(f"{filename}:{row_number}: empty required field {column}")

    for row in entities:
        unknown = sorted(set(split_ids(row.get("source_ids"))) - source_ids)
        if unknown:
            errors.append(f"Entity {row.get('entity_id')}: unknown source IDs {unknown}")

    for row in relations:
        rid = row.get("relation_id", "?")
        if row.get("source_entity_id") not in entity_ids:
            errors.append(f"Relation {rid}: unknown subject {row.get('source_entity_id')}")
        if row.get("target_entity_id") not in entity_ids:
            errors.append(f"Relation {rid}: unknown object {row.get('target_entity_id')}")
        unknown = sorted(set(split_ids(row.get("evidence_source_ids"))) - source_ids)
        if unknown:
            errors.append(f"Relation {rid}: unknown source IDs {unknown}")

    for row in configurations:
        try:
            upper = int(row.get("upper_chapters", ""))
            lower = int(row.get("lower_chapters", ""))
            if upper + lower != 12:
                errors.append(f"Configuration {row.get('configuration_id')}: upper + lower must equal 12")
        except ValueError:
            errors.append(f"Configuration {row.get('configuration_id')}: chapter counts must be integers")
        unknown = sorted(set(split_ids(row.get("source_ids"))) - source_ids)
        if unknown:
            errors.append(f"Configuration {row.get('configuration_id')}: unknown source IDs {unknown}")

    relation_by_id = {row.get("relation_id"): row for row in relations}
    claim_relation_ids = [row.get("relation_id") for row in claims]
    if set(claim_relation_ids) != relation_ids:
        missing = sorted(relation_ids - set(claim_relation_ids))
        extra = sorted(set(claim_relation_ids) - relation_ids)
        if missing:
            errors.append(f"claims.csv: missing relation records {missing[:10]}")
        if extra:
            errors.append(f"claims.csv: unknown relation records {extra[:10]}")

    for row in claims:
        rid = row.get("relation_id", "?")
        relation = relation_by_id.get(rid)
        if relation:
            for claim_field, relation_field in (
                ("subject_id", "source_entity_id"),
                ("predicate", "relation_type"),
                ("object_id", "target_entity_id"),
                ("claim_text", "statement"),
            ):
                if row.get(claim_field, "").strip() != relation.get(relation_field, "").strip():
                    errors.append(f"Claim {row.get('claim_id')}: {claim_field} differs from {rid}")
        unknown = sorted(set(split_ids(row.get("source_ids"))) - source_ids)
        if unknown:
            errors.append(f"Claim {row.get('claim_id')}: unknown source IDs {unknown}")
        if row.get("review_status") not in {"pending_review", "approved", "rejected", "needs_revision"}:
            errors.append(f"Claim {row.get('claim_id')}: invalid review_status")

    evidence_claim_ids = {row.get("claim_id") for row in evidence}
    for row in evidence:
        if row.get("claim_id") not in claim_ids:
            errors.append(f"Evidence {row.get('evidence_id')}: unknown claim {row.get('claim_id')}")
        if row.get("source_id") not in source_ids:
            errors.append(f"Evidence {row.get('evidence_id')}: unknown source {row.get('source_id')}")
        if row.get("review_status") == "verified":
            if not row.get("source_span", "").strip() or not row.get("original_quote", "").strip():
                errors.append(f"Evidence {row.get('evidence_id')}: verified evidence needs source_span and original_quote")
            if row.get("claim_scope") in {"", "unclassified"}:
                errors.append(f"Evidence {row.get('evidence_id')}: verified evidence needs claim_scope")
            if row.get("independence_group") in {"", "unassigned"}:
                errors.append(f"Evidence {row.get('evidence_id')}: verified evidence needs independence_group")

    claims_without_evidence = claim_ids - evidence_claim_ids
    if claims_without_evidence:
        errors.append(f"Claims without evidence rows: {len(claims_without_evidence)}")

    pending = [
        row for row in evidence
        if row.get("review_status") != "verified"
        or not row.get("source_span", "").strip()
        or not row.get("original_quote", "").strip()
    ]
    if pending:
        warnings.append(
            f"{len(pending)} evidence records still need exact source locations, quotations, and human review; "
            "they are intentionally not marked verified."
        )
        if strict_evidence:
            errors.append(f"Strict evidence gate failed: {len(pending)} evidence records remain unverified.")

    manifest_path = root / "manifest.json"
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            expected = {
                "source_count": len(sources),
                "entity_count": len(entities),
                "relation_count": len(relations),
                "configuration_records": len(configurations),
            }
            for key, actual in expected.items():
                if key in manifest and manifest[key] != actual:
                    errors.append(f"manifest.json: {key}={manifest[key]}, actual={actual}")
        except (OSError, json.JSONDecodeError) as exc:
            errors.append(f"manifest.json cannot be read: {exc}")

    counts = {
        "sources": len(sources),
        "entities": len(entities),
        "relations": len(relations),
        "configurations": len(configurations),
        "claims": len(claims),
        "evidence_records": len(evidence),
        "evidence_pending": len(pending),
    }
    return {"errors": errors, "warnings": warnings, "counts": counts}
