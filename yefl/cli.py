"""CLI-first interface for YEFL."""
from __future__ import annotations

import argparse
import json
import logging
import shutil
import sys
import time
from pathlib import Path
from typing import Any

from .analysis import analyze_firmware, identify_architecture
from . import maps as maps_module
from . import simulation as simulation_module
from . import simulation_models as simulation_models_module
from . import faults as faults_module
from .binary import byte_histogram, compare_bytes, entropy, find_ascii_strings, find_utf16le_strings
from .corpus import (
    detect_revision_candidates,
    find_duplicates,
    generate_report,
    import_file,
    list_corpus,
    scan_corpus,
)
from .db import Database
from .environment import inspect_environment, write_environment_report
from .formats import parse_firmware_file
from . import ghidra as ghidra_module
from .paths import DB_PATH, MODIFIED_DIR, PROJECT_ROOT, SOURCE_CORPUS, ensure_project_dirs
from .util import json_dumps, sha256_file, utc_now

LOG = logging.getLogger("yefl")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="yefl",
        description="Yamaha ECU Firmware Lab - evidence-first firmware analysis (originals are immutable).",
    )
    parser.add_argument("--db", default=str(DB_PATH), help="SQLite database path")
    parser.add_argument("--json", action="store_true", help="emit JSON instead of human-readable text")
    parser.add_argument("--verbose", action="store_true", help="enable debug logging")
    parser.add_argument("--log-file", help="append log messages to this file")
    subparsers = parser.add_subparsers(dest="command", required=True)

    env_parser = subparsers.add_parser("environment", help="inspect the local environment")
    env_sub = env_parser.add_subparsers(dest="environment_command", required=True)
    env_inspect = env_sub.add_parser("inspect", help="report OS, CPU, RAM, disk and tools")
    env_inspect.add_argument("--write", action="store_true", help="write ENVIRONMENT_REPORT.md")
    env_inspect.set_defaults(func=cmd_environment_inspect)

    corpus_parser = subparsers.add_parser("corpus", help="firmware corpus management")
    corpus_sub = corpus_parser.add_subparsers(dest="corpus_command", required=True)
    corpus_scan = corpus_sub.add_parser("scan", help="index files without copying or modifying them")
    corpus_scan.add_argument("--root", default=str(SOURCE_CORPUS), help="corpus root (read-only)")
    corpus_scan.add_argument("--write-report", action="store_true")
    corpus_scan.set_defaults(func=cmd_corpus_scan)
    corpus_list = corpus_sub.add_parser("list", help="list catalogued firmware")
    corpus_list.add_argument("--format")
    corpus_list.set_defaults(func=cmd_corpus_list)
    corpus_dupes = corpus_sub.add_parser("duplicates", help="show exact duplicate groups")
    corpus_dupes.set_defaults(func=cmd_corpus_duplicates)
    corpus_revisions = corpus_sub.add_parser("compare-revisions", help="run revision heuristics")
    corpus_revisions.set_defaults(func=cmd_corpus_compare_revisions)

    firmware_parser = subparsers.add_parser("firmware", help="firmware inspection and safe derivatives")
    firmware_sub = firmware_parser.add_subparsers(dest="firmware_command", required=True)
    import_cmd = firmware_sub.add_parser("import", help="catalogue a file by reference")
    import_cmd.add_argument("path")
    import_cmd.set_defaults(func=cmd_firmware_import)
    inspect_cmd = firmware_sub.add_parser("inspect", help="inspect a firmware record")
    inspect_cmd.add_argument("firmware")
    inspect_cmd.set_defaults(func=cmd_firmware_inspect)
    analyze_cmd = firmware_sub.add_parser("analyze", help="run read-only binary analysis")
    analyze_cmd.add_argument("firmware")
    analyze_cmd.set_defaults(func=cmd_firmware_analyze)
    compare_cmd = firmware_sub.add_parser("compare", help="bytewise compare two firmware records")
    compare_cmd.add_argument("firmware_a")
    compare_cmd.add_argument("firmware_b")
    compare_cmd.set_defaults(func=cmd_firmware_compare)
    patch_cmd = firmware_sub.add_parser("patch", help="create a patched working copy (never edits original)")
    patch_cmd.add_argument("firmware")
    patch_cmd.add_argument("--offset", required=True, help="file offset, decimal or 0x-prefixed")
    patch_cmd.add_argument("--bytes", required=True, help="hex bytes to write, e.g. 90 90 or 9090")
    patch_cmd.add_argument("--output", help="output path (default: workspace/modified)")
    patch_cmd.add_argument("--description", default="")
    patch_cmd.add_argument("--dry-run", action="store_true")
    patch_cmd.set_defaults(func=cmd_firmware_patch)
    derivatives_cmd = firmware_sub.add_parser("derivatives", help="list derived working copies")
    derivatives_cmd.add_argument("firmware", nargs="?")
    derivatives_cmd.set_defaults(func=cmd_firmware_derivatives)
    restore_cmd = firmware_sub.add_parser("restore", help="restore a previously saved derivative to a working copy")
    restore_cmd.add_argument("derivative_id")
    restore_cmd.add_argument("--output")
    restore_cmd.set_defaults(func=cmd_firmware_restore)

    arch_parser = subparsers.add_parser("architecture", help="architecture hypotheses")
    arch_sub = arch_parser.add_subparsers(dest="architecture_command", required=True)
    identify_cmd = arch_sub.add_parser("identify", help="report evidence and confidence, never a verified MCU claim")
    identify_cmd.add_argument("firmware")
    identify_cmd.set_defaults(func=cmd_architecture_identify)

    maps_parser = subparsers.add_parser("maps", help="versioned memory-map hypotheses (never verified facts)")
    maps_sub = maps_parser.add_subparsers(dest="maps_command", required=True)
    maps_add = maps_sub.add_parser("add", help="add a memory-map hypothesis")
    maps_add.add_argument("firmware")
    maps_add.add_argument("--name", required=True)
    maps_add.add_argument("--type", required=True, dest="region_type",
                          help="rom|code|vector|ram|peripheral|calibration|data|unknown")
    maps_add.add_argument("--start", required=True, type=lambda v: int(v, 0), help="start address (decimal or 0x)")
    maps_add.add_argument("--end", required=True, type=lambda v: int(v, 0), help="end address exclusive (decimal or 0x)")
    maps_add.add_argument("--confidence", default="UNKNOWN")
    maps_add.add_argument("--evidence", action="append", default=[], help="evidence string (repeatable)")
    maps_add.add_argument("--competing", action="append", default=[], help="competing hypothesis (repeatable)")
    maps_add.add_argument("--notes", default="")
    maps_add.set_defaults(func=cmd_maps_add)
    maps_list = maps_sub.add_parser("list", help="list memory-map hypotheses")
    maps_list.add_argument("--firmware")
    maps_list.add_argument("--type", dest="region_type")
    maps_list.add_argument("--status")
    maps_list.add_argument("--confidence")
    maps_list.set_defaults(func=cmd_maps_list)
    maps_show = maps_sub.add_parser("show", help="show one hypothesis with revision chain")
    maps_show.add_argument("id", type=int)
    maps_show.set_defaults(func=cmd_maps_show)
    maps_revise = maps_sub.add_parser("revise", help="create a new revision of a hypothesis")
    maps_revise.add_argument("id", type=int)
    maps_revise.add_argument("--name")
    maps_revise.add_argument("--type", dest="region_type")
    maps_revise.add_argument("--start", type=lambda v: int(v, 0))
    maps_revise.add_argument("--end", type=lambda v: int(v, 0))
    maps_revise.add_argument("--confidence")
    maps_revise.add_argument("--evidence", action="append", default=None)
    maps_revise.add_argument("--competing", action="append", default=None)
    maps_revise.add_argument("--notes")
    maps_revise.add_argument("--status")
    maps_revise.set_defaults(func=cmd_maps_revise)
    maps_reject = maps_sub.add_parser("reject", help="mark a hypothesis as rejected")
    maps_reject.add_argument("id", type=int)
    maps_reject.add_argument("--reason", default="")
    maps_reject.set_defaults(func=cmd_maps_reject)
    maps_seed = maps_sub.add_parser("seed", help="seed observed-address hypotheses for a firmware")
    maps_seed.add_argument("firmware")
    maps_seed.set_defaults(func=cmd_maps_seed)

    simulate_parser = subparsers.add_parser("simulate", help="model-based simulation interface (no firmware execution)")
    simulate_sub = simulate_parser.add_subparsers(dest="simulate_command", required=True)
    simulate_describe = simulate_sub.add_parser("describe", help="print the simulation interface contract")
    simulate_describe.set_defaults(func=cmd_simulate_describe)
    simulate_list = simulate_sub.add_parser("list", help="list available simulation models")
    simulate_list.set_defaults(func=cmd_simulate_list)
    simulate_run = simulate_sub.add_parser("run", help="run a simulation model on an input JSON")
    simulate_run.add_argument("model")
    simulate_run.add_argument("input")
    simulate_run.add_argument("--output", help="write output JSON to this path")
    simulate_run.set_defaults(func=cmd_simulate_run)
    simulate_fault = simulate_sub.add_parser("fault", help="apply a deterministic fault to a value")
    simulate_fault.add_argument("--type", required=True, dest="fault_type")
    simulate_fault.add_argument("--target", default="signal")
    simulate_fault.add_argument("--value", type=float, required=True)
    simulate_fault.add_argument("--unit", default="")
    simulate_fault.add_argument("--param", action="append", default=[], help="key=value parameter (repeatable)")
    simulate_fault.set_defaults(func=cmd_simulate_fault)
    simulate_validate = simulate_sub.add_parser("validate", help="validate a simulation input JSON against a model")
    simulate_validate.add_argument("model", help="model id")
    simulate_validate.add_argument("input", help="path to simulation input JSON")
    simulate_validate.set_defaults(func=cmd_simulate_validate)

    ghidra_parser = subparsers.add_parser("ghidra", help="Ghidra integration (explicit processor required)")
    ghidra_sub = ghidra_parser.add_subparsers(dest="ghidra_command", required=True)
    ghidra_status = ghidra_sub.add_parser("status", help="inspect Ghidra installation and processor modules")
    ghidra_status.set_defaults(func=cmd_ghidra_status)
    ghidra_analyze = ghidra_sub.add_parser("analyze", help="run headless analysis with an explicit processor")
    ghidra_analyze.add_argument("firmware")
    ghidra_analyze.add_argument("--processor", required=True, help="Ghidra language ID, e.g. m32r:2:default")
    ghidra_analyze.add_argument("--base", default="0x0", help="loader base address")
    ghidra_analyze.add_argument("--target", action="append", default=[], dest="targets",
                                help="explicit address to disassemble (repeatable)")
    ghidra_analyze.add_argument("--use-vector-targets", action="store_true",
                                help="also disassemble plausible vector-table targets from stored analysis")
    ghidra_analyze.add_argument("--acknowledge-unverified", action="store_true",
                                help="explicitly allow an unverified processor hypothesis")
    ghidra_analyze.set_defaults(func=cmd_ghidra_analyze)
    ghidra_verify = ghidra_sub.add_parser("verify-synthetic",
                                          help="verify the headless pipeline on a documented synthetic fixture")
    ghidra_verify.set_defaults(func=cmd_ghidra_verify_synthetic)
    ghidra_verify_m32r = ghidra_sub.add_parser(
        "verify-m32r",
        help="decode documented M32R bytes with the isolated community processor module",
    )
    ghidra_verify_m32r.set_defaults(func=cmd_ghidra_verify_m32r)

    binary_parser = subparsers.add_parser("binary", help="generic binary utilities")
    binary_sub = binary_parser.add_subparsers(dest="binary_command", required=True)
    entropy_cmd = binary_sub.add_parser("entropy", help="Shannon entropy and byte histogram")
    entropy_cmd.add_argument("path")
    entropy_cmd.set_defaults(func=cmd_binary_entropy)
    strings_cmd = binary_sub.add_parser("strings", help="ASCII and UTF-16LE strings with raw file offsets")
    strings_cmd.add_argument("path")
    strings_cmd.add_argument("--limit", type=int, default=100)
    strings_cmd.set_defaults(func=cmd_binary_strings)
    parse_cmd = binary_sub.add_parser("parse-format", help="parse BIN, Intel HEX or S-record")
    parse_cmd.add_argument("path")
    parse_cmd.add_argument("--format")
    parse_cmd.set_defaults(func=cmd_binary_parse_format)

    report_parser = subparsers.add_parser("report", help="generate reports")
    report_sub = report_parser.add_subparsers(dest="report_command", required=True)
    report_generate = report_sub.add_parser("generate", help="write corpus and environment reports")
    report_generate.add_argument("--include-environment", action="store_true")
    report_generate.set_defaults(func=cmd_report_generate)

    status_cmd = subparsers.add_parser("project", help="project status")
    status_sub = status_parser = status_cmd.add_subparsers(dest="project_command", required=True)
    status_parser.add_parser("status", help="summarize current project state").set_defaults(func=cmd_project_status)

    native_parser = subparsers.add_parser("native", help="experimental native M32R execution lab")
    native_sub = native_parser.add_subparsers(dest="native_command", required=True)
    native_info = native_sub.add_parser("info", help="describe the native execution lab")
    native_info.set_defaults(func=cmd_native_info)
    native_run = native_sub.add_parser("run", help="run experimental startup execution")
    native_run.add_argument("--firmware-path", required=True, help="path to firmware image")
    native_run.add_argument("--limit", type=int, default=200)
    native_run.add_argument("--policy", default="stop", choices=["stop", "return_zero", "return_configured"])
    native_run.add_argument("--trace-out", help="write JSON trace to this path")
    native_run.set_defaults(func=cmd_native_run)
    native_validate = native_sub.add_parser("validate", help="report CPU validation coverage")
    native_validate.set_defaults(func=cmd_native_validate)

    func_parser = subparsers.add_parser("functions", help="firmware function classification")
    func_sub = func_parser.add_subparsers(dest="functions_command", required=True)
    func_classify = func_sub.add_parser("classify", help="classify functions for a firmware")
    func_classify.add_argument("--firmware-id", required=True)
    func_classify.set_defaults(func=cmd_functions_classify)

    aux_parser = subparsers.add_parser("auxiliary", help="auxiliary 81984-byte dump analysis")
    aux_sub = aux_parser.add_subparsers(dest="aux_command", required=True)
    aux_info = aux_sub.add_parser("info", help="identify and hash an auxiliary dump")
    aux_info.add_argument("path")
    aux_info.set_defaults(func=cmd_aux_info)
    aux_compare = aux_sub.add_parser("compare", help="compare two auxiliary dumps")
    aux_compare.add_argument("path_a")
    aux_compare.add_argument("path_b")
    aux_compare.set_defaults(func=cmd_aux_compare)
    aux_entropy = aux_sub.add_parser("entropy", help="entropy + sliding window")
    aux_entropy.add_argument("path")
    aux_entropy.add_argument("--window", type=int, default=256)
    aux_entropy.set_defaults(func=cmd_aux_entropy)
    aux_regions = aux_sub.add_parser("regions", help="boundary + structure scan")
    aux_regions.add_argument("path")
    aux_regions.set_defaults(func=cmd_aux_regions)
    aux_correlate = aux_sub.add_parser("correlate", help="correlate auxiliary dump with firmware")
    aux_correlate.add_argument("aux_path")
    aux_correlate.add_argument("fw_path")
    aux_correlate.set_defaults(func=cmd_aux_correlate)
    aux_verify = aux_sub.add_parser("verify", help="reproduce Phase 7 verification")
    aux_verify.add_argument("path_a")
    aux_verify.add_argument("path_b")
    aux_verify.set_defaults(func=cmd_aux_verify)
    aux_stats = aux_sub.add_parser("statistics", help="statistical analysis of a dump")
    aux_stats.add_argument("path")
    aux_stats.set_defaults(func=cmd_aux_statistics)
    aux_region = aux_sub.add_parser("region", help="characterize a byte region")
    aux_region.add_argument("path")
    aux_region.add_argument("start", type=lambda x: int(x, 0))
    aux_region.add_argument("end", type=lambda x: int(x, 0))
    aux_region.set_defaults(func=cmd_aux_region)
    aux_crypto = aux_sub.add_parser("crypto-scan", help="experimental transformation scan")
    aux_crypto.add_argument("path")
    aux_crypto.add_argument("start", type=lambda x: int(x, 0))
    aux_crypto.add_argument("end", type=lambda x: int(x, 0))
    aux_crypto.set_defaults(func=cmd_aux_crypto)
    aux_series = aux_sub.add_parser("compare-series", help="stability across multiple acquisitions")
    aux_series.add_argument("paths", nargs="+")
    aux_series.add_argument("--block-size", type=int, default=256)
    aux_series.set_defaults(func=cmd_aux_compare_series)
    aux_rh = aux_sub.add_parser("region-history", help="region behavior across acquisitions")
    aux_rh.add_argument("paths", nargs="+")
    aux_rh.add_argument("start", type=lambda x: int(x, 0))
    aux_rh.add_argument("end", type=lambda x: int(x, 0))
    aux_rh.set_defaults(func=cmd_aux_region_history)

    wb_parser = subparsers.add_parser("workbench", help="launch the YEFL Workbench desktop GUI")
    wb_parser.add_argument("db", nargs="?", help="optional database path (default: project db)")
    wb_parser.set_defaults(func=cmd_workbench)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    ensure_project_dirs()
    logging.basicConfig(
        level=logging.DEBUG if args.verbose else logging.INFO,
        format="%(asctime)s %(levelname)s %(name)s: %(message)s",
    )
    if args.log_file:
        handler = logging.FileHandler(args.log_file, encoding="utf-8")
        handler.setFormatter(logging.Formatter("%(asctime)s %(levelname)s %(name)s: %(message)s"))
        LOG.addHandler(handler)

    db = Database(args.db)
    try:
        result = args.func(args, db)
        emit(result, args.json)
        return 0
    except Exception as exc:
        LOG.exception("command failed")
        error = {"ok": False, "error_type": type(exc).__name__, "error": str(exc)}
        if args.json:
            print(json_dumps(error))
        else:
            print(f"ERROR [{error['error_type']}]: {exc}", file=sys.stderr)
        return 1
    finally:
        db.close()


