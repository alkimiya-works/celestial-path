"""Resolve 2.06.1 (1.0.0.3850) RTTI -> COL -> vtable -> Slot2 & static objects for Celestial Path Troc handlers.

Read-only static analysis against CrimsonDesert.exe. Outputs data/2.06.1/phase1_troc_sites.json.
"""

from __future__ import annotations

import json
import os
import struct
import sys
from pathlib import Path

import numpy as np

PROJECT = Path(__file__).resolve().parent.parent
GAME_EXE = Path(os.environ.get(
    "CRIMSON_DESERT_EXE",
    r"C:\Program Files (x86)\Steam\steamapps\common\Crimson Desert\bin64\CrimsonDesert.exe",
))
OUT_JSON = PROJECT / "data" / "2.06.1" / "phase1_troc_sites.json"

TARGET_CLASSES = [
    "TrocTrMoveFieldCheatReq",
    "TrocTrMovePlayerByCheatReq",
    "TrocTrMoveFieldAck",
    "TrocTrReadyBossRushReq",
    "TrocTrReadyBossRushAck",
    "TrocTrSetBossRematchLevelReq",
    "TrocTrSpawnMiniGameCharacterReq",
    "TrocTrSpawnMiniGameCharacterAck",
    "TrocTrUnspawnMiniGameCharacterReq",
    "TrocTrUnspawnMiniGameCharacterAck",
    "TrocTrSpawnItemToGroundByCheatReq",
    "TrocTrCreateItemFromTrItemValueCheatReq",
    "TrocTrKillCheatReq",
    "TrocTrVaryStatCheatReq",
    "TrocTrReloadStageStartReq",
    "TrocTrDoTeleportAck",
    "TrocTrUseItemReq",
    "TrocTrUseInventoryItemReq",
]


def parse_pe_sections(buf: bytes) -> tuple[int, list[dict]]:
    pe_off = struct.unpack_from("<I", buf, 0x3C)[0]
    assert buf[pe_off : pe_off + 4] == b"PE\x00\x00"
    num_sec = struct.unpack_from("<H", buf, pe_off + 6)[0]
    opt_size = struct.unpack_from("<H", buf, pe_off + 20)[0]
    image_base = struct.unpack_from("<Q", buf, pe_off + 24 + 24)[0]
    sec_off = pe_off + 24 + opt_size
    sections = []
    for i in range(num_sec):
        off = sec_off + i * 40
        name = buf[off : off + 8].rstrip(b"\x00").decode("ascii", "ignore")
        vsize, vaddr, rsize, rptr = struct.unpack_from("<IIII", buf, off + 8)
        chars = struct.unpack_from("<I", buf, off + 36)[0]
        sections.append(
            {
                "name": name,
                "vaddr": vaddr,
                "vsize": vsize,
                "rptr": rptr,
                "rsize": rsize,
                "chars": chars,
            }
        )
    return image_base, sections


def off_to_rva(sections: list[dict], file_off: int) -> int | None:
    for s in sections:
        if s["rptr"] <= file_off < s["rptr"] + s["rsize"]:
            return s["vaddr"] + (file_off - s["rptr"])
    return None


def rva_to_off(sections: list[dict], rva: int) -> int | None:
    for s in sections:
        if s["vaddr"] <= rva < s["vaddr"] + max(s["vsize"], s["rsize"]):
            rel = rva - s["vaddr"]
            if rel < s["rsize"]:
                return s["rptr"] + rel
    return None


def rva_section_name(sections: list[dict], rva: int) -> str:
    for s in sections:
        if s["vaddr"] <= rva < s["vaddr"] + max(s["vsize"], s["rsize"]):
            return s["name"]
    return "?"


