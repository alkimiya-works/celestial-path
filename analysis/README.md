# analysis/ — Read-Only Static Analysis Scripts

This directory contains Celestial Path's read-only static analysis scripts for *Crimson Desert* (`CrimsonDesert.exe`), covering instance-field entry/exit paths, hub metadata, reward/minigame handlers, and offline binary code-gate extraction.

## Project Scripts

| Script | Purpose |
| --- | --- |
| `resolve_troc_and_fields.py` | Extracts RTTI, COL, vtable, and `Slot0..2` RVAs for 57 `Troc` classes plus key string RVAs from `CrimsonDesert.exe` (2.06.1) -> `data/2.06.1/phase1_troc_sites.json` |
| `poc1_addresses.py` | Extracts PoC #1 function signatures, global pointers, ABI code gates, call checks, and struct offsets directly from `CrimsonDesert.exe` -> `data/2.06.1/poc1_addresses.json` (also imported by `poc2_addresses.py`) |
| `poc2_addresses.py` | PoC #1 + #2 extractor: 37 sites, 36 globals, 78 code gates (43 PoC #2 gates with in-order Capstone fragment checks), 13 vtable pointer gates, 31 call checks -> `data/2.06.1/poc2_addresses.json` |
| `resolve_keys.py` | Resolves the combat names in `source/CelestialPath.ini` (characters, `Hp` stat, reward item) to table keys across base + `dlc_01` via CDMW alpha.8 and rewrites the `*Key(s)` lines (`--write`); record -> `data/2.06.1/poc2_keys.json` |
| `../source/gen_gates.py` | Generates `source/gates_2_06_1.h` (signatures, globals, code gates, pointer gates, `CP_SIZE_*`) from `data/2.06.1/poc2_addresses.json` |
| `../source/verify_gates.py` | Replays every signature, code gate, pointer gate, call check, `.pdata` non-stub hook check, return-site `E8 CALL` check, and `OFF_*` offset check, plus a 1-byte negative self-test (253/253 on `0.3.0-poc2`) -> `build/poc2/gate-verification.json` |

## Usage

Override the game binary, extra Python dependency paths, or the CDMW location with environment variables if needed (`CRIMSON_DESERT_EXE`, `ANALYSIS_DEPS_DIR`, `CD_MODING_SCRIPTS`, `CDMW_ROOT`):

```powershell
$env:PYTHONIOENCODING = 'utf-8'
python -I analysis/resolve_troc_and_fields.py
python -I analysis/poc2_addresses.py
python -I source/gen_gates.py
python -I source/verify_gates.py
python -I analysis/resolve_keys.py --write   # INI combat keys by name (base + DLC)
```
