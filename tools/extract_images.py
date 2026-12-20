import os
import struct
import sys
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kana_isf as k


def decrypt_ggp_to_png(raw: bytes) -> bytes:
    if raw[:8] != b"GGPFAIKE":
        raise ValueError("Not a GGPFAIKE file")
    key = bytes(a ^ b for a, b in zip(b"GGPFAIKE", raw[0x0C:0x14]))
    off, length = struct.unpack_from("<II", raw, 0x14)
    enc = raw[off : off + length]
    return bytes(b ^ key[i & 7] for i, b in enumerate(enc))


def unlzss(data: bytes, size: int) -> bytearray:
    ring = bytearray(4096)
    rpos = 0xFEE
    out = bytearray()
    i = 0
    while len(out) < size and i < len(data):
        flags = data[i]
        i += 1
        for bit in range(8):
            if len(out) >= size or i >= len(data):
                break
            if flags & (1 << bit):
                b = data[i]
                i += 1
                out.append(b)
                ring[rpos] = b
                rpos = (rpos + 1) & 0xFFF
            else:
                if i + 1 >= len(data):
                    break
                b1, b2 = data[i], data[i + 1]
                i += 2
                off = b1 | ((b2 & 0xF0) << 4)
                ln = (b2 & 0x0F) + 3
                for _ in range(ln):
                    if len(out) >= size:
                        break
                    b = ring[off]
                    out.append(b)
                    ring[rpos] = b
                    off = (off + 1) & 0xFFF
                    rpos = (rpos + 1) & 0xFFF
    return out


def decode_ggd_to_image(raw: bytes) -> Image.Image:
    w, h = struct.unpack_from("<ii", raw, 8)
    h = abs(h)
    pal_raw = raw[0x2C:0x42C]
    pal = []
    for idx in range(256):
        b, g, r, _ = pal_raw[idx * 4 : idx * 4 + 4]
        pal.extend((r, g, b))
    out_size = struct.unpack_from("<I", raw, 0x42C)[0]
    pix = unlzss(raw[0x430:], out_size)
    im = Image.frombytes("P", (w, h), bytes(pix[: w * h]))
    im.putpalette(pal)
    return im.convert("RGB")


def decode_gan_rle24(data: bytes) -> bytearray:
    out = bytearray()
    i = 0
    prev = None
    while i + 2 < len(data):
        px = data[i : i + 3]
        i += 3
        out.extend(px)
        if px == prev and i < len(data):
            cnt = data[i]
            i += 1
            if cnt > 2:
                out.extend(px * (cnt - 2))
            prev = None
        else:
            prev = px
    return out


def decode_gan_frames(raw: bytes) -> list[tuple[int, Image.Image]]:
    _, n_frames = struct.unpack_from("<II", raw, 8)
    frames_by_idx: dict[int, bytearray] = {}
    results: list[tuple[int, Image.Image]] = []
    expected_bytes = 800 * 600 * 3

    for fidx in range(n_frames):
        idx, base_idx, off, size = struct.unpack_from("<4I", raw, 0x2010 + fidx * 16)
        chunk = raw[off : off + size]
        if base_idx == 0:
            buf = decode_gan_rle24(chunk)[:expected_bytes]
            if len(buf) < expected_bytes:
                buf.extend(b"\x00" * (expected_bytes - len(buf)))
        else:
            cmd_end = struct.unpack_from("<I", chunk, 0)[0]
            cmd = chunk[4:cmd_end]
            pix_stream = decode_gan_rle24(chunk[cmd_end:])
            base_buf = frames_by_idx.get(base_idx)
            if base_buf is None:
                base_buf = bytearray(expected_bytes)
            buf = bytearray(base_buf)

            ci = 0
            pi = 0
            dst = 0
            is_copy = True
            while ci < len(cmd) and dst < expected_bytes:
                b = cmd[ci]
                ci += 1
                if b < 0x80:
                    val = b
                elif b == 0xFF and ci < len(cmd) and cmd[ci] == 0xFF:
                    ci += 1
                    val = struct.unpack_from("<I", cmd, ci)[0]
                    ci += 4
                else:
                    val = ((b & 0x7F) << 8) | cmd[ci]
                    ci += 1
                byte_len = val * 3
                if is_copy and val > 0:
                    end_dst = min(dst + byte_len, expected_bytes)
                    take = end_dst - dst
                    if pi + take <= len(pix_stream):
                        buf[dst:end_dst] = pix_stream[pi : pi + take]
                    pi += byte_len
                dst += byte_len
                is_copy = not is_copy

        frames_by_idx[idx] = buf
        im = Image.frombytes("RGB", (800, 600), bytes(buf), "raw", "BGR")
        results.append((fidx, im))
    return results


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out_root = root / "extracted_images"
    ggd_png_dir = out_root / "ggd_png"
    ggd_masks_dir = out_root / "ggd_masks_png"
    gan_png_dir = out_root / "gan_png"
    ggd_other_dir = out_root / "ggd_other"
    data_bmp_dir = out_root / "data_bmp"
    data_other_dir = out_root / "data_other"

    for d in (ggd_png_dir, ggd_masks_dir, gan_png_dir, ggd_other_dir, data_bmp_dir, data_other_dir):
        d.mkdir(parents=True, exist_ok=True)

    test_img = out_root / "test_ke025ba_0.png"
    if test_img.exists():
        test_img.unlink()

    _, _, ggd_files = k.read_sm2mpx10(root / "GGD")
    png_count = 0
    mask_count = 0
    gan_frame_count = 0
    ggd_other_count = 0

    for name, raw in ggd_files:
        stem = Path(name).stem
        if raw[:8] == b"GGPFAIKE":
            (ggd_png_dir / f"{stem}.png").write_bytes(decrypt_ggp_to_png(raw))
            png_count += 1
        elif name.upper().endswith(".GGD"):
            im = decode_ggd_to_image(raw)
            im.save(ggd_masks_dir / f"{stem}.png")
            mask_count += 1
        elif raw[:8] == b"GANM0100":
            for fidx, im in decode_gan_frames(raw):
                im.save(gan_png_dir / f"{stem}_{fidx:02d}.png")
                gan_frame_count += 1
        else:
            (ggd_other_dir / name).write_bytes(raw)
            ggd_other_count += 1

    _, _, data_files = k.read_sm2mpx10(root / "DATA")
    bmp_count = 0
    data_other_count = 0
    for name, raw in data_files:
        if raw[:2] == b"BM":
            stem = Path(name).stem
            (data_bmp_dir / f"{stem}.bmp").write_bytes(raw)
            bmp_count += 1
        else:
            (data_other_dir / name).write_bytes(raw)
            data_other_count += 1

    print(f"GGD PNGs: {png_count} -> {ggd_png_dir}")
    print(f"GGD Masks PNGs: {mask_count} -> {ggd_masks_dir}")
    print(f"GAN Frames PNGs: {gan_frame_count} -> {gan_png_dir}")
    print(f"GGD other: {ggd_other_count} -> {ggd_other_dir}")
    print(f"DATA BMPs: {bmp_count} -> {data_bmp_dir}")
    print(f"DATA other: {data_other_count} -> {data_other_dir}")


if __name__ == "__main__":
    main()
