"""Replay every Celestial Path PoC #1 + #2 runtime gate against the on-disk CrimsonDesert.exe (read-only).

Parses source/gates_2_06_1.h, source/CelestialPath.c and source/combat_loop.c, then checks:
  - Executable SHA-256
  - Every 32-byte function signature
  - Every hard and soft code gate
  - Every vtable pointer gate (slot qword == image base + target)
  - Every call check recorded in data/2.06.1/poc2_addresses.json (E8 at the site, expected callee)
  - Every hooked function starts a pdata entry and is not a jump stub
  - Every hand-written CP_RET_* return address immediately follows an E8 CALL to the expected callee
  - Every OFF_* macro in the C sources matches data/2.06.1/poc2_addresses.json (and every OFF_* macro is mapped)
  - Negative self-check: flipping 1 expected signature byte MUST fail.

    python -I verify_gates.py [source_dir] [exe] [report.json]
"""
import hashlib
import json
import mmap
import os
import re
import struct
import sys
from pathlib import Path

_deps = os.environ.get('ANALYSIS_DEPS_DIR') or str(
    Path.home() / 'Documents' / 'Codex' / '2026-11-13' / 'new-chat' / 'work' / 'treasure-lantern' / 'analysis-deps'
)
if Path(_deps).is_dir() and _deps not in sys.path:
    sys.path.insert(0, _deps)
import pefile  # noqa: E402

SRC = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent
EXE = Path(sys.argv[2]) if len(sys.argv) > 2 else Path(os.environ.get(
    'CRIMSON_DESERT_EXE',
    r'C:\Program Files (x86)\Steam\steamapps\common\Crimson Desert\bin64\CrimsonDesert.exe',
))
REPORT = Path(sys.argv[3]) if len(sys.argv) > 3 else SRC.parent / 'build' / 'poc2' / 'gate-verification.json'

header = (SRC / 'gates_2_06_1.h').read_text(encoding='utf-8')
source = (SRC / 'CelestialPath.c').read_text(encoding='utf-8') + '\n' + (SRC / 'combat_loop.c').read_text(encoding='utf-8')
macros = {m.group(1): int(m.group(2), 16) for m in re.finditer(r'#define (CP_\w+)\s+0x([0-9A-Fa-f]+)u', header + '\n' + source)}
off_macros = {m.group(1): int(m.group(2), 16) for m in re.finditer(r'#define (OFF_\w+)\s+0x([0-9A-Fa-f]+)u', source)}


def byte_list(text):
    return bytes(int(x, 16) for x in re.findall(r'0x([0-9A-Fa-f]{2})', text))


signatures = [(m.group(1), int(m.group(2), 16), byte_list(m.group(3)))
              for m in re.finditer(r'\{"([^"]+)", 0x([0-9a-f]+)u, \{([^}]*)\}\}', header)]
gate_bytes = {int(m.group(1)): byte_list(m.group(2))
              for m in re.finditer(r'cp_gate_bytes_(\d+)\[\d+\] = \{([^}]*)\}', header)}
code_gates = [(m.group(1), int(m.group(2), 16), int(m.group(3)), int(m.group(4)), gate_bytes[int(m.group(5))])
              for m in re.finditer(r'\{"([^"]+)", 0x([0-9a-f]+)u, (\d), (\d+), cp_gate_bytes_(\d+)\}', header)]
pointer_gates = [(m.group(1), int(m.group(2), 16), int(m.group(3), 16))
                 for m in re.finditer(r'\{"([^"]+)", 0x([0-9a-f]+)u, 0x([0-9a-f]+)u\}', header)]
expected_sha = re.search(r'cp_expected_sha256\[\] = "([0-9a-f]{64})"', header).group(1)

ADDRESSES = SRC.parent / 'data' / '2.06.1' / 'poc2_addresses.json'
address_db = json.loads(ADDRESSES.read_text(encoding='utf-8'))
offsets = {o['name']: int(o['value'], 16) for o in address_db['offsets']}
call_checks = [(c['name'], int(c['call'], 16), int(c['target'], 16)) for c in address_db.get('call_checks', [])]

