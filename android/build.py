# SPDX-License-Identifier: MIT
"""Build a dark Telegram Android .attheme from a palette file.

Base: Telegram's own night.attheme (remapped onto the palette), plus keys night
leaves out (their light defaults would leak into a dark theme otherwise),
then explicit overrides for every surface, text and accent that matters.
"""
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from themekit import chroma, cli, invert_lightness, lightness, mix, rgb  # noqa: E402

args, T = cli("Build a dark Telegram Android theme from a palette",
              HERE / "src", ["night.attheme", "ThemeColors.java"], ".attheme")
SRC, OUT = args.src, args.out

DEEP, DEEP2, BG, CHROME = T.deep, T.deep2, T.bg, T.chrome
RAISED, BORDER, SEL = T.raised, T.border, T.selected
DIM, MUTED, FG, FG_EM, LIGHT = T.dim, T.muted, T.fg, T.fg_em, T.light
ON_ACC, ON, ACC = T.on_accent, T.on_color, T.accent
C = T.colors
RED, ORANGE, YELLOW, GREEN = C["red"], C["orange"], C["yellow"], C["green"]
CYAN, BLUE, VIOLET, MAG = C["cyan"], C["blue"], C["violet"], C["magenta"]
CHECK, AV, CODE, ATTACH = T.check, T.avatars, T.code, T.attach
P = T.palette

OUT_BG = T.out_bubble
OUT_DARK = mix(OUT_BG, BG, 0.35)
OUT_LIGHT = mix(OUT_BG, FG_EM, 0.18)
remap = T.remap


def to_int(alpha, hex_color):
    r, g, b = (round(v * 255) for v in rgb(hex_color))
    value = (alpha << 24) | (r << 16) | (g << 8) | b
    return value - (1 << 32) if value >= 1 << 31 else value


def parse_value(raw):
    raw = raw.strip()
    if raw.startswith("#"):
        return int(raw[1:], 16)
    return int(raw) & 0xffffffff


def light_default(raw):
    """Parse a ThemeColors.java default; None when it's computed at runtime."""
    raw = raw.strip()
    named = {
        "TELEGRAM_COLOR": 0xff268bd2, "TELEGRAM_COLOR_TEXT": 0xff268bd2,
        "DEFAULT_BLACK_TEXT": 0xff222222, "Color.WHITE": 0xffffffff,
        "ColorUtils.setAlphaComponent(Color.WHITE, 90)": 0x5affffff,
    }
    if raw in named:
        return named[raw]
    if re.fullmatch(r"0[xX][0-9a-fA-F]+", raw):
        return int(raw, 16)
    if re.fullmatch(r"-?\d+", raw):
        return int(raw) & 0xffffffff
    return None


BG_LIKE = re.compile(r"Background|Placeholder|Table|Border|Divider|Line|Scrollbar|InputField|buttonNeutral$|Gifts|compact_background|Overlay|msgIvButton")
FG_LIKE = re.compile(r"Text|Name|Icon|Check|Arrow|Image|Progress|Cursor")


def darken_light_default(key, color):
    """Light-theme default -> dark equivalent before the palette remap."""
    if chroma(color) >= 0.12:
        return color
    light = lightness(color)
    is_bg = bool(BG_LIKE.search(key)) and not FG_LIKE.search(key)
    is_fg = bool(FG_LIKE.search(key))
    if (light > 0.7 and is_bg) or (light < 0.3 and is_fg):
        return invert_lightness(color)
    return color


OUT_DETAIL = re.compile(r"^chat_out")
OUT_SURFACE = re.compile(r"Background|Bubble|Shadow|Highlight|Placeholder|Divider|Table|Code|Selector|Overlay")


def out_tint(color):
    return T.bubble_tint(color, OUT_BG)


SKIP = re.compile(r"wallpaperFileOffset|wallpaper_gradient|gradient_rotation")

AVATAR_ROLES = [
    ("Red", "red"), ("Orange", "orange"), ("Violet", "violet"), ("Green", "green"),
    ("Cyan", "cyan"), ("Blue", "blue"), ("Pink", "pink"), ("Saved", "saved"),
]

