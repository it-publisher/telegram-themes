# SPDX-License-Identifier: MIT
"""Shared palette loading and colour remapping for the Telegram theme builders."""
import argparse
import colorsys
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HEX = re.compile(r"#[0-9a-fA-F]{6}")
DEFAULT_PALETTE = ROOT / "palettes/solarized-dark.json"

SECTIONS = ("neutrals", "colors", "avatars", "code", "attach")
ROLES = ("on_accent", "on_color", "out_bubble", "accent", "check")


def rgb(h):
    h = h.lstrip("#")[-6:]
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def hexrgb(c):
    return "#" + "".join(f"{round(max(0, min(1, v)) * 255):02x}" for v in c)


def mix(a, b, t):
    ca, cb = rgb(a), rgb(b)
    return hexrgb(tuple(x + (y - x) * t for x, y in zip(ca, cb)))


def split_argb(color):
    """ARGB int -> (alpha, r, g, b) as 0..255 ints."""
    return tuple((color >> s) & 0xff for s in (24, 16, 8, 0))


def lightness(color):
    _, r, g, b = split_argb(color)
    return colorsys.rgb_to_hls(r / 255, g / 255, b / 255)[1]


def chroma(color):
    _, r, g, b = split_argb(color)
    return (max(r, g, b) - min(r, g, b)) / 255


def invert_lightness(color):
    """Grey of the opposite lightness, same alpha: light-theme grey -> dark one."""
    v = round((1 - lightness(color)) * 255)
    return (color & 0xff000000) | (v << 16) | (v << 8) | v


def luminance(hex_color):
    def channel(x):
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = (channel(v) for v in rgb(hex_color))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


class PaletteError(ValueError):
    pass


def load_palette(path):
    palette = json.loads(Path(path).read_text())
    for section in SECTIONS:
        for role, value in palette[section].items():
            if not HEX.fullmatch(value):
                raise PaletteError(f"{Path(path).name}: {section}.{role} must be #rrggbb, got {value!r}")
    for role in ROLES:
        if not HEX.fullmatch(palette.get(role, "")):
            raise PaletteError(f"{Path(path).name}: {role} must be #rrggbb")
    palette.setdefault("counter_muted", palette["neutrals"]["dim"])
    if not HEX.fullmatch(palette["counter_muted"]):
        raise PaletteError(f"{Path(path).name}: counter_muted must be #rrggbb")
    return palette


class Theme:
    """Palette roles plus the remap from Telegram's night colours onto them."""

    def __init__(self, palette, accent=None):
        self.palette = palette
        self.name = palette["name"]
        n = palette["neutrals"]
        self.deep, self.deep2, self.bg, self.chrome = n["deep"], n["deep2"], n["bg"], n["chrome"]
        self.raised, self.border, self.selected = n["raised"], n["border"], n["selected"]
        self.dim, self.muted, self.fg = n["dim"], n["muted"], n["fg"]
        self.fg_em, self.light = n["fg_em"], n["light"]
        self.on_accent = palette["on_accent"]  # text and icons on accent fills
        self.on_color = palette["on_color"]    # text and icons on other colour fills
        self.accent = accent or palette["accent"]
        self.colors, self.avatars = palette["colors"], palette["avatars"]
        self.code, self.attach = palette["code"], palette["attach"]
        self.check, self.counter_muted = palette["check"], palette["counter_muted"]
        self.out_bubble = palette["out_bubble"]
        c = self.colors
        # Night neutral lightness -> palette tone (piecewise linear).
        self.ramp = [
            (0x00, self.deep), (0x10, self.deep2), (0x18, self.bg), (0x1f, self.chrome),
            (0x2a, self.raised), (0x34, self.border), (0x48, self.selected), (0x60, self.dim),
            (0x7d, self.muted), (0x8e, self.fg), (0xc8, self.fg_em), (0xff, self.fg_em),
        ]
        # Hue bins tuned so Telegram's greens stay green and its blues become the accent.
        self.hues = [
            (12, c["red"]), (35, c["orange"]), (55, c["yellow"]), (150, c["green"]),
            (190, c["cyan"]), (225, self.accent), (285, c["violet"]), (345, c["magenta"]),
            (361, c["red"]),
        ]

    def neutral(self, light):
        v = light * 255
        for (x0, c0), (x1, c1) in zip(self.ramp, self.ramp[1:]):
            if v <= x1:
                return mix(c0, c1, (v - x0) / (x1 - x0) if x1 > x0 else 0)
        return self.ramp[-1][1]

    def accent_for(self, hue_deg, light):
        acc = next(c for limit, c in self.hues if hue_deg < limit)
        if light < 0.3:
            return mix(self.bg, acc, (light / 0.3) ** 1.5 * 0.7)
        if light > 0.72:
            return mix(acc, self.light, (light - 0.72) / 0.28 * 0.85)
        return acc

    def remap(self, color):
        """Map any ARGB int onto the palette, keeping alpha."""
        alpha, r, g, b = split_argb(color)
        if (r, g, b) == (255, 255, 255):
            # Opaque white in night is mostly icons on colour fills; translucent
            # white is an overlay, so it brightens with the palette's light tone.
            return alpha, (self.on_color if alpha == 0xff else self.light)
        h, l, s = colorsys.rgb_to_hls(r / 255, g / 255, b / 255)
        weight = max(0, min(1, (s - 0.25) / 0.35)) * min(1, chroma(color) / 0.25)
        return alpha, mix(self.neutral(l), self.accent_for(h * 360, l), weight)

    def bubble_tint(self, color, bubble):
        """Secondary text/icons inside a coloured bubble: a light tone of it.

        Remapping night's light blues onto the palette's blue would put blue
        text on a blue bubble, so these follow the bubble instead, brighter
        for brighter originals.
        """
        alpha = split_argb(color)[0]
        return alpha, mix(bubble, self.light, max(0.6, min(1, (lightness(color) - 0.3) / 0.6)))


def cli(description, src_dir, src_files, out_suffix):
    """Common command line: --palette, --accent, --src, --out. Returns (args, theme)."""
    parser = argparse.ArgumentParser(description=description)
    parser.add_argument("--palette", type=Path, default=DEFAULT_PALETTE,
                        help="palette JSON (see palettes/)")
    parser.add_argument("--accent", help="accent colour as #rrggbb (default: the palette's accent)")
    parser.add_argument("--src", type=Path, default=src_dir,
                        help=f"folder with Telegram's {', '.join(src_files)}")
    parser.add_argument("--out", type=Path,
                        help=f"output file (default: '<palette name>{out_suffix}' next to the builder); "
                             "its file name is the theme name in Telegram")
    args = parser.parse_args()

    if args.accent and not HEX.fullmatch(args.accent):
        parser.error(f"--accent must look like #rrggbb, got {args.accent!r}")
    for required in (args.palette, *(args.src / name for name in src_files)):
        if not required.is_file():
            parser.error(f"file not found: {required}")
    try:
        theme = Theme(load_palette(args.palette), args.accent)
    except (PaletteError, KeyError, json.JSONDecodeError) as error:
        parser.error(f"bad palette {args.palette}: {error}")
    if args.out is None:
        args.out = Path(src_dir).parent / f"{theme.name}{out_suffix}"
    return args, theme