HOOKS = ('FrameLoop_Update', 'LoadingManager_QueueRequest', 'SaveCatalogue_CheckSaveRules',
         'ServerTransformSync_MoveField', 'ServerTransformSync_ExecuteCrossField',
         'ServerField_SendActorAppear', 'SceneActor_LookupCompByType',
         'TrocOpenUIAck_Slot2', 'UiControlManager_GetMenuTimeScale',
         # PoC #2 (combat_loop.c)
         'ServerRequest_ExecuteQueuedEvent', 'TrocTrMoveActorReq_Slot2', 'ICreateServerActorDesc_ApplyToActor',
         'Error_Lookup', 'ServerStatus_NotifyDead', 'Relation_Query')
RETURN_SITES = (('CP_RET_LOADSLOT_QUEUE', 'CP_RVA_LoadingManager_QueueRequest'),
                ('CP_RET_MANUAL_CHECK', 'CP_RVA_SaveCatalogue_CheckSaveRules'),
                ('CP_RET_AUTO_CHECK', 'CP_RVA_SaveCatalogue_CheckSaveRules'),
                ('CP_RET_RELOAD_WORKER_MOVEFIELD', 'CP_RVA_ServerTransformSync_MoveField'),
                ('CP_RET_349_CALL', 'CP_RVA_ServerRequest_ExecuteQueuedEvent'))

