"""Resolve the PoC #2 combat keys of CelestialPath.ini by name (read-only on game archives).

Sequential table keys may shift between patches, so the INI names every character, status and item and this
script writes the matching numeric keys next to them. Names are looked up in the base (0008/0.pamt) and the DLC
(dlc/dlc_01/0008/0.pamt) tables through CDMW 0.12.0-alpha.8; a name that maps to different keys in the two
archives is an error.

    python -I analysis/resolve_keys.py [--ini source/CelestialPath.ini] [--write] [--json out.json]

Name -> key lines handled (section: names line -> keys line, table):
    [Spawn]  PackNames    -> PackKeys     characterinfo (spawnable: _spawnActorType in {3, 5, 6}, not blocked,
                                                         and the mercenary/summon screen below)
    [Spawn]  TwistedNames -> TwistedKeys  characterinfo
    [Boss]   Name         -> Key          characterinfo
    [Boss]   HpStatName   -> HpStatKey    statusinfo
    [Reward] ItemName     -> ItemKey      iteminfo (not blocked; Count must fit _maxStackCount)
    [TestSpawn] Names     -> Keys         characterinfo (spawnable; spawn verification harness, at most 16)

Mercenary/summon screen (every characterinfo name, every archive copy): _spawnActorType 4 (hirable companions) is
refused, and _isHirable=0, _mercenaryInfo=255, _ownedMercenaryCharacterInfo=0 and _vehicleInfo=0 are required, so no
spawn can reach the persisted mercenary, pet or mount structures.

Environment overrides: CD_MODING_SCRIPTS (folder holding cdmw_env.py), CDMW_ROOT (unpacked CDMW alpha.8),
CRIMSON_DESERT_EXE (bin64\\CrimsonDesert.exe; the game folder is two levels up).
Without --write the INI is left untouched and the would-be lines are printed.
"""
from __future__ import annotations

import argparse
import json
import os
import re
import sys
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
SCRIPTS = Path(os.environ.get('CD_MODING_SCRIPTS') or Path.home() / '.agents' / 'skills' / 'cd-moding' / 'scripts')
sys.path.insert(0, str(SCRIPTS))
import cdmw_env  # noqa: E402

CDMW_ROOT = Path(os.environ.get('CDMW_ROOT') or cdmw_env.TOOLS / 'cdmw-alpha8')
if not (CDMW_ROOT / 'cdmw').is_dir():
    raise SystemExit(f'CDMW alpha.8 not found at {CDMW_ROOT} (set CDMW_ROOT)')
cdmw_env.activate(CDMW_ROOT, CDMW_ROOT / 'native')
from cdmw.core.archive_format import parse_archive_pamt  # noqa: E402
from cdmw.core.archive_extraction import read_archive_entry_data  # noqa: E402
from cdmw.core import static_table_records as st  # noqa: E402

GAME_EXE = Path(os.environ.get(
    'CRIMSON_DESERT_EXE', r'C:\Program Files (x86)\Steam\steamapps\common\Crimson Desert\bin64\CrimsonDesert.exe'))
GAME = GAME_EXE.parent.parent
PRE = 'gamedata/binarystaticinfo__/bin/'
DLC = 'dlc_01'
SPAWNABLE_ACTOR_TYPES = {3, 5, 6}
# Mercenary/summon exclusion ("nativeType 4" in RESEARCH.md). In the 2.06.1 tables all 317 characterinfo rows with
# _spawnActorType 4 are hirable companions (Damian, Oongka, Yann, Nairah, hirable townsfolk), so type 4 is refused
# outright. Every other row must also carry no hire, mercenary, owned-mercenary or vehicle link; in 2.06.1 this
# leaves type 3 only (all type 5 rows have a vehicle and mercenary profile, all type 6 rows are hirable).
COMPANION_ACTOR_TYPE = 4
COMPANION_SCREEN = {'_isHirable': 0, '_mercenaryInfo': 255, '_ownedMercenaryCharacterInfo': 0, '_vehicleInfo': 0}
NAME_MAX = 63      # CP_TEST_NAME_LEN - 1: longer [TestSpawn] names would be cut in the log and the Atlas list