def emit(payload: Any, as_json: bool) -> None:
    if as_json:
        print(json_dumps(_json_safe(payload)))
    else:
        print_human(payload)


def _json_safe(value: Any) -> Any:
    if isinstance(value, Path):
        return str(value)
    if isinstance(value, dict):
        return {str(key): _json_safe(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_json_safe(item) for item in value]
    return value


def print_human(value: Any, *, indent: int = 0) -> None:
    prefix = " " * indent
    if isinstance(value, dict):
        for key, item in value.items():
            if isinstance(item, (dict, list)) and item:
                print(f"{prefix}{key}:")
                print_human(item, indent=indent + 2)
            elif isinstance(item, (dict, list)):
                print(f"{prefix}{key}: []" if isinstance(item, list) else f"{prefix}{key}: {{}}")
            else:
                print(f"{prefix}{key}: {item}")
    elif isinstance(value, list):
        for index, item in enumerate(value, start=1):
            if isinstance(item, dict):
                print(f"{prefix}[{index}]")
                print_human(item, indent=indent + 2)
            else:
                print(f"{prefix}- {item}")
    else:
        print(f"{prefix}{value}")


def _resolve_firmware(db: Database, reference: str):
    record = db.get_firmware(reference)
    if record is not None:
        return record
    path = Path(reference)
    if path.is_file():
        digest = sha256_file(path)
        record = db.get_firmware_by_hash(digest)
        if record is not None:
            return record
    raise KeyError(f"unknown firmware reference: {reference}")


def _read_record_bytes(record: Any) -> tuple[Path, bytes]:
    for candidate in json.loads(record["original_paths"]):
        path = Path(candidate)
        if path.is_file():
            return path, path.read_bytes()
    raise FileNotFoundError(f"no readable original path for {record['id']}")


def _short_analysis(record: dict[str, Any]) -> dict[str, Any]:
    basic = record.get("analysis", {}).get("basic", {})
    return {
        "entropy_shannon": basic.get("entropy_shannon"),
        "ascii_string_count": len(basic.get("ascii_strings", [])),
        "repeated_quadgrams": basic.get("repeated_quadgrams", [])[:3],
        "longest_run": basic.get("longest_run"),
    }


def cmd_environment_inspect(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    report = inspect_environment()
    if args.write:
        report["report_paths"] = write_environment_report(report)
        db.log_event("INFO", "environment", "wrote environment report", report["report_paths"])
    return report


def cmd_corpus_scan(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    result = scan_corpus(args.root, db)
    if args.write_report:
        environment = inspect_environment()
        result["report_paths"] = generate_report(db, environment)
    return result


def cmd_corpus_list(args: argparse.Namespace, db: Database) -> list[dict[str, Any]]:
    return list_corpus(db) if not args.format else [
        record for record in list_corpus(db) if record["format"] == args.format
    ]


def cmd_corpus_duplicates(args: argparse.Namespace, db: Database) -> list[dict[str, Any]]:
    return find_duplicates(db)


def cmd_corpus_compare_revisions(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    relations = detect_revision_candidates(db)
    return {"relations": relations, "count": len(relations)}


def cmd_firmware_import(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    return import_file(args.path, db)


def cmd_firmware_inspect(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    record = _resolve_firmware(db, args.firmware)
    output = dict(record)
    output["analysis_summary"] = _short_analysis(output)
    return output


def cmd_firmware_analyze(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    result = analyze_firmware(args.firmware, db)
    return {
        "firmware_id": result["firmware_id"],
        "source_path": result["source_path"],
        "basic": {
            key: value for key, value in result["basic"].items()
            if key not in {"first_256_hexdump", "ascii_strings", "utf16le_strings"}
        },
        "ascii_strings_sample": result["basic"]["ascii_strings"][:5],
        "utf16le_strings_sample": result["basic"]["utf16le_strings"][:3],
        "vector_best": {
            key: value for key, value in result["vector_table"]["best"].items() if key != "entries"
        },
        "regions_summary": result["regions_summary"],
    }


def cmd_firmware_compare(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    left = _resolve_firmware(db, args.firmware_a)
    right = _resolve_firmware(db, args.firmware_b)
    _, left_data = _read_record_bytes(left)
    _, right_data = _read_record_bytes(right)
    return {
        "firmware_a": left["id"],
        "firmware_b": right["id"],
        "sha256_a": left["sha256"],
        "sha256_b": right["sha256"],
        **compare_bytes(left_data, right_data, max_regions=64),
    }


def cmd_firmware_patch(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    record = _resolve_firmware(db, args.firmware)
    source_path, data = _read_record_bytes(record)
    try:
        offset = int(args.offset, 0)
    except ValueError as exc:
        raise ValueError(f"invalid --offset {args.offset!r}") from exc
    try:
        patch = bytes.fromhex(args.bytes.replace(" ", "").replace(",", ""))
    except ValueError as exc:
        raise ValueError(f"invalid --bytes {args.bytes!r}") from exc
    if offset < 0 or offset + len(patch) > len(data):
        raise ValueError(f"patch range {offset:#x}..{offset + len(patch):#x} exceeds file size {len(data)}")
    modified = bytearray(data)
    modified[offset:offset + len(patch)] = patch
    result: dict[str, Any] = {
        "ok": True,
        "firmware_id": record["id"],
        "parent_sha256": record["sha256"],
        "source_path": str(source_path),
        "offset": offset,
        "patch_hex": patch.hex().upper(),
        "dry_run": args.dry_run,
    }
    if args.dry_run:
        result["resulting_sha256"] = sha256_bytes_local(bytes(modified))
        return result
    output = Path(args.output) if args.output else MODIFIED_DIR / f"{record['id']}_patch_{offset:X}_{int(time.time())}.bin"
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_bytes(modified)
    derived_sha = sha256_file(output)
    history = [{"action": "patch", "offset": offset, "bytes": patch.hex().upper(), "timestamp": utc_now()}]
    derivative_id = db.add_derivative(
        parent_firmware_id=record["id"],
        parent_sha256=record["sha256"],
        derived_path=output,
        derived_sha256=derived_sha,
        description=args.description or f"patch at {offset:#x}",
        history=history,
    )
    db.log_event("INFO", "firmware", "created patched working copy",
                 {"derivative_id": derivative_id, "output": str(output)})
    result.update({"derivative_id": derivative_id, "output": str(output), "derived_sha256": derived_sha})
    return result


def sha256_bytes_local(data: bytes) -> str:
    import hashlib

    return hashlib.sha256(data).hexdigest()


def cmd_firmware_derivatives(args: argparse.Namespace, db: Database) -> list[dict[str, Any]]:
    rows = db.list_derivatives(args.firmware)
    return [{key: value for key, value in dict(row).items() if key != "history"} | {"history": json.loads(row["history"])}
            for row in rows]


def cmd_firmware_restore(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    derivative = db.get_derivative(args.derivative_id)
    if derivative is None:
        raise KeyError(f"unknown derivative id: {args.derivative_id}")
    source = Path(derivative["derived_path"])
    if not source.is_file():
        raise FileNotFoundError(f"derivative file missing: {source}")
    output = Path(args.output) if args.output else MODIFIED_DIR / f"restored_{derivative['id']}_{source.name}"
    output = output.resolve()
    output.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(source, output)
    db.log_event("INFO", "firmware", "restored derivative to a new working copy",
                 {"derivative_id": args.derivative_id, "output": str(output)})
    return {
        "ok": True,
        "derivative_id": args.derivative_id,
        "source": str(source),
        "output": str(output),
        "sha256": sha256_file(output),
        "parent_sha256": derivative["parent_sha256"],
    }


def cmd_architecture_identify(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    return identify_architecture(args.firmware, db)


def cmd_maps_add(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    hid = maps_module.add_hypothesis(
        db, args.firmware, args.name, args.region_type, args.start, args.end,
        confidence=args.confidence, evidence=args.evidence, competing=args.competing, notes=args.notes,
    )
    return maps_module.get_hypothesis(db, hid)


def cmd_maps_list(args: argparse.Namespace, db: Database) -> list[dict[str, Any]]:
    return maps_module.list_hypotheses(
        db, firmware=args.firmware, region_type=args.region_type,
        status=args.status, confidence=args.confidence,
    )


def cmd_maps_show(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    hyp = maps_module.get_hypothesis(db, args.id)
    if hyp is None:
        raise KeyError(f"unknown hypothesis id: {args.id}")
    chain = []
    cur = hyp
    seen = set()
    while cur is not None and cur["id"] not in seen:
        seen.add(cur["id"])
        chain.append(cur)
        if cur["parent_id"] is None:
            break
        cur = maps_module.get_hypothesis(db, cur["parent_id"])
    return {"hypothesis": hyp, "revision_chain": chain}


def cmd_maps_revise(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    new_id = maps_module.revise_hypothesis(
        db, args.id, name=args.name, region_type=args.region_type,
        start=args.start, end=args.end, confidence=args.confidence,
        evidence=args.evidence, competing=args.competing, notes=args.notes, status=args.status,
    )
    return maps_module.get_hypothesis(db, new_id)


def cmd_maps_reject(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    maps_module.reject_hypothesis(db, args.id, args.reason)
    return maps_module.get_hypothesis(db, args.id)


def cmd_maps_seed(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    created = maps_module.seed_observed(db, args.firmware)
    return {"firmware": args.firmware, "created": created, "count": len(created)}


def cmd_simulate_describe(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    return {
        "boundary": simulation_module.BOUNDARY_STATEMENT,
        "models": [
            {"model_id": m.model_id, "description": m.description,
             "required_signals": list(m.required_signals),
             "required_calibration": list(m.required_calibration)}
            for m in simulation_models_module.MODEL_REGISTRY.values()
        ],
        "note": "No firmware is executed. Models consume named signals and calibration tables only.",
    }


def cmd_simulate_list(args: argparse.Namespace, db: Database) -> list[dict[str, Any]]:
    return [
        {"model_id": m.model_id, "description": m.description,
         "required_signals": list(m.required_signals)}
        for m in simulation_models_module.MODEL_REGISTRY.values()
    ]


def cmd_simulate_run(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    inp = simulation_module.load_input(args.input)
    out = simulation_models_module.run_model(args.model, inp)
    result = out.to_dict()
    if args.output:
        Path(args.output).write_text(json.dumps(result, indent=2), encoding="utf-8")
    return result


def cmd_simulate_fault(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    params = {}
    for kv in args.param:
        key, _, value = kv.partition("=")
        try:
            params[key] = float(value)
        except ValueError:
            params[key] = value
    fault = faults_module.Fault(faults_module.FaultType(args.fault_type), args.target, params)
    result = faults_module.apply_fault(fault, args.value, args.unit)
    return result.to_dict()


def cmd_simulate_validate(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    inp = simulation_module.load_input(args.input)
    # Minimal built-in model registry: only the interface is defined here.
    model = simulation_module.SimulationModel()
    model.model_id = args.model
    return simulation_module.validate_input(model, inp)


def cmd_ghidra_status(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    result = ghidra_module.status()
    db.log_event("INFO", "ghidra", "inspected local Ghidra installation",
                 {"installed": result["installed"], "version": result.get("version")})
    return result


def cmd_ghidra_analyze(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    return ghidra_module.analyze_firmware(
        args.firmware,
        db,
        processor=args.processor,
        base_address=args.base,
        acknowledge_unverified=args.acknowledge_unverified,
        targets=args.targets,
        use_vector_targets=args.use_vector_targets,
    )


def cmd_ghidra_verify_synthetic(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    result = ghidra_module.verify_synthetic()
    db.log_event("INFO", "ghidra", "verified headless pipeline on synthetic fixture",
                 {"pipeline_ok": result["pipeline_ok"], "output_json": result["output_json"]})
    return result


def cmd_ghidra_verify_m32r(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    result = ghidra_module.verify_m32r_synthetic()
    db.log_event("INFO", "ghidra", "verified isolated M32R module on synthetic fixture",
                 {"all_expected_matched": result["all_expected_matched"],
                  "output_json": result["output_json"]})
    return result


def cmd_binary_entropy(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    path = Path(args.path)
    data = path.read_bytes()
    return {
        "path": str(path),
        "size": len(data),
        "sha256": sha256_file(path),
        "entropy_shannon": round(entropy(data), 6),
        "byte_histogram_top_16": byte_histogram(data, 16),
    }


def cmd_binary_strings(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    path = Path(args.path)
    data = path.read_bytes()
    return {
        "path": str(path),
        "ascii": find_ascii_strings(data, limit=args.limit),
        "utf16le": find_utf16le_strings(data, limit=args.limit),
    }


def cmd_binary_parse_format(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    image = parse_firmware_file(args.path, args.format)
    span = image.address_span
    return {
        "path": str(args.path),
        "format": image.fmt,
        "segments": len(image.segments),
        "data_length": image.data_length,
        "address_span": None if span is None else {"min": span[0], "max": span[1]},
        "entrypoint": image.entrypoint,
        "metadata": image.metadata,
        "note": "Addresses are CPU-address candidates from the container, not raw file offsets.",
    }


def cmd_report_generate(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    environment = inspect_environment() if args.include_environment else None
    paths = generate_report(db, environment)
    return {"ok": True, "paths": paths}


def cmd_project_status(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    firmware_rows = db.list_firmware()
    return {
        "project_root": str(PROJECT_ROOT),
        "database": str(db.path),
        "firmware_records": len(firmware_rows),
        "analyzed": sum(1 for row in firmware_rows if row["analysis_status"] == "ANALYZED"),
        "derivatives": len(db.list_derivatives()),
        "relations": len(db.list_relations()),
        "implemented_cli_groups": [
            "environment", "corpus", "firmware", "architecture", "ghidra", "binary", "report", "project",
        ],
        "planned_groups": ["maps", "emulator", "simulation", "debugger"],
        "timestamp_utc": utc_now(),
    }

def cmd_workbench(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .workbench.main_window import main as wb_main
    db_path = args.db if args.db else str(db.path)
    db.close()
    rc = wb_main([sys.argv[0], db_path])
    return {"exit_code": rc}


def cmd_native_info(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    return {
        "component": "Native Execution Lab",
        "status": "experimental",
        "cpu": "M32R (IDENTIFIED family, exact MCU UNKNOWN)",
        "endianness": "big",
        "unknown_memory_policy": "stop by default",
        "note": "Memory map, reset behaviour and peripherals are not verified.",
    }


def cmd_native_run(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .native.loader import load_firmware
    from .native.session import NativeSession
    img = load_firmware(args.firmware_path)
    sess = NativeSession(img, unknown_policy=args.policy, max_instructions=args.limit)
    rep = sess.run()
    if args.trace_out:
        sess.export_trace(args.trace_out)
    return rep


def cmd_native_validate(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    return {
        "supported_instructions": "see yefl/native/decoder.py",
        "status": "experimental",
        "tests": "tests/test_native.py",
    }


def cmd_functions_classify(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .core import Project
    from .function_analysis import build_inventory
    p = Project(db.path)
    try:
        inv = build_inventory(p, args.firmware_id)
        from collections import Counter
        counts = Counter(i["classification"] for i in inv)
        return {"firmware_id": args.firmware_id, "total": len(inv),
                "counts": dict(counts),
                "sample": inv[:10]}
    finally:
        p.close()


def cmd_aux_info(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .auxiliary import load, boundary_analysis, entropy, candidate_strings, compression_scan
    a = load(args.path)
    return {
        "path": a["path"], "size": a["size"], "sha256": a["sha256"],
        "entropy": round(entropy(a["data"]), 4),
        "boundary": boundary_analysis(a["data"]),
        "strings": len(candidate_strings(a["data"])),
        "compression_signatures": compression_scan(a["data"]),
    }


def cmd_aux_compare(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .auxiliary import load, compare, entropy
    a = load(args.path_a); b = load(args.path_b)
    return {
        "a": {"path": a["path"], "sha256": a["sha256"], "size": a["size"]},
        "b": {"path": b["path"], "sha256": b["sha256"], "size": b["size"]},
        "comparison": compare(a["data"], b["data"]),
        "entropy_a": round(entropy(a["data"]), 4),
        "entropy_b": round(entropy(b["data"]), 4),
    }


def cmd_aux_entropy(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .auxiliary import load, sliding_entropy
    a = load(args.path)
    return {"path": a["path"], "window_entropy": sliding_entropy(a["data"], args.window)}


def cmd_aux_regions(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .auxiliary import load, boundary_analysis, candidate_strings, compression_scan
    a = load(args.path)
    return {
        "boundary": boundary_analysis(a["data"]),
        "strings": candidate_strings(a["data"])[:50],
        "compression_signatures": compression_scan(a["data"]),
    }


def cmd_aux_correlate(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .auxiliary import load, correlate
    aux = load(args.aux_path); fw = load(args.fw_path)
    return {"matches": correlate(fw["data"], aux["data"])}


def cmd_aux_verify(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .auxiliary import verify
    return verify(args.path_a, args.path_b)


def cmd_aux_statistics(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .auxiliary import load, statistics
    a = load(args.path)
    return {"path": a["path"], "sha256": a["sha256"], "statistics": statistics(a["data"])}


def cmd_aux_region(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .auxiliary import load, characterize_region
    a = load(args.path)
    return {"path": a["path"], "region": characterize_region(a["data"], args.start, args.end)}


def cmd_aux_crypto(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .auxiliary import load
    from .crypto_analysis import xor_single_byte, try_transformations
    a = load(args.path)
    chunk = a["data"][args.start:args.end+1]
    return {
        "path": a["path"],
        "region": [args.start, args.end],
        "xor_single_byte_top": xor_single_byte(chunk)[:5],
        "transformations": try_transformations(chunk),
    }


def cmd_aux_compare_series(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .auxiliary import load, compare_series
    acqs = []
    for p in args.paths:
        a = load(p)
        acqs.append({"path": a["path"], "sha256": a["sha256"], "data": a["data"]})
    return compare_series(acqs, block_size=args.block_size)


def cmd_aux_region_history(args: argparse.Namespace, db: Database) -> dict[str, Any]:
    from .auxiliary import load, region_history
    acqs = []
    for p in args.paths:
        a = load(p)
        acqs.append({"path": a["path"], "sha256": a["sha256"], "data": a["data"]})
    return region_history(acqs, args.start, args.end)

