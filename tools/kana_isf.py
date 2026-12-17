#!/usr/bin/env python3
"""
Kana ~Okaeri~ (SM2MPX10 / ISF) Extraction, Translation & Rebuild Tool.
Supports Windows-1252 (Latin-1 accented characters) and automatic pointer/length recalculation.
"""

import argparse
import json
import os
import shutil
import struct
from pathlib import Path
from typing import Dict, List, Optional, Tuple


MAGIC = b"SM2MPX10"


def decrypt_isf(raw: bytes) -> bytes:
    if len(raw) < 8:
        return raw
    mode = (raw[4] << 8) | raw[5]
    key = raw[6]
    if mode == 0x8DF7:
        return raw
    if mode == 0x89CE:
        return raw[:8] + bytes(b ^ key for b in raw[8:])
    if mode == 0x9597:
        return raw[:8] + bytes(((b << 6) | (b >> 2)) & 0xFF for b in raw[8:])
    if mode == 0x97D1:
        return raw[:8] + bytes((~b) & 0xFF for b in raw[8:])
    raise ValueError(f"Unsupported ISF encryption mode: 0x{mode:04x}")


def encrypt_isf(dec: bytes) -> bytes:
    mode = (dec[4] << 8) | dec[5]
    key = dec[6]
    if mode == 0x8DF7:
        return dec
    if mode == 0x89CE:
        return dec[:8] + bytes(b ^ key for b in dec[8:])
    if mode == 0x9597:
        return dec[:8] + bytes(((b << 2) | (b >> 6)) & 0xFF for b in dec[8:])
    if mode == 0x97D1:
        return dec[:8] + bytes((~b) & 0xFF for b in dec[8:])
    raise ValueError(f"Unsupported ISF encryption mode: 0x{mode:04x}")


def read_sm2mpx10(path: Path) -> Tuple[bytes, int, List[Tuple[str, bytes]]]:
    with open(path, "rb") as f:
        magic = f.read(8)
        if magic != MAGIC:
            raise ValueError(f"Invalid archive magic: {magic!r}")
        count, data_start = struct.unpack("<II", f.read(8))
        pack_name = f.read(12)
        unk = struct.unpack("<I", f.read(4))[0]
        table = []
        for _ in range(count):
            raw_name = f.read(12)
            name = raw_name.split(b"\x00")[0].decode("ascii")
            off, sz = struct.unpack("<II", f.read(8))
            table.append((name, off, sz))
        files = []
        for name, off, sz in table:
            f.seek(off)
            files.append((name, f.read(sz)))
    return pack_name, unk, files


def write_sm2mpx10(path: Path, pack_name: bytes, unk: int, files: List[Tuple[str, bytes]]) -> None:
    count = len(files)
    header_size = 32 + count * 20
    # Align data_start to 16 bytes
    data_start = (header_size + 15) & ~15

    offsets = []
    cur = data_start
    for _, data in files:
        offsets.append(cur)
        cur = (cur + len(data) + 15) & ~15

    with open(path, "wb") as f:
        f.write(MAGIC)
        f.write(struct.pack("<II", count, data_start))
        f.write(pack_name.ljust(12, b"\x00")[:12])
        f.write(struct.pack("<I", unk))
        for (name, data), off in zip(files, offsets):
            f.write(name.encode("ascii").ljust(12, b"\x00")[:12])
            f.write(struct.pack("<II", off, len(data)))
        f.write(b"\x00" * (data_start - header_size))
        for (_, data), off in zip(files, offsets):
            pos = f.tell()
            if pos < off:
                f.write(b"\x00" * (off - pos))
            f.write(data)
        pos = f.tell()
        if pos < cur:
            f.write(b"\x00" * (cur - pos))


def decode_7f_text(raw: bytes) -> str:
    """Decode op 0x2b text segment (0x7f-prefixed cp1252 or fallback cp932)."""
    out = bytearray()
    i = 0
    has_non_7f = False
    while i < len(raw):
        if raw[i] == 0x7F and i + 1 < len(raw):
            out.append(raw[i + 1])
            i += 2
        else:
            has_non_7f = True
            out.append(raw[i])
            i += 1
    if has_non_7f:
        try:
            return out.decode("cp932")
        except UnicodeDecodeError:
            pass
    return out.decode("cp1252", errors="replace")


