"""Firmware corpus cataloguing, duplicate detection and revision heuristics."""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Iterable

from .binary import compare_bytes, detect_vector_table
from .db import Database
from .formats import detect_format
from .paths import PROJECT_ROOT, REPORTS_DIR
from .reporting import corpus_markdown, rows_to_dicts, write_csv, write_json, write_text
from .util import human_size, sha256_file, utc_now


def _file_metadata(path: Path) -> dict[str, Any]:
    stat = path.stat()
    with path.open("rb") as handle:
        prefix = handle.read(8192)
    return {
        "size": stat.st_size,
        "mtime_utc": datetime.fromtimestamp(stat.st_mtime, timezone.utc).isoformat(timespec="seconds"),
        "ctime_utc": datetime.fromtimestamp(stat.st_ctime, timezone.utc).isoformat(timespec="seconds"),
        "format": detect_format(prefix, path.name),
    }


def import_file(path: str | Path, db: Database, *, family: str = "Yamaha 6D3") -> dict[str, Any]:
    path = Path(path).resolve()
    if not path.is_file():
        raise FileNotFoundError(f"not a file: {path}")
    metadata = _file_metadata(path)
    digest = sha256_file(path)
    firmware_id = db.upsert_firmware(
        sha256=digest,
        size=metadata["size"],
        path=path,
        fmt=metadata["format"],
        family=family,
        format_status="IDENTIFIED" if metadata["format"] != "UNKNOWN" else "UNPARSED",
        notes=f"mtime_utc={metadata['mtime_utc']}; ctime_utc={metadata['ctime_utc']}",
    )
    db.log_event("INFO", "corpus", f"imported reference {path.name}", {"firmware_id": firmware_id, "sha256": digest})
    return {"firmware_id": firmware_id, "sha256": digest, "path": str(path), **metadata}


def scan_corpus(root: str | Path, db: Database, *, family: str = "Yamaha 6D3") -> dict[str, Any]:
    root = Path(root).resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"corpus root is not a directory: {root}")
    imported: list[dict[str, Any]] = []
    errors: list[dict[str, str]] = []
    for path in sorted(root.rglob("*")):
        if not path.is_file():
            continue
        try:
            imported.append(import_file(path, db, family=family))
        except Exception as exc:
            errors.append({"path": str(path), "error": str(exc)})
    duplicates = find_duplicates(db)
    relations = detect_revision_candidates(db)
    return {
        "root": str(root),
        "files_seen": len(imported) + len(errors),
        "files_indexed": len(imported),
        "errors": errors,
        "duplicate_groups": len(duplicates),
        "candidate_relations": len(relations),
        "firmware": imported,
    }


def _records_by_hash(db: Database) -> dict[str, list[str]]:
    grouped: dict[str, list[str]] = {}
    for row in db.list_firmware():
        grouped.setdefault(row["sha256"], []).append(row["id"])
    return grouped


def find_duplicates(db: Database) -> list[dict[str, Any]]:
    grouped: dict[str, list[dict[str, Any]]] = {}
    for row in db.list_firmware():
        grouped.setdefault(row["sha256"], []).append(dict(row))
    output: list[dict[str, Any]] = []
    for digest, records in sorted(grouped.items()):
        paths: list[str] = []
        firmware_ids: list[str] = []
        for record in records:
            paths.extend(json.loads(record["original_paths"]))
            firmware_ids.append(record["id"])
        if len(paths) < 2:
            continue
        output.append({
            "sha256": digest,
            "count": len(paths),
            "firmware_ids": sorted(set(firmware_ids)),
            "paths": paths,
            "size": records[0]["size"],
        })
        for index, first_id in enumerate(sorted(set(firmware_ids))):
            for second_id in sorted(set(firmware_ids))[index + 1:]:
                db.add_relation(first_id, second_id, "EXACT_DUPLICATE", 1.0,
                                {"sha256": digest, "method": "SHA-256"})
    return output


def _read_firmware_bytes(record: Any, limit: int | None = None) -> bytes:
    paths = json.loads(record["original_paths"])
    for candidate in paths:
        path = Path(candidate)
        if path.is_file():
            with path.open("rb") as handle:
                return handle.read() if limit is None else handle.read(limit)
    raise FileNotFoundError(f"no original path available for {record['id']}")


