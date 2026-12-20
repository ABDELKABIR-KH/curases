#!/usr/bin/python3
"""Validate all packaged cursor sizes, representations, masks and hotspots."""
import plistlib
import struct
from zipfile import ZipFile

from artwork import NAME, NAMES, SIZES, hotspot
from build import MAC, OUTPUT, WINDOWS


def check_windows(archive, size):
    for state in NAMES:
        filename = WINDOWS.get(state, state) + ".cur"
        data = archive.read(next(path for path in archive.namelist() if path.endswith("/" + filename)))
        kind, count, w, h, colors, reserved, x, y, length, offset = struct.unpack_from("<HH4BHHII", data, 2)
        assert (kind, count, w, h, colors, reserved) == (2, 1, size, size, 0, 0)
        assert length + offset == len(data) and offset == 22
        assert struct.unpack_from("<IiiHH", data, offset) == (40, size, size * 2, 1, 32)
        hx, hy = hotspot(state)
        assert abs(x - size * hx / 32) <= 0.5 and abs(y - size * hy / 32) <= 0.5
        end = offset + 40 + 4 * size * size
        alpha = data[offset + 43:end:4]
        mask = data[end:]
        stride = (size + 31) // 32 * 4
        assert any(alpha) and len(mask) == stride * size
        for i, opacity in enumerate(alpha):
            row, col = divmod(i, size)
            assert bool(mask[row * stride + col // 8] & (128 >> (col % 8))) == (opacity == 0)


def check_mac(archive, size):
    doc = plistlib.loads(archive.read(next(p for p in archive.namelist() if p.endswith(".cape"))))
    assert doc["HiDPI"] and doc["Identifier"].endswith(f"size{size}")
    cursors = doc["Cursors"]
    assert len(cursors) == sum(map(len, MAC.values()))
    for state, roles in MAC.items():
        for role in roles:
            name = f"com.apple.cursor.{role}" if isinstance(role, int) else f"com.apple.coregraphics.{role}"
            cursor = cursors[name]
            assert cursor["PointsWide"] == cursor["PointsHigh"] == size
            assert [cursor["HotSpotX"], cursor["HotSpotY"]] == [v * size / 32 for v in hotspot(state)]
            assert cursor["FrameCount"] == 1 and len(cursor["Representations"]) == 2
            for scale, png in enumerate(cursor["Representations"], 1):
                assert png.startswith(b"\x89PNG\r\n\x1a\n")
                assert struct.unpack_from(">II", png, 16) == (size * scale, size * scale)


if __name__ == "__main__":
    for size in SIZES:
        for system, check in [("Windows", check_windows), ("macOS", check_mac)]:
            with ZipFile(OUTPUT / f"{NAME}-{system}-{size}.zip") as archive:
                assert archive.testzip() is None
                check(archive, size)
                print(f"PASS {system} {size}")
