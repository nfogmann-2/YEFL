"""Ghidra integration with explicit, unverified-analysis boundaries."""
from __future__ import annotations

import json
import re
import subprocess
import time
from pathlib import Path
from typing import Any

from .db import Database
from .paths import PROJECT_ROOT, REPORTS_DIR, SYNTHETIC_DIR, WORKSPACE_DIR
from .util import sha256_file, utc_now

VERSION_PATTERN = re.compile(r"ghidra_(\d+\.\d+\.\d+(?:\.\d+)?)", re.IGNORECASE)

# Community module provenance is recorded in research/M32R_SLEIGH_PROVENANCE.md.
# This is a tool id, not an architecture claim about any Yamaha ECU.
M32R_LANGUAGE_ID = "m32r:2:default"
M32R_EXPECTED_INSTRUCTIONS = [
    {"address": "00000000", "length": 2, "mnemonic": "NOP", "text": "NOP"},
    {"address": "00000002", "length": 2, "mnemonic": "ADD", "text": "ADD R0,R1"},
    {"address": "00000004", "length": 2, "mnemonic": "ADDI", "text": "ADDI R0,#0x10"},
    {"address": "00000006", "length": 4, "mnemonic": "LD24", "text": "LD24 R0,#0x100"},
    {"address": "0000000a", "length": 2, "mnemonic": "JMP", "text": "JMP R0"},
]


def find_install() -> Path | None:
    candidates: list[Path] = []
    bundled = PROJECT_ROOT / "tools" / "ghidra"
    if bundled.is_dir():
        candidates.extend(sorted((item for item in bundled.iterdir() if item.is_dir()), reverse=True))
    for raw in (r"C:\Program Files\Ghidra", r"C:\Ghidra", Path.home() / "ghidra"):
        path = Path(raw)
        if path.is_dir():
            candidates.append(path)
            candidates.extend(sorted((item for item in path.iterdir() if item.is_dir()), reverse=True))
    for candidate in candidates:
        if (candidate / "support" / "analyzeHeadless.bat").is_file() or (candidate / "support" / "analyzeHeadless").is_file():
            return candidate
    return None


def headless_path(install: Path) -> Path:
    windows = install / "support" / "analyzeHeadless.bat"
    if windows.is_file():
        return windows
    return install / "support" / "analyzeHeadless"


def processors(install: Path) -> list[str]:
    processor_dir = install / "Ghidra" / "Processors"
    if not processor_dir.is_dir():
        return []
    return sorted(item.name for item in processor_dir.iterdir() if item.is_dir())


def java_version() -> str:
    try:
        completed = subprocess.run(["java", "-version"], capture_output=True, text=True,
                                   errors="replace", timeout=20, check=False)
        return (completed.stderr or completed.stdout).strip().splitlines()[0]
    except (OSError, subprocess.SubprocessError) as exc:
        return f"ERROR: {exc}"


def status() -> dict[str, Any]:
    install = find_install()
    if install is None:
        return {
            "installed": False,
            "install_path": None,
            "headless_available": False,
            "java": java_version(),
            "processors": [],
            "m32r_core_module": False,
            "m32r_experiment_module": False,
            "script_path": str(PROJECT_ROOT / "tools" / "ghidra_scripts"),
        }
    match = VERSION_PATTERN.search(install.name)
    available = processors(install)
    m32r_path = install / "Ghidra" / "Processors" / "M32R"
    m32r_junction = m32r_path.exists() and m32r_path.is_junction()
    return {
        "installed": True,
        "install_path": str(install),
        "version": match.group(1) if match else "UNKNOWN",
        "headless_path": str(headless_path(install)),
        "headless_available": headless_path(install).is_file(),
        "java": java_version(),
        "processors": available,
        # A junction into tools/experiments is not a bundled core processor.
        "m32r_core_module": "M32R" in available and not m32r_junction,
        "m32r_experiment_module": m32r_junction,
        "m32r_module_path": str(m32r_path) if m32r_path.exists() else None,
        "script_path": str(PROJECT_ROOT / "tools" / "ghidra_scripts"),
        "export_script": str(PROJECT_ROOT / "tools" / "ghidra_scripts" / "YEFL_ExportInventory.java"),
    }