OVERRIDES = {
    # Surfaces
    "windowBackgroundWhite": BG, "windowBackgroundGray": DEEP,
    "windowBackgroundGrayShadow": DEEP, "graySection": DEEP,
    "key_graySectionText": MUTED, "divider": BORDER,
    "windowBackgroundUnchecked": RAISED, "windowBackgroundChecked": ACC,
    "windowBackgroundCheckText": ON_ACC,
    # Text
    "windowBackgroundWhiteBlackText": FG_EM,
    "windowBackgroundWhiteBlueText": ACC, "windowBackgroundWhiteBlueText2": ACC,
    "windowBackgroundWhiteBlueText3": ACC, "windowBackgroundWhiteBlueText4": ACC,
    "windowBackgroundWhiteBlueText5": ACC, "windowBackgroundWhiteBlueText6": ACC,
    "windowBackgroundWhiteBlueText7": ACC, "windowBackgroundWhiteBlueButton": ACC,
    "windowBackgroundWhiteBlueIcon": ACC, "windowBackgroundWhiteBlueHeader": ACC,
    "windowBackgroundWhiteLinkText": ACC, "windowBackgroundWhiteValueText": ACC,
    "windowBackgroundWhiteGreenText": GREEN, "windowBackgroundWhiteGreenText2": GREEN,
    "windowBackgroundWhiteGrayText": MUTED, "windowBackgroundWhiteGrayText2": MUTED,
    "windowBackgroundWhiteGrayText3": MUTED, "windowBackgroundWhiteGrayText4": MUTED,
    "windowBackgroundWhiteGrayText5": MUTED, "windowBackgroundWhiteGrayText6": MUTED,
    "windowBackgroundWhiteGrayText7": MUTED, "windowBackgroundWhiteGrayText8": MUTED,
    "windowBackgroundWhiteHintText": DIM, "windowBackgroundWhiteGrayIcon": MUTED,
    "windowBackgroundWhiteInputField": SEL, "windowBackgroundWhiteInputFieldActivated": ACC,
    "emptyListPlaceholder": MUTED,
    # Controls
    "switchTrack": DIM, "switchTrackChecked": ACC, "switchTrackBlue": DIM,
    "switchTrackBlueChecked": ACC, "switchTrackBlueThumb": BG,
    "switchTrackBlueThumbChecked": ON, "switch2Track": RED, "switch2TrackChecked": ACC,
    "checkbox": ACC, "checkboxCheck": ON_ACC, "checkboxDisabled": DIM,
    "checkboxSquareBackground": ACC, "checkboxSquareCheck": ON_ACC,
    "checkboxSquareUnchecked": DIM, "checkboxSquareDisabled": SEL,
    "radioBackground": DIM, "radioBackgroundChecked": ACC, "progressCircle": ACC,
    "fastScrollActive": ACC, "fastScrollInactive": DIM, "fastScrollText": ON_ACC,
    # Action bar
    "actionBarDefault": CHROME, "actionBarDefaultIcon": FG_EM,
    "actionBarDefaultTitle": FG_EM, "actionBarDefaultSubtitle": FG,
    "actionBarDefaultSearch": FG_EM, "actionBarDefaultSearchPlaceholder": MUTED,
    "actionBarDefaultSubmenuBackground": RAISED, "actionBarDefaultSubmenuItem": FG_EM,
    "actionBarDefaultSubmenuItemIcon": FG, "actionBarDefaultSubmenuSeparator": BG,
    "actionBarActionModeDefault": CHROME, "actionBarActionModeDefaultTop": CHROME,
    "actionBarActionModeDefaultIcon": FG_EM, "actionBarActionModeReactionText": FG_EM,
    "actionBarTabActiveText": ACC, "actionBarTabUnactiveText": MUTED,
    "actionBarTabLine": ACC, "actionBarDefaultArchived": RAISED,
    "actionBarDefaultArchivedIcon": FG_EM, "actionBarDefaultArchivedTitle": FG_EM,
    "actionBarDefaultArchivedSearch": FG_EM, "actionBarBrowser": CHROME,
    # Avatars and names
    "avatar_text": ON, **{f"avatar_background{name}": AV[role] for name, role in AVATAR_ROLES},
    **{f"avatar_background2{name}": mix(AV[role], BG, 0.25) for name, role in AVATAR_ROLES},
    "avatar_backgroundArchived": DIM, "avatar_backgroundArchivedHidden": ACC,
    "avatar_backgroundActionBarBlue": CHROME, "avatar_actionBarIconBlue": FG_EM,
    "avatar_backgroundInProfileBlue": ACC,
    "avatar_nameInMessageRed": RED, "avatar_nameInMessageOrange": ORANGE,
    "avatar_nameInMessageViolet": VIOLET, "avatar_nameInMessageGreen": GREEN,
    "avatar_nameInMessageCyan": CYAN, "avatar_nameInMessageBlue": BLUE,
    "avatar_nameInMessagePink": MAG,
    # Chat list
    "chats_name": FG_EM, "chats_secretName": GREEN, "chats_secretIcon": GREEN,
    "chats_message": FG, "chats_message_threeLines": FG, "chats_nameMessage": FG_EM,
    "chats_nameMessage_threeLines": FG_EM, "chats_draft": RED,
    "chats_attachMessage": ACC, "chats_actionMessage": ACC, "chats_date": MUTED,
    "chats_date_bold": FG, "chats_pinnedIcon": DIM, "chats_unreadCounter": ACC,
    "chats_unreadCounterMuted": P["counter_muted"], "chats_unreadCounterText": ON_ACC,
    "chats_muteIcon": DIM, "chats_mentionIcon": ON_ACC, "chats_sentCheck": CHECK,
    "chats_sentReadCheck": CHECK, "chats_sentClock": DIM, "chats_sentError": RED,
    "chats_sentErrorIcon": ON, "chats_verifiedBackground": ACC,
    "chats_verifiedCheck": ON_ACC, "chats_onlineCircle": GREEN,
    "chats_menuBackground": CHROME, "chats_menuItemText": FG_EM,
    "chats_menuItemIcon": FG, "chats_menuItemCheck": ACC, "chats_menuName": FG_EM,
    "chats_menuPhone": FG, "chats_menuPhoneCats": FG,
    "chats_menuTopBackground": RAISED, "chats_menuTopBackgroundCats": RAISED,
    "chats_actionBackground": ACC, "chats_actionIcon": ON_ACC,
    "chats_archiveBackground": ACC, "chats_archivePinBackground": DIM,
    "chats_archiveIcon": ON_ACC, "chats_archiveText": ON_ACC,
    "chats_archivePullDownBackground": RAISED, "chats_archivePullDownBackgroundActive": ACC,
    "chats_nameArchived": FG, "chats_tabUnreadActiveBackground": ACC,
    "chats_tabUnreadUnactiveBackground": DIM,
    # Chat
    "chat_wallpaper": BG, "chat_inBubble": CHROME, "chat_inBubbleSelected": SEL,
    "chat_outBubble": OUT_BG, "chat_outBubbleGradient": OUT_BG,
    "chat_outBubbleSelected": OUT_LIGHT,
    "chat_messageTextIn": FG_EM, "chat_messageTextOut": LIGHT,
    "chat_messageLinkIn": ACC, "chat_inViews": MUTED,
    "chat_inMenu": MUTED, "chat_inReplyLine": ACC, "chat_inReplyNameText": ACC,
    "chat_inReplyMessageText": FG, "chat_inForwardedNameText": ACC,
    "chat_inViaBotNameText": ACC, "chat_inContactNameText": ACC,
    "chat_inSiteNameText": ACC, "chat_inPreviewLine": ACC, "chat_inInstant": ACC,
    "chat_inLoader": ACC, "chat_inMediaIcon": ON_ACC, "chat_inFileNameText": FG_EM,
    "chat_inFileInfoText": MUTED, "chat_inAudioTitleText": FG_EM,
    "chat_inAudioSeekbar": SEL, "chat_inAudioSeekbarFill": ACC,
    "chat_inVoiceSeekbar": SEL, "chat_inVoiceSeekbarFill": ACC,
    "chat_inAudioProgress": ON_ACC, "chat_inFileProgress": ON_ACC,
    "chat_inContactBackground": ACC, "chat_inContactIcon": ON_ACC,
    "chat_inLocationBackground": SEL, "chat_inLocationIcon": ON,
    "chat_inReactionButtonBackground": ACC, "chat_inReactionButtonText": FG_EM,
    "chat_inReactionButtonTextSelected": ON_ACC,
    "chat_outReactionButtonBackground": LIGHT, "chat_outReactionButtonText": LIGHT,
    "chat_outReactionButtonTextSelected": OUT_BG,
    "chat_reactionServiceButtonBackgroundSelected": LIGHT,
    "chat_reactionServiceButtonTextSelected": CHROME,
    "chat_serviceText": FG_EM, "chat_serviceLink": FG_EM, "chat_serviceIcon": FG_EM,
    "chat_inCodeBackground": BG, "chat_messagePanelVoiceDuration": FG_EM,
    "chat_messagePanelVoiceDelete": FG, "key_chat_messagePanelVoiceLock": FG,
    "key_chat_messagePanelVoiceLockBackground": RAISED, "chat_messagePanelVoicePressed": ON_ACC,
    "chat_inTimeText": FG, "chat_inTimeSelectedText": FG_EM,
    "chat_status": ACC, "chat_TextSelectionCursor": ACC,
    "chat_outTextSelectionCursor": LIGHT, "chat_messagePanelCursor": ACC,
    "chat_messagePanelBackground": CHROME, "chat_messagePanelText": FG_EM,
    "chat_messagePanelHint": MUTED, "chat_messagePanelIcons": MUTED,
    "chat_messagePanelSend": ACC, "chat_messagePanelVoiceBackground": ACC,
    "chat_recordedVoiceBackground": ACC, "chat_recordedVoicePlayPause": ON_ACC,
    "chat_recordedVoiceProgressInner": ON_ACC, "chat_inMediaIconSelected": ON_ACC,
    "chat_inFileProgressSelected": ON_ACC, "chat_inAudioSelectedProgress": ON_ACC, "chat_recordedVoiceDot": RED,
    "chat_recordTime": FG, "chat_recordVoiceCancel": ACC,
    "chat_emojiPanelBackground": CHROME, "chat_emojiPanelIcon": DIM,
    "chat_emojiPanelIconSelected": ACC, "chat_emojiBottomPanelIcon": DIM,
    "chat_emojiPanelBackspace": DIM, "chat_emojiSearchBackground": RAISED,
    "chat_emojiSearchIcon": MUTED, "chat_emojiPanelStickerSetName": MUTED,
    "chat_emojiPanelStickerSetNameHighlight": ACC, "chat_emojiPanelNewTrending": ACC,
    "chat_emojiPanelEmptyText": MUTED, "chat_emojiPanelTrendingTitle": FG_EM,
    "chat_goDownButton": CHROME,
    "chat_goDownButtonCounterBackground": ACC, "chat_goDownButtonCounter": ON_ACC,
    "chat_topPanelBackground": CHROME, "chat_topPanelTitle": ACC,
    "chat_topPanelMessage": FG, "chat_topPanelLine": ACC, "chat_topPanelClose": MUTED,
    "chat_replyPanelIcons": ACC, "chat_replyPanelName": ACC, "chat_replyPanelClose": MUTED,
    "chat_unreadMessagesStartBackground": CHROME, "chat_unreadMessagesStartText": FG,
    "chat_unreadMessagesStartArrowIcon": MUTED,
    "chat_botKeyboardButtonBackground": RAISED, "chat_botKeyboardButtonBackgroundPressed": SEL,
    "chat_botKeyboardButtonText": FG_EM, "chat_searchPanelText": FG_EM,
    "chat_lockIcon": FG, "chat_muteIcon": DIM, "chat_secretTimeText": FG,
    "chat_attachActiveTab": ACC, "chat_attachUnactiveTab": MUTED,
    "chat_attachCheckBoxBackground": ACC, "chat_attachCheckBoxCheck": ON_ACC,
    "chat_attachIcon": ON, "chat_attachGalleryBackground": ATTACH["gallery"],
    "chat_attachAudioBackground": ATTACH["audio"], 
    "chat_attachContactBackground": ATTACH["contact"],
    "chat_attachLocationBackground": ATTACH["location"], "chat_attachPollBackground": ATTACH["poll"], "chat_attachContactText": YELLOW,
    "chat_inPollCorrectAnswer": GREEN, "chat_outPollCorrectAnswer": mix(GREEN, LIGHT, 0.35),
    "chat_inPollWrongAnswer": RED, "chat_outPollWrongAnswer": mix(RED, LIGHT, 0.4),
    "chat_inTableBackground": RAISED, "chat_inTableBorder": BORDER,
    "chat_inDivider": BORDER, "chat_inArticleCodeBackground": RAISED,
    "chat_inArticleCodeScrollbarBackground": RAISED, "chat_inArticleCodeScrollbar": SEL,
    "chat_inArticleDetailsArrow": MUTED, "chat_inArticleDetailsLine": BORDER,
    # Outgoing bubble details sit on a blue-tinted bubble, not Telegram's green
    "chat_outTableBackground": OUT_DARK, "chat_outTableBorder": OUT_LIGHT,
    "chat_outArticleCodeBackground": OUT_DARK,
    "chat_outArticleCodeScrollbarBackground": OUT_DARK,
    "chat_outArticleCodeScrollbar": OUT_LIGHT, "chat_outArticleDetailsArrow": FG_EM,
    "chat_outArticleDetailsLine": OUT_LIGHT, "chat_outQuote": CYAN,
    "chat_outReplyLine": CYAN, "chat_outReplyLine2": CYAN,
    "chat_outAdminText": FG_EM, "chat_outAdminSelectedText": FG_EM,
    "chat_outPsaNameText": FG_EM, "chat_inPsaNameText": GREEN,
    "chat_outSentCheckReadSelected": LIGHT,
    "chat_tagAdmin": GREEN, "chat_tagCreator": VIOLET,
    # Instant-view buttons inside messages
    "chat_msgIvButtonPrimaryIn": ACC, "chat_msgIvButtonPrimaryOut": ACC,
    "chat_msgIvButtonPrimaryInPressed": mix(ACC, BG, 0.2),
    "chat_msgIvButtonPrimaryOutPressed": mix(ACC, BG, 0.2),
    "chat_msgIvButtonPrimaryInText": ON_ACC, "chat_msgIvButtonPrimaryOutText": ON_ACC,
    "chat_msgIvButtonDefaultIn": RAISED, "chat_msgIvButtonDefaultInPressed": SEL,
    "chat_msgIvButtonDefaultInText": FG_EM,
    "chat_msgIvButtonDefaultOut": OUT_LIGHT, "chat_msgIvButtonDefaultOutPressed": OUT_DARK,
    "chat_msgIvButtonDefaultOutText": LIGHT,
    "chat_msgIvButtonDangerIn": RAISED, "chat_msgIvButtonDangerInPressed": SEL,
    "chat_msgIvButtonDangerInText": RED,
    "chat_msgIvButtonDangerOut": OUT_LIGHT, "chat_msgIvButtonDangerOutPressed": OUT_DARK,
    "chat_msgIvButtonDangerOutText": LIGHT,
    "chat_msgIvButtonSuccessIn": RAISED, "chat_msgIvButtonSuccessInPressed": SEL,
    "chat_msgIvButtonSuccessInText": GREEN,
    "chat_msgIvButtonSuccessOut": OUT_LIGHT, "chat_msgIvButtonSuccessOutPressed": OUT_DARK,
    "chat_msgIvButtonSuccessOutText": LIGHT,
    "chat_msgIvButtonDefaultInlineIn": RAISED, "chat_msgIvButtonDefaultInlineInPressed": SEL,
    "chat_msgIvButtonDefaultInlineInText": ACC,
    "chat_msgIvButtonDefaultInlineOut": OUT_LIGHT,
    "chat_msgIvButtonDefaultInlineOutPressed": OUT_DARK,
    "chat_msgIvButtonDefaultInlineOutText": LIGHT,
    # Code blocks: syntax roles from the palette
    "code_keyword": CODE["keyword"], "code_constant": CODE["constant"],
    "code_function": CODE["function"], "code_string": CODE["string"],
    "code_number": CODE["number"], "code_operator": FG,
    # Dialogs
    "dialogBackground": CHROME, "dialogBackgroundGray": BG,
    "dialogTextBlack": FG_EM, "dialogTextGray": MUTED, "dialogTextGray2": MUTED,
    "dialogTextGray3": DIM, "dialogTextGray4": MUTED, "dialogTextHint": DIM,
    "dialogTextBlue": ACC, "dialogTextBlue2": ACC, "dialogTextBlue4": ACC,
    "dialogTextLink": ACC, "text_RedBold": RED, "text_RedRegular": RED, "fill_RedNormal": RED, "calls_callReceivedRedIcon": RED, "dialogButton": ACC, "dialogIcon": FG,
    "dialogInputField": DIM, "dialogInputFieldActivated": ACC,
    "dialogLineProgress": ACC, "dialogLineProgressBackground": SEL,
    "dialogRadioBackground": DIM, "dialogRadioBackgroundChecked": ACC,
    "dialogCheckboxSquareBackground": ACC, "dialogCheckboxSquareCheck": ON_ACC,
    "dialogCheckboxSquareUnchecked": DIM, "dialogCheckboxSquareDisabled": SEL,
    "dialogRoundCheckBox": ACC, "dialogRoundCheckBoxCheck": ON_ACC,
    "dialogFloatingButton": ACC, "dialogFloatingIcon": ON_ACC,
    "dialogSearchBackground": RAISED, "dialogSearchHint": DIM,
    "dialogSearchIcon": MUTED, "dialogSearchText": FG_EM, "dialogGrayLine": BORDER,
    "dialogEmptyImage": DIM, "dialogEmptyText": MUTED, "dialogSwipeRemove": RED,
    "dialogTopBackground": ACC, "dialogGiftsBackground": BG, "dialogGiftsTabText": MUTED,
    "dialog_inlineProgressBackground": RAISED, "dialog_inlineProgress": FG,
    "buttonNeutral": RAISED, "buttonNeutralText": FG_EM,
    # Profile, stickers, player, misc
    "profile_actionBackground": ACC, "profile_actionIcon": ON_ACC, "profile_title": FG_EM,
    "profile_status": ACC, "profile_verifiedBackground": ACC, "profile_verifiedCheck": ON_ACC,
    "profile_tabText": MUTED, "profile_tabSelectedText": ACC, "profile_tabSelectedLine": ACC,
    "featuredStickers_addButton": ACC, "featuredStickers_buttonText": ON_ACC,
    "featuredStickers_unread": ACC, "featuredStickers_addedIcon": ACC,
    "featuredStickers_buttonProgress": ON_ACC, "featuredStickers_removeButtonText": ACC,
    "undo_background": RAISED, "undo_cancelColor": ACC, "undo_infoColor": FG_EM,
    "inappPlayerBackground": CHROME, "inappPlayerPlayPause": ACC,
    "inappPlayerTitle": FG_EM, "inappPlayerPerformer": FG, "inappPlayerClose": MUTED,
    "player_background": CHROME, "player_button": FG_EM, "player_buttonActive": ACC,
    "player_progress": ACC, "player_progressBackground": SEL, "player_time": MUTED,
    "player_actionBarTitle": FG_EM, "player_actionBarItems": FG_EM,
    "files_folderIcon": ON_ACC, "files_folderIconBackground": ACC, "files_iconText": ON,
    "groupcreate_spanBackground": RAISED, "groupcreate_spanText": FG_EM,
    "groupcreate_spanDelete": ON, "groupcreate_cursor": ACC,
    "location_actionBackground": CHROME, "location_actionPressedBackground": RAISED,
    "location_actionIcon": FG, "location_actionActiveIcon": ACC,
    "location_sendLocationBackground": ACC, "location_sendLocationIcon": ON_ACC,
    "location_sendLocationText": ACC, "location_sendLiveLocationBackground": GREEN,
    "location_sendLiveLocationIcon": ON_ACC, "location_sendLiveLocationText": GREEN,
    "returnToCallBackground": ACC, "returnToCallMutedBackground": DIM,
    "returnToCallText": ON_ACC, "passport_authorizeBackground": ACC,
    "passport_authorizeText": ON_ACC, "contacts_inviteBackground": GREEN,
    "contacts_inviteText": ON_ACC, "topics_unreadCounter": ACC,
    "topics_unreadCounterMuted": DIM, "glass_tabSelected": ACC,
    "glass_tabSelectedText": ACC, "glass_tabUnselected": FG,
    "statisticChartLine_blue": BLUE, "statisticChartLine_lightblue": BLUE,
    "color_blue": BLUE, "color_lightblue": BLUE, "telegram_color": ACC, "telegram_color_text": ACC, "telegram_color_dialogsLogo": ACC,
    "share_icon": FG_EM, "picker_badgeText": ON_ACC, "chat_mediaSentCheck": ON,
}

