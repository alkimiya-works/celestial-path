"""Extract and verify all 2.06.1 (1.0.0.3850) addresses, 32-byte signatures, and ABI code gates
for Celestial Path PoC #1 directly from the installed CrimsonDesert.exe (read-only).

Outputs: data/2.06.1/poc1_addresses.json
"""
import hashlib
import json
import mmap
import os
import struct
import sys
from pathlib import Path

_deps = os.environ.get('ANALYSIS_DEPS_DIR') or str(
    Path.home() / 'Documents' / 'Codex' / '2026-11-13' / 'new-chat' / 'work' / 'treasure-lantern' / 'analysis-deps'
)
if Path(_deps).is_dir() and _deps not in sys.path:
    sys.path.insert(0, _deps)
import pefile  # noqa: E402

EXE = Path(os.environ.get(
    'CRIMSON_DESERT_EXE',
    r'C:\Program Files (x86)\Steam\steamapps\common\Crimson Desert\bin64\CrimsonDesert.exe',
))
PROJECT = Path(__file__).resolve().parent.parent
OUT = PROJECT / 'data' / '2.06.1' / 'poc1_addresses.json'

# Hooked (H) or Called (C) functions for PoC #1 (all verified in .shared, non-stub)
SITES = [
    ('FrameLoop.Update',                     0x0C6AAD0, 'H', 'CDAL 217: client main frame loop tick (void(void* this_ptr))'),
    ('LoadingManager.QueueRequest',          0x08BCE30, 'H', 'CDAL 39: loading transition queue (void(void* mgr, const uint8_t* req))'),
    ('SaveCatalogue.CheckSaveRules',         0x1AB60C0, 'H', 'CDAL 3752: manual/auto save pre-check'),
    ('ServerTransformSync.MoveField',        0x3019440, 'H', 'Server MoveField staging (void(comp, user, MoveFieldDesc*, xform, u8* reason, u8 f6, u8 f7))'),
    ('ServerTransformSync.ExecuteCrossField',0x301FB70, 'H', 'Server cross-field transfer wrapper around 0x3012FF0 (u32*(comp, u32* err, desc))'),
    ('ServerField.SendActorAppear',          0x2F43AC0, 'H', 'Server actor appear packet builder/sender (void(u8 flag, sessions*, actorKeys*))'),
    ('SceneActor.LookupCompByType',          0x05764A0, 'H', 'Component type lookup on scene owner (void*(void* owner)); guards NULL deref during unload'),
    ('TrocOpenUIAck.Slot2',                  0x0D8B9F0, 'H', 'TrocTrProcessUseItemOpenUIAck::Slot2 (u32*(this, u32* err, pkt)): Astrolabe OpenUI trigger'),
    ('UiControlManager.GetMenuTimeScale',    0x3A7A3D0, 'H', 'CDAL 323: returns target menu timescale float (0.0 pauses world while Atlas is open)'),
    ('UiPhaseManager.RequestMenu',           0x0769AB0, 'C', 'CDAL 620: enqueues UiPhaseManager open/close screen request (void(mgr, u8 screenId, u8 open))'),
    ('SerializeStream.Ctor',                 0x16CDDA0, 'C', 'Constructs 0x18B serialization stream (void*(void* stream, u32 initCap))'),
    ('LoadingRequest.Ctor',                  0x08BC910, 'C', 'Initializes 0x160-byte LoadingRequest struct'),
    ('LoadingRequest.Dtor',                  0x052ABD0, 'C', 'Destroys 0x160-byte LoadingRequest struct'),
    ('ClientRequest.BuildReloadStageStart',  0x0DC5560, 'C', 'CDAL 685: sends 53B TrocTrReloadStageStartReq (msgId 0x8BB)'),
    ('ReturnFromInstanceField',              0x07562A0, 'C', 'Native instance-field exit (void(void* comp_0x20))'),
    ('ClientActorManager.GetSelfPlayer',     0x0A0C5E0, 'C', 'Acquires 0x20B lease on ClientPlayerActor'),
    ('ClientPlayer.GetUserActor',            0x1A36340, 'C', 'Acquires 0x30B lease on ClientUserActor (unlock via [lease+0x28]->vt[0x148/8])'),
    ('FieldInfoManager.Find',                0x05B1960, 'C', 'Looks up FieldInfo* by u16 fieldInfoIndex'),
    ('SpawnTransform.FromPacket',            0x1A2C5B0, 'C', 'Reads world Transform snapshot for actorKey (supports both client & server realm)'),
    ('Transform.Get',                        0x03EF900, 'C', 'Decodes Transform snapshot into 40B {scale[3], quat[4], pos[3]}'),
    ('ClientActorScope.Release',             0x16E3A50, 'C', 'Releases ActorScope lease after resetting vptr to ScopeAttacherBase'),
]

