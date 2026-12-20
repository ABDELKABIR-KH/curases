#!/usr/bin/python3
"""Build the native Xcursor distribution from the same 32px paths as the site."""
import argparse
import json
import math
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import sys


sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "desktop"))
from artwork import NAME, NAMES, ROOT, SIZES, artwork, hotspot


def build(temp, args):
    theme = temp / NAME
    cursors = theme / "cursors"
    cursors.mkdir(parents=True)
    for state, names in NAMES.items():
        name, *aliases = names.split()
        busy = state in ("wait", "progress")
        frames = 1 if args.static else (12 if busy else 3)
        lines = []
        batch = {}
        for frame in range(frames):
            svg = artwork(state, frame, args.color or ("#050505" if args.scribble else ""), args.scribble)
            for size in SIZES:
                scaled = svg.replace('width="32" height="32"', f'width="{size}" height="{size}"')
                png = temp / f"{size}-{frame}.png"
                batch[str(png)] = scaled
                x, y = (math.floor(v * size / 32 + 0.5) for v in hotspot(state))
                lines.append(f"{size} {x} {y} {png.name} {90 if busy else 400}")
        # Use the same SVG rasterizer as the Next.js installation.
        subprocess.run(["node", "-e", """
            const sharp = require('sharp');
            const images = JSON.parse(require('fs').readFileSync(0, 'utf8'));
            Promise.all(Object.entries(images).map(([file, svg]) =>
              sharp(Buffer.from(svg)).png().toFile(file)
            )).catch(error => { console.error(error); process.exitCode = 1; });
        """], input=json.dumps(batch), text=True, cwd=ROOT, check=True)
        (temp / "config").write_text("\n".join(lines) + "\n")
        subprocess.run(["xcursorgen", "config", cursors / name], cwd=temp, check=True)
        for alias in set(aliases + [state]) - {name}:
            (cursors / alias).symlink_to(name)
    (theme / "index.theme").write_text("[Icon Theme]\nName=Curases Handy\nComment=Hand-drawn cursors for Linux\nInherits=Adwaita\n")
    for filename in ["manage.py", "README.md"]:
        shutil.copy(Path(__file__).with_name(filename), theme)
    shutil.copy(ROOT / "LICENSE", theme)
    archive = ROOT / "public" / f"{NAME}.tar.gz"
    subprocess.run(["tar", "--sort=name", "--mtime=@0", "--owner=0", "--group=0",
                    "-czf", archive, "-C", temp, NAME], check=True)
    print(f"{archive} ({len(NAMES)} cursors, {len(list(cursors.iterdir()))} names)")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--static", action="store_true")
    parser.add_argument("--scribble", action="store_true")
    parser.add_argument("--color", type=str, default="")
    args = parser.parse_args()
    if args.color and not re.fullmatch("#[0-9a-fA-F]{6}", args.color):
        parser.error("Use a six-digit hex color such as '#4380ee'")
    with tempfile.TemporaryDirectory() as directory:
        build(Path(directory), args)