def run_headless(
    source: Path,
    *,
    processor: str,
    output_json: Path,
    base_address: str = "0x0",
    analysis_timeout: int = 120,
    project_name: str | None = None,
    targets: list[str] | None = None,
) -> dict[str, Any]:
    install = find_install()
    if install is None:
        raise RuntimeError("Ghidra installation not found")
    script = PROJECT_ROOT / "tools" / "ghidra_scripts" / "YEFL_ExportInventory.java"
    if not script.is_file():
        raise FileNotFoundError(f"missing Ghidra export script: {script}")
    project_root = WORKSPACE_DIR / "ghidra_projects"
    project_root.mkdir(parents=True, exist_ok=True)
    output_json.parent.mkdir(parents=True, exist_ok=True)
    name = project_name or ("YEFL_" + source.stem + "_" + str(int(time.time())))
    command = [
        str(headless_path(install)),
        str(project_root),
        name,
        "-import", str(source),
        "-processor", processor,
        "-loader", "BinaryLoader",
        "-loader-baseAddr", base_address,
        "-analysisTimeoutPerFile", str(analysis_timeout),
        "-scriptPath", str(PROJECT_ROOT / "tools" / "ghidra_scripts"),
        "-postScript", script.name, str(output_json),
        *[str(target) for target in (targets or [])],
        "-deleteProject",
    ]
    completed = subprocess.run(
        command, capture_output=True, text=True, errors="replace",
        timeout=analysis_timeout + 600, check=False,
    )
    if completed.returncode != 0:
        raise RuntimeError(
            f"Ghidra headless failed with exit {completed.returncode}\n"
            f"STDERR:\n{completed.stderr[-4000:]}\nSTDOUT:\n{completed.stdout[-4000:]}"
        )
    payload = json.loads(output_json.read_text(encoding="utf-8"))
    return {
        "ok": True,
        "source": str(source),
        "processor": processor,
        "base_address": base_address,
        "output_json": str(output_json),
        "schema": payload.get("schema"),
        "functions": len(payload.get("functions", [])),
        "symbols_sample": len(payload.get("symbols_sample", [])),
        "defined_data_sample": len(payload.get("defined_data_sample", [])),
        "instructions_sample": payload.get("instruction_count_sample", 0),
        "targeted_disassembly_count": len(payload.get("targeted_disassembly", [])),
        "stdout_tail": completed.stdout[-1000:],
    }


def vector_table_targets(db: Database, firmware_id: str, limit: int = 64) -> list[str]:
    """Return plausible vector entries that fall inside the raw image.

    The image is loaded at base address 0x0, so a decoded value can only be a
    useful disassembly target when it is also a valid raw-file offset. This
    deliberately rejects the 0xFF000000-based candidates produced by the
    heuristic's alternative base-address hypotheses.
    """
    analysis = db.latest_analysis(firmware_id, "vector_table")
    record = db.get_firmware(firmware_id)
    if analysis is None or record is None:
        return []
    image_size = int(record["size"])
    targets: list[str] = []
    for entry in analysis.get("best", {}).get("entries", []):
        if not entry.get("plausible"):
            continue
        raw_value = entry.get("decoded_value", "")
        try:
            value = int(str(raw_value), 0)
        except (TypeError, ValueError):
            continue
        if not 0 <= value < image_size:
            continue
        target = f"0x{value:X}"
        if target not in targets:
            targets.append(target)
        if len(targets) >= limit:
            break
    return targets