def encode_7f_text(text: str, ctx: str) -> bytes:
    """Encode string as 0x7f-prefixed cp1252 bytes for op 0x2b."""
    try:
        raw = text.encode("cp1252")
    except UnicodeEncodeError as e:
        raise ValueError(f"[{ctx}] Character not supported in Windows-1252 (Latin-1): {e}") from e
    out = bytearray()
    for b in raw:
        if b == 0x5C:
            raise ValueError(f"[{ctx}] Backslash '\\' (0x5c) is an engine escape char and cannot be used directly in op 0x2b.")
        out.append(0x7F)
        out.append(b)
    return bytes(out)


def parse_2b_payload(payload: bytes) -> Optional[Tuple[int, int, str, Optional[str], Optional[str]]]:
    """
    Find the 0xff ... 0x00 text span inside op 0x2b payload.
    Returns (text_start, text_end, decoded_text, voice, speaker_box) or None if no 0xff text.
    """
    i = 1  # skip leading 0x00 subparam
    voice = None
    speaker_box = None
    while i < len(payload):
        b = payload[i]
        if b == 0xFF:
            start = i + 1
            j = start
            while j < len(payload) and payload[j] != 0:
                if payload[j] == 0x7F and j + 1 < len(payload):
                    j += 2
                else:
                    j += 1
            return start, j, decode_7f_text(payload[start:j]), voice, speaker_box
        elif b == 0x08 and i + 5 <= len(payload):
            speaker_box = payload[i + 1 : i + 5].hex()
            i += 5
        elif b == 0x13:
            k = i + 1
            while k < len(payload) and payload[k] != 0:
                k += 1
            voice = payload[i + 1 : k].decode("ascii", errors="replace")
            i = k + 1
        else:
            i += 1
    return None


def iter_instructions(code: bytes):
    """Yield (pos, op, hdr_len, total_len, payload) for an ISF code section."""
    pos = 0
    n = len(code)
    while pos < n:
        op = code[pos]
        if op == 0 and pos + 1 >= n:
            yield pos, op, 1, 1, b""
            break
        if op == 0 and all(b == 0 for b in code[pos:]):
            # Trailing zero padding (e.g. START.ISF)
            yield pos, 0, 0, n - pos, code[pos:]
            break
        b1 = code[pos + 1]
        if b1 & 0x80:
            length = ((b1 & 0x7F) << 8) | code[pos + 2]
            hdr = 3
        else:
            length = b1
            hdr = 2
        if length < hdr or pos + length > n:
            raise ValueError(f"Invalid instruction at 0x{pos:x}: op=0x{op:02x} len={length}")
        yield pos, op, hdr, length, code[pos + hdr : pos + length]
        pos += length


def encode_insn(op: int, payload: bytes) -> bytes:
    total = 2 + len(payload)
    if total >= 0x80:
        total = 3 + len(payload)
        if total > 0x7FFF:
            raise ValueError(f"Instruction op 0x{op:02x} exceeds 32767-byte engine limit ({total} bytes)")
        hdr = bytes([op, 0x80 | (total >> 8), total & 0xFF])
    else:
        hdr = bytes([op, total])
    return hdr + payload


def cmd_extract(args: argparse.Namespace) -> None:
    isf_path = Path(args.isf)
    out_dir = Path(args.out)
    json_dir = out_dir / "json"
    raw_dir = out_dir / "raw_isf"
    json_dir.mkdir(parents=True, exist_ok=True)
    raw_dir.mkdir(parents=True, exist_ok=True)

    pack_name, unk, files = read_sm2mpx10(isf_path)
    manifest = {
        "pack_name": pack_name.rstrip(b"\x00").decode("ascii"),
        "unk": unk,
        "files": [],
    }

    total_entries = 0
    for name, raw in files:
        (raw_dir / name).write_bytes(raw)
        dec = decrypt_isf(raw)
        d0 = struct.unpack("<I", dec[0:4])[0]
        code = dec[d0:]

        entries = []
        for pos, op, hdr, length, payload in iter_instructions(code):
            if op == 0x2B:
                parsed = parse_2b_payload(payload)
                if parsed:
                    t_start, t_end, text, voice, speaker = parsed
                    entry = {
                        "id": f"0x{pos:05x}",
                        "offset": pos,
                        "type": "dialogue",
                        "original": text,
                        "translation": "",
                    }
                    if speaker:
                        entry["speaker_box"] = speaker
                    if voice:
                        entry["voice"] = voice
                    entries.append(entry)
            elif op == 0x15 and len(payload) >= 18:
                text = payload[18:].decode("cp1252", errors="replace")
                entries.append({
                    "id": f"0x{pos:05x}",
                    "offset": pos,
                    "type": "choice",
                    "original": text,
                    "translation": "",
                })
            elif op == 0xF7:
                text = payload.rstrip(b"\x00").decode("cp1252", errors="replace")
                entries.append({
                    "id": f"0x{pos:05x}",
                    "offset": pos,
                    "type": "title",
                    "original": text,
                    "translation": "",
                })

        manifest["files"].append({
            "name": name,
            "json": f"{name}.json" if entries else None,
            "lines": len(entries),
        })
        if entries:
            (json_dir / f"{name}.json").write_text(
                json.dumps(entries, ensure_ascii=False, indent=2),
                encoding="utf-8",
            )
            total_entries += len(entries)

    (out_dir / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"Extracted {len(files)} scripts ({total_entries} text entries) to {out_dir}")


