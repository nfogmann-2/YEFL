"""Versioned memory-map hypothesis store.

Memory-map claims in YEFL are hypotheses, never facts. This module stores them
with firmware association, address ranges, region types, evidence, confidence,
competing hypotheses, and revision history. It never silently promotes an
address to a verified map.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from .db import Database
from .util import utc_now

REGION_TYPES = ("rom", "code", "vector", "ram", "peripheral", "calibration", "data", "unknown")
CONFIDENCE_LEVELS = ("UNKNOWN", "POSSIBLE", "CANDIDATE", "IDENTIFIED", "VERIFIED")
STATUSES = ("active", "superseded", "rejected")


def _resolve_firmware(db: Database, reference: str) -> Any:
    record = db.get_firmware(reference)
    if record is not None:
        return record
    path = Path(reference)
    if path.is_file():
        import hashlib
        digest = hashlib.sha256(path.read_bytes()).hexdigest().upper()
        record = db.get_firmware_by_hash(digest)
        if record is not None:
            return record
    raise KeyError(f"unknown firmware reference: {reference}")


def _row_to_dict(row: Any) -> dict[str, Any]:
    return {
        "id": row["id"],
        "firmware_id": row["firmware_id"],
        "sha256": row["sha256"],
        "name": row["name"],
        "region_type": row["region_type"],
        "start_address": row["start_address"],
        "end_address": row["end_address"],
        "confidence": row["confidence"],
        "evidence": json.loads(row["evidence"]),
        "competing": json.loads(row["competing"]),
        "parent_id": row["parent_id"],
        "revision": row["revision"],
        "status": row["status"],
        "notes": row["notes"],
        "created_utc": row["created_utc"],
        "updated_utc": row["updated_utc"],
    }


def add_hypothesis(
    db: Database,
    firmware: str,
    name: str,
    region_type: str,
    start: int,
    end: int,
    confidence: str = "UNKNOWN",
    evidence: list[str] | None = None,
    competing: list[str] | None = None,
    notes: str = "",
) -> int:
    if region_type not in REGION_TYPES:
        raise ValueError(f"unknown region type {region_type!r}; allowed: {REGION_TYPES}")
    if confidence not in CONFIDENCE_LEVELS:
        raise ValueError(f"unknown confidence {confidence!r}; allowed: {CONFIDENCE_LEVELS}")
    if start < 0 or end <= start:
        raise ValueError("end address must be greater than start address")
    record = _resolve_firmware(db, firmware)
    now = utc_now()
    cursor = db.execute(
        """INSERT INTO memory_map_hypothesis(
               firmware_id, sha256, name, region_type, start_address, end_address,
               confidence, evidence, competing, parent_id, revision, status, notes,
               created_utc, updated_utc)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (record["id"], record["sha256"], name, region_type, start, end, confidence,
         json.dumps(evidence or []), json.dumps(competing or []), None, 1, "active",
         notes, now, now),
    )
    db.commit()
    db.log_event("INFO", "maps", "added memory-map hypothesis",
                 {"firmware_id": record["id"], "name": name, "region_type": region_type,
                  "range": [start, end], "confidence": confidence})
    return int(cursor.lastrowid)


def list_hypotheses(
    db: Database,
    firmware: str | None = None,
    region_type: str | None = None,
    status: str | None = None,
    confidence: str | None = None,
) -> list[dict[str, Any]]:
    sql = "SELECT * FROM memory_map_hypothesis WHERE 1=1"
    params: list[Any] = []
    if firmware is not None:
        record = _resolve_firmware(db, firmware)
        sql += " AND firmware_id = ?"
        params.append(record["id"])
    if region_type is not None:
        sql += " AND region_type = ?"
        params.append(region_type)
    if status is not None:
        sql += " AND status = ?"
        params.append(status)
    if confidence is not None:
        sql += " AND confidence = ?"
        params.append(confidence)
    sql += " ORDER BY firmware_id, start_address, revision"
    return [_row_to_dict(r) for r in db.execute(sql, params).fetchall()]


def get_hypothesis(db: Database, hypothesis_id: int) -> dict[str, Any] | None:
    row = db.execute("SELECT * FROM memory_map_hypothesis WHERE id = ?", (hypothesis_id,)).fetchone()
    return _row_to_dict(row) if row else None


