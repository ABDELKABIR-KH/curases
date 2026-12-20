#!/usr/bin/python3
"""Check Xcursor files and exercise the installer with an isolated GNOME backend."""
import os
from pathlib import Path
import struct
import sys
import subprocess
import tempfile

from build import NAME, NAMES, ROOT, SIZES, hotspot


def verify(theme, static=False):
    cursors = theme / "cursors"
    for file in cursors.iterdir():
        assert file.is_file() and file.resolve().parent == cursors
    for state, names in NAMES.items():
        primary, *aliases = names.split()
        file = cursors / primary
        for alias in aliases + [state]:
            assert (cursors / alias).resolve() == file
        data = file.read_bytes()
        assert data[:4] == b"Xcur"
        header, version, count = struct.unpack_from("<III", data, 4)
        frames = 1 if static else (12 if state in ("wait", "progress") else 3)
        assert count == frames * len(SIZES)
        images = {size: set() for size in SIZES}
        for index in range(count):
            kind, size, offset = struct.unpack_from("<III", data, header + index * 12)
            assert kind == 0xfffd0002
            length, _, _, _, w, h, x, y, delay = struct.unpack_from("<9I", data, offset)
            assert w == h == size and delay > 0
            hx, hy = hotspot(state)
            assert abs(x - hx * size / 32) <= 0.5 and abs(y - hy * size / 32) <= 0.5
            start = offset + length
            pixels = data[start:start + size * size * 4]
            assert len(pixels) == size * size * 4 and any(pixels[3::4])
            images[size].add(pixels)
        assert all(len(group) == frames for group in images.values()), state
    print(f"Verified {len(NAMES)} designs at {len(SIZES)} sizes.")


def smoke_test(home):
    env = dict(os.environ, HOME=str(home), XDG_DATA_HOME=str(home / ".local/share"),
               XDG_CONFIG_HOME=str(home / ".config"), GSETTINGS_BACKEND="keyfile")
    subprocess.run(["tar", "xzf", ROOT / "public" / f"{NAME}.tar.gz", "-C", home], check=True)
    theme = home / NAME
    verify(theme, "--static" in sys.argv)
    installed = home / ".local/share/icons" / NAME

    def settings(*args):
        command, *rest = args
        return subprocess.check_output(["gsettings", command, "org.gnome.desktop.interface", *rest],
                                       text=True, env=env).strip()

    settings("set", "cursor-theme", "Adwaita")
    settings("set", "cursor-size", "48")
    subprocess.run([theme / "manage.py", "install"], check=True, env=env)
    assert settings("get", "cursor-theme") == repr(NAME)
    assert settings("get", "cursor-size") == "32"
    assert (home / ".icons" / NAME).resolve() == installed
    subprocess.run([installed / "manage.py", "uninstall"], check=True, env=env)
    assert settings("get", "cursor-theme") == "'Adwaita'"
    assert settings("get", "cursor-size") == "48"
    assert not installed.exists() and not (home / ".icons" / NAME).is_symlink()
    print("Install and rollback passed.")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        smoke_test(Path(directory))