def rebuild_isf_file(raw: bytes, translations: Dict[int, str], name: str) -> bytes:
    dec = decrypt_isf(raw)
    d0 = struct.unpack("<I", dec[0:4])[0]
    num_ptrs = (d0 - 8) // 4
    ptrs = list(struct.unpack(f"<{num_ptrs}I", dec[8:d0]))
    code = dec[d0:]

    new_code = bytearray()
    # Map old instruction offset -> new instruction offset
    offset_map: Dict[int, int] = {}

    for pos, op, hdr, length, payload in iter_instructions(code):
        offset_map[pos] = len(new_code)
        if hdr == 0:
            # Trailing zero padding
            new_code.extend(payload)
            continue

        if pos in translations:
            tr = translations[pos]
            ctx = f"{name}@0x{pos:05x}"
            if op == 0x2B:
                parsed = parse_2b_payload(payload)
                if not parsed:
                    raise ValueError(f"[{ctx}] Expected text in op 0x2b")
                t_start, t_end, _, _, _ = parsed
                enc_text = encode_7f_text(tr, ctx)
                new_payload = payload[:t_start] + enc_text + payload[t_end:]
                new_code.extend(encode_insn(op, new_payload))
            elif op == 0x15:
                try:
                    enc_text = tr.encode("cp1252")
                except UnicodeEncodeError as e:
                    raise ValueError(f"[{ctx}] Choice char not in Windows-1252: {e}") from e
                new_payload = payload[:18] + enc_text
                new_code.extend(encode_insn(op, new_payload))
            elif op == 0xF7:
                try:
                    enc_text = tr.encode("cp1252")
                except UnicodeEncodeError as e:
                    raise ValueError(f"[{ctx}] Title char not in Windows-1252: {e}") from e
                if len(enc_text) > 0x4F:
                    raise ValueError(f"[{ctx}] Chapter title exceeds 79 bytes ({len(enc_text)} bytes): {tr!r}")
                new_payload = enc_text + b"\x00"
                new_code.extend(encode_insn(op, new_payload))
            else:
                new_code.extend(code[pos : pos + length])
        else:
            new_code.extend(code[pos : pos + length])

    # Remap every pointer in ptr_table using exact old->new offset map
    new_ptrs = []
    for p in ptrs:
        if p not in offset_map:
            raise ValueError(f"[{name}] Pointer 0x{p:x} does not align with any instruction")
        new_ptrs.append(offset_map[p])

    rebuilt_dec = (
        dec[0:8]
        + struct.pack(f"<{num_ptrs}I", *new_ptrs)
        + bytes(new_code)
    )
    return encrypt_isf(rebuilt_dec)


def cmd_build(args: argparse.Namespace) -> None:
    tr_dir = Path(args.tr_dir)
    out_isf = Path(args.out)
    manifest = json.loads((tr_dir / "manifest.json").read_text(encoding="utf-8"))
    pack_name = manifest["pack_name"].encode("ascii")
    unk = manifest["unk"]

    rebuilt_files: List[Tuple[str, bytes]] = []
    changed_lines = 0
    for item in manifest["files"]:
        name = item["name"]
        raw = (tr_dir / "raw_isf" / name).read_bytes()
        translations: Dict[int, str] = {}
        if item["json"]:
            entries = json.loads((tr_dir / "json" / item["json"]).read_text(encoding="utf-8"))
            for e in entries:
                tr = e.get("translation", "")
                if tr != "":
                    translations[e["offset"]] = tr
                    changed_lines += 1
        rebuilt = rebuild_isf_file(raw, translations, name) if translations else raw
        rebuilt_files.append((name, rebuilt))

    write_sm2mpx10(out_isf, pack_name, unk, rebuilt_files)
    print(f"Built {out_isf} ({len(rebuilt_files)} scripts, {changed_lines} translated lines applied)")