GLOBALS = [
    ('WorldSystem.sInstance',                0x73F0CD0, 'CDAL 1: [ptr+0x60]=LoadingManager*, [ptr+0x88]=InstanceReturnSnapshotMgr*'),
    ('ClientApp.sInstance',                  0x73F0D20, '0x7878A8/0x78794D: [ptr+0x10]=LoadingManager*, [ptr+0x30]=ClientActorManager*'),
    ('ClientRequest.Framework',              0x73F0CB0, 'CDAL 336: byte [ptr+0x112] must be non-zero for client packet send'),
    ('RealmContext.Client',                  0x73F1018, '0x1A2C65F: client realm context selected when TLS[0]+0x1FB == 0'),
    ('RealmContext.Server',                  0x73F1020, '0x1A2C66A: server realm context selected when TLS[0]+0x1FB != 0'),
    ('ActorRegistry.Client',                 0x73F1038, '0x2F4CF70: client actor registry selected when TLS[0]+0x1FB == 0 ([reg+0x08]=ActorMgr*)'),
    ('ActorRegistry.Server',                 0x73F1040, '0x2F4CF7C: server actor registry selected when TLS[0]+0x1FB != 0 ([reg+0x08]=ActorMgr*)'),
    ('FieldInfoManager.sInstance',           0x73F63F8, '0x787809/0x7562F3: FieldInfoManager* for FieldInfoManager::Find (0x5B1960)'),
    ('FieldInfo.Empty',                      0x737DCC0, '0x787815/0x7562FF: fallback FieldInfo* when Find returns NULL'),
    ('LoadingManager.CompletionProperty',    0x736E9C0, 'CDAL 246: bool at +0x38 (CDAL 395); true when world loading is complete'),
    ('ErrNo.UnsaveableFieldInfo',            0x735FF98, 'u32 error code returned for manual save block'),
    ('ErrNo.PlayerMoveLoadingStateNoAlert',  0x737B928, 'u32 error code returned for auto save block'),
    ('ScopeAttacherBase.vtable',             0x5CD4A00, 'CDAL 6061: base scope vptr written before ClientActorScope::Release'),
]

