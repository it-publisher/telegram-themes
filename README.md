# Тёмные темы для Telegram

**Solarized Dark** — сине-бирюзовая тема. **GitHub Dark** — почти чёрная тема с зелёным акцентом. Обе доступны для Android и Telegram Desktop. Это неофициальные темы.

| Тема | Android | Telegram Desktop |
| --- | --- | --- |
| Solarized Dark | [Скачать `.attheme`](android/Solarized%20Dark.attheme?raw=true) | [Скачать `.tdesktop-theme`](desktop/Solarized%20Dark.tdesktop-theme?raw=true) |
| GitHub Dark | [Скачать `.attheme`](android/GitHub%20Dark.attheme?raw=true) | [Скачать `.tdesktop-theme`](desktop/GitHub%20Dark.tdesktop-theme?raw=true) |

![Сравнение палитр Solarized Dark и GitHub Dark: список чатов и переписка](docs/preview.svg)

*Макет Telegram Desktop с цветами из готовых тем. Это не скриншот клиента.*

[Как установить](#установка) · [Как пересобрать](#пересборка) · [Лицензии тем и исходников](THIRD_PARTY.md) · [MIT для генераторов](LICENSE)

---

## Что в папке

```text
telegram-themes/
├── palettes/                 — палитры, общие для обеих платформ
│   ├── solarized-dark.json   — Solarized (палитра herdr-темы solarized-dark)
│   └── github-dark.json      — фирменные цвета GitHub (brand.github.com)
├── themekit.py               — общий код: загрузка палитры, перевод цветов
├── android/
│   ├── build.py              — генератор .attheme
│   ├── src/                  — night.attheme и ThemeColors.java из Telegram Android
│   ├── Solarized Dark.attheme
│   └── GitHub Dark.attheme
└── desktop/
    ├── build.py              — генератор .tdesktop-theme
    ├── src/                  — colors.palette и night.tdesktop-theme из Telegram Desktop
    ├── Solarized Dark.tdesktop-theme
    └── GitHub Dark.tdesktop-theme
```

Точные версии исходников в `src/` указаны в [THIRD_PARTY.md](THIRD_PARTY.md).

---

## Установка

### Android

1. Отправь `.attheme` себе в «Избранное».
2. На телефоне нажми на файл в чате.
3. В предпросмотре нажми «Применить».

### Desktop (macOS, Windows, Linux)

1. Перетащи `.tdesktop-theme` в любой чат, например в «Избранное», и отправь.
2. Нажми на файл в чате: откроется предпросмотр.
3. Нажми «Применить тему».

Новая версия с тем же именем файла заменяет старую.

---

## Пересборка

Нужен только Python 3, без сторонних библиотек. Запускай команды из корня проекта.

```bash
python3 android/build.py                                  # Solarized Dark
python3 android/build.py --palette palettes/github-dark.json

python3 desktop/build.py                                  # Solarized Dark
python3 desktop/build.py --palette palettes/github-dark.json
```

Готовый файл называется по полю `name` палитры и сохраняется в папке платформы.

### Параметры

У обоих генераторов параметры одинаковые.

| Параметр | По умолчанию | Что делает |
|---|---|---|
| `--palette путь.json` | `palettes/solarized-dark.json` | Палитра темы |
| `--accent #rrggbb` | `accent` из палитры | Цвет кнопок, ссылок, счётчиков, переключателей |
| `--out путь` | `<name из палитры>.attheme` / `.tdesktop-theme` | Куда сохранить. Имя файла становится названием темы в Telegram |
| `--src папка` | `android/src` / `desktop/src` | Исходники Telegram |

### Пример

```bash
# Solarized с оранжевым акцентом для Desktop
python3 desktop/build.py --accent '#cb4b16' --out 'Solarized Orange.tdesktop-theme'
```

---

## Палитра

Все цвета — `#rrggbb`. Если цвет записан неверно или роль отсутствует, генератор остановится и назовёт ошибочное поле.

| Поле | Что это |
|---|---|
| `name` | Название темы и имя файла |
| `neutrals.deep`, `deep2` | Темнее фона: разделы настроек, панель папок в Desktop |
| `neutrals.bg` | Фон списка чатов и чата |
| `neutrals.chrome` | Шапки, входящие пузыри, панель ввода |
| `neutrals.raised`, `border`, `selected` | Приподнятые элементы и наведение, рамки, выделение |
| `neutrals.dim`, `muted`, `fg` | Подсказки, даты, превью сообщений — от тусклого к яркому |
| `neutrals.fg_em` | Основной текст: имена, сообщения, заголовки |
| `neutrals.light` | Текст в исходящих пузырях, светлые оверлеи |
| `accent` | Акцент |
| `on_accent` | Текст и иконки на акцентных кнопках и счётчиках |
| `on_color` | Текст и иконки на прочих цветных плашках: аватары, вложения, медиа |
| `out_bubble` | Исходящий пузырь |
| `check` | Галочки прочтения в списке чатов |
| `counter_muted` | Счётчик заглушённых чатов (необязательно, по умолчанию `neutrals.dim`) |
| `colors.*` | Цвета, на которые раскладываются цветные элементы Telegram по оттенку, и цвета имён в группах |
| `avatars.*` | Фоны аватаров (`yellow` нужен только Desktop) |
| `attach.*` | Кружки в меню вложений (только Android) |
| `code.*` | Подсветка синтаксиса в блоках кода |

### Новая тема

1. Скопируй палитру: `cp palettes/github-dark.json palettes/my-theme.json`.
2. Поменяй `name` и цвета.
3. Собери для обеих платформ:

```bash
python3 android/build.py --palette palettes/my-theme.json
python3 desktop/build.py --palette palettes/my-theme.json
```

⚠️ Генераторы только для тёмных тем: нейтральные цвета должны идти от тёмного (`deep`) к светлому (`light`). Если акцент яркий, как зелёный у GitHub, ставь тёмный `on_accent`, иначе текст на кнопках не прочитать.

---

## Как устроены генераторы

1. Берут встроенную тёмную тему Telegram своей платформы и переводят её цвета в палитру (`themekit.py`):
   - серые раскладываются по шкале `neutrals` по яркости;
   - цветные заменяются ближайшим по оттенку цветом из `colors`;
   - детали внутри исходящих пузырей (время, галочки, имена) становятся светлым тоном пузыря.
2. Добавляют ключи, которых нет в тёмной теме Telegram, из полного списка цветов платформы: `ThemeColors.java` для Android, `colors.palette` для Desktop.
3. Применяют ручные переопределения (`OVERRIDES` и `ALPHA_OVERRIDES` в `build.py` каждой платформы).
4. Desktop дополнительно разрешает ссылки вида `ключ: другойКлюч;` после переопределений и кладёт в архив `background.png` 1×1 цвета фона — это обои чата.

### Как поправить конкретный цвет

- **Для одной темы** — поменяй роль в её палитре.
- **Для всех тем одной платформы** — поправь ключ в `OVERRIDES` нужного `build.py`. Названия говорящие:
  - Android: `chat_outBubble` — исходящий пузырь, `glass_tabUnselected` — неактивные иконки нижней панели;
  - Desktop: `msgOutBg` — исходящий пузырь, `dialogsBgActive` — выбранный чат, `sideBarBg` — панель папок.

После правки пересобери тему и заново примени её в Telegram.

💡 Готовый `.attheme` хранит цвета десятичными ARGB-числами, а `.tdesktop-theme` — это zip-архив. Править цвета удобнее в палитре, а не в готовых файлах.

---

## Обновление исходников Telegram

Запускай команды из корня проекта. Здесь указаны версии, с которыми собраны готовые темы. Для обновления подставь новый коммит Android или тег Desktop и запиши их в [THIRD_PARTY.md](THIRD_PARTY.md).

### Android

```bash
REF=55356b2a7b7e6d3d5ec188b54f0ce3e05c5e9601
BASE="https://raw.githubusercontent.com/TelegramMessenger/Telegram-Android/$REF/TMessagesProj/src/main"
curl -fL "$BASE/assets/night.attheme" -o android/src/night.attheme
curl -fL "$BASE/java/org/telegram/ui/ActionBar/ThemeColors.java" -o android/src/ThemeColors.java
```

### Desktop

Подставь в `TAG` версию из «Настройки → О программе».

```bash
TAG=v7.4.4
LIB_UI=$(gh api "repos/telegramdesktop/tdesktop/contents/Telegram/lib_ui?ref=$TAG" --jq .sha) &&
  curl -fL "https://raw.githubusercontent.com/desktop-app/lib_ui/$LIB_UI/ui/colors.palette" -o desktop/src/colors.palette &&
  curl -fL "https://raw.githubusercontent.com/telegramdesktop/tdesktop/$TAG/Telegram/Resources/night.tdesktop-theme" -o desktop/src/night.tdesktop-theme
```

Без `gh` коммит `lib_ui` можно посмотреть на GitHub: `telegramdesktop/tdesktop` → нужный тег → папка `Telegram/lib_ui`.

После обновления пересобери темы. Если генератор Desktop упадёт с `override for unknown key`, проверь, не переименовал ли Telegram ключ, и обнови `OVERRIDES`.

## Публикация релиза

Прикрепи к GitHub Release четыре готовых файла из `android/` и `desktop/`, тексты лицензий и уведомления из `licenses/`. В описании релиза укажи [условия распространения тем](THIRD_PARTY.md) и дай ссылку на исходники по тегу релиза, чтобы каждую тему можно было пересобрать.

Сохрани исходные имена файлов: в Telegram имя файла становится названием темы. Ссылки в начале README ведут напрямую на файлы в репозитории и не зависят от релиза.