# (section, names key, keys key, table, multi)
MAPPINGS = (
    ('Spawn', 'PackNames', 'PackKeys', 'characterinfo', True),
    ('Spawn', 'TwistedNames', 'TwistedKeys', 'characterinfo', True),
    ('Boss', 'Name', 'Key', 'characterinfo', False),
    ('Boss', 'HpStatName', 'HpStatKey', 'statusinfo', False),
    ('Reward', 'ItemName', 'ItemKey', 'iteminfo', False),
    ('TestSpawn', 'Names', 'Keys', 'characterinfo', True),
)
MAX_NAMES = {('Spawn', 'PackNames'): 8, ('Spawn', 'TwistedNames'): 8, ('TestSpawn', 'Names'): 16}

_archives: dict = {}


def _entries(dlc):
    if dlc not in _archives:
        pamt = GAME / (f'dlc/{dlc}/0008/0.pamt' if dlc else '0008/0.pamt')
        _archives[dlc] = {e.path.replace('\\', '/').lower(): e for e in parse_archive_pamt(pamt)}
    return _archives[dlc]


_tables: dict = {}


def rows_by_name(table):
    """{name: [(archive, key, fields)]} over the base and DLC copies of one table."""
    if table in _tables:
        return _tables[table]
    out: dict = {}
    for dlc in (None, DLC):
        stem = table + (f'.{DLC}' if dlc else '')
        ents = _entries(dlc)
        try:
            header, body = (read_archive_entry_data(ents[PRE + stem + suffix])[0]
                            for suffix in ('.staticinfoheader', '.staticinfobody'))
        except KeyError:
            continue
        decoded = st.decode_static_table(st.require_table_kind(table), header, body)
        if decoded.refused:
            print(f'note: {stem}: CDMW refused {len(decoded.refused)} rows (names there cannot be resolved)')
        for r in decoded.records:
            out.setdefault(r.name, []).append((stem, r.key, {f.name: f.value for f in r.fields}))
    _tables[table] = out
    return out


def resolve(table, name, problems):
    hits = rows_by_name(table).get(name)
    if not hits:
        problems.append(f'{table}: "{name}" not found in base or {DLC}')
        return None
    keys = {key for _, key, _ in hits}
    if len(keys) != 1:
        problems.append(f'{table}: "{name}" maps to different keys {sorted(keys)} across archives')
        return None
    key = keys.pop()
    fields = hits[0][2]
    if fields.get('_isBlocked'):
        problems.append(f'{table}: "{name}" ({key}) is blocked (_isBlocked)')
    if table == 'characterinfo':
        kind = fields.get('_spawnActorType')
        if kind == COMPANION_ACTOR_TYPE:
            problems.append(f'characterinfo: "{name}" ({key}) _spawnActorType=4 is a hirable companion '
                            '(mercenary/summon type 4); never spawn it')
        elif kind not in SPAWNABLE_ACTOR_TYPES:
            problems.append(f'characterinfo: "{name}" ({key}) _spawnActorType={kind} is not spawnable {sorted(SPAWNABLE_ACTOR_TYPES)}')
        for stem, _, row in hits:                     # every archive copy must pass the companion screen
            bad = companion_screen(row)
            if bad:
                problems.append(f'{stem}: "{name}" ({key}) fails the mercenary/summon screen: {", ".join(bad)}')
    return key, [stem for stem, _, _ in hits], fields


def companion_screen(fields):
    """Fields that tie a character row to the mercenary, pet or mount systems (persisted save structures).
    Returns the failing `field=value` strings; empty when the row is safe to cheat-spawn."""
    return [f'{field}={fields.get(field)}' for field, want in COMPANION_SCREEN.items() if fields.get(field) != want]


def read_ini(path):
    """{section: {key: value}} keeping the last value (GetPrivateProfileString semantics are first-match;
    duplicates are reported)."""
    data: dict = {}
    section = None
    for line in path.read_text(encoding='utf-8').splitlines():
        m = re.match(r'\s*\[([^\]]+)\]', line)
        if m:
            section = m.group(1)
            data.setdefault(section, {})
            continue
        m = re.match(r'\s*([A-Za-z0-9_]+)\s*=\s*(.*?)\s*$', line)
        if m and section and not line.lstrip().startswith(';'):
            data[section].setdefault(m.group(1), m.group(2))
    return data