# ABI code gates: verify exact instruction sequences our C code relies on
CODE_GATES = [
    ('FrameLoop.CallSite',            0x073A178, 9,  False, 'mov rcx, [rsi+0x30]; call FrameLoop::Update (1-arg void calling convention)'),
    ('Reload.ClientAppAndQueue',      0x0787924, 57, False, 'LoadingRequest::ctor + offsets +0x18=0x905/+0xBF=1/+0xC8=1/+0xCC=4 + [ClientApp+0x10] QueueRequest'),
    ('Reload.BuildCall',              0x07879C7, 9,  False, 'mov rcx, [r14+0x18]; call ClientRequest::BuildReloadStageStart'),
    ('Reload.FieldInfoLookup',        0x07877F6, 42, False, '[[actor+0x68]+0x1A0]+0x28 -> FieldInfoManager::Find -> [FieldInfo+0] key'),
    ('Reload.UserSessionVcall',       0x078784D, 10, False, 'ClientUserActor vtable +0x48 -> session wrapper'),
    ('Reload.UserLeaseRelease',       0x078774F, 44, False, 'if (valid) [lease+0x28]->vt[+0x148](); vptr=ScopeAttacherBase; Release'),
    ('BuildReload.MsgIdAndFramework', 0x0DC5710, 34, False, 'msgId 0x8BB + ClientRequest.Framework +0x112 guard'),
    ('BuildReload.TransformOffsets',  0x0DC5676, 46, False, 'Transform layout: pos=+0x1C (12B), quat=+0x0C (0x16CED90), scale=+0x00 (12B)'),
    ('ReturnInst.SnapshotRead',       0x07562C9, 23, False, '[WorldSystem+0x88] -> 0x1AB8760'),
    ('ReturnInst.RollbackOffset',     0x075630D, 6,  False, 'cmp byte ptr [rcx+0x7A], sil (_isRollbackOnExit at FieldInfo+0x7A)'),
    ('ReturnInst.Comp20Call',         0x0E80205, 13, False, '[[player+0x68]+0x20] -> call ReturnFromInstanceField'),
    ('Snapshot.PtrOffsetA8',          0x01AB878F, 10, False, 'mov rdx, [rbx+0xA8]; test rdx, rdx (InstanceReturnSnapshot ptr)'),
    ('QueueRequest.StageRead',        0x08BCED6, 9,  False, 'LoadingRequest +0x18 is stage byte'),
    ('RefTransform.RealmSelect',      0x1A2C64E, 54, False, 'TLS[0]+0x1FB selects Client (0x73F1018) vs Server (0x73F1020) RealmContext'),
    ('ReloadWorker.MoveFieldCall',    0x2C89B4B, 15, False, 'mov rcx, [rcx+0x1A0]; vzeroupper; call MoveField (ret 0x2C89B5A)'),
    ('MoveField.FlagOffsets',         0x3019492, 32, False, 'MoveFieldDesc +0x0C/+0x0D/+0x0E/+0x0F flag reads in MoveField'),
    ('MoveFieldConsume.Branch0C',     0x301F94F, 21, False, 'MoveFieldDesc +0x0C != 0 branches to ExecuteCrossField (0x301FB70)'),
    ('CrossField.Call3012FF0',        0x301FC1C, 18, False, 'ExecuteCrossField calls [comp+0x518]::TransferField (0x3012FF0)'),
    ('FieldInfo.IsInstanceOffset',    0x2C6A1B1, 7,  False, 'movzx edi, byte ptr [rcx+0x79]; test dil, dil (_isInstance at FieldInfo+0x79)'),
    ('SendAppear.SerializeAndSend',   0x2F43C67, 34, False, 'SendActorAppear calls BuildAppearPackets (0x2F4E620) then SendAppearBatch (0x2F4DDD0)'),
    ('ResolveActors.ServerMgrFind',   0x2F4CF70, 57, False, 'ActorRegistry.Client/Server (0x73F1038/0x73F1040) -> [reg+8]->vt[+0x20] FindActor + Release'),
    ('Stream.GetSizeOffset',          0x16CDFF0, 8,  False, 'mov rax, [rcx+0x10]; mov eax, [rax+8]; ret (Stream buffer ptr +0x10, size +0x08)'),
    ('RebuildHead.NullOwnerCall',     0x0867757, 38, False, 'Detached controller passes rcx=0 to 0x5764A0; caller handles NULL return safely'),
    ('OpenUIAck.PacketHeader',        0x0D8BA16, 27, False, 'packet+0x18 raw ptr, raw+0x03 payload len, packet+0x10 total len - 5 == payload len'),
    ('OpenUIAck.ItemUseInfoRead',     0x0D8BB2B, 35, False, 'reads 4B itemUseInfoKey into [rbp+0x58] after 4B actorKey and checks len == 8'),
    ('OpenUIAck.OpenUICall',          0x0D8BC4F, 57, False, 'checks byte [action+0x18]==0x11 (OpenUI) and calls OpenUI (0x769380)'),
    ('FrameTimer.MenuTimeScaleCall1', 0x0C69AF9, 12, False, 'FrameTimer::Update first call to UiControlManager::GetMenuTimeScale (0x3A7A3D0)'),
    ('FrameTimer.MenuTimeScaleCall2', 0x0C69B8C, 15, False, 'FrameTimer::Update second call to UiControlManager::GetMenuTimeScale (0x3A7A3D0)'),
    ('UiPhase.RequestMenuCloseCall',  0x06F900D, 19, False, 'xor r8d, r8d; [ClientApp+0x20] -> call UiPhaseManager::RequestMenu(mgr, screenId, 0)'),
    ('UiPhase.ScreenFlagsScan',       0x076A6E4, 30, False, 'UiPhaseManager::ProcessTransitions scans 18 active screen flags at [mgr+0x41..+0x52]'),
    ('ServerActor.SerializeComps',    0xBA3BD62, 48, True,  'soft (.sxdata): actor+0x78/0x80 component loop calling comp->vt[+0xC8]'),
    ('SkillComp.SerializeLayout',     0xD2F6ECA, 40, True,  'soft (.sxdata): ServerSkillActorComponent +0x30 hashmap count +0x0C'),
    ('LoadSlot.QueueRequestCall',     0x98EC6C7, 14, True,  'soft (.sxdata): return address 0x98EC6D5 marks save load'),
    ('ManualSave.CheckSaveRulesCall', 0xEA45DDF, 12, True,  'soft (.sxdata): return address 0xEA45DEB marks manual save'),
    ('AutoSave.CheckSaveRulesCall',   0xBD11F84, 19, True,  'soft (.sxdata): return address 0xBD11F97 marks auto save'),
]

