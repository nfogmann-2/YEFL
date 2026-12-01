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
            "script_path": str(PROJECT_ROOT / "tools" / "ghidra_scripts"),
        }
    match = VERSION_PATTERN.search(install.name)
    available = processors(install)
    return {
        "installed": True,
        "install_path": str(install),
        "version": match.group(1) if match else "UNKNOWN",
        "headless_path": str(headless_path(install)),
        "headless_available": headless_path(install).is_file(),
        "java": java_version(),
        "processors": available,
        "m32r_core_module": "M32R" in available,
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
        "stdout_tail": completed.stdout[-1000:],
    }


def analyze_firmware(
    firmware_id: str,
    db: Database,
    *,
    processor: str,
    base_address: str,
    acknowledge_unverified: bool,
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
    output = REPORTS_DIR / f"ghidra_{firmware_id}_{int(time.time())}.json"
    result = run_headless(source, processor=processor, output_json=output, base_address=base_address,
                          project_name=f"YEFL_{firmware_id}_{int(time.time())}")
    payload = json.loads(output.read_text(encoding="utf-8"))
    payload["yefl_metadata"] = {
        "firmware_id": firmware_id,
        "source_sha256": sha256_file(source),
        "requested_processor": processor,
        "requested_base_address": base_address,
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