def main() -> int:
    buf = GAME_EXE.read_bytes()
    image_base, sections = parse_pe_sections(buf)
    print(f"Loaded {GAME_EXE.name}: {len(buf)} bytes, image_base=0x{image_base:X}, sections={[s['name'] for s in sections]}")

    # Build aligned u32 / u64 views over non-code data sections for fast RTTI COL + vtable + static-obj lookup
    data_secs = [s for s in sections if not (s["chars"] & 0x20000000) and s["rsize"] >= 8]

    def find_u32_in_data(val: int) -> list[int]:
        out = []
        for s in data_secs:
            arr = np.frombuffer(buf, dtype="<u4", count=s["rsize"] // 4, offset=s["rptr"])
            idxs = np.nonzero(arr == val)[0]
            for idx in idxs:
                out.append(s["rptr"] + int(idx) * 4)
        return out

    def find_u64_in_data(val: int) -> list[int]:
        out = []
        for s in data_secs:
            arr = np.frombuffer(buf, dtype="<u8", count=s["rsize"] // 8, offset=s["rptr"])
            idxs = np.nonzero(arr == val)[0]
            for idx in idxs:
                out.append(s["rptr"] + int(idx) * 8)
        return out

    # Also discover all UseItem Troc classes dynamically!
    use_item_classes = set()
    p = 0
    while True:
        idx = buf.find(b".?AVTrocTr", p)
        if idx < 0:
            break
        end = buf.find(b"\x00", idx, idx + 120)
        if end > idx:
            rtti = buf[idx:end].decode("ascii", "ignore")
            low = rtti.lower()
            if "useitem" in low or "itemuse" in low or "usable" in low or "field" in low or "instance" in low or "bossrush" in low or "rematch" in low:
                if rtti.endswith("@pa@@"):
                    cls = rtti[4:-5]
                    use_item_classes.add(cls)
        p = idx + 10

    all_targets = sorted(set(TARGET_CLASSES) | {c for c in use_item_classes if "use" in c.lower() or "field" in c.lower() or "bossrush" in c.lower() or "rematch" in c.lower() or "instance" in c.lower()})
    print(f"Resolving {len(all_targets)} Troc classes...")

    results = {}
    for cls in all_targets:
        rtti_str = f".?AV{cls}@pa@@".encode("ascii") + b"\x00"
        pos = buf.find(rtti_str)
        if pos < 0:
            continue
        td_off = pos - 0x10
        td_rva = off_to_rva(sections, td_off)
        if td_rva is None:
            continue

        # COL has signature=1 (u32), offset=0, cdOffset=0, pTypeDescriptor=td_rva at +0x0C, pClassDescriptor at +0x10, pSelf=col_rva at +0x14
        col_rvas = []
        for hit_off in find_u32_in_data(td_rva):
            col_off = hit_off - 0x0C
            if col_off < 0:
                continue
            col_rva = off_to_rva(sections, col_off)
            if col_rva is None:
                continue
            sig, offset, cd_off, p_td, p_chd, p_self = struct.unpack_from("<IIIIII", buf, col_off)
            if sig == 1 and offset == 0 and p_td == td_rva and p_self == col_rva:
                col_rvas.append(col_rva)

        vtables = []
        for col_rva in col_rvas:
            col_va = image_base + col_rva
            for meta_off in find_u64_in_data(col_va):
                vt_off = meta_off + 8
                vt_rva = off_to_rva(sections, vt_off)
                if vt_rva is None:
                    continue
                slots = [struct.unpack_from("<Q", buf, vt_off + i * 8)[0] - image_base for i in range(4)]
                slot2_rva = slots[2]
                # Find static handler object(s) pointing to vt_va
                vt_va = image_base + vt_rva
                objs = []
                for obj_off in find_u64_in_data(vt_va):
                    obj_rva = off_to_rva(sections, obj_off)
                    if obj_rva is None:
                        continue
                    msg_id = struct.unpack_from("<H", buf, obj_off + 0x0C)[0]
                    disabled = buf[obj_off + 0x21]
                    raw_name = buf[obj_off + 0x22 : obj_off + 0x22 + 64].split(b"\x00", 1)[0].decode("ascii", "ignore")
                    objs.append(
                        {
                            "obj_rva": hex(obj_rva),
                            "section": rva_section_name(sections, obj_rva),
                            "msg_id": msg_id,
                            "disabled_flag": disabled,
                            "embedded_name": raw_name,
                        }
                    )
                vtables.append(
                    {
                        "vtable_rva": hex(vt_rva),
                        "slot0_rva": hex(slots[0]),
                        "slot1_rva": hex(slots[1]),
                        "slot2_rva": hex(slot2_rva),
                        "slot2_section": rva_section_name(sections, slot2_rva),
                        "static_objects": objs,
                    }
                )
        results[cls] = {"td_rva": hex(td_rva), "vtables": vtables}
        if vtables:
            v0 = vtables[0]
            o0 = v0["static_objects"][0] if v0["static_objects"] else {}
            print(
                f"  {cls:46s} slot2={v0['slot2_rva']:10s} ({v0['slot2_section']:7s}) "
                f"obj={o0.get('obj_rva','-'):10s} msg={o0.get('msg_id','-')} name={o0.get('embedded_name','-')}"
            )

    # Also locate key strings for ReturnFromInstanceField, _isRollbackOnExit, _isInstance, _isLootable, _disableInstantRevive, _disableGamePlayTrigger
    str_sites = {}
    for kw in [
        "ReturnFromInstanceField",
        "_isInstance",
        "_isRollbackOnExit",
        "_isLootable",
        "_disableGamePlayTrigger",
        "_disableInstantRevive",
        "eErrNoHasntEnterFieldPermision",
        "BossRushField",
        "RematchField",
        "RoguelikeField",
    ]:
        pat = kw.encode("ascii") + b"\x00"
        hits = []
        p = 0
        while True:
            idx = buf.find(pat, p)
            if idx < 0:
                break
            rva = off_to_rva(sections, idx)
            if rva is not None:
                hits.append({"rva": hex(rva), "section": rva_section_name(sections, rva)})
            p = idx + 1
        str_sites[kw] = hits
        print(f"STRING {kw:32s}: {hits}")

    out = {"exe": str(GAME_EXE), "troc_classes": results, "string_sites": str_sites}
    OUT_JSON.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Saved {OUT_JSON}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