# Translucent keys keep their alpha; only the colour is replaced.
ALPHA_OVERRIDES = {
    "listSelectorSDK21": (0x0f, FG_EM), "chat_selectedBackground": (0x2a, ACC),
    "chat_textSelectBackground": (0x5a, ACC), "chat_linkSelectBackground": (0x5a, ACC),
    "chat_inTextSelectionHighlight": (0x5a, ACC), "chat_outTextSelectionHighlight": (0x5a, LIGHT),
    "chat_serviceBackground": (0xb4, CHROME), "chat_serviceBackgroundSelected": (0xd2, SEL),
    "code_comment": (0xff, CODE["comment"]), "chat_outCodeBackground": (0x40, DEEP), "chat_outDivider": (0x33, FG_EM),
    "chat_outBubbleLocationPlaceholder": (0x1e, FG_EM),
}


def load_names_and_defaults():
    java = (SRC / "ThemeColors.java").read_text()
    names = dict(re.findall(r'colorKeysMap\.put\((key_\w+),\s*"([^"]+)"\)', java))
    defaults = dict(re.findall(r"defaultColors\[(key_\w+)\]\s*=\s*([^;]+);", java))
    return {name: defaults.get(key, "") for key, name in names.items()}


def build():
    light_defaults = load_names_and_defaults()
    night = {}
    for line in (SRC / "night.attheme").read_text().splitlines():
        if "=" in line:
            key, raw = line.split("=", 1)
            night[key.strip()] = parse_value(raw)

    sources = {key: value for key, value in night.items() if not SKIP.search(key)}
    for key, raw in light_defaults.items():
        if key in sources or SKIP.search(key):
            continue
        value = light_default(raw)
        if value is not None:
            sources[key] = darken_light_default(key, value)

    result = {}
    for key, value in sources.items():
        is_out_detail = OUT_DETAIL.search(key) and not OUT_SURFACE.search(key)
        result[key] = out_tint(value) if is_out_detail else remap(value)
    for key, color in OVERRIDES.items():
        result[key] = (result.get(key, (0xff, ""))[0] or 0xff, color)
    for key, (alpha, color) in ALPHA_OVERRIDES.items():
        result[key] = (alpha, color)

    # Telegram Android skips these notice lines because they have no "=".
    notice = (
        "// Telegram Themes: recolored and extended Telegram Android Night (2026-12-23).",
        "// Bundled Android themes: GPL-2.0-only. See THIRD_PARTY.md and licenses/GPL-2.0.txt.",
    )
    lines = [f"{key}={to_int(alpha, color)}" for key, (alpha, color) in sorted(result.items())]
    OUT.write_text("\n".join((*notice, *lines)) + "\n")
    print(f"{len(lines)} keys -> {OUT}")


build()