OFFSET_MAP = {
    'OFF_ACTOR_KEY': 'Actor.Key',
    'OFF_ACTOR_COMPONENTS': 'Actor.Components',
    'OFF_COMP_STATUS_OR_INST': 'ActorComponents.StatusOrInst',
    'OFF_COMP_FIELD_INFO': 'ActorComponents.FieldInfo',
    'OFF_FIELD_COMP_INDEX': 'FieldComp.FieldInfoIndex',
    'OFF_FIELD_INFO_KEY': 'FieldInfo.Key',
    'OFF_FIELD_INFO_LEVEL_IDX': 'FieldInfo.LevelNameIndex',
    'OFF_FIELD_INFO_IS_INSTANCE': 'FieldInfo.IsInstance',
    'OFF_FIELD_INFO_ROLLBACK': 'FieldInfo.IsRollbackOnExit',
    'OFF_MOVEDESC_FIELD_KEY': 'MoveFieldDesc.FieldKey',
    'OFF_MOVEDESC_IS_CROSS_FIELD': 'MoveFieldDesc.IsCrossField',
    'OFF_MOVEDESC_IS_SAME_RELOAD': 'MoveFieldDesc.IsSameFieldReload',
    'OFF_MOVEDESC_RELOAD_FLAG2': 'MoveFieldDesc.ReloadFlag2',
    'OFF_CLIENTAPP_LOADING_MGR': 'ClientApp.LoadingManager',
    'OFF_CLIENTAPP_UIPHASE_MGR': 'ClientApp.UiPhaseManager',
    'OFF_CLIENTAPP_ACTOR_MGR': 'ClientApp.ClientActorManager',
    'OFF_UIPHASE_CURRENT_PHASE': 'UiPhaseMgr.CurrentPhase',
    'OFF_UIPHASE_CURRENT_SCREEN': 'UiPhaseMgr.CurrentScreen',
    'OFF_UIPHASE_SCREEN_FLAGS': 'UiPhaseMgr.ScreenFlags',
    'OFF_WORLDSYS_LOADING_MGR': 'WorldSystem.LoadingManager',
    'OFF_WORLDSYS_SNAPSHOT_MGR': 'WorldSystem.InstanceSnapshotMgr',
    'OFF_SNAPSHOT_MGR_PTR': 'SnapshotMgr.SnapshotPtr',
    'OFF_SESSION_WRAPPER_SESSION': 'SessionWrapper.Session',
    'OFF_FRAMEWORK_CONNECTED': 'Framework.Connected',
    'OFF_LOAD_STAGE': 'LoadingRequest.Stage',
    'OFF_LOAD_FLAG_BF': 'LoadingRequest.FlagBF',
    'OFF_LOAD_FLAG_C8': 'LoadingRequest.FlagC8',
    'OFF_LOAD_FLAG_CC': 'LoadingRequest.FlagCC',
    'OFF_COMPLETION_VALUE': 'LoadingManager.CompletionValue',
    'OFF_TLS_REALM_SERVER': 'Tls0.RealmIsServer',
    'OFF_SCOPE_ACTOR': 'Scope.Actor',
    'OFF_SCOPE_VALID': 'Scope.Valid',
    'OFF_USER_SCOPE_LOCK_OWNER': 'UserScope.LockOwner',
    'OFF_ACTOR_REGISTRY_MGR': 'ActorRegistry.ActorMgr',
    'OFF_SERVER_ACTOR_COMP_ARRAY': 'ServerActor.CompArray',
    'OFF_SERVER_ACTOR_COMP_COUNT': 'ServerActor.CompCount',
    'OFF_SERVER_ACTOR_CHILD_COUNT': 'ServerActor.ChildKeyCount',
    'OFF_OWNER_COMP_HIDDEN': 'OwnerComp.HiddenComp',
    'OFF_OWNER_HIDDEN_FLAG': 'OwnerHiddenComp.IsHidden',
    'OFF_STREAM_BUFFER_PTR': 'Stream.BufferPtr',
    'OFF_STREAMBUF_SIZE': 'StreamBuf.Size',
    'OFF_SKILL_LIST1_PTR': 'SkillComp.List1Ptr',
    'OFF_SKILL_LIST1_COUNT': 'SkillComp.List1Count',
    'OFF_SKILL_MAP2_PTR': 'SkillComp.Map2Ptr',
    'OFF_SKILL_MAP2_COUNT': 'SkillComp.Map2Count',
    'OFF_SKILL_MAP2_ENTRIES': 'SkillComp.Map2Entries',
    'OFF_SKILL_MAP2_SUBCOUNT': 'SkillComp.Map2EntrySubCount',
    'OFF_SKILL_LIST3_COUNT': 'SkillComp.List3Count',
    'OFF_SKILL_LIST4_COUNT': 'SkillComp.List4Count',
    'OFF_SKILL_LIST5_COUNT': 'SkillComp.List5Count',
    'OFF_PACKET_TOTAL_LEN': 'Packet.TotalLen',
    'OFF_PACKET_RAW_PTR': 'Packet.RawPtr',
    'OFF_PACKET_RAW_PAYLOAD_LEN': 'PacketRaw.PayloadLen',
    # PoC #2 (combat_loop.c)
    'OFF_ACTOR_KIND_INFO': 'Actor.KindInfo',
    'OFF_ACTOR_USER_ACTOR': 'Actor.UserActor',
    'OFF_STATUS_OWNER': 'ServerStatus.Owner',
    'OFF_STATUS_SPAWN_REASON': 'ServerStatus.SpawnReason',
    'OFF_STATUS_PAYLOAD_E': 'ServerStatus.PayloadE',
    'OFF_STATUS_DESPAWN_DIST': 'ServerStatus.DespawnDistance',
    'OFF_STATUS_DEAD_FLAG': 'CommonStatus.DeadFlag',
    'OFF_TROC_HANDLER_MSG_ID': 'TrocHandler.MsgId',
    'OFF_TROC_HANDLER_DISABLED': 'TrocHandler.Disabled',
    'OFF_PACKET_SENDER': 'Packet.Sender',
    'OFF_PACKET_TRUSTED': 'Packet.Trusted',
    'OFF_REALM_ACTOR_MGR': 'RealmContext.ActorManager',
    'OFF_USER_COMP_CHILDREN': 'UserActorComps.ChildContainer',
    'OFF_CHILD_OWNER': 'ChildContainer.Owner',
    'OFF_CHILD_SLOTS': 'ChildContainer.Slots',
    'OFF_CHILD_CAPACITY': 'ChildContainer.Capacity',
    'OFF_ACTOR_STATE_WORD': 'Actor.StateWord',
    'OFF_ACTOR_PARENT_KEY': 'Actor.ParentKey',
    'OFF_ACTOR_FLAG94': 'Actor.Flag94',
}

