"""Local environment audit. Results are observations, not compatibility claims."""
from __future__ import annotations

import platform
import shutil
import subprocess
from pathlib import Path
from typing import Any

from .paths import PROJECT_ROOT, REPORTS_DIR
from .reporting import markdown_table, write_json, write_text


def _run(command: list[str], timeout: int = 20) -> str:
    executable = shutil.which(command[0])
    if executable is None:
        return "NOT FOUND"
    try:
        completed = subprocess.run(
            [executable, *command[1:]],
            capture_output=True,
            text=True,
            errors="replace",
            timeout=timeout,
            check=False,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return f"ERROR: {exc}"
    output = ((completed.stdout or "") + (completed.stderr or "")).strip()
    if completed.returncode != 0:
        error = (completed.stderr or completed.stdout or "").strip()
        return f"EXIT {completed.returncode}: {error}"
    return output


def _disk_usage() -> list[dict[str, Any]]:
    if platform.system() != "Windows":
        usage = shutil.disk_usage(Path.cwd())
        return [{"device": str(Path.cwd().anchor or "."), "total_gib": round(usage.total / 2**30, 2),
                 "free_gib": round(usage.free / 2**30, 2)}]
    output: list[dict[str, Any]] = []
    for letter in "CDEFGHIJKLMNOPQRSTUVWXYZ":
        root = Path(f"{letter}:\\")
        if not root.exists():
            continue
        try:
            usage = shutil.disk_usage(root)
        except OSError:
            continue
        output.append({
            "device": str(root),
            "total_gib": round(usage.total / 2**30, 2),
            "free_gib": round(usage.free / 2**30, 2),
        })
    return output


def find_tool(name: str, common_windows_paths: tuple[str, ...] = ()) -> str | None:
    found = shutil.which(name)
    if found:
        return found
    if platform.system() == "Windows":
        for raw in common_windows_paths:
            candidate = Path(raw)
            if candidate.is_file():
                return str(candidate)
    return None


def inspect_environment() -> dict[str, Any]:
    cpu = platform.processor() or "unknown"
    if platform.system() == "Windows":
        try:
            import ctypes
            from ctypes import wintypes

            class MEMORYSTATUSEX(ctypes.Structure):
                _fields_ = [
                    ("dwLength", wintypes.DWORD),
                    ("dwMemoryLoad", wintypes.DWORD),
                    ("ullTotalPhys", ctypes.c_ulonglong),
                    ("ullAvailPhys", ctypes.c_ulonglong),
                    ("ullTotalPageFile", ctypes.c_ulonglong),
                    ("ullAvailPageFile", ctypes.c_ulonglong),
                    ("ullTotalVirtual", ctypes.c_ulonglong),
                    ("ullAvailVirtual", ctypes.c_ulonglong),
                    ("ullAvailExtendedVirtual", ctypes.c_ulonglong),
                ]

            status = MEMORYSTATUSEX()
            status.dwLength = ctypes.sizeof(MEMORYSTATUSEX)
            ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(status))
            ram_total_gib = round(status.ullTotalPhys / 2**30, 2)
        except Exception:
            ram_total_gib = "unknown"
    else:
        ram_total_gib = "unknown"

    return {
        "os_platform": platform.system(),
        "os_release": platform.release(),
        "os_version": platform.version(),
        "os_machine": platform.machine(),
        "python": platform.python_version(),
        "cpu": cpu,
        "logical_cpus": cpu_count(),
        "ram_total_gib": ram_total_gib,
        "disks": _disk_usage(),
        "dotnet_sdk": _run(["dotnet", "--list-sdks"]),
        "dotnet_runtime": _run(["dotnet", "--list-runtimes"]),
        "git": _run([find_tool("git", (
            r"C:\Program Files\Git\cmd\git.exe",
            r"C:\Program Files\Git\bin\git.exe",
        )) or "git", "--version"]),
        "java": _run(["java", "-version"]),
        "node": _run(["node", "--version"]),
        "npm": _run(["npm", "--version"]),
        "ghidra_path": find_ghidra(),
        "winget": _run(["winget", "--version"]),
    }


def cpu_count() -> int:
    import os

    return os.cpu_count() or 0


def find_ghidra() -> str:
    candidates = [
        PROJECT_ROOT / "tools" / "ghidra",
        Path(r"C:\Program Files\Ghidra"),
        Path(r"C:\Program Files (x86)\Ghidra"),
        Path(r"C:\Ghidra"),
        Path(r"C:\tools\ghidra"),
        Path.home() / "ghidra",
        Path.home() / "Documents" / "ghidra",
    ]
    for candidate in candidates:
        if candidate.is_dir():
            versions = sorted((item.name for item in candidate.iterdir() if item.is_dir()), reverse=True)
            return str(candidate) + (" [" + ", ".join(versions[:5]) + "]" if versions else "")
    analyze_headless = shutil.which("analyzeHeadless")
    return analyze_headless or "NOT FOUND"


def environment_markdown(report: dict[str, Any]) -> str:
    simple = {
        "OS": f"{report['os_platform']} {report['os_release']} ({report['os_version']})",
        "Architecture": report["os_machine"],
        "CPU": report["cpu"],
        "Logical CPUs": report["logical_cpus"],
        "RAM (GiB)": report["ram_total_gib"],
        "Python": report["python"],
        ".NET SDK": report["dotnet_sdk"],
        ".NET Runtime": report["dotnet_runtime"],
        "Git": report["git"],
        "Java": report["java"],
        "Node": report["node"],
        "npm": report["npm"],
        "Ghidra": report["ghidra_path"],
        "winget": report["winget"],
    }
    parts = ["# Environment Report", "", markdown_table(["Property", "Value"], simple.items()), "", "## Disks", ""]
    parts.append(markdown_table(
        ["Device", "Total GiB", "Free GiB"],
        [(disk["device"], disk["total_gib"], disk["free_gib"]) for disk in report["disks"]],
    ))
    parts.extend([
        "",
        "## Notes",
        "",
        "- Firmware parsing and static analysis are CPU/memory workloads; GPU acceleration is not required.",
        "- Tool availability was checked locally. Absence of a tool does not prevent core analysis.",
        "",
    ])
    return "\n".join(parts)


def write_environment_report(report: dict[str, Any]) -> dict[str, str]:
    json_path = write_json(REPORTS_DIR / "environment.json", report)
    markdown_path = write_text(PROJECT_ROOT / "ENVIRONMENT_REPORT.md", environment_markdown(report))
    workspace_path = write_text(REPORTS_DIR / "ENVIRONMENT_REPORT.md", environment_markdown(report))
    return {"json": str(json_path), "markdown": str(markdown_path), "workspace_markdown": str(workspace_path)}