def analyze_firmware(
    firmware_id: str,
    db: Database,
    *,
    processor: str,
    base_address: str,
    acknowledge_unverified: bool,
    targets: list[str] | None = None,
    use_vector_targets: bool = False,
) -> dict[str, Any]:
    if not acknowledge_unverified:
        raise ValueError(
            "Refusing to run Ghidra with an explicit processor until the architecture is verified. "
            "Pass --acknowledge-unverified only for a deliberate experiment; results remain UNKNOWN."
        )
    record = db.get_firmware(firmware_id)
    if record is None:
        raise KeyError(f"unknown firmware id: {firmware_id}")
    source: Path | None = None
    for candidate in json.loads(record["original_paths"]):
        path = Path(candidate)
        if path.is_file():
            source = path
            break
    if source is None:
        raise FileNotFoundError(f"no readable original path for {firmware_id}")
    requested_targets = list(targets or [])
    if use_vector_targets:
        requested_targets.extend(
            target for target in vector_table_targets(db, firmware_id)
            if target not in requested_targets
        )
    output = REPORTS_DIR / f"ghidra_{firmware_id}_{int(time.time())}.json"
    result = run_headless(source, processor=processor, output_json=output, base_address=base_address,
                          project_name=f"YEFL_{firmware_id}_{int(time.time())}",
                          targets=requested_targets or None)
    payload = json.loads(output.read_text(encoding="utf-8"))
    payload["yefl_metadata"] = {
        "firmware_id": firmware_id,
        "source_sha256": sha256_file(source),
        "requested_processor": processor,
        "requested_base_address": base_address,
        "requested_targets": requested_targets,
        "target_source": "explicit+vector_table" if use_vector_targets else "explicit",
        "timestamp_utc": utc_now(),
        "confidence": "UNKNOWN",
        "statement": "Processor selection was user-supplied and is not independently verified.",
    }
    db.add_analysis(firmware_id, "ghidra_inventory", payload, confidence="UNKNOWN")
    result["firmware_id"] = firmware_id
    result["stored_analysis"] = "ghidra_inventory"
    return result


def verify_synthetic() -> dict[str, Any]:
    source = SYNTHETIC_DIR / "synthetic_vector_big_endian.bin"
    if not source.is_file():
        raise FileNotFoundError(f"synthetic fixture missing: {source}")
    output = REPORTS_DIR / "ghidra_inventory_synthetic.json"
    result = run_headless(source, processor="V850:LE:32:default", output_json=output,
                          project_name="YEFL_verify_synthetic")
    result["pipeline_ok"] = result.get("schema") == "yefl.ghidra.inventory.v1"
    result["statement"] = (
        "This verifies the Ghidra pipeline on a synthetic file only. "
        "It does not establish any Yamaha 6D3 architecture."
    )
    return result


def verify_m32r_synthetic() -> dict[str, Any]:
    """Decode documented M32R bytes with the isolated community module.

    This validates tooling only. It is not evidence about any Yamaha ECU.
    """
    source = SYNTHETIC_DIR / "synthetic_m32r_big_endian.bin"
    if not source.is_file():
        raise FileNotFoundError(f"synthetic M32R fixture missing: {source}")
    output = REPORTS_DIR / "ghidra_m32r_verify_synthetic.json"
    result = run_headless(
        source,
        processor=M32R_LANGUAGE_ID,
        output_json=output,
        project_name="YEFL_verify_m32r_synthetic",
    )
    payload = json.loads(output.read_text(encoding="utf-8-sig"))
    decoded = [
        {"address": item.get("address"), "mnemonic": item.get("mnemonic"), "text": item.get("text")}
        for item in payload.get("instructions_sample", [])
    ]
    matches: list[bool] = []
    for expected, actual in zip(M32R_EXPECTED_INSTRUCTIONS, decoded):
        matches.append(
            actual.get("address") == expected["address"]
            and actual.get("mnemonic") == expected["mnemonic"]
            and actual.get("text") == expected["text"]
        )
    result["language_id"] = M32R_LANGUAGE_ID
    result["decoded_instructions"] = decoded
    result["expected_instructions"] = M32R_EXPECTED_INSTRUCTIONS
    result["all_expected_matched"] = bool(matches) and len(matches) == len(M32R_EXPECTED_INSTRUCTIONS) and all(matches)
    result["statement"] = (
        "Synthetic M32R decoding verifies the isolated processor module only. "
        "It does not establish that any Yamaha 6D3 image contains M32R code."
    )
    return result
