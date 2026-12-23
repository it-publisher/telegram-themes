# Third-Party Sources and Licenses

The files in `android/src/` and `desktop/src/` match the upstream versions below byte for byte. The generated themes use Telegram's built-in Night themes as a starting point and are not official Telegram themes.

| Local file | Upstream source | Upstream license and notices |
| --- | --- | --- |
| `android/src/night.attheme` | [Telegram Android, `55356b2`](https://github.com/TelegramMessenger/Telegram-Android/blob/55356b2a7b7e6d3d5ec188b54f0ce3e05c5e9601/TMessagesProj/src/main/assets/night.attheme) | [GNU GPL v2](licenses/GPL-2.0.txt) |
| `android/src/ThemeColors.java` | [Telegram Android, `55356b2`](https://github.com/TelegramMessenger/Telegram-Android/blob/55356b2a7b7e6d3d5ec188b54f0ce3e05c5e9601/TMessagesProj/src/main/java/org/telegram/ui/ActionBar/ThemeColors.java) | [GNU GPL v2](licenses/GPL-2.0.txt) |
| `desktop/src/night.tdesktop-theme` | [Telegram Desktop, `v7.4.4` (`bf4f714`)](https://github.com/telegramdesktop/tdesktop/blob/bf4f714036f21c750d535dab199c811b3f9bfdd4/Telegram/Resources/night.tdesktop-theme) | [Telegram Desktop legal notice](licenses/telegram-desktop-LEGAL.txt), [GNU GPL v3](licenses/GPL-3.0.txt) |
| `desktop/src/colors.palette` | [Desktop App Toolkit, `caaa3f1`](https://github.com/desktop-app/lib_ui/blob/caaa3f1eb20bab7ef838c6aea35db2397e8f3f07/ui/colors.palette) (submodule of Telegram Desktop `v7.4.4`) | [Desktop App Toolkit legal notice](licenses/desktop-app-toolkit-LEGAL.txt), [GNU GPL v3](licenses/desktop-app-toolkit-LICENSE.txt) |

## Palettes

- **Solarized Dark** uses colors from Ethan Schoonover's [Solarized](https://github.com/altercation/solarized) ([MIT](licenses/solarized-MIT.txt)), based on the Solarized Dark theme in [herdr](https://github.com/herdrdev/herdr).
- **GitHub Dark** uses colors from the [GitHub Brand Toolkit](https://brand.github.com/). This theme is not affiliated with GitHub and does not include its logos.

## Generated themes

You may download, use, modify, and distribute the themes under the following licenses:

| Files | License |
| --- | --- |
| `android/*.attheme` | [GNU GPL v2](licenses/GPL-2.0.txt) (`GPL-2.0-only`) |
| `desktop/*.tdesktop-theme` | [GNU GPL v3](licenses/GPL-3.0.txt) (`GPL-3.0-only`) |

The generated themes recolor Telegram's Night themes using the Solarized Dark and GitHub Dark palettes, add missing color keys, and replace the Desktop wallpaper with a solid color. The generated files include notices dated 2026-12-23 identifying these changes. The palettes, generators, and upstream files needed to rebuild the themes are in this repository.

The original generator code is licensed under the [MIT License](LICENSE). The MIT license does not replace the licenses of the generated themes or change the terms for third-party materials.
