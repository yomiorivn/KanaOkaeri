#!/usr/bin/env python3
"""
Inject approved PNGs from extracted_images/ggd_png/Imagens editadas/Aprovadas back into GGD (SM2MPX10 / GGPFAIKE).
Creates GGD.bak on first run if it does not exist.
"""

import shutil
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kana_isf as k
from extract_images import decrypt_ggp_to_png


def encrypt_png_to_ggp(orig_raw: bytes, new_png: bytes) -> bytes:
    if orig_raw[:8] != b"GGPFAIKE":
        raise ValueError("Original entry is not GGPFAIKE")
    key = bytes(a ^ b for a, b in zip(b"GGPFAIKE", orig_raw[0x0C:0x14]))
    off = struct.unpack_from("<I", orig_raw, 0x14)[0]
    hdr = bytearray(orig_raw[:off])
    struct.pack_into("<I", hdr, 0x18, len(new_png))
    enc = bytes(b ^ key[i & 7] for i, b in enumerate(new_png))
    return bytes(hdr) + enc


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    ggd_path = root / "GGD"
    bak_path = root / "GGD.bak"
    apr_dir = root / "extracted_images" / "ggd_png" / "Imagens editadas" / "Aprovadas"

    if not bak_path.exists():
        shutil.copy2(ggd_path, bak_path)
        print(f"Backup created: {bak_path}")

    approved = {p.stem.upper(): p.read_bytes() for p in sorted(apr_dir.glob("*.png"))}
    print(f"Approved PNGs to inject: {len(approved)}")

    pack_name, unk, files = k.read_sm2mpx10(bak_path)
    updated = []
    injected = []
    for name, raw in files:
        stem = Path(name).stem.upper()
        if stem in approved and raw[:8] == b"GGPFAIKE":
            new_raw = encrypt_png_to_ggp(raw, approved[stem])
            updated.append((name, new_raw))
            injected.append(name)
        else:
            updated.append((name, raw))

    k.write_sm2mpx10(ggd_path, pack_name, unk, updated)
    print(f"Rebuilt {ggd_path} ({len(injected)} entries replaced): {injected}")

    # Round-trip verification
    _, _, verify_files = k.read_sm2mpx10(ggd_path)
    verified = 0
    for name, raw in verify_files:
        stem = Path(name).stem.upper()
        if stem in approved:
            dec = decrypt_ggp_to_png(raw)
            assert dec == approved[stem], f"Round-trip mismatch on {name}!"
            verified += 1
    print(f"Round-trip verification PASSED for {verified}/{len(approved)} images!")


if __name__ == "__main__":
    main()