OFFSETS = [
    ('Actor.Key',                         0x60),
    ('Actor.Components',                  0x68),
    ('ActorComponents.StatusOrInst',      0x20),
    ('ActorComponents.FieldInfo',         0x1A0),
    ('FieldComp.FieldInfoIndex',          0x28),
    ('FieldInfo.Key',                     0x00),
    ('FieldInfo.LevelNameIndex',          0x0A),
    ('FieldInfo.IsInstance',              0x79),
    ('FieldInfo.IsRollbackOnExit',        0x7A),
    ('MoveFieldDesc.FieldKey',            0x00),
    ('MoveFieldDesc.IsCrossField',        0x0C),
    ('MoveFieldDesc.IsSameFieldReload',   0x0D),
    ('MoveFieldDesc.ReloadFlag2',         0x0E),
    ('ClientApp.LoadingManager',          0x10),
    ('ClientApp.UiPhaseManager',          0x20),
    ('ClientApp.ClientActorManager',      0x30),
    ('UiPhaseMgr.CurrentPhase',           0x30),
    ('UiPhaseMgr.CurrentScreen',          0x32),
    ('UiPhaseMgr.ScreenFlags',            0x41),
    ('WorldSystem.LoadingManager',        0x60),
    ('WorldSystem.InstanceSnapshotMgr',   0x88),
    ('SnapshotMgr.SnapshotPtr',           0xA8),
    ('SessionWrapper.Session',            0x18),
    ('Framework.Connected',               0x112),
    ('LoadingRequest.Stage',              0x18),
    ('LoadingRequest.FlagBF',             0xBF),
    ('LoadingRequest.FlagC8',             0xC8),
    ('LoadingRequest.FlagCC',             0xCC),
    ('LoadingManager.CompletionValue',    0x38),
    ('Tls0.RealmIsServer',                0x1FB),
    ('Scope.Actor',                       0x08),
    ('Scope.Valid',                       0x10),
    ('UserScope.LockOwner',               0x28),
    ('ActorRegistry.ActorMgr',            0x08),
    ('ServerActor.CompArray',             0x78),
    ('ServerActor.CompCount',             0x80),
    ('ServerActor.ChildKeyCount',         0xB8),
    ('OwnerComp.HiddenComp',              0x130),
    ('OwnerHiddenComp.IsHidden',          0x18),
    ('Stream.BufferPtr',                  0x10),
    ('StreamBuf.Size',                    0x08),
    ('SkillComp.List1Ptr',                0x28),
    ('SkillComp.List1Count',              0x10),
    ('SkillComp.Map2Ptr',                 0x30),
    ('SkillComp.Map2Count',               0x0C),
    ('SkillComp.Map2Entries',             0x20),
    ('SkillComp.Map2EntrySubCount',       0x18),
    ('SkillComp.List3Count',              0x60),
    ('SkillComp.List4Count',              0x88),
    ('SkillComp.List5Count',              0x228),
    ('Packet.TotalLen',                   0x10),
    ('Packet.RawPtr',                     0x18),
    ('PacketRaw.PayloadLen',              0x03),
]