pe = pefile.PE(str(EXE), fast_load=True)
f = open(EXE, 'rb')
mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
d = pe.OPTIONAL_HEADER.DATA_DIRECTORY[3]
pdata = sorted(struct.iter_unpack('<III', pe.get_data(d.VirtualAddress, d.Size)))
pdata_starts = {b: (b, e) for b, e, _ in pdata}


def read(rva, n):
    return pe.get_data(rva, n)


results = []
quiet = False


def check(name, ok, detail=''):
    results.append({'check': name, 'ok': bool(ok), 'detail': detail})
    if not quiet:
        print(('PASS ' if ok else 'FAIL ') + name + (f'  {detail}' if detail else ''))


def call_target(rva):
    b = read(rva, 5)
    return rva + 5 + struct.unpack('<i', b[1:])[0] if b[0] == 0xE8 else None


def run(sig_override=None):
    sha = hashlib.sha256(mm).hexdigest()
    check('executable SHA256', sha == expected_sha, sha)
    for name, rva, sig in signatures:
        expected = sig_override(name, sig) if sig_override else sig
        check(f'signature {name} @{rva:#x}', read(rva, 32) == expected)
    for name, rva, soft, length, gbytes in code_gates:
        check(f'code gate {name} @{rva:#x}{" (soft)" if soft else ""}', read(rva, length) == gbytes)
    image_base = pe.OPTIONAL_HEADER.ImageBase
    for name, slot, target in pointer_gates:
        value = struct.unpack('<Q', read(slot, 8))[0]
        check(f'pointer gate {name} @{slot:#x}', value - image_base == target,
              f'{value - image_base:#x} vs {target:#x}')
    for name, site, target in call_checks:
        got = call_target(site)
        check(f'call check {name} @{site:#x}', got == target,
              f'call target {got:#x}' if got is not None else 'no E8 call')
    for h in HOOKS:
        rva = macros[f'CP_RVA_{h}']
        first = read(rva, 2)
        check(f'hook target {h} starts pdata function, non-stub',
              rva in pdata_starts and first[0] not in (0xE9, 0xEB) and first != b'\xFF\x25', f'{rva:#x}')
    for macro, callee in RETURN_SITES:
        got = call_target(macros[macro] - 5)
        check(f'{macro} follows call to {callee[7:]}', got == macros[callee],
              f'call target {got:#x}' if got is not None else 'no E8 call')
    for macro, record_name in OFFSET_MAP.items():
        got, want = off_macros.get(macro), offsets.get(record_name)
        check(f'{macro} = {record_name}', got is not None and got == want,
              f'{got:#x} vs {want:#x}' if got is not None and want is not None else f'missing ({got}, {want})')
    unmapped = sorted(set(off_macros) - set(OFFSET_MAP))
    check('every OFF_* macro is mapped to a verified offset', not unmapped, ', '.join(unmapped))


run()
failed = [r for r in results if not r['ok']]
results_main = list(results)
results.clear()
quiet = True
run(lambda name, sig: bytes([sig[0] ^ 0xFF]) + sig[1:] if name == signatures[0][0] else sig)
self_check_ok = any(not r['ok'] for r in results)
print(('PASS ' if self_check_ok else 'FAIL ') + 'self-check: flipped signature byte detected')

REPORT.parent.mkdir(parents=True, exist_ok=True)
REPORT.write_text(json.dumps({
    'exe': str(EXE),
    'checks': results_main,
    'passed': len(results_main) - len(failed),
    'total': len(results_main),
    'failed': len(failed),
    'self_check_detects_flip': self_check_ok,
}, indent=2), encoding='utf-8')
print(f'{len(results_main) - len(failed)}/{len(results_main)} passed; report {REPORT}')
sys.exit(0 if not failed and self_check_ok else 1)
