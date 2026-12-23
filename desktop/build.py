# SPDX-License-Identifier: MIT
"""Build a dark Telegram Desktop .tdesktop-theme from a palette file.

Base: Telegram Desktop's own night theme (remapped onto the palette), plus keys
it leaves out (taken from colors.palette, the full list with light defaults),
then explicit overrides. Links like `key: otherKey;` are resolved after the
overrides, so derived colours follow them. The result is a zip with
colors.tdesktop-theme and a 1x1 background.png in the chat background colour.
"""
import re
import struct
import sys
import zipfile
import zlib
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from themekit import cli, mix, rgb  # noqa: E402

args, T = cli("Build a dark Telegram Desktop theme from a palette",
              HERE / "src", ["colors.palette", "night.tdesktop-theme"], ".tdesktop-theme")

DEEP, BG, CHROME = T.deep, T.bg, T.chrome
RAISED, BORDER, SEL = T.raised, T.border, T.selected
DIM, MUTED, FG, FG_EM, LIGHT = T.dim, T.muted, T.fg, T.fg_em, T.light
ON_ACC, ON, ACC = T.on_accent, T.on_color, T.accent
C, AV, CODE = T.colors, T.avatars, T.code
RED, ORANGE, YELLOW, GREEN = C["red"], C["orange"], C["yellow"], C["green"]
CYAN, VIOLET, MAG = C["cyan"], C["violet"], C["magenta"]

OUT_BG = T.out_bubble
IN_SELECTED = mix(CHROME, ACC, 0.25)
OUT_SELECTED = mix(OUT_BG, ACC, 0.25)
ACTIVE_BG = mix(BG, ACC, 0.35)  # selected chat in the list: dark accent tint, light text

