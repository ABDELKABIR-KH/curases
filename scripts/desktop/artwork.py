"""Shared geometry and artwork for the desktop cursor packages."""
import json
from pathlib import Path
import random
import re

ROOT = Path(__file__).resolve().parents[2]
PACK = json.loads((ROOT / "src/data/cursors/handy.json").read_text())
NAME = "Curases-Handy"
SIZES = (24, 32, 48, 64)
# The first name is the real file. All other names are relative aliases.
NAMES = {
    "normal": "left_ptr default arrow top_left_arrow wayland-cursor wayland_cursor",
    "hover": "pointer hand hand1 hand2 pointing_hand 9d800788f1b08800ae810202380a0822 e29285e634086352946a0e7090d73106",
    "click": "click pressed",
    "drag": "grabbing closedhand closed_hand dnd-move",
    "typing": "text xterm ibeam",
    "resize-h": "ew-resize e-resize w-resize left_side right_side sb_h_double_arrow h_double_arrow size_hor size-hor col-resize split_h 028006030e0e7ebffc7f7070c0600140 14fef782d02440884392942c11205230",
    "resize-v": "ns-resize n-resize s-resize top_side bottom_side sb_v_double_arrow v_double_arrow double_arrow size_ver size-ver row-resize split_v 00008160000006810000408080010102 2870a09082c103050810ffdffffe0204",
    "move": "move fleur size_all all-scroll pointer-move 4498f0e0c1937ffe01fd06f973665830 9081237383d90e509aa00f00170e968f fcf21c00b30f7e3f83fe0dfd12e71cff",
    "not-allowed": "not-allowed forbidden no-drop dnd-no-drop dnd-none crossed_circle circle X_cursor x-cursor 03b6e0fcb3499374a867c041f52298f0",
    "grab": "grab openhand open_hand",
    "vertical-text": "vertical-text",
    "nwse-resize": "nwse-resize nw-resize se-resize top_left_corner bottom_right_corner bd_double_arrow size_fdiag size-fdiag c7088f0f3e6c8088236ef8e1e3e70000",
    "nesw-resize": "nesw-resize ne-resize sw-resize top_right_corner bottom_left_corner fd_double_arrow size_bdiag size-bdiag fcf1c3c7cd4491d801f1e1c78f100000",
    "crosshair": "crosshair cross cross_reverse diamond_cross tcross cell plus",
    "wait": "wait watch",
    "progress": "progress half-busy left_ptr_watch 00000000000000020006000e7e9ffc3f 08e8e1c95fe2fc01f976f1e063a24ccd 3ecb610c1bf2410f44200f48c40d3599",
    "help": "help question_arrow left_ptr_help whats_this 5c6cd98b3f3ebcb1f9c7f1c204630408 d9ce0ab605698f320427677b458ad60b",
    "copy": "copy dnd-copy 1081e37283d90000800003c07f3ef6bf 6407b0e94181790501fd1e167b474872",
    "alias": "alias link dnd-link 3085a0e285430894940527032f8b26df 640fb0e74195791501fd1ed57b41487f a2a266d0498c3104214a47bd64ab0fc8",
    "zoom-in": "zoom-in",
    "zoom-out": "zoom-out",
    "context-menu": "context-menu",
}
BADGES = {
    "copy": "M-3 0H3 M0 -3V3",
    "help": "M-2 -2Q-2 -4 0 -4C3 -4 3 -1 1 0L0 1 M0 3V3.2",
    "alias": "M-2 2L2 -2 M-2 -2H2V2",
    "context-menu": "M-2.5 -2.5H2.5 M-2.5 0H2.5 M-2.5 2.5H2.5",
}


def source(state):
    if state in BADGES or state == "progress":
        return "normal"
    if state in ("nwse-resize", "nesw-resize"):
        return "resize-h"
    return "typing" if state == "vertical-text" else state


def hotspot(state):
    if state.startswith("zoom"):
        return [13, 13]
    return PACK["hotspots"].get(source(state), [16, 16])


def artwork(state, frame, color, scribble):
    base = source(state)
    rng = random.Random(frame)
    svg = PACK["states"].get(base, "")
    body = svg.partition(">")[2].removesuffix("</svg>")

    def wobble(match):
        # Handy uses absolute M/L/C coordinates. Vary ink without moving the hotspot.
        path = match[1]
        if re.search("[A-BD-KN-Ya-z]", path):
            raise ValueError("Unexpected path command")
        def jitter(n):
            return f"{float(n[0]) + rng.uniform(-0.24, 0.24):.3f}"
        return ' d="' + re.sub(r'-?\d+(?:\.\d+)?', jitter, path) + '"'

    if frame:
        body = re.sub(r' d="([^"]+)"', wobble, body)
    angle = {"vertical-text": 90, "nwse-resize": 45, "nesw-resize": -45}.get(state, 0)
    body = f'<g transform="rotate({angle} 16 16)">{body}</g>'
    if state == "grab":
        body = '<path fill="#fff" d="M9 27C9 23 3 19 3 14Q3 11 6 13L9 16L7 7Q7 3 10 5L13 13V4Q14 1 16 4L17 13L19 5Q21 2 22 6L21 14L24 9Q28 7 27 12L25 21Q24 24 22 27Z"/>'
    if state in BADGES:
        body += f'<g transform="translate(25 24)"><circle r="6" fill="white"/><path d="{BADGES[state]}"/></g>'
    if state == "crosshair":
        body = '<path d="M16 3V29M3 16H29" stroke="white" stroke-width="4"/><path d="M16 3V29M3 16H29"/>'
    if state.startswith("zoom"):
        plus = "M13 9V17" if state == "zoom-in" else ""
        body = f'<path d="M19 19L27 27" stroke-width="4"/><circle cx="13" cy="13" r="9" fill="#fff"/><path d="M9 13H17{plus}"/>'
    if state in ("wait", "progress"):
        center, radius = (16, 10) if state == "wait" else (25, 5)
        body += f'<g transform="translate({center} {center}) rotate({frame * 30})"><circle r="{radius}" fill="white"/><path d="M0 -{radius}A{radius} {radius} 0 0 1 {radius} 0" stroke-width="3.5"/></g>'
    ink = color if scribble else "#050505"
    fill = "url(#hatch)" if scribble else color
    if fill:
        body = re.sub('fill="(?:#fff|#f8f8f8)"', f'fill="{fill}"', body)
    body = body.replace("#050505", ink)
    weight = (1.7, 1.55, 1.83)[frame % 3]
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 32 32">
    <defs><pattern id="hatch" patternUnits="userSpaceOnUse" width="6" height="4">
    <rect width="6" height="4" fill="white"/><path d="M0 1L6 3" stroke="{ink}" stroke-width="1.15"/></pattern></defs>
    <g stroke="{ink}" stroke-width="{weight}" stroke-linejoin="round" stroke-linecap="round" fill="none">{body}</g></svg>'''