def write_ini(path, updates):
    """Replace `Key=` lines in place inside their section; append the key at the section end if absent."""
    raw = path.read_bytes().decode('utf-8')
    newline = '\r\n' if '\r\n' in raw else '\n'
    lines = raw.splitlines()
    section = None
    done = set()
    out = []
    for line in lines:
        m = re.match(r'\s*\[([^\]]+)\]', line)
        if m:
            for (sec, key), value in updates.items():           # append missing keys of the section just closed
                if sec == section and (sec, key) not in done:
                    out.append(f'{key}={value}')
                    done.add((sec, key))
            section = m.group(1)
            out.append(line)
            continue
        m = re.match(r'(\s*)([A-Za-z0-9_]+)(\s*=\s*)(.*)$', line)
        if m and not line.lstrip().startswith(';') and (section, m.group(2)) in updates:
            out.append(f'{m.group(1)}{m.group(2)}{m.group(3)}{updates[(section, m.group(2))]}')
            done.add((section, m.group(2)))
            continue
        out.append(line)
    for (sec, key), value in updates.items():
        if sec == section and (sec, key) not in done:
            out.append(f'{key}={value}')
            done.add((sec, key))
    missing = [k for k in updates if k not in done]
    if missing:
        raise SystemExit(f'sections not found in {path}: {sorted({s for s, _ in missing})}')
    path.write_bytes((newline.join(out) + newline).encode('utf-8'))


def main():
    ap = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    ap.add_argument('--ini', type=Path, default=PROJECT / 'source' / 'CelestialPath.ini')
    ap.add_argument('--write', action='store_true', help='rewrite the *Key(s) lines in place')
    ap.add_argument('--json', type=Path, help='write the resolution record here')
    args = ap.parse_args()

    ini = read_ini(args.ini)
    problems: list = []
    updates: dict = {}
    provenance = CDMW_ROOT / 'PROVENANCE.json'
    cdmw_version = json.loads(provenance.read_text(encoding='utf-8')).get('cdmw_version') if provenance.exists() else None
    record: dict = {'cdmw_version': cdmw_version, 'tables': 'base 0008 + dlc_01', 'resolved': []}   # no local paths
    for section, names_key, keys_key, table, multi in MAPPINGS:
        text = ini.get(section, {}).get(names_key, '')
        names = [n.strip() for n in text.split(',') if n.strip()] if multi else ([text.strip()] if text.strip() else [])
        if not names:
            print(f'[{section}] {names_key} is empty; {keys_key} left as is')
            continue
        limit = MAX_NAMES.get((section, names_key))
        if limit and len(names) > limit:
            problems.append(f'[{section}] {names_key} lists {len(names)} names; the ASI reads at most {limit}')
        keys = []
        for name in names:
            hit = resolve(table, name, problems)
            if hit is None:
                continue
            key, stems, fields = hit
            keys.append(key)
            entry = {'section': section, 'name': name, 'key': key, 'table': table, 'archives': stems}
            if table == 'characterinfo':
                entry['spawn_actor_type'] = fields.get('_spawnActorType')
                entry['companion_screen'] = {field: fields.get(field) for field in COMPANION_SCREEN}
            if (section, names_key) == ('TestSpawn', 'Names') and len(name) > NAME_MAX:
                problems.append(f'[TestSpawn] "{name}" is longer than {NAME_MAX} characters')
            if table == 'iteminfo':
                entry['max_stack'] = fields.get('_maxStackCount')
                count = int(ini.get('Reward', {}).get('Count', '0') or 0)
                if fields.get('_maxStackCount') and count > int(fields['_maxStackCount']):
                    problems.append(f'iteminfo: Count={count} exceeds "{name}" _maxStackCount={fields["_maxStackCount"]}')
            record['resolved'].append(entry)
            print(f'[{section}] {name} -> {key}  ({table}; {", ".join(stems)})')
        if len(keys) == len(names):
            updates[(section, keys_key)] = ','.join(str(k) for k in keys)

    for p in problems:
        print('PROBLEM:', p)
    record['problems'] = problems
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(record, indent=2), encoding='utf-8')
    if problems:
        print('Not writing the INI: fix the names above first.')
        return 1
    for (section, key), value in updates.items():
        print(f'  [{section}] {key}={value}')
    if args.write:
        write_ini(args.ini, updates)
        print(f'updated {args.ini}')
    else:
        print('(dry run; pass --write to update the INI)')
    return 0


if __name__ == '__main__':
    sys.exit(main())
