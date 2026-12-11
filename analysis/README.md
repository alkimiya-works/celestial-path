# analysis/ — Read-Only Static Analysis Scripts

This directory contains Celestial Path's read-only static analysis scripts for *Crimson Desert* (`CrimsonDesert.exe`), covering instance-field entry/exit paths, hub metadata, reward/minigame handlers, and offline binary code-gate extraction.

## Project Scripts

| Script | Purpose |
| --- | --- |
| `resolve_troc_and_fields.py` | Extracts RTTI, COL, vtable, and `Slot0..2` RVAs for 57 `Troc` classes plus key string RVAs from `CrimsonDesert.exe` (2.06.1) -> `data/2.06.1/phase1_troc_sites.json` |
| `poc1_addresses.py` | Extracts PoC #1 function signatures (18 sites), global pointers (13), ABI code gates (28), and struct offsets directly from `CrimsonDesert.exe` -> `data/2.06.1/poc1_addresses.json` |
| `../source/gen_gates.py` | Generates `source/gates_2_06_1.h` from `data/2.06.1/poc1_addresses.json` |
| `../source/verify_gates.py` | Replays every binary signature, ABI code gate, `.pdata` non-stub hook check, return-site `E8 CALL` check, and `OFF_*` offset check (104/104 checks on `0.1.3-poc1`, including a 1-byte negative self-test) |

## Usage

Override the game binary or extra Python dependency paths with environment variables if needed (`CRIMSON_DESERT_EXE`, `ANALYSIS_DEPS_DIR`):

```powershell
$env:PYTHONIOENCODING = 'utf-8'
python -I analysis/resolve_troc_and_fields.py
python -I analysis/poc1_addresses.py
python -I source/gen_gates.py
python -I source/verify_gates.py
```