def detect_revision_candidates(db: Database, *, min_score: float = 0.50) -> list[dict[str, Any]]:
    records = [dict(row) for row in db.list_firmware()]
    loaded: dict[str, bytes] = {}
    results: list[dict[str, Any]] = []

    for index, record in enumerate(records):
        for other in records[index + 1:]:
            pair_key = tuple(sorted((record["id"], other["id"])))
            if record["sha256"] == other["sha256"]:
                continue
            if record["size"] == other["size"]:
                left = loaded.setdefault(record["id"], _read_firmware_bytes(record))
                right = loaded.setdefault(other["id"], _read_firmware_bytes(other))
                stats = compare_bytes(left, right)
                score = stats["similarity_over_longest"]
                if score >= min_score:
                    evidence = {
                        "method": "bytewise_same_size",
                        "equal_bytes": stats["equal_bytes_in_common_range"],
                        "differing_bytes": stats["differing_bytes_in_common_range"],
                        "changed_region_count": len(stats["changed_regions"]),
                        "first_difference": stats["first_difference"],
                    }
                    db.add_relation(pair_key[0], pair_key[1], "CANDIDATE_REVISION", score, evidence)
                    results.append({"a": pair_key[0], "b": pair_key[1], "relation": "CANDIDATE_REVISION",
                                    "score": score, "evidence": evidence})
            left_prefix = loaded.setdefault(record["id"] + ":prefix", _read_firmware_bytes(record, 64))
            right_prefix = loaded.setdefault(other["id"] + ":prefix", _read_firmware_bytes(other, 64))
            prefix_stats = compare_bytes(left_prefix, right_prefix)
            if prefix_stats["similarity_over_common_range"] >= 0.75:
                evidence = {
                    "method": "shared_first_64_bytes",
                    "equal_bytes": prefix_stats["equal_bytes_in_common_range"],
                    "sizes": [record["size"], other["size"]],
                }
                db.add_relation(pair_key[0], pair_key[1], "SHARED_PREFIX",
                                prefix_stats["similarity_over_common_range"], evidence)
                results.append({"a": pair_key[0], "b": pair_key[1], "relation": "SHARED_PREFIX",
                                "score": prefix_stats["similarity_over_common_range"], "evidence": evidence})
    return results


def list_corpus(db: Database) -> list[dict[str, Any]]:
    output: list[dict[str, Any]] = []
    for row in db.list_firmware():
        record = dict(row)
        basic = db.latest_analysis(record["id"], "basic")
        vector = db.latest_analysis(record["id"], "vector_table")
        record["analysis"] = {
            "basic": basic or {},
            "vector_table": vector or {},
        }
        output.append(record)
    return output


def analysis_priorities(db: Database) -> list[dict[str, Any]]:
    priorities: list[dict[str, Any]] = []
    for record in list_corpus(db):
        reasons: list[str] = []
        basic = record["analysis"].get("basic", {})
        vector = record["analysis"].get("vector_table", {})
        if vector.get("best", {}).get("plausible_entries", 0) >= 8:
            reasons.append("structured candidate vector table")
        if int(record["size"]) == 524288:
            reasons.append("512 KiB image consistent with a flash dump size")
        if int(record["size"]) == 81984:
            reasons.append("81984-byte image with non-random header; possible structured container")
        if basic.get("repeated_quadgrams_nontrivial"):
            reasons.append("repeated non-fill 4-byte patterns")
        if reasons:
            priorities.append({
                "firmware_id": record["id"],
                "name": ", ".join(json.loads(record["original_names"])),
                "score": len(reasons),
                "reasons": reasons,
            })
    return sorted(priorities, key=lambda item: item["score"], reverse=True)


def generate_report(db: Database, environment: dict[str, Any] | None = None) -> dict[str, str]:
    records = list_corpus(db)
    duplicates = find_duplicates(db)
    relations: list[dict[str, Any]] = []
    for row in db.list_relations():
        evidence = json.loads(row["evidence"])
        summary_parts = [f"{key}={value}" for key, value in evidence.items() if key != "changed_regions"]
        relations.append({
            "firmware_a": row["firmware_a"],
            "firmware_b": row["firmware_b"],
            "relation": row["relation"],
            "score": round(float(row["score"]), 6),
            "evidence_summary": "; ".join(summary_parts[:5]),
        })

    text = corpus_markdown(records, duplicates, relations, environment)
    priorities = analysis_priorities(db)
    if priorities:
        text += "\n## Analysis Priorities\n\n"
        for item in priorities:
            text += f"- **{item['firmware_id']}** ({item['name']}): " + "; ".join(item["reasons"]) + "\n"

    report_path = write_text(PROJECT_ROOT / "FIRMWARE_CORPUS_REPORT.md", text)
    workspace_report = write_text(REPORTS_DIR / "FIRMWARE_CORPUS_REPORT.md", text)
    json_path = write_json(REPORTS_DIR / "corpus.json", {
        "generated_utc": utc_now(),
        "firmware": records,
        "duplicates": duplicates,
        "relations": relations,
        "priorities": priorities,
        "environment": environment or {},
    })
    csv_rows = []
    for record in records:
        basic = record["analysis"].get("basic", {})
        csv_rows.append({
            "firmware_id": record["id"],
            "sha256": record["sha256"],
            "size": record["size"],
            "format": record["format"],
            "names": ";".join(json.loads(record["original_names"])),
            "paths": ";".join(json.loads(record["original_paths"])),
            "entropy": basic.get("entropy_shannon", ""),
            "analysis_status": record["analysis_status"],
            "confidence": record["confidence"],
        })
    csv_path = write_csv(REPORTS_DIR / "corpus.csv", csv_rows)
    return {
        "markdown": str(report_path),
        "workspace_markdown": str(workspace_report),
        "json": str(json_path),
        "csv": str(csv_path),
    }
