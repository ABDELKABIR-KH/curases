#!/usr/bin/python3
"""Install or restore a per-user GNOME cursor theme."""
import argparse
import json
import os
from pathlib import Path
import shutil
import tempfile

from gi.repository import Gio, GLib

NAME = "Curases-Handy"
SOURCE = Path(__file__).resolve().parent
DEST = Path(GLib.get_user_data_dir()) / "icons" / NAME
LINK = Path.home() / ".icons" / NAME
BACKUP = DEST / ".previous-settings.json"
KEYS = ("cursor-theme", "cursor-size")


def apply(settings, values):
    settings.delay()
    for key, value in values.items():
        if value is None:
            settings.reset(key)
        elif not settings.set_value(key, GLib.Variant("s" if key == "cursor-theme" else "i", value)):
            settings.revert()
            raise RuntimeError(f"Cannot write {key}")
    settings.apply()
    Gio.Settings.sync()
    live = Gio.Settings.new("org.gnome.desktop.interface")
    if previous(live) != values:
        raise RuntimeError("GNOME did not retain the cursor settings")


def previous(settings):
    result = {}
    for key in KEYS:
        value = settings.get_user_value(key)
        result[key] = value.unpack() if value is not None else None
    return result


def install(settings, size):
    if not (SOURCE / "cursors/left_ptr").is_file():
        raise SystemExit("Run the installer from the extracted theme archive.")
    if os.path.lexists(DEST) or os.path.lexists(LINK):
        raise SystemExit("Curases-Handy already exists. Uninstall it before replacing it.")
    original = previous(settings)
    DEST.parent.mkdir(parents=True, exist_ok=True)
    LINK.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=DEST.parent) as stage:
        theme = Path(stage) / NAME
        theme.mkdir()
        shutil.copytree(SOURCE / "cursors", theme / "cursors", symlinks=True)
        for filename in ("index.theme", "manage.py", "LICENSE", "README.md"):
            shutil.copy(SOURCE / filename, theme / filename)
        (theme / BACKUP.name).write_text(json.dumps(original))
        theme.rename(DEST)
    try:
        if LINK.resolve() != DEST.resolve():
            LINK.symlink_to(DEST, target_is_directory=True)
        apply(settings, {"cursor-theme": NAME, "cursor-size": size})
    except Exception:
        apply(settings, original)
        remove_files()
        raise
    print(f"Activated {NAME} at {size}px. Restore with {DEST}/manage.py uninstall")


def remove_files():
    if LINK.is_symlink() and LINK.readlink() == DEST:
        LINK.unlink()
    shutil.rmtree(DEST)


def uninstall(settings):
    if DEST.is_symlink() or not BACKUP.is_file():
        raise SystemExit("No managed Curases-Handy installation found.")
    original = json.loads(BACKUP.read_text())
    if settings.get_string("cursor-theme") == NAME:
        apply(settings, original)
    remove_files()
    print("Removed Curases-Handy.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("action", choices=["install", "uninstall"])
    parser.add_argument("--size", type=int, default=32, choices=[24, 32, 48, 64])
    args = parser.parse_args()
    if os.geteuid() == 0:
        parser.error("Run as your desktop user without sudo.")
    settings = Gio.Settings.new("org.gnome.desktop.interface")
    if not all(settings.is_writable(key) for key in KEYS):
        parser.error("GNOME cursor settings are locked.")
    if args.action == "install":
        install(settings, args.size)
    else:
        uninstall(settings)
