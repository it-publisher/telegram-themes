# Источники и лицензии

Файлы в `android/src/` и `desktop/src/` побайтно совпадают с указанными ниже версиями. Штатные темы Telegram используются как основа для перекраски; готовые темы в этом проекте не являются штатными или официальными.

| Локальный файл | Исходник | Условия в исходном репозитории |
| --- | --- | --- |
| `android/src/night.attheme` | [Telegram Android, `55356b2`](https://github.com/TelegramMessenger/Telegram-Android/blob/55356b2a7b7e6d3d5ec188b54f0ce3e05c5e9601/TMessagesProj/src/main/assets/night.attheme) | [GNU GPL v2](licenses/GPL-2.0.txt) |
| `android/src/ThemeColors.java` | [Telegram Android, `55356b2`](https://github.com/TelegramMessenger/Telegram-Android/blob/55356b2a7b7e6d3d5ec188b54f0ce3e05c5e9601/TMessagesProj/src/main/java/org/telegram/ui/ActionBar/ThemeColors.java) | [GNU GPL v2](licenses/GPL-2.0.txt) |
| `desktop/src/night.tdesktop-theme` | [Telegram Desktop, `v7.4.4` (`bf4f714`)](https://github.com/telegramdesktop/tdesktop/blob/bf4f714036f21c750d535dab199c811b3f9bfdd4/Telegram/Resources/night.tdesktop-theme) | [Уведомление Telegram Desktop](licenses/telegram-desktop-LEGAL.txt), [GNU GPL v3](licenses/GPL-3.0.txt) |
| `desktop/src/colors.palette` | [Desktop App Toolkit, `caaa3f1`](https://github.com/desktop-app/lib_ui/blob/caaa3f1eb20bab7ef838c6aea35db2397e8f3f07/ui/colors.palette) (подмодуль Telegram Desktop `v7.4.4`) | [Уведомление Desktop App Toolkit](licenses/desktop-app-toolkit-LEGAL.txt), [GNU GPL v3](licenses/desktop-app-toolkit-LICENSE.txt) |

## Палитры

- **Solarized Dark** использует цвета [Solarized](https://github.com/altercation/solarized) Итана Скуновера ([MIT](licenses/solarized-MIT.txt)); отправной точкой была одноимённая тема [herdr](https://github.com/herdrdev/herdr).
- **GitHub Dark** использует цвета из [GitHub Brand Toolkit](https://brand.github.com/). Тема не связана с GitHub и не включает его логотипы.

## Готовые темы

Темы можно бесплатно скачивать, использовать, изменять и распространять на условиях указанных лицензий:

| Файлы | Лицензия |
| --- | --- |
| `android/*.attheme` | [GNU GPL v2](licenses/GPL-2.0.txt) (`GPL-2.0-only`) |
| `desktop/*.tdesktop-theme` | [GNU GPL v3](licenses/GPL-3.0.txt) (`GPL-3.0-only`) |

Изменения в штатных темах Telegram: перекраска под Solarized Dark и GitHub Dark, добавление отсутствующих цветовых ключей, а для Desktop — также замена обоев однотонным фоном. Уведомления об изменениях от 2026-12-23 включены в готовые файлы. Исходники для пересборки — палитры, генераторы и оригинальные файлы Telegram — находятся в этом репозитории.

Оригинальный код генераторов распространяется по [лицензии MIT](LICENSE). Она не заменяет лицензий готовых тем и не меняет условий для сторонних материалов.
