"""Generate a C/C++ header embedding a binary asset into a static byte array.

    python -I gen_embedded_asset.py <input_file> <output_header> <symbol_name>
"""
import sys
from pathlib import Path


def main():
    if len(sys.argv) != 4:
        raise SystemExit("Usage: gen_embedded_asset.py <input> <output.h> <symbol>")
    src = Path(sys.argv[1])
    dst = Path(sys.argv[2])
    sym = sys.argv[3]
    data = src.read_bytes()
    dst.parent.mkdir(parents=True, exist_ok=True)
    with dst.open("w", encoding="utf-8", newline="\n") as f:
        f.write(f"/* Generated from {src.name} ({len(data)} bytes). Do not edit. */\n")
        f.write("#pragma once\n#include <stddef.h>\n#include <stdint.h>\n")
        f.write(f"static const uint8_t {sym}[{len(data)}] = {{\n")
        for i in range(0, len(data), 16):
            chunk = data[i:i + 16]
            f.write("    " + ",".join(f"0x{b:02X}" for b in chunk) + ",\n")
        f.write("};\n")
        f.write(f"static const size_t {sym}_size = {len(data)}u;\n")
    print(f"Embedded {src.name} ({len(data)} B) -> {dst.name}")


if __name__ == "__main__":
    main()