def section_of(pe, rva):
    for s in pe.sections:
        if s.VirtualAddress <= rva < s.VirtualAddress + max(s.Misc_VirtualSize, s.SizeOfRawData):
            return s.Name.rstrip(b'\x00').decode('ascii', errors='ignore')
    return '?'


POC1_CALL_CHECKS = [
    ('FrameLoop.CallSite',          0x073A17C, 0x0C6AAD0),
    ('Reload.QueueRequestCall',     0x0787958, 0x08BCE30),
    ('Reload.BuildCall',            0x07879CB, 0x0DC5560),
    ('ReturnInst.Comp20Call',       0x0E8020D, 0x07562A0),
    ('LoadSlot.QueueRequestCall',   0x98EC6D0, 0x08BCE30),
    ('ManualSave.CheckSaveRules',   0xEA45DE6, 0x1AB60C0),
    ('AutoSave.CheckSaveRules',     0xBD11F92, 0x1AB60C0),
    ('ReloadWorker.MoveFieldCall',  0x2C89B55, 0x3019440),
    ('MoveFieldConsume.Branch0C',   0x301F95F, 0x301FB70),
    ('SyncVisible.SendAppear1',     0x2F3BCD1, 0x2F43AC0),
    ('SyncVisible.SendAppear2',     0x2F3BEBE, 0x2F43AC0),
    ('SendAppear.BuildPackets',     0x2F43C6F, 0x2F4E620),
    ('SendAppear.SendBatch',        0x2F43C83, 0x2F4DDD0),
    ('RebuildHead.NullOwnerCall',   0x0867775, 0x05764A0),
    ('FrameTimer.MenuTimeScale1',   0x0C69B00, 0x3A7A3D0),
    ('FrameTimer.MenuTimeScale2',   0x0C69B96, 0x3A7A3D0),
    ('UiPhase.RequestMenuClose1',   0x06F901B, 0x0769AB0),
    ('UiPhase.RequestMenuClose2',   0x08B7CD1, 0x0769AB0),
]


