# Tool Availability (Phase 24)

**Date:** 2026-12-03

## Installed tools

- Process Monitor 4.13: `C:\Users\NFogmann\AppData\Local\Microsoft\WinGet\Packages\Microsoft.Sysinternals.ProcessMonitor_Microsoft.Winget.Source_8wekyb3d8bbwe\Procmon64.exe`
- x32dbg (via x64dbg 2026.05.27): `C:\Users\NFogmann\AppData\Local\Microsoft\WinGet\Packages\x64dbg.x64dbg_Microsoft.Winget.Source_8wekyb3d8bbwe\release\x32\x32dbg.exe`

## Status

Tools are now installed. Dynamic analysis of YDS 1.33 DB file access can proceed.
Process Monitor should be used to capture file/registry activity during YDS startup.
x32dbg should be used to set breakpoints on file I/O APIs and trace call stacks.