LINE = re.compile(r"^\s*([A-Za-z_]\w*)\s*:\s*([^;]+);")
HEX_VALUE = re.compile(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?")

# Details inside outgoing bubbles follow the bubble (see Theme.bubble_tint).
OUT_DETAIL = re.compile(r"Out(?!er)")
OUT_SURFACE = re.compile(r"Bg|Shadow|slideFade")

# Peer N in Telegram Desktop: 1 red, 2 green, 3 yellow, 4 blue, 5 violet, 6 pink, 7 cyan, 8 orange.
PEERS = {1: "red", 2: "green", 3: "yellow", 4: "blue", 5: "violet", 6: "pink", 7: "cyan", 8: "orange"}
PEER_NAME = {"red": RED, "green": GREEN, "yellow": YELLOW, "blue": C["blue"],
             "violet": VIOLET, "pink": MAG, "cyan": CYAN, "orange": ORANGE}

OVERRIDES = {
    # Basics
    "windowBg": BG, "windowFg": FG_EM, "windowBgOver": RAISED, "windowBgRipple": SEL,
    "windowFgOver": FG_EM, "windowSubTextFg": MUTED, "windowSubTextFgOver": FG,
    "windowBoldFg": FG_EM, "windowBoldFgOver": FG_EM, "windowBgActive": ACC,
    "windowFgActive": ON_ACC, "windowActiveTextFg": ACC, "windowShadowFgFallback": BG,
    # Buttons
    "activeButtonBg": ACC, "activeButtonBgOver": mix(ACC, LIGHT, 0.1),
    "activeButtonBgRipple": mix(ACC, LIGHT, 0.2), "activeButtonFg": ON_ACC,
    "activeButtonFgOver": ON_ACC, "activeButtonSecondaryFg": mix(ON_ACC, ACC, 0.3),
    "activeLineFg": ACC, "activeLineFgError": RED,
    "lightButtonBg": BG, "lightButtonBgOver": RAISED, "lightButtonBgRipple": SEL,
    "lightButtonFg": ACC,
    "attentionButtonFg": RED, "attentionButtonFgOver": RED,
    "attentionButtonBgOver": mix(BG, RED, 0.2), "attentionButtonBgRipple": mix(BG, RED, 0.3),
    # Menus, inputs, tooltips
    "menuBg": BG, "menuBgOver": RAISED, "menuBgRipple": SEL, "menuIconFg": MUTED,
    "menuIconFgOver": FG_EM, "menuSubmenuArrowFg": MUTED, "menuFgDisabled": DIM,
    "menuSeparatorFg": BORDER, "smallCloseIconFg": DIM, "smallCloseIconFgOver": FG,
    "placeholderFg": MUTED, "placeholderFgActive": DIM, "inputBorderFg": BORDER,
    "filterInputBorderFg": RAISED, "filterInputInactiveBg": RAISED, "filterInputActiveBg": RAISED,
    "checkboxFg": DIM, "sliderBgInactive": SEL, "sliderBgActive": ACC,
    "tooltipBg": RAISED, "tooltipFg": FG_EM, "tooltipBorderFg": RAISED,
    "cancelIconFg": MUTED, "cancelIconFgOver": FG_EM,
    # Window title
    "titleBg": CHROME, "titleBgActive": CHROME, "titleButtonFg": MUTED,
    "titleButtonBgOver": RAISED, "titleButtonFgOver": FG_EM, "titleButtonBgActive": CHROME,
    "titleButtonBgActiveOver": RAISED, "titleButtonCloseBgOver": RED,
    "titleButtonCloseBgActive": CHROME, "titleButtonCloseBgActiveOver": RED,
    "titleFg": MUTED, "titleFgActive": FG, "trayCounterBg": RED, "trayCounterBgMute": DIM,
    # Boxes and contacts
    "boxBg": BG, "boxTextFgGood": ACC, "boxTextFgError": RED, "boxTitleFg": FG_EM,
    "boxSearchBg": BG, "boxTitleAdditionalFg": MUTED, "membersAboutLimitFg": MUTED,
    "contactsBg": BG, "contactsBgOver": RAISED, "contactsStatusFg": MUTED,
    "contactsStatusFgOver": MUTED, "contactsStatusFgOnline": ACC,
    "introBg": BG, "introTitleFg": FG_EM, "introDescriptionFg": MUTED,
    # Folder sidebar
    "sideBarBg": DEEP, "sideBarBgActive": RAISED, "sideBarBgRipple": SEL,
    "sideBarTextFg": MUTED, "sideBarTextFgActive": ACC, "sideBarIconFg": MUTED,
    "sideBarIconFgActive": ACC, "sideBarBadgeBg": ACC, "sideBarBadgeBgMuted": T.counter_muted,
    "sideBarBadgeFg": ON_ACC,
    # Chat list
    "dialogsBg": BG, "dialogsNameFg": FG_EM, "dialogsDateFg": MUTED, "dialogsTextFg": FG,
    "dialogsTextFgService": ACC, "dialogsDraftFg": RED, "dialogsVerifiedIconBg": ACC,
    "dialogsVerifiedIconFg": ON_ACC, "dialogsSendingIconFg": DIM, "dialogsSentIconFg": T.check,
    "dialogsUnreadBg": ACC, "dialogsUnreadBgMuted": T.counter_muted, "dialogsUnreadFg": ON_ACC,
    "dialogsOnlineBadgeFg": GREEN, "dialogsBgOver": RAISED, "dialogsDateFgOver": MUTED,
    "dialogsTextFgOver": FG, "dialogsTextFgServiceOver": ACC, "dialogsVerifiedIconBgOver": ACC,
    "dialogsSentIconFgOver": T.check, "dialogsUnreadBgOver": ACC,
    "dialogsUnreadBgMutedOver": T.counter_muted, "dialogsRippleBg": SEL,
    "dialogsBgActive": ACTIVE_BG, "dialogsNameFgActive": LIGHT,
    "dialogsDateFgActive": mix(LIGHT, ACTIVE_BG, 0.25),
    "dialogsTextFgActive": mix(LIGHT, ACTIVE_BG, 0.15), "dialogsDraftFgActive": LIGHT,
    "dialogsVerifiedIconBgActive": LIGHT, "dialogsVerifiedIconFgActive": ACTIVE_BG,
    "dialogsSentIconFgActive": LIGHT, "dialogsUnreadBgActive": LIGHT,
    "dialogsUnreadFgActive": ACTIVE_BG, "dialogsUnreadBgMutedActive": mix(LIGHT, ACTIVE_BG, 0.4),
    "dialogsOnlineBadgeFgActive": LIGHT, "dialogsRippleBgActive": mix(ACTIVE_BG, LIGHT, 0.1),
    "searchedBarBg": RAISED, "searchedBarFg": MUTED,
    "searchedTextMatchBg": YELLOW, "searchedTextMatchFg": BG,
    "searchedTextCurrentMatchBg": ORANGE, "searchedTextCurrentMatchFg": BG,
    # Main menu
    "mainMenuBg": BG, "mainMenuCoverBg": CHROME,
    "mainMenuCloudBg": ACC, "mainMenuCloudFg": ON_ACC,
    # Chat: bars and compose area
    "topBarBg": CHROME, "historyComposeAreaBg": CHROME, "historyComposeAreaFgService": MUTED,
    "historyComposeButtonBgOver": RAISED, "historyComposeButtonBgRipple": SEL,
    "historyPinnedBg": CHROME, "historyToDownBg": CHROME, "historyToDownBgOver": RAISED,
    "historyToDownBgRipple": SEL, "historyToDownFg": FG,
    "historyUnreadBarBg": CHROME, "historyUnreadBarFg": FG,
    "emojiPanBg": CHROME, "emojiPanCategories": CHROME, "emojiPanHeaderFg": MUTED,
    "emojiIconFg": MUTED, "botKbBg": RAISED, "botKbDownBg": SEL,
    # Chat: bubbles
    "msgInBg": CHROME, "msgInBgSelected": IN_SELECTED, "msgOutBg": OUT_BG,
    "msgOutBgSelected": OUT_SELECTED, "msgServiceFg": FG_EM, "msgServiceBgSelected": SEL,
    "msgInServiceFg": ACC, "msgInDateFg": FG, "msgInReplyBarColor": ACC,
    "msgOutReplyBarColor": CYAN, "msgInMonoFg": CODE["constant"],
    "historyTextInFg": FG_EM, "historyTextOutFg": LIGHT, "historyLinkInFg": ACC,
    "historyLinkOutFg": mix(ACC, LIGHT, 0.45), "historyLinkOutFgSelected": LIGHT,
    "historyPeerUserpicFg": ON, "historyPeerSavedMessagesBg": AV["saved"],
    "historyPeerSavedMessagesBg2": mix(AV["saved"], BG, 0.25),
    # Files and voice in bubbles: incoming on the accent, outgoing on a light disc
    "msgFileInBg": ACC, "msgFileInBgOver": mix(ACC, LIGHT, 0.1),
    "msgFileInBgSelected": mix(ACC, LIGHT, 0.2), "historyFileInIconFg": ON_ACC,
    "historyFileInIconFgSelected": ON_ACC, "historyFileInRadialFg": ON_ACC,
    "msgFileOutBg": LIGHT,
    "msgFileOutBgSelected": mix(LIGHT, OUT_BG, 0.15), "historyFileOutIconFg": OUT_BG,
    "historyFileOutIconFgSelected": OUT_SELECTED, "historyFileOutRadialFg": OUT_BG,
    "historyFileOutRadialFgSelected": OUT_SELECTED,
    "msgWaveformInActive": ACC, "msgWaveformInInactive": SEL,
    "msgWaveformOutActive": LIGHT, "msgWaveformOutInactive": mix(OUT_BG, LIGHT, 0.35),
    # Media player, profile, misc
    "mediaPlayerBg": BG, "mediaPlayerActiveFg": ACC, "mediaPlayerDisabledFg": DIM,
    "profileVerifiedCheckBg": ACC, "profileVerifiedCheckFg": ON_ACC,
    "overviewCheckFgActive": ON_ACC, "importantTooltipFgLink": ACC,
    "callHangupBg": RED, "spellUnderline": RED, "paymentsTipActive": GREEN,
    "rankAdminFg": GREEN, "rankOwnerFg": VIOLET,
    "settingsIconBg1": AV["red"], "settingsIconBg2": AV["green"], "settingsIconBg3": AV["orange"],
    "settingsIconBg4": AV["blue"], "settingsIconBg5": AV["cyan"], "settingsIconBg6": AV["violet"],
    "settingsIconBg8": AV["orange"], "settingsIconBgArchive": DIM, "settingsIconFg": ON,
}
for n, role in PEERS.items():
    OVERRIDES[f"historyPeer{n}NameFg"] = PEER_NAME[role]
    OVERRIDES[f"historyPeer{n}UserpicBg"] = AV[role]
    OVERRIDES[f"historyPeer{n}UserpicBg2"] = mix(AV[role], BG, 0.25)

# Translucent keys keep a set alpha; only the colour is replaced.
ALPHA_OVERRIDES = {
    "msgSelectOverlay": (0x4c, ACC), "msgStickerOverlay": (0x7f, ACC),
    "overviewPhotoSelectOverlay": (0x33, ACC), "msgServiceBg": (0xd5, CHROME),
}


def parse_entries(text):
    """`key: value;` lines -> {key: value}, ignoring comments."""
    entries = {}
    for line in text.splitlines():
        match = LINE.match(line)
        if match:
            entries[match.group(1)] = match.group(2).strip()
    return entries


def parse_value(raw):
    """'#rrggbb[aa]' -> ('hex', argb); 'key' or '#.. | key' -> ('ref', key)."""
    if "|" in raw:  # palette default with a fallback key: the theme defines every key
        return ("ref", raw.split("|")[1].strip())
    match = HEX_VALUE.fullmatch(raw)
    if match:
        alpha = int(match.group(2) or "ff", 16)
        return ("hex", (alpha << 24) | int(match.group(1), 16))
    if re.fullmatch(r"[A-Za-z_]\w*", raw):
        return ("ref", raw)
    raise ValueError(f"unexpected colour value: {raw!r}")


def load_sources():
    palette = parse_entries((args.src / "colors.palette").read_text())
    with zipfile.ZipFile(args.src / "night.tdesktop-theme") as night_zip:
        night = parse_entries(night_zip.read("colors.tdesktop-theme").decode("utf-8"))
    # Keys outside colors.palette are obsolete in this Telegram version.
    return {key: parse_value(night.get(key, default)) for key, default in palette.items()}


def remap_sources(sources):
    result = {}
    for key, (kind, value) in sources.items():
        if kind == "ref":
            result[key] = ("ref", value)
        elif OUT_DETAIL.search(key) and not OUT_SURFACE.search(key):
            result[key] = ("hex", T.bubble_tint(value, OUT_BG))
        else:
            result[key] = ("hex", T.remap(value))
    for key, color in OVERRIDES.items():
        if key not in result:
            raise KeyError(f"override for unknown key: {key}")
        result[key] = ("hex", (0xff, color))
    for key, pair in ALPHA_OVERRIDES.items():
        result[key] = ("hex", pair)
    return result


def resolve(result):
    """Follow `key: otherKey` links to final (alpha, hex) values."""
    resolved = {}

    def get(key, seen=()):
        if key in resolved:
            return resolved[key]
        if key in seen:
            raise ValueError(f"colour link cycle: {' -> '.join(seen + (key,))}")
        kind, value = result[key]
        resolved[key] = get(value, seen + (key,)) if kind == "ref" else value
        return resolved[key]

    for key in result:
        get(key)
    return resolved


def format_color(alpha, hex_color):
    return hex_color.lower() + ("" if alpha == 0xff else f"{alpha:02x}")


def solid_png(hex_color):
    """1x1 PNG: Telegram Desktop stretches background.png over the chat."""
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data))
    pixel = bytes(round(v * 255) for v in rgb(hex_color))
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", struct.pack(">IIBBBBB", 1, 1, 8, 2, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(b"\x00" + pixel)) + chunk(b"IEND", b""))


def build():
    colors = resolve(remap_sources(load_sources()))
    notice = (
        "// Telegram Themes: recolored and extended Telegram Desktop Night (2026-12-23).",
        "// Includes color keys from Desktop App Toolkit.",
        "// Bundled Desktop themes: GPL-3.0-only. See THIRD_PARTY.md and licenses/GPL-3.0.txt.",
    )
    lines = [f"{key}: {format_color(*value)};" for key, value in colors.items()]
    with zipfile.ZipFile(args.out, "w", zipfile.ZIP_DEFLATED) as theme_zip:
        theme_zip.writestr("colors.tdesktop-theme", "\n".join((*notice, *lines)) + "\n")
        theme_zip.writestr("background.png", solid_png(BG))
    print(f"{len(lines)} keys -> {args.out}")


build()
