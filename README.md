# Презентации по курсу «Формальные языки и трансляции» (ФЯиТ)

Интерактивные лекционные презентации, созданные с помощью **Manim Community Edition** и **manim-slides**.  
Руководство рассчитано на сборку и запуск через терминал в **Linux**.

---

## 1. Установка системных зависимостей

Для работы Manim (рендеринг текста через Pango, графики через Cairo, формул через LaTeX и видео через FFmpeg) и графического плеера `manim-slides` требуются системные пакеты.

### Ubuntu / Debian

```bash
sudo apt update
sudo apt install -y \
    python3 python3-pip python3-venv python3-dev \
    build-essential pkg-config \
    libcairo2-dev libpango1.0-dev ffmpeg sox \
    fonts-dejavu-core fontconfig \
    libxcb-cursor0 libgl1 libegl1
```

Установка LaTeX (для `MathTex` и математических символов `amsmath` / `amssymb`):

```bash
sudo apt install -y \
    texlive-latex-base \
    texlive-latex-extra \
    texlive-fonts-recommended \
    texlive-science \
    texlive-lang-cyrillic \
    dvisvgm
```

> Если место на диске не ограничено (~5 ГБ) и нужно гарантированно избежать нехватки отдельных пакетов TeX, вместо списка выше можно поставить `sudo apt install -y texlive-full`.

### Fedora

```bash
sudo dnf install -y \
    python3 python3-devel gcc-c++ pkg-config \
    cairo-devel pango-devel ffmpeg sox \
    texlive-scheme-medium texlive-dvisvgm texlive-collection-langcyrillic \
    dejavu-sans-fonts
```

### Arch Linux

```bash
sudo pacman -S --needed \
    python base-devel pkgconf cairo pango ffmpeg sox \
    texlive-basic texlive-latex texlive-latexextra \
    texlive-fontsrecommended texlive-mathscience texlive-dvisvgm \
    ttf-dejavu
```

### Проверка системных утилит

```bash
python3 --version
ffmpeg -version | head -n 1
latex --version | head -n 1
dvisvgm --version
```

---

## 2. Настройка Python-окружения

Перейдите в директорию с файлами презентаций, создайте виртуальное окружение и установите зависимости:

```bash
cd /путь/к/папке/проекта

python3 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip
pip install manim "manim-slides[pyside6]" numpy
```

> Флаг `[pyside6]` устанавливает Qt-бэкенд, необходимый для интерактивного запуска презентаций командой `manim-slides present`. Если нужно только экспортировать слайды в HTML/PDF без локального GUI-плеера, достаточно `pip install manim manim-slides numpy`.

При каждом новом открытии терминала активируйте окружение заново:

```bash
source .venv/bin/activate
```

Проверка установки:

```bash
manim --version
manim-slides --version
```

---

## 3. Генерация (рендеринг) презентаций

Слайды собираются командой `manim-slides render` с указанием флага качества, имени файла и имени класса сцены:

```bash
manim-slides render -qh FormalLanguages_13-05.py FormalLanguages_13_05
```

### Режимы качества

| Флаг | Разрешение и FPS | Назначение |
| :--- | :--- | :--- |
| `-ql` | 480p, 15 fps | Быстрый черновик при правке кода |
| `-qm` | 720p, 30 fps | Среднее качество для проверки деталей |
| `-qh` | 1080p, 60 fps | Основной режим для показа на лекции |
| `-qk` | 2160p (4K), 60 fps | Максимальное качество (рендерится долго) |

### Примеры команд

Быстрая сборка черновика:

```bash
manim-slides render -ql FormalLanguages_13-04.py FormalLanguages_13_04
```

Сборка всех презентаций в Full HD:

```bash
manim-slides render -qh FormalLanguages_12-01.py FormalLanguages_12_01
manim-slides render -qh FormalLanguages_12-02.py FormalLanguages_12_02
manim-slides render -qh FormalLanguages_13-04.py FormalLanguages_13_04
manim-slides render -qh FormalLanguages_13-05.py FormalLanguages_13_05
```

После рендеринга готовые видеофрагменты и индекс слайдов сохраняются в директорию `slides/` (служебные файлы Manim — в `media/`).

> **Ускорение отладки:** во время редактирования можно отрендерить только нужный диапазон анимаций с помощью флага `-n <от>,<до>`, например:
> ```bash
> manim -ql -n 45,60 FormalLanguages_13-05.py FormalLanguages_13_05
> ```

---

## 4. Запуск презентаций

### Интерактивный показ в плеере `manim-slides`

Запуск одной презентации (в оконном режиме):

```bash
manim-slides present FormalLanguages_13_05
```

Запуск сразу на весь экран:

```bash
manim-slides present --fullscreen FormalLanguages_13_05
```

Последовательный показ нескольких презентаций подряд:

```bash
manim-slides present --fullscreen FormalLanguages_13_04 FormalLanguages_13_05
```

### Горячие клавиши во время показа

| Клавиша | Действие |
| :--- | :--- |
| `Space` / `→` | Следующий слайд |
| `←` | Предыдущий слайд |
| `R` | Повторить текущий слайд |
| `F` | Включить / выключить полноэкранный режим |
| `H` | Показать / скрыть справку по управлению |
| `Q` / `Esc` | Выход из презентации |

---

## 5. Экспорт в HTML, PDF или PowerPoint

Если на компьютере в аудитории не установлен Python/Manim, презентацию можно конвертировать в автономный формат.

### В HTML (Reveal.js — открывается в любом браузере)

```bash
manim-slides convert FormalLanguages_13_05 lecture_13_05.html
```

Открыть сразу после конвертации:

```bash
manim-slides convert --open FormalLanguages_13_05 lecture_13_05.html
```

> Вместе с файлом `lecture_13_05.html` создаётся папка `lecture_13_05_assets/` с видеослайдами — при переносе на другой компьютер копируйте их вместе.

### В PDF (статичные кадры слайдов)

```bash
manim-slides convert FormalLanguages_13_05 lecture_13_05.pdf
```

### В PowerPoint (`.pptx`)

```bash
pip install python-pptx
manim-slides convert FormalLanguages_13_05 lecture_13_05.pptx
```

---

## 6. Очистка кэша и частые проблемы

### Очистка временных файлов

Если после правок отображаются старые фрагменты анимации или нужно освободить место на диске:

```bash
rm -rf media/ slides/
```

Либо принудительный перерендер без кэша:

```bash
manim-slides render -qh --disable_caching FormalLanguages_13-05.py FormalLanguages_13_05
```

### Ошибка Qt / Wayland при запуске `manim-slides present`

Если плеер падает с сообщением `qt.qpa.plugin: Could not load the Qt platform plugin "xcb"` или проблемами отрисовки под Wayland:

1. Убедитесь, что установлен пакет `libxcb-cursor0` (Ubuntu/Debian).
2. Запустите плеер с явным указанием бэкенда:
   ```bash
   QT_QPA_PLATFORM=xcb manim-slides present FormalLanguages_13_05
   ```
   (или `QT_QPA_PLATFORM=wayland`).

### Ошибка компиляции LaTeX (`latex error converting to dvi`)

Проверьте, что установлены `dvisvgm` и пакеты `amsmath` / `amssymb` (`texlive-latex-extra`, `texlive-science`). Лог последней ошибки LaTeX Manim сохраняет в `media/Tex/`.

### Проблемы с отображением кириллицы в `Text(...)`

Убедитесь, что в системе есть шрифты с поддержкой кириллицы и обновлён их кэш:

```bash
sudo apt install -y fonts-dejavu-core
fc-cache -fv
```