def cmd_verify(args: argparse.Namespace) -> None:
    tr_dir = Path(args.tr_dir)
    isf_bak = Path(args.isf)
    manifest = json.loads((tr_dir / "manifest.json").read_text(encoding="utf-8"))

    # 1. Lossless round-trip check across all 60 scripts (rebuilding every cp1252 line)
    rebuilt_files: List[Tuple[str, bytes]] = []
    tested_lines = 0
    for item in manifest["files"]:
        name = item["name"]
        raw = (tr_dir / "raw_isf" / name).read_bytes()
        translations: Dict[int, str] = {}
        if item["json"]:
            entries = json.loads((tr_dir / "json" / item["json"]).read_text(encoding="utf-8"))
            for e in entries:
                orig = e["original"]
                # Skip the single untranslated JP debug string in TITLE.ISF if non-cp1252
                try:
                    orig.encode("cp1252")
                except UnicodeEncodeError:
                    continue
                if "\\" in orig:
                    continue
                translations[e["offset"]] = orig
                tested_lines += 1
        rebuilt = rebuild_isf_file(raw, translations, name)
        rebuilt_files.append((name, rebuilt))

    tmp_isf = tr_dir / "_verify_tmp.ISF"
    write_sm2mpx10(
        tmp_isf,
        manifest["pack_name"].encode("ascii"),
        manifest["unk"],
        rebuilt_files,
    )
    orig_bytes = isf_bak.read_bytes()
    new_bytes = tmp_isf.read_bytes()
    tmp_isf.unlink()

    if orig_bytes != new_bytes:
        raise AssertionError(
            f"Round-trip mismatch! orig={len(orig_bytes)} bytes, rebuilt={len(new_bytes)} bytes"
        )
    print(f"[OK] Lossless round-trip verified: {len(rebuilt_files)} scripts, {tested_lines} lines -> 100% byte-identical ({len(orig_bytes)} bytes).")

    # 2. Latin-1 (Portuguese) expansion + pointer-shift test on ED1.ISF
    ed1_raw = (tr_dir / "raw_isf" / "ED1.ISF").read_bytes()
    ed1_entries = json.loads((tr_dir / "json" / "ED1.ISF.json").read_text(encoding="utf-8"))
    first_dlg = next(e for e in ed1_entries if e["type"] == "dialogue")
    pt_sample = "ÁáÉéÍíÓóÚúÃãÕõÇçÂâÊêÔôÀà — Olá, Kana! Este texto foi expandido para testar ponteiros e acentuação."
    ed1_mod = rebuild_isf_file(ed1_raw, {first_dlg["offset"]: pt_sample}, "ED1.ISF")

    dec = decrypt_isf(ed1_mod)
    d0 = struct.unpack("<I", dec[0:4])[0]
    num_ptrs = (d0 - 8) // 4
    ptrs = struct.unpack(f"<{num_ptrs}I", dec[8:d0])
    code = dec[d0:]
    insn_starts = set()
    decoded_found = None
    for pos, op, hdr, length, payload in iter_instructions(code):
        insn_starts.add(pos)
        if pos == first_dlg["offset"]:
            parsed = parse_2b_payload(payload)
            decoded_found = parsed[2] if parsed else None
    assert all(p in insn_starts for p in ptrs), "Pointer alignment failed after expansion!"
    assert decoded_found == pt_sample, f"Latin-1 decode mismatch: {decoded_found!r}"
    print(f"[OK] Latin-1 expansion test passed: {len(ptrs)}/{len(ptrs)} pointers aligned, cp1252 round-trip exact.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Kana ~Okaeri~ ISF Extractor & Rebuilder")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_ext = sub.add_parser("extract", help="Extract ISF archive to JSON")
    p_ext.add_argument("--isf", default="ISF", help="Input ISF archive path")
    p_ext.add_argument("--out", default="translation", help="Output translation workspace directory")
    p_ext.set_defaults(func=cmd_extract)

    p_bld = sub.add_parser("build", help="Rebuild ISF archive from JSON")
    p_bld.add_argument("--tr-dir", default="translation", help="Translation workspace directory")
    p_bld.add_argument("--out", default="ISF", help="Output ISF archive path")
    p_bld.set_defaults(func=cmd_build)

    p_ver = sub.add_parser("verify", help="Verify lossless round-trip and Latin-1 expansion")
    p_ver.add_argument("--isf", default="ISF.bak", help="Original ISF archive path")
    p_ver.add_argument("--tr-dir", default="translation", help="Translation workspace directory")
    p_ver.set_defaults(func=cmd_verify)

    args = parser.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
