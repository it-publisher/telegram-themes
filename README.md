# Dark Themes for Telegram

**Solarized Dark** uses blue and teal tones. **GitHub Dark** pairs a near-black background with a green accent. Both are unofficial themes for Telegram on Android and Telegram Desktop.

| Theme | Android | Telegram Desktop |
| --- | --- | --- |
| Solarized Dark | [Download `.attheme`](android/Solarized%20Dark.attheme?raw=true) | [Download `.tdesktop-theme`](desktop/Solarized%20Dark.tdesktop-theme?raw=true) |
| GitHub Dark | [Download `.attheme`](android/GitHub%20Dark.attheme?raw=true) | [Download `.tdesktop-theme`](desktop/GitHub%20Dark.tdesktop-theme?raw=true) |

Download all four themes in one ZIP from [GitHub Releases](https://github.com/it-publisher/telegram-themes/releases/latest).

![Solarized Dark and GitHub Dark side by side, showing the chat list and a conversation](docs/preview.svg)

*Telegram Desktop mockup using the colors from the generated themes. This is not a screenshot.*

[Installation](#installation) · [Build from source](#build-from-source) · [Theme and upstream licenses](THIRD_PARTY.md) · [MIT license for the generators](LICENSE)

---

## Project layout

```text
telegram-themes/
├── palettes/                 — shared palettes for both platforms
│   ├── solarized-dark.json   — based on herdr's Solarized Dark palette
│   └── github-dark.json      — GitHub brand colors (brand.github.com)
├── themekit.py               — shared palette loading and color remapping
├── android/
│   ├── build.py              — .attheme generator
│   ├── src/                  — night.attheme and ThemeColors.java from Telegram Android
│   ├── Solarized Dark.attheme
│   └── GitHub Dark.attheme
└── desktop/
    ├── build.py              — .tdesktop-theme generator
    ├── src/                  — colors.palette and night.tdesktop-theme from Telegram Desktop
    ├── Solarized Dark.tdesktop-theme
    └── GitHub Dark.tdesktop-theme
```

See [THIRD_PARTY.md](THIRD_PARTY.md) for the exact versions of the files in each `src/` directory.

---

## Installation

### Android

1. Send the `.attheme` file to **Saved Messages**.
2. On your phone, tap the file in the chat.
3. Tap **Apply** in the preview.

### Desktop (macOS, Windows, Linux)

1. Drag the `.tdesktop-theme` file into a chat, such as **Saved Messages**, and send it.
2. Click the file in the chat to open the preview.
3. Click **Apply Theme**.

Applying a new theme file with the same name replaces the previous version.

---

## Build from source

You only need Python 3. There are no third-party dependencies. Run these commands from the project root:

```bash
python3 android/build.py                                  # Solarized Dark
python3 android/build.py --palette palettes/github-dark.json

python3 desktop/build.py                                  # Solarized Dark
python3 desktop/build.py --palette palettes/github-dark.json
```

By default, each generator names the output after the palette's `name` and saves it in the platform directory.

### Options

Both generators accept the same options:

| Option | Default | Purpose |
| --- | --- | --- |
| `--palette path.json` | `palettes/solarized-dark.json` | Theme palette |
| `--accent #rrggbb` | The palette's `accent` | Accent color for buttons, links, badges, and toggles |
| `--out path` | Palette name plus `.attheme` or `.tdesktop-theme` | Output path. Telegram uses the filename as the theme name. |
| `--src directory` | `android/src` or `desktop/src` | Directory containing the upstream Telegram files |

### Example

```bash
# Solarized with an orange accent for Desktop
python3 desktop/build.py --accent '#cb4b16' --out 'Solarized Orange.tdesktop-theme'
```

---

## Palette format

All colors use `#rrggbb`. If a required color is missing or invalid, the generator reports a palette error.

| Field | Purpose |
| --- | --- |
| `name` | Theme name and default filename |
| `neutrals.deep`, `deep2` | Surfaces darker than the main background, such as settings sections and the Desktop folder sidebar |
| `neutrals.bg` | Chat list and conversation background |
| `neutrals.chrome` | Headers, incoming bubbles, and the message composer |
| `neutrals.raised`, `border`, `selected` | Raised surfaces and hover states, borders, and selections |
| `neutrals.dim`, `muted`, `fg` | Hints, timestamps, and message previews, from dim to bright |
| `neutrals.fg_em` | Primary text: names, messages, and headings |
| `neutrals.light` | Text in outgoing bubbles and light overlays |
| `accent` | Accent color |
| `on_accent` | Text and icons on accent-colored buttons and badges |
| `on_color` | Text and icons on other colored surfaces, such as avatars, attachments, and media |
| `out_bubble` | Outgoing bubble background |
| `check` | Read check marks in the chat list |
| `counter_muted` | Unread badge for muted chats (optional, defaults to `neutrals.dim`) |
| `colors.*` | Target colors for hue remapping and sender names in group chats |
| `avatars.*` | Avatar backgrounds (`yellow` is needed only on Desktop) |
| `attach.*` | Attachment menu icon backgrounds (Android only) |
| `code.*` | Syntax highlighting in code blocks |

### Create a theme

1. Copy a palette: `cp palettes/github-dark.json palettes/my-theme.json`.
2. Edit its `name` and colors.
3. Build it for both platforms:

```bash
python3 android/build.py --palette palettes/my-theme.json
python3 desktop/build.py --palette palettes/my-theme.json
```

The generators are designed for dark themes. Keep neutral colors ordered from dark (`deep`) to light (`light`). For a bright accent like GitHub Dark's green, choose a dark `on_accent` so button text stays readable.

---

## How the generators work

1. Start with each platform's built-in Telegram Night theme and remap its colors to the palette in `themekit.py`:
   - Neutral colors are mapped along the `neutrals` scale by lightness.
   - Saturated colors are mapped by hue to palette colors.
   - Timestamps, check marks, and names in outgoing bubbles are tinted with a lighter shade of the bubble color.
2. Add missing keys from the platform's full color list: `ThemeColors.java` on Android and `colors.palette` on Desktop.
3. Apply the manual overrides in `OVERRIDES` and `ALPHA_OVERRIDES` in each platform's `build.py`.
4. On Desktop, resolve references such as `key: otherKey;` after applying overrides, then add a 1×1 `background.png` in the background color as chat wallpaper.

### Change a specific color

- **For one theme:** Edit the corresponding role in its palette.
- **For all themes on one platform:** Edit the key in `OVERRIDES` in the platform's `build.py`.
  - Android: `chat_outBubble` controls the outgoing bubble, and `glass_tabUnselected` controls inactive bottom bar icons.
  - Desktop: `msgOutBg` controls the outgoing bubble, `dialogsBgActive` controls the selected chat, and `sideBarBg` controls the folder sidebar.

After making a change, rebuild the theme and apply it again in Telegram.

An `.attheme` file stores colors as decimal ARGB values, and a `.tdesktop-theme` file is a ZIP archive. Edit the palette rather than the generated files.

---

## Update the upstream Telegram files

Run these commands from the project root. The examples use the versions used to build the bundled themes. To update them, replace the Android commit or Desktop tag and record the new versions in [THIRD_PARTY.md](THIRD_PARTY.md).

### Android

```bash
REF=55356b2a7b7e6d3d5ec188b54f0ce3e05c5e9601
BASE="https://raw.githubusercontent.com/TelegramMessenger/Telegram-Android/$REF/TMessagesProj/src/main"
curl -fL "$BASE/assets/night.attheme" -o android/src/night.attheme
curl -fL "$BASE/java/org/telegram/ui/ActionBar/ThemeColors.java" -o android/src/ThemeColors.java
```

### Desktop

Set `TAG` to the Desktop version you want to target. You can check your installed version in Telegram's settings.

```bash
TAG=v7.4.4
LIB_UI=$(gh api "repos/telegramdesktop/tdesktop/contents/Telegram/lib_ui?ref=$TAG" --jq .sha) &&
  curl -fL "https://raw.githubusercontent.com/desktop-app/lib_ui/$LIB_UI/ui/colors.palette" -o desktop/src/colors.palette &&
  curl -fL "https://raw.githubusercontent.com/telegramdesktop/tdesktop/$TAG/Telegram/Resources/night.tdesktop-theme" -o desktop/src/night.tdesktop-theme
```

Without `gh`, open the relevant tag in [telegramdesktop/tdesktop](https://github.com/telegramdesktop/tdesktop) and follow the `Telegram/lib_ui` submodule link to find the pinned commit.

Rebuild the themes after updating. If the Desktop generator reports `override for unknown key`, check whether Telegram renamed or removed the key and update `OVERRIDES`.

## Publish a release

Attach the four generated themes from `android/` and `desktop/` to the GitHub release. Include a ZIP with the original filenames and the license texts and notices from `licenses/`. Telegram uses the filename as the theme name, and GitHub may replace spaces in individual asset filenames with dots.

In the release notes, link to the [theme licenses](THIRD_PARTY.md) and to the source at the release tag so that users can rebuild each theme. The download links at the top of this README point directly to the repository files and do not depend on a release.
