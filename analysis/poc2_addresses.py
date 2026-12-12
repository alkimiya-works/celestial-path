"""Extract and verify the 2.06.1 (1.0.0.3850) addresses, 32-byte signatures, ABI code gates and pointer gates
for Celestial Path PoC #2 (combat loop) directly from the installed CrimsonDesert.exe (read-only).

PoC #2 is a superset of PoC #1: every PoC #1 site, global, gate and offset is kept, then the server-side
combat additions are appended. Each PoC #2 code gate also carries the instruction fragments its bytes must
disassemble to (checked here with capstone), so a gate documents what our C code relies on, not only bytes.

Sources: direct disassembly of CrimsonDesert.exe, CDAL 0.8.0 catalog IDs (offline reference), MIT Trinity
Fork patterns, and the read-only CrimsonDesertBountyHunt A2 research (reports/a2-static-analysis-2026-12-03.md).

    python -I analysis/poc2_addresses.py

Outputs: data/2.06.1/poc2_addresses.json (input of source/gen_gates.py).
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import poc1_addresses as p1  # noqa: E402  (also puts ANALYSIS_DEPS_DIR on sys.path)
from capstone import Cs, CS_ARCH_X86, CS_MODE_64  # noqa: E402

OUT = p1.PROJECT / 'data' / '2.06.1' / 'poc2_addresses.json'

# ---------------------------------------------------------------------------------------------- sites ----
# H = hooked, C = called, R = reference only (signature-gated because our logic depends on its body).
POC2_SITES = [
    ('ServerRequest.ExecuteQueuedEvent',    0x2B38C30, 'H', 'CDAL 341: server event dispatch (u64(opaque, event, u64, u8* keep_going)); combat pump runs after the 349 call'),
    ('TrocTrMoveActorReq.Slot2',            0x2D8FCC0, 'H', 'CDAL 3038: server move request; sender with [+0x88]+1 == 1 is the player body (server player key)'),
    ('ICreateServerActorDesc.ApplyToActor', 0x2B58450, 'H', 'descriptor apply (u32*(desc, u32* err, field, actor)); result 0 = applied; captures spawned keys'),
    ('Error.Lookup',                        0x16D7040, 'H', 'error table lookup (void*(table, const u32* code)); captures worker refusal codes by return address'),
    ('ServerStatus.NotifyDead',             0x2D553D0, 'H', 'CDAL 389: void(status, source_actor, u64 time, u8 reason, u8 flag); owner = [status+8]'),
    ('TrocTrSpawnCharacterCheatReq.Slot2',  0x2DE45C0, 'C', 'CDAL 3445: spawn handler (u32*(handler, u32* err, packet)); 58-byte payload'),
    ('SpawnCharacterCheat.Worker',          0x3096A00, 'R', 'spawn worker called by 3445; Error.Lookup return addresses inside it are spawn refusals'),
    ('Relation.Query',                      0x253A660, 'H', 'RelQuery (u8(actorA, actorB, u8 static, r9 unused)): 0 Enemy, 1 Neutral, 2 Ally, 3, 4; both realms'),
    ('TrocTrKillCheatReq.Slot2',            0x2DE5670, 'C', 'kill handler: 8-byte payload {u32 target key, u32 lethal flag (0 = kill)}'),
    ('KillCheat.Worker',                    0x3098AA0, 'R', 'kill worker: admin gate selector 2, ApplyStatDelta(-HP), status vfunc +0x158 -> HandleDead -> NotifyDead'),
    ('TrocTrVaryStatCheatReq.Slot2',        0x2DE52B0, 'C', 'VaryStat handler: 15-byte payload {u32 key, u32 stat, u8 op, i32 amount, u8 modeA, u8 modeB}'),
    ('VaryStatCheat.Worker',                0x3097A90, 'R', 'VaryStat worker: admin gate selector 3, amount * 1000, op 0 current / 1 max / 2 regen'),
    ('TrocTrSpawnItemToGroundByCheatReq.Slot2', 0x2E339F0, 'C', 'ground item handler: 236-byte payload {u32 item, i64 count, i16 enchant, ..., quat @190, pos @206}'),
    ('SpawnItemToGround.Worker',            0x309C9D0, 'R', 'ground item worker: TrItemValue::Construct + drop at the requested world position'),
    ('TrocTrCreateItemFromTrItemValueCheatReq.Slot2', 0x2E337C0, 'C', 'inventory item handler: 369-byte TrItemValue payload parsed by 0x27A2E30'),
    ('CreateItemFromTrItemValue.Worker',    0x309C7F0, 'R', 'inventory item worker: pushes the item into the sender holder inventory'),
]

POC2_GLOBALS = [
    ('ServerActorManager.vtable',           0x60FA878, 'expected vtable of [RealmContext.Server + 0x10]'),
    ('SpawnCheatHandler.Object',            0x70E0FC0, 'static TrocTrSpawnCharacterCheatReq handler (vtable +0, u16 msg id +0x0C, disabled byte +0x21)'),
    ('SpawnCheatHandler.vtable',            0x60F8A78, 'vtable .?AVTrocTrSpawnCharacterCheatReq@pa@@'),
    ('CheatCleanupEnabled',                 0x738E268, 'byte set by static init 0x27250F; despawn case 9 (reason 0x21) runs only when nonzero'),
    ('KillCheatHandler.Object',             0x70E1290, 'static TrocTrKillCheatReq handler (static init 0x260DE5)'),
    ('KillCheatHandler.vtable',             0x60F8AB8, 'vtable .?AVTrocTrKillCheatReq@pa@@'),
    ('VaryStatCheatHandler.Object',         0x70E1200, 'static TrocTrVaryStatCheatReq handler (static init 0x260D95)'),
    ('VaryStatCheatHandler.vtable',         0x60F8AD8, 'vtable .?AVTrocTrVaryStatCheatReq@pa@@'),
    ('ItemGroundHandler.Object',            0x70E71A0, 'static TrocTrSpawnItemToGroundByCheatReq handler (static init 0x2642B5)'),
    ('ItemGroundHandler.vtable',            0x60F7D78, 'vtable .?AVTrocTrSpawnItemToGroundByCheatReq@pa@@'),
    ('CreateItemHandler.Object',            0x70E7110, 'static TrocTrCreateItemFromTrItemValueCheatReq handler (static init 0x264265)'),
    ('CreateItemHandler.vtable',            0x60F7D98, 'vtable .?AVTrocTrCreateItemFromTrItemValueCheatReq@pa@@'),
    ('ServerNormalInGameActor.vtable',      0x60F2708, 'class created by the cheat spawn path (CDAL 1932); reclaim only actors with this vptr'),
    ('Actor.RequestLeaveStub',              0x235FEA0, 'Actor::RequestLeave jmp stub -> .sxdata 0xCE3C710 (u32*(actor, u32* res, u8 reason, u32 arg)); called, never hooked'),
    ('RequestLeave.CheatDespawnArg',        0x737BC68, 'u32 arg the cheat-cleanup despawn passes with reason 0x19 (0x3090000)'),
    ('ErrNo.TrocParse',                     0x735D638, 'u32 code: Troc payload parse / length mismatch'),
    ('ErrNo.BadArgument',                   0x735D640, 'u32 code: worker bad argument (e.g. key 0)'),
    ('ErrNo.StatTargetMissing',             0x735D6AC, 'u32 code: VaryStat target not found'),
    ('ErrNo.AdminGate',                     0x737BD28, 'u32 code: admin component gate failed'),
    ('ErrNo.NoInventoryHolder',             0x737B554, 'u32 code: item worker found no inventory holder'),
    ('ErrNo.BadEnchant',                    0x737AFB4, 'u32 code: bad enchant level'),
    ('ErrNo.TooManySockets',                0x737B53C, 'u32 code: too many sockets'),
    ('ErrNo.LeaveRefused',                  0x735D5FC, 'u32 code: RequestLeave refused (actor already leaving)'),
]

# name, rva, length, soft, meaning, expected capstone fragments (call targets printed as absolute VAs are
# normalised to RVAs before matching).
POC2_CODE_GATES = [
    ('Pump.CallSite349', 0x2B3769D, 0x19, False,
     '349 calls 341 here; the combat pump runs only when 341 returns to 0x2B376B2',
     ['lea r9, [rsp + 0x90]', 'mov rdx, rdi', 'call 0x2b38c30', 'cmp byte ptr [rdi + 0x78], 0']),
    ('Pump.ContinueFlag341', 0x2B38C5B, 0x10, False,
     '*(u8*)r9 is the 349 loop-continue flag: 341 writes 0 and returns when [rdx+0x60] is null',
     ['mov byte ptr [r9], 1', 'mov r13, qword ptr [rdx + 0x60]', 'mov byte ptr [r9], dil']),
    ('SpawnHandler.WorkerCall', 0x2DE4814, 0xF, False,
     '3445 hands the parsed request to the worker 0x3096A00',
     ['lea r8, [rbp + 0x68]', 'mov rdx, r14', 'mov rcx, rsi', 'call 0x3096a00']),
    ('Worker.ErrorLookupCall', 0x3096A73, 0x15, False,
     'worker refusal: rdx points to the u32 error code passed to Error.Lookup',
     ['mov dword ptr [rbp + 0x668], ebx', 'lea rdx, [rbp + 0x668]', 'call 0x16d7040']),
    ('CreateOne.ApplyCall', 0x2F3D3BF, 0x17, False,
     'after CreateNormalAndRegister the descriptor slot 3 (apply, 0x2B58450) receives the new actor in r9',
     ['mov r9, r14', 'lea rdx, [rbp - 0x19]', 'mov rcx, r15', 'call qword ptr [rax + 0x18]']),
    ('Apply.StatusComponent', 0x2B5848B, 0x13, False,
     'ServerStatusActorComponent = [[actor+0x68]+0x20]; spawn reason D stored at +0x2F0',
     ['mov rax, qword ptr [r9 + 0x68]', 'mov r10, qword ptr [rax + 0x20]', 'mov byte ptr [r10 + 0x2f0], al']),
    ('SpawnHandler.ObjectInit', 0x260C55, 0xE, False,
     'static initializer stores vtable 0x60F8A78 into the handler object 0x70E0FC0',
     ['lea rax, [rip + 0x5e97e1c]', 'mov qword ptr [rip + 0x6e8035d], rax']),
    ('RefTransform.SnapshotCopy', 0x1A2C6CC, 0x19, False,
     'read lock on [actor+8], then copy the 0x78-byte snapshot at [[actor+0x68]+0x1A0]+0x98',
     ['call 0x3f0370', 'mov rax, qword ptr [rbx + 0x68]', 'mov rcx, qword ptr [rax + 0x1a0]']),
    ('RefTransform.ScopeRelease', 0x1A2C7D0, 0x16, False,
     'key-lookup scope vptr reset to ScopeAttacherBase (0x5CD4A00) then released with 0x16E3A50',
     ['lea rax, [rip + 0x42a8229]', 'lea rcx, [rsp + 0x20]', 'call 0x16e3a50']),
    ('NotifyDead.OwnerRead', 0x2D55405, 0xB, False,
     '389 keeps the reason byte in r12 and reads the victim owner actor from [status+8]',
     ['movzx r12d, r9b', 'mov rdi, rcx', 'mov rsi, qword ptr [rcx + 8]']),
    ('NotifyDead.KindInfoRead', 0x2D55440, 0xB, False,
     '389 reads [owner+0x88]+1 (actor kind; 1 = player body)',
     ['mov rax, qword ptr [rsi + 0x88]', 'movzx ecx, byte ptr [rax + 1]']),
    ('Despawn.SpawnReasonTable', 0x308ECCB, 0x2D, True,
     'soft: despawn routine switches on spawn reason; reason 0x21 alone takes case 9 (cheat cleanup)',
     ['movzx ebx, byte ptr [rax + 0x2f0]', 'cmp bl, 0x29', 'jmp rcx']),
    ('Despawn.PerActorDistanceRead', 0x309061F, 8, True,
     'soft: CDAL 5271 compares against the per-actor despawn distance +0x49C',
     ['vmovss xmm6, dword ptr [rcx + 0x49c]']),
    # --- RelQuery (scoped twisted-ally hostility) ---
    ('RelQuery.ArgSave', 0x253A684, 0xA, False,
     'RelQuery keeps r8b (static flag), rdx (actor B) and rcx (actor A): arguments are actor objects',
     ['movzx r13d, r8b', 'mov rbx, rdx', 'mov r15, rcx']),
    ('RelQuery.AllyResult', 0x253A8A0, 0x16, False,
     'same-key/same-owner helper 0x253AAC0 makes the answer 2 (Ally)',
     ['lea r9, [rbp - 0x29]', 'mov rdx, rbx', 'mov rcx, r15', 'call 0x253aac0', 'test al, al', 'mov dil, 2']),
    ('RelQuery.ReturnByte', 0x253AA93, 4, False,
     'the relation is returned zero-extended in eax from dil',
     ['movzx eax, dil']),
    ('RelAlly.KeyCompare', 0x253AAED, 6, False,
     'actor key at +0x60 on both arguments',
     ['mov eax, dword ptr [rdx + 0x60]', 'cmp dword ptr [rcx + 0x60], eax']),
    ('AiAggro.AllyPurgeSite', 0xA72591, 0x15, False,
     'client AI drops aggro (RemoveHate) when RelQuery answers 2: the hook must answer Enemy, not only AddHate',
     ['xor r8d, r8d', 'mov rcx, qword ptr [r15 + 8]', 'call 0x253a660', 'cmp al, 2']),
    ('Crime.EnemyCheckSite', 0x298A857, 0x16, False,
     'CheckCrimeTarget returns false when RelQuery answers 0: forced-Enemy pairs raise no crime or wanted level',
     ['mov r8b, 1', 'call 0x253a660', 'test al, al']),
    # --- kill + reclaim ---
    ('KillHandler.DecodeAndWorkerCall', 0x2DE5779, 0x2F, False,
     'kill handler: consumed length must equal payload length, then worker(handler, ctx, &key, &lethal)',
     ['movzx eax, word ptr [r15 + 3]', 'cmp dword ptr [rbp + 0x1b], eax', 'lea r9, [rbp + 0x7f]',
      'lea r8, [rbp + 0x77]', 'call 0x3098aa0']),
    ('KillWorker.AdminGate', 0x3098B6A, 0x2C, False,
     'sender [+0xA0] user actor -> [+0x68] -> [+0x130] admin component vfunc +0x140(2): sender must be the player body',
     ['mov r15, qword ptr [rdx]', 'mov rax, qword ptr [r15 + 0xa0]', 'mov rcx, qword ptr [rcx + 0x130]',
      'mov edx, 2', 'call qword ptr [rax + 0x140]']),
    ('KillWorker.HandleDeadVcall', 0x30990B4, 0xE, False,
     'kill worker reaches the death pipeline through status vfunc +0x158 (HandleDead -> NotifyDead)',
     ['mov rcx, qword ptr [rbp - 0x70]', 'mov r10, qword ptr [rax + 0x158]']),
    ('AdminComp.AlwaysTrue', 0x3B8F80, 3, False,
     'CommonAdminActorComponent vfunc +0x140 returns true for every selector (no real cheat permission)',
     ['mov al, 1', 'ret']),
    ('Despawn.CheatLeaveCall', 0x3090000, 0x17, False,
     'cheat-cleanup despawn: RequestLeave(actor, &res, 0x19, [0x737BC68]) - the call our reclaim mirrors',
     ['mov r9d, dword ptr [rip + 0x42ebc61]', 'mov r8b, 0x19', 'call 0x235fea0']),
    ('RequestLeave.Stub', 0x235FEA0, 5, False,
     'Actor::RequestLeave entry is a jmp stub into .sxdata',
     ['jmp 0xce3c710']),
    ('RequestLeave.Body', 0xCE3C710, 0x23, True,
     'soft (.sxdata): RequestLeave(actor rcx, u32* res rdx, u8 reason r8b, u32 arg r9d); reclaim is disabled if it differs',
     ['mov edi, r9d', 'movzx ebp, r8b', 'mov rsi, rdx', 'mov r14, rcx', 'lea rbx, [rcx + 0x18]']),
    ('RequestLeave.StateGuard', 0xCE3C742, 0x18, True,
     'soft (.sxdata): refuses actors whose state word +0x5E is 0x20/0x40 (already leaving); stores reason/arg otherwise',
     ['movzx ecx, word ptr [r14 + 0x5e]', 'cmp cx, 8', 'mov edx, 0xffdf']),
    # --- boss scaling ---
    ('VaryStatHandler.WorkerCall', 0x2DE54A8, 0x37, False,
     'VaryStat handler passes key, stat, op, amount, modeA, modeB to the worker 0x3097A90',
     ['lea rax, [rbp + 0x77]', 'lea rax, [rbp + 0x7f]', 'lea rax, [rbp - 1]', 'lea rax, [rbp - 0x49]',
      'lea r9, [rbp + 3]', 'lea r8, [rbp - 0x11]', 'call 0x3097a90']),
    ('VaryStatWorker.AdminGate', 0x3097B5B, 0x2C, False,
     'VaryStat admin gate selector 3 on the sender user actor',
     ['mov r13, qword ptr [rdx]', 'mov rax, qword ptr [r13 + 0xa0]', 'mov edx, 3', 'call qword ptr [rax + 0x140]']),
    ('VaryStatWorker.AmountScale', 0x3097E07, 0xA, False,
     'VaryStat multiplies the signed amount by 1000 (internal fixed point)',
     ['movsxd rax, dword ptr [rdi]', 'imul rsi, rax, 0x3e8']),
    # --- rewards ---
    ('ItemGroundHandler.StructParse', 0x2E33BAF, 0xD, False,
     'ground item handler parses the drop struct with 0x279AC80 after key/count/enchant',
     ['lea rdx, [rbp - 0x20]', 'lea rcx, [rbp - 0x80]', 'call 0x279ac80']),
    ('ItemGroundHandler.WorkerCall', 0x2E33C03, 0x16, False,
     'ground item handler calls the worker 0x309C9D0 with the count and key',
     ['lea r9, [rbp - 0x50]', 'lea r8, [rbp + 0x118]', 'mov rdx, r14', 'mov rcx, rsi', 'call 0x309c9d0']),
    ('ItemDropStruct.RotPosReads', 0x279ACD9, 0x2A, False,
     'drop struct: Transform +0x88 (40B), drop quat +0xB0 (16B), drop pos +0xC0 (12B) => wire quat @190, pos @206',
     ['lea rdx, [rdi + 0xb0]', 'call 0x16ced10', 'lea rdx, [rdi + 0xc0]', 'mov r8d, 0xc']),
    ('DropCore.RotPosUse', 0x2F877E8, 0x28, False,
     'drop core uses only struct +0xC0 (position) and +0xB0 (rotation)',
     ['mov rcx, qword ptr [rsp + 0x198]', 'vmovsd xmm0, qword ptr [rcx + 0xc0]', 'vmovups xmm0, xmmword ptr [rcx + 0xb0]']),
    ('CreateItemHandler.ParseAndWorker', 0x2E3386F, 0x46, False,
     'inventory item handler: TrItemValue parse 0x27A2E30, length check, worker 0x309C7F0',
     ['call 0x27a2e30', 'test al, al', 'movzx eax, word ptr [r15 + 3]', 'lea r8, [rbp - 0x30]', 'call 0x309c7f0']),
    ('TrItemParse.Loop5', 0x27A2FAE, 7, False, 'TrItemValue parser: 5 x {u32, u16, u8} records', ['inc ebx', 'cmp ebx, 5']),
    ('TrItemParse.Loop12', 0x27A301D, 7, False, 'TrItemValue parser: 12 x 13-byte records', ['inc ebx', 'cmp ebx, 0xc']),
    ('TrItemParse.Loop6', 0x27A31B4, 7, False, 'TrItemValue parser: 6 x {u8, i32} records', ['inc ebx', 'cmp ebx, 6']),
    ('TrItemParse.Loop3', 0x27A3253, 0xB, False, 'TrItemValue parser: 3 x {u32, u8, u32} records', ['inc r14d', 'add rbx, 0xc', 'cmp r14d, 3']),
    # --- handler objects (static initialisers) ---
    ('KillHandler.ObjectInit', 0x260DE5, 0xE, False, 'static init stores vtable 0x60F8AB8 into 0x70E1290',
     ['lea rax, [rip + 0x5e97ccc]', 'mov qword ptr [rip + 0x6e8049d], rax']),
    ('VaryStatHandler.ObjectInit', 0x260D95, 0xE, False, 'static init stores vtable 0x60F8AD8 into 0x70E1200',
     ['lea rax, [rip + 0x5e97d3c]', 'mov qword ptr [rip + 0x6e8045d], rax']),
    ('ItemGroundHandler.ObjectInit', 0x2642B5, 0xE, False, 'static init stores vtable 0x60F7D78 into 0x70E71A0',
     ['lea rax, [rip + 0x5e93abc]', 'mov qword ptr [rip + 0x6e82edd], rax']),
    ('CreateItemHandler.ObjectInit', 0x264265, 0xE, False, 'static init stores vtable 0x60F7D98 into 0x70E7110',
     ['lea rax, [rip + 0x5e93b2c]', 'mov qword ptr [rip + 0x6e82e9d], rax']),
]

# name, slot RVA, expected target RVA, meaning
POC2_POINTER_GATES = [
    ('TrocTrMoveActorReq.vtable[2]',            0x60F9FC8, 0x2D8FCC0, 'vtable .?AVTrocTrMoveActorReq@pa@@ at 0x60F9FB8'),
    ('TrocTrSpawnCharacterCheatReq.vtable[2]',  0x60F8A88, 0x2DE45C0, 'vtable .?AVTrocTrSpawnCharacterCheatReq@pa@@ at 0x60F8A78'),
    ('ServerActorManager.vtable[5]',            0x60FA8A0, 0x2EBA910, 'vtable .?AVServerActorManager@pa@@ at 0x60FA878, slot +0x28 (key lookup)'),
    ('ICreateServerActorDesc.vtable[3]',        0x60D95A8, 0x2B58450, 'vtable .?AVICreateServerActorDesc@pa@@ at 0x60D9590, slot +0x18 (apply)'),
    ('ServerField.vtable[17]',                  0x60FE188, 0x2F3CA00, 'vtable .?AVServerField@pa@@ at 0x60FE100, slot +0x88 (CreateActors)'),
    ('TrocTrKillCheatReq.vtable[2]',            0x60F8AC8, 0x2DE5670, 'vtable 0x60F8AB8 slot +0x10'),
    ('TrocTrVaryStatCheatReq.vtable[2]',        0x60F8AE8, 0x2DE52B0, 'vtable 0x60F8AD8 slot +0x10'),
    ('TrocTrSpawnItemToGroundByCheatReq.vtable[2]', 0x60F7D88, 0x2E339F0, 'vtable 0x60F7D78 slot +0x10'),
    ('TrocTrCreateItemFromTrItemValueCheatReq.vtable[2]', 0x60F7DA8, 0x2E337C0, 'vtable 0x60F7D98 slot +0x10'),
    ('CommonAdminActorComponent.vtable[40]',    0x5ED5530, 0x3B8F80, 'admin gate vfunc +0x140 -> mov al,1; ret'),
    ('ServerStatusActorComponent.vtable[96]',   0x60F51C0, 0x2D553D0, 'vtable 0x60F4EC0 slot +0x300 = NotifyDead (389)'),
    ('ServerNormalInGameActor.vtable[16]',      0x60F2708 + 0x80, 0x2CFB8F0, 'vtable 0x60F2708 slot +0x80 (RequestLeave sets state 0x20)'),
    ('ServerNormalInGameActor.vtable[34]',      0x60F2708 + 0x110, 0x2CFB320, 'vtable 0x60F2708 slot +0x110 = ServerActor::Leave'),
]

POC2_CALL_CHECKS = [
    ('Pump.Call349To341',          0x2B376AD, 0x2B38C30),
    ('SpawnHandler.WorkerCall',    0x2DE481E, 0x3096A00),
    ('Worker.ErrorLookupCall',     0x3096A83, 0x16D7040),
    ('KillHandler.WorkerCall',     0x2DE57A3, 0x3098AA0),
    ('VaryStatHandler.WorkerCall', 0x2DE54DA, 0x3097A90),
    ('ItemGround.WorkerCall',      0x2E33C14, 0x309C9D0),
    ('ItemGround.StructParse',     0x2E33BB7, 0x279AC80),
    ('CreateItem.Parse',           0x2E3386F, 0x27A2E30),
    ('CreateItem.WorkerCall',      0x2E338B0, 0x309C7F0),
    ('Despawn.CheatLeave1',        0x3090012, 0x235FEA0),
    ('Despawn.CheatLeave2',        0x3090058, 0x235FEA0),
    ('AiAggro.RelQuery',           0xA7259D,  0x253A660),
    ('Crime.RelQuery',             0x298A860, 0x253A660),
]

POC2_OFFSETS = [
    ('Actor.KindInfo',                    0x88),
    ('Actor.UserActor',                   0xA0),
    ('ServerStatus.Owner',                0x08),
    ('ServerStatus.SpawnReason',          0x2F0),
    ('ServerStatus.PayloadE',             0x300),
    ('ServerStatus.DespawnDistance',      0x49C),
    ('CommonStatus.DeadFlag',             0x293),
    ('TrocHandler.MsgId',                 0x0C),
    ('TrocHandler.Disabled',              0x21),
    ('Packet.Sender',                     0x00),
    ('Packet.Trusted',                    0x38),
    ('RealmContext.ActorManager',         0x10),
    ('UserActorComps.ChildContainer',     0x18),
    ('ChildContainer.Owner',              0x08),
    ('ChildContainer.Slots',              0x18),
    ('ChildContainer.Capacity',           0x20),
    ('Actor.StateWord',                   0x5E),
    ('Actor.ParentKey',                   0xAC),
    ('Actor.Flag94',                      0x94),
]

SITES = p1.SITES + POC2_SITES
GLOBALS = p1.GLOBALS + POC2_GLOBALS
CODE_GATES = p1.CODE_GATES + [g[:5] for g in POC2_CODE_GATES]
OFFSETS = p1.OFFSETS + POC2_OFFSETS
CALL_CHECKS = p1.POC1_CALL_CHECKS + POC2_CALL_CHECKS


def fragment_failures():
    """Disassemble every PoC #2 code gate and require each expected fragment (in order of appearance)."""
    pe = p1.pefile.PE(str(p1.EXE), fast_load=True)
    base = pe.OPTIONAL_HEADER.ImageBase
    md = Cs(CS_ARCH_X86, CS_MODE_64)
    failures = []
    for name, rva, length, _soft, _meaning, fragments in POC2_CODE_GATES:
        code = pe.get_data(rva, length)
        text = []
        for ins in md.disasm(code, base + rva):
            op = ins.op_str
            if ins.mnemonic in ('call', 'jmp') and op.startswith('0x'):
                op = f'{int(op, 16) - base:#x}'
            text.append(f'{ins.mnemonic} {op}'.strip())
        joined = ' ; '.join(text)
        pos = 0
        for frag in fragments:
            at = joined.find(frag, pos)
            if at < 0:
                failures.append(f'gate {name} @{rva:#x}: fragment "{frag}" missing in "{joined}"')
                break
            pos = at + len(frag)
    return failures


def main():
    failed = p1.extract(SITES, GLOBALS, CODE_GATES, OFFSETS, CALL_CHECKS, OUT, pointer_gates=POC2_POINTER_GATES)
    frag_failed = fragment_failures()
    for f in frag_failed:
        print('  FAIL:', f)
    if frag_failed:
        import json
        doc = json.loads(OUT.read_text(encoding='utf-8'))
        doc['gates_failed'] = doc['gates_failed'] + frag_failed
        OUT.write_text(json.dumps(doc, indent=2), encoding='utf-8')
    if failed or frag_failed:
        sys.exit(1)
    print(f'Fragment checks passed for {len(POC2_CODE_GATES)} PoC #2 code gates.')


if __name__ == '__main__':
    main()
