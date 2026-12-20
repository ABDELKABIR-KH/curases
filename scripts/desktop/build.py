#!/usr/bin/python3
"""Write size-specific Windows and Mousecape downloads from Handy artwork."""
import json
import math
from pathlib import Path
import plistlib
import struct
import subprocess
import tempfile
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

from artwork import NAME, NAMES, ROOT, SIZES, artwork, hotspot

OUTPUT = ROOT / "public/desktop"
# Mousecape's MCDefs.m assigns both CoreGraphics names and numeric cursor IDs.
MAC = {
    "normal": ["Arrow"], "hover": [13], "typing": ["IBeam", "IBeamXOR"],
    "alias": ["Alias", 2], "copy": ["Copy", 5], "move": ["Move"],
    "context-menu": ["ArrowCtx", 24], "not-allowed": [3], "progress": [4],
    "crosshair": [7, 8, 41], "drag": [11], "grab": [12], "vertical-text": [26],
    "resize-h": [17, 18, 19, 27, 28, 38], "resize-v": [21, 22, 23, 31, 32, 36],
    "nesw-resize": [29, 30, 37], "nwse-resize": [33, 34, 35],
    "help": [40], "zoom-in": [42], "zoom-out": [43],
}
WINDOWS = {
    "normal": "Normal Select", "hover": "Link Select", "typing": "Text Select",
    "wait": "Busy", "progress": "Working in Background", "move": "Move",
    "help": "Help Select", "crosshair": "Precision Select", "not-allowed": "Unavailable",
    "resize-h": "Horizontal Resize", "resize-v": "Vertical Resize",
    "nwse-resize": "Diagonal Resize 1", "nesw-resize": "Diagonal Resize 2",
}


def rasterize(folder):
    tasks = {str(folder / f"{state}-{size}"): artwork(state, 0, "", False)
             for state in NAMES for size in set(SIZES) | {2 * s for s in SIZES}}
    subprocess.run(["node", "-e", """
        const sharp = require('sharp');
        const tasks = JSON.parse(require('fs').readFileSync(0, 'utf8'));
        Promise.all(Object.entries(tasks).map(async ([path, svg]) => {
          const size = Number(path.split('-').pop());
          const image = sharp(Buffer.from(svg), {density: size * 72 / 32}).ensureAlpha();
          await image.png().toFile(path + '.png');
          const pixels = await image.raw().toBuffer();
          require('fs').writeFileSync(path + '.rgba', pixels);
        })).catch(error => { console.error(error); process.exitCode = 1; });
    """], cwd=ROOT, input=json.dumps(tasks), text=True, check=True)


def cur(folder, state, size):
    # A 32-bit Windows DIB stores bottom-up BGRA rows followed by a DWORD-aligned AND mask.
    pixels = (folder / f"{state}-{size}.rgba").read_bytes()
    mask_stride = (size + 31) // 32 * 4
    bitmap = bytearray()
    mask = bytearray(mask_stride * size)
    for row in range(size):
        for col in range(size):
            index = 4 * ((size - row - 1) * size + col)
            r, g, b, a = pixels[index:index + 4]
            bitmap.extend((b, g, r, a))
            if not a:
                mask[row * mask_stride + col // 8] |= 128 >> (col % 8)
    dib = struct.pack("<IiiHH6I", 40, size, size * 2, 1, 32, 0, len(bitmap), 0, 0, 0, 0)
    payload = dib + bitmap + mask
    x, y = (math.floor(v * size / 32 + 0.5) for v in hotspot(state))
    return struct.pack("<HHH4BHHII", 0, 2, 1, size, size, 0, 0, x, y, len(payload), 22) + payload


def cape(folder, size):
    cursors = {}
    for state, roles in MAC.items():
        x, y = (v * size / 32 for v in hotspot(state))
        images = [(folder / f"{state}-{scale * size}.png").read_bytes() for scale in (1, 2)]
        for role in roles:
            key = f"com.apple.cursor.{role}" if isinstance(role, int) else f"com.apple.coregraphics.{role}"
            cursors[key] = dict(FrameCount=1, FrameDuration=1.0, HotSpotX=x, HotSpotY=y,
                                PointsWide=float(size), PointsHigh=float(size), Representations=images)
    return plistlib.dumps(dict(Author="Curases", CapeName=f"Handy {size} pt", CapeVersion=1.0,
                               Cloud=False, HiDPI=True, Identifier=f"com.curases.handy.size{size}",
                               MinimumVersion=2.0, Version=2.0, Cursors=cursors))


def package(platform, size, files):
    stem = f"{NAME}-{platform}-{size}"
    with ZipFile(OUTPUT / f"{stem}.zip", "w") as archive:
        files["LICENSE.txt"] = (ROOT / "LICENSE").read_bytes()
        for filename, data in files.items():
            archive.writestr(ZipInfo(f"{stem}/{filename}"), data, compress_type=ZIP_DEFLATED)


def build(folder):
    OUTPUT.mkdir(exist_ok=True)
    rasterize(folder)
    for size in SIZES:
        files = {f"{WINDOWS.get(state, state)}.cur": cur(folder, state, size) for state in NAMES}
        files["README.txt"] = f"""Curases Handy for Windows | {size} px | static cursors

Extract this folder somewhere permanent. Press Win + R, enter main.cpl and
open Pointers. Save your current scheme first. For each role, click Browse,
open the matching .cur file and select Apply. Start with Normal Select.
Save As lets you name the new scheme. Extra files can replace any role.
To undo, select your old scheme and click Apply before deleting this folder.
Windows and display scaling can affect the final pointer size.
""".encode()
        package("Windows", size, files)
        package("macOS", size, {
            f"{NAME}-{size}.cape": cape(folder, size),
            "README.txt": f"""Curases Handy for macOS | {size} pt | static cursors

Requires a compatible version of Mousecape (https://github.com/alexzielenski/Mousecape).
Extract this folder. Double-click the .cape file to import it, then apply
Handy {size} pt in Mousecape. To undo, restore the default cursors or reapply
your previous cape. The system wait animation is preserved.
For size alone, use System Settings > Accessibility > Display > Pointer size.
""".encode(),
        })
    (OUTPUT / "handy.png").write_bytes((folder / "normal-128.png").read_bytes())


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as directory:
        build(Path(directory))