def extract(sites, globals_, code_gates, offsets, call_checks, out_path, pointer_gates=()):
    """Read every site, gate, pointer gate and call check from EXE and write out_path (JSON).

    pointer_gates: (name, slot_rva, expected_target_rva, meaning): the qword at slot must point to target.
    Returns the list of failures (empty when every check passed)."""
    pe = pefile.PE(str(EXE), fast_load=True)
    with open(EXE, 'rb') as f:
        mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
        sha = hashlib.sha256(mm).hexdigest()
        mm.close()

    pdata_dir = pe.OPTIONAL_HEADER.DATA_DIRECTORY[3]
    pdata_entries = list(struct.iter_unpack('<III', pe.get_data(pdata_dir.VirtualAddress, pdata_dir.Size)))
    pdata_starts = {b: (b, e) for b, e, _ in pdata_entries}
    image_base = pe.OPTIONAL_HEADER.ImageBase

    site_rows = []
    gates_failed = []
    seen = set()
    for name, rva, use, desc in sites:
        if name in seen:
            gates_failed.append(f'duplicate site name {name}')
        seen.add(name)
        sig = pe.get_data(rva, 32)
        sec = section_of(pe, rva)
        is_pdata = rva in pdata_starts
        jmp_stub = sig[0] in (0xE9, 0xEB) or sig[:2] == b'\xFF\x25'
        if not is_pdata or jmp_stub:
            gates_failed.append(f'site {name} @{rva:#x}: pdata={is_pdata} jmp_stub={jmp_stub}')
        site_rows.append({
            'name': name,
            'rva': f'0x{rva:x}',
            'use': use,
            'section': sec,
            'pdata_start': is_pdata,
            'pdata_size': (pdata_starts[rva][1] - rva) if is_pdata else 0,
            'jmp_stub': jmp_stub,
            'sig32': sig.hex(' '),
            'meaning': desc,
        })

    gate_rows = []
    for name, rva, length, soft, meaning in code_gates:
        raw_bytes = pe.get_data(rva, length)
        sec = section_of(pe, rva)
        gate_rows.append({
            'name': name,
            'rva': f'0x{rva:x}',
            'len': length,
            'soft': soft,
            'section': sec,
            'bytes': raw_bytes.hex(' '),
            'meaning': meaning,
        })

    ptr_rows = []
    for name, slot, target, meaning in pointer_gates:
        value = struct.unpack('<Q', pe.get_data(slot, 8))[0]
        got = value - image_base
        if got != target:
            gates_failed.append(f'pointer gate {name}: slot {slot:#x} -> {got:#x}, expected {target:#x}')
        ptr_rows.append({'name': name, 'slot': f'0x{slot:x}', 'target': f'0x{target:x}',
                         'section': section_of(pe, slot), 'meaning': meaning})

    # Sanity check direct CALL targets inside key gates
    for label, call_rva, expect_target in call_checks:
        b = pe.get_data(call_rva, 5)
        if b[0] != 0xE8:
            gates_failed.append(f'{label}: expected E8 at {call_rva:#x}, got {b.hex()}')
            continue
        got = call_rva + 5 + struct.unpack('<i', b[1:])[0]
        if got != expect_target:
            gates_failed.append(f'{label}: call at {call_rva:#x} -> {got:#x}, expected {expect_target:#x}')

    out_doc = {
        'patch': '2.06.1',
        'file_version': '1.0.0.3850',
        'sha256': sha,
        'sites': site_rows,
        'globals': [{'name': n, 'rva': f'0x{r:x}', 'source': s} for n, r, s in globals_],
        'gates': gate_rows,
        'pointer_gates': ptr_rows,
        'offsets': [{'name': n, 'value': f'0x{v:x}'} for n, v in offsets],
        'call_checks': [{'name': n, 'call': f'0x{c:x}', 'target': f'0x{t:x}'} for n, c, t in call_checks],
        'gates_failed': gates_failed,
    }
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(out_doc, indent=2), encoding='utf-8')
    print(f'Wrote {out_path}: {len(site_rows)} sites, {len(globals_)} globals, {len(gate_rows)} gates, '
          f'{len(ptr_rows)} pointer gates, {len(call_checks)} call checks, failed={len(gates_failed)}')
    for e in gates_failed:
        print('  FAIL:', e)
    return gates_failed


def main():
    if extract(SITES, GLOBALS, CODE_GATES, OFFSETS, POC1_CALL_CHECKS, OUT):
        sys.exit(1)


if __name__ == '__main__':
    main()