def revise_hypothesis(
    db: Database,
    hypothesis_id: int,
    name: str | None = None,
    region_type: str | None = None,
    start: int | None = None,
    end: int | None = None,
    confidence: str | None = None,
    evidence: list[str] | None = None,
    competing: list[str] | None = None,
    notes: str | None = None,
    status: str | None = None,
) -> int:
    parent = get_hypothesis(db, hypothesis_id)
    if parent is None:
        raise KeyError(f"unknown hypothesis id: {hypothesis_id}")
    if region_type is not None and region_type not in REGION_TYPES:
        raise ValueError(f"unknown region type {region_type!r}")
    if confidence is not None and confidence not in CONFIDENCE_LEVELS:
        raise ValueError(f"unknown confidence {confidence!r}")
    if status is not None and status not in STATUSES:
        raise ValueError(f"unknown status {status!r}")

    record = db.get_firmware(parent["firmware_id"])
    new_name = name if name is not None else parent["name"]
    new_type = region_type if region_type is not None else parent["region_type"]
    new_start = start if start is not None else parent["start_address"]
    new_end = end if end is not None else parent["end_address"]
    new_conf = confidence if confidence is not None else parent["confidence"]
    new_evidence = evidence if evidence is not None else parent["evidence"]
    new_competing = competing if competing is not None else parent["competing"]
    new_notes = notes if notes is not None else parent["notes"]
    new_status = status if status is not None else "active"

    if new_end <= new_start:
        raise ValueError("end address must be greater than start address")

    now = utc_now()
    cursor = db.execute(
        """INSERT INTO memory_map_hypothesis(
               firmware_id, sha256, name, region_type, start_address, end_address,
               confidence, evidence, competing, parent_id, revision, status, notes,
               created_utc, updated_utc)
           VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
        (parent["firmware_id"], parent["sha256"], new_name, new_type, new_start, new_end,
         new_conf, json.dumps(new_evidence), json.dumps(new_competing), hypothesis_id,
         parent["revision"] + 1, new_status, new_notes, now, now),
    )
    new_id = int(cursor.lastrowid)
    # Mark the parent as superseded when a new active revision is created.
    if new_status == "active":
        db.execute(
            "UPDATE memory_map_hypothesis SET status='superseded', updated_utc=? WHERE id=?",
            (now, hypothesis_id),
        )
    db.commit()
    db.log_event("INFO", "maps", "revised memory-map hypothesis",
                 {"parent_id": hypothesis_id, "new_id": new_id, "revision": parent["revision"] + 1})
    return new_id


def reject_hypothesis(db: Database, hypothesis_id: int, reason: str = "") -> None:
    now = utc_now()
    db.execute(
        "UPDATE memory_map_hypothesis SET status='rejected', notes=CASE WHEN notes='' THEN ? ELSE notes || '; ' || ? END, updated_utc=? WHERE id=?",
        (reason, reason, now, hypothesis_id),
    )
    db.commit()


# Seed data: observed addresses from the 6D3/6BU analysis. These are HYPOTHESES,
# not verified facts. Confidence is CANDIDATE at best.
OBSERVED_6D3 = [
    ("reset_vector_table", "vector", 0x00000000, 0x00000230, "CANDIDATE",
     ["reset 0x0 -> BRA 0x200", "94/128 BRA words in the vector table",
      "correlated via yefl/m32r.py and the Ghidra inventory"]),
    ("reset_stub_and_init", "code", 0x00000200, 0x0000022E, "CANDIDATE",
     ["coherent reset/init sequence disassembled from the 6D3 image"]),
    ("shared_boot_prefix", "code", 0x00000000, 0x0000022E, "VERIFIED",
     ["byte-identical between VX1100.MPC and Sport.MPC through 0x22D"]),
    ("high_address_operand_0x800004", "peripheral", 0x00800004, 0x00800008, "CANDIDATE",
     ["literal operand observed in reset/init code; role unverified"]),
    ("high_address_operand_0x807F54", "peripheral", 0x00807F54, 0x00807F58, "CANDIDATE",
     ["literal operand observed in reset/init code; role unverified"]),
    ("high_address_operand_0x807FF4", "peripheral", 0x00807FF4, 0x00807FF8, "CANDIDATE",
     ["literal operand observed in reset/init code; role unverified"]),
    ("high_address_operand_0x807FF8", "peripheral", 0x00807FF8, 0x00807FFC, "CANDIDATE",
     ["literal operand observed in reset/init code; role unverified"]),
    ("high_address_operand_0x808000", "peripheral", 0x00808000, 0x00808004, "CANDIDATE",
     ["literal operand observed in reset/init code; role unverified"]),
    ("identifier_field_0x3FFFA", "data", 0x0003FFFA, 0x00040000, "IDENTIFIED",
     ["ASCII 'HAD124' in VX1100.MPC; identifier field, not a vector"]),
    ("part_identifier_0x3FF64", "data", 0x0003FF64, 0x0003FF6E, "IDENTIFIED",
     ["ASCII '6D38591AB0' in VX1100.MPC"]),
]

OBSERVED_6BU = [
    ("reset_vector_table", "vector", 0x00000000, 0x00000230, "CANDIDATE",
     ["reset 0x0 -> BRA 0x200", "94/128 BRA words in the vector table",
      "correlated via yefl/m32r.py and the Ghidra inventory"]),
    ("reset_stub_and_init", "code", 0x00000200, 0x0000022E, "CANDIDATE",
     ["coherent reset/init sequence disassembled from the 6BU image"]),
    ("shared_boot_prefix", "code", 0x00000000, 0x0000022E, "VERIFIED",
     ["byte-identical between VX1100.MPC and Sport.MPC through 0x22D"]),
    ("high_address_operand_0x800004", "peripheral", 0x00800004, 0x00800008, "CANDIDATE",
     ["literal operand observed in reset/init code; role unverified"]),
    ("high_address_operand_0x807F54", "peripheral", 0x00807F54, 0x00807F58, "CANDIDATE",
     ["literal operand observed in reset/init code; role unverified"]),
    ("high_address_operand_0x807FF4", "peripheral", 0x00807FF4, 0x00807FF8, "CANDIDATE",
     ["literal operand observed in reset/init code; role unverified"]),
    ("high_address_operand_0x807FF8", "peripheral", 0x00807FF8, 0x00807FFC, "CANDIDATE",
     ["literal operand observed in reset/init code; role unverified"]),
    ("high_address_operand_0x808000", "peripheral", 0x00808000, 0x00808004, "CANDIDATE",
     ["literal operand observed in reset/init code; role unverified"]),
    ("identifier_field_0x3FFFA", "data", 0x0003FFFA, 0x00040000, "IDENTIFIED",
     ["ASCII 'HAD187' in Sport.MPC; identifier field, not a vector"]),
    ("part_identifier_0x3FF64", "data", 0x0003FF64, 0x0003FF6E, "IDENTIFIED",
     ["ASCII '6BU8591A00' in Sport.MPC"]),
]


def seed_observed(db: Database, firmware: str) -> list[int]:
    record = _resolve_firmware(db, firmware)
    sha = record["sha256"].upper()
    if sha == "5675CD818B258300E1759BF1FC6DB008BEA6B342C7D9E85330051062463A70DC":
        seeds = OBSERVED_6BU
    elif sha == "F1ABD4C9AC6BBE2904F40CC0875AA76F662CAB4CD8FD21944C85234CBE6D0929":
        seeds = OBSERVED_6D3
    else:
        seeds = OBSERVED_6D3
    created: list[int] = []
    for name, rtype, start, end, conf, evidence in seeds:
        # Skip if an active hypothesis with the same name already exists.
        existing = db.execute(
            "SELECT id FROM memory_map_hypothesis WHERE firmware_id=? AND name=? AND status='active'",
            (record["id"], name),
        ).fetchone()
        if existing is not None:
            continue
        hid = add_hypothesis(
            db, firmware, name, rtype, start, end, confidence=conf,
            evidence=list(evidence), notes="seeded from observed analysis; not verified",
        )
        created.append(hid)
    db.log_event("INFO", "maps", "seeded observed hypotheses",
                 {"firmware_id": record["id"], "created": len(created)})
    return created
