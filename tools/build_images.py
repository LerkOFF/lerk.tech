"""Готовит картинки сайта из tools/raw в public/assets/img.

Запуск: python3 tools/build_images.py
Исходники: скриншоты (tools/shoot*.mjs), картинки гербов, шаблонов метрики,
ИИ-обложек lodki.site, экран приложения из App Store и знак сайта из tools/brand. В public/assets/img остаются только файлы,
собранные этим скриптом: остальные .webp удаляются, чтобы на сервер не ехал лишний вес.
Новую картинку для страницы добавлять в списки ниже, а не класть руками.
"""
import shutil
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "tools" / "raw"
IMG = ROOT / "public" / "assets" / "img"
PUB = ROOT / "public"
BRAND = ROOT / "tools" / "brand"  # знак сайта: hero-l.png, logo.svg, icon.png (tools/build_brand.mjs)

# Скриншоты сайтов 16:10: имя -> (исходник, нужен крупный 1200px, нужен мелкий 640px)
SITES = {
    "metrika": ("metrika-desk.png", True, True),
    "lodki": ("lodki-desk.png", True, True),
    "parkhotel": ("parkhotel-desk.png", True, False),
    "tabson": ("tabson-desk.png", False, True),
    "slapi": ("slapi-desk.png", False, True),
    "sanlux": ("aqcentr-desk.png", False, True),
    "ss14": ("ss14-desk.png", False, True),
    "svet": ("svet-desk.png", True, True),
    "ekatrvl": ("ekatrvl-desk.png", True, True),
    "karat": ("karat-desk.png", True, True),
    "rabota": ("rabota-desk.png", True, True),
    "arxprod": ("pf/arx-home.png", False, True),  # новый сайт лейбла, главная
    "afterlight": ("pf/afterlight-home.png", False, True),  # сайт лейбла Afterlight Records, главная
    "mtdelivery": ("pf/mt-home.png", False, True),  # прототип витрины магазина (не продан)
    "kinozal": ("pf/kinozal-view.jpg", False, True),  # прототип выбора места, вид с места (не продан)
    "lerkvpn": ("gen/note-vpn.png", False, True),  # иллюстрация сервиса каскадных VPN
    "invoice": ("invoice-payments.png", True, True),  # демо-данные из репозитория invoice-keeper
    "agecms": ("agecms-desk.png", True, True),  # админка AgeCMS с локального запуска, демо-сайт
    # малые карточки
    "kosmos": ("kosmos-desk.png", False, True),
    "anonimku": ("anonimku-desk.png", False, True),
    "energoproms": ("energoproms-desk.png", False, True),
    "zaryanka": ("zaryanka-desk.png", False, True),
    "rocketeda": ("rocketeda-desk.png", False, True),
    "gold777": ("gold777-desk.png", False, True),
    "crestmaker": ("crestmaker-desk.png", False, True),
}
# Рамка обрезки исходника (x0, y0, x1, y1, пиксели исходника) до приведения к 16:10.
# Так отсекается лишнее: телефоны, лица, пустые места.
BOX = {
    "svet": (0, 0, 2200, 1375),  # только карта, без боковой панели с телефонами диспетчеров
    "ekatrvl": (1238, 167, 2642, 1045),  # карточка с заголовком, без фото автора
    "kosmos": (0, 785, 1624, 1800),  # афиша без шапки с телефоном и пустого экрана
    "gold777": (190, 40, 1850, 1077),  # категории без баннера с моделью
    "mtdelivery": (0, 90, 2880, 1800),  # без верхней полосы с телефонами
}
# Качество крупного кадра, если дефолтные 78 дают слишком тяжёлый файл (мелкая карта)
QUAL = {"svet": 56, "energoproms": 66}
# Закраска и размытие мест, которым не место на картинке: (вид, (x0, y0, x1, y1))
REDACT = {
    "karat": [("fill", (2445, 30, 2800, 120))],  # телефон в шапке
    "kosmos": [("blur", (50, 1175, 490, 1735))],  # постер с лицами
}
# Обложки заметок блога: иллюстрации Codex из tools/raw/gen (без текста и лиц)
NOTES = ["svet", "invoice", "mirror", "agecms", "avtomatizaciya", "agent", "seeyer", "app", "snowdrift", "vpn", "snowdrift-ny", "pzbridge", "eye", "forma"]
# Экраны телефонов
PHONES = {
    "assistant": "lodki-assistant-mob.png",
    "donnu": "donnu-mob.png",
    "app": "app/app2.jpg",
    "rabota": "rabota-mob.png",
}
# Гербы без лиц людей: Салдушкины, Рудак, Салдушкин
GERBS = ["42034", "42046", "42033"]
# Шаблоны метрики с тестовыми данными «Артём» / «София»
TEMPLATES = ["ezhik-malchik", "kit-malchik", "belchonok-devochka", "podvodnaya-lodka"]
# ИИ-обложки статей lodki.site
COVERS = [
    "kilevatye-6-metrov-20260926083422",
    "motornaia-lodka-2-metra-20260927163326",
    "iaxta-more-20260925203421",
]

IMG.mkdir(parents=True, exist_ok=True)
made = []


def save(im, name, width, height=None, q=80):
    im = im.convert("RGB")
    if height is None:
        height = round(im.height * width / im.width)
    im.resize((width, height), Image.LANCZOS).save(IMG / name, "WEBP", quality=q, method=6)
    made.append(name)


def crop_ratio(im, ratio, top=0.0):
    """Обрезает до соотношения ratio (ширина/высота), по вертикали сдвиг top (0..1)."""
    w, h = im.size
    if w / h > ratio:
        nw = round(h * ratio)
        x = (w - nw) // 2
        return im.crop((x, 0, x + nw, h))
    nh = round(w / ratio)
    y = round((h - nh) * top)
    return im.crop((0, y, w, y + nh))


for name, (src, big, small) in SITES.items():
    im = Image.open(RAW / src).convert("RGB")
    for kind, box in REDACT.get(name, []):
        if kind == "fill":
            im.paste(im.getpixel((box[2] + 40, box[1] + 10)), box)
        else:
            im.paste(im.crop(box).filter(ImageFilter.GaussianBlur(40)), box)
    if name in BOX:
        im = im.crop(BOX[name])
    im = crop_ratio(im, 16 / 10)
    if big:
        save(im, f"site-{name}.webp", 1200, 750, q=QUAL.get(name, 78))
    if small:
        save(im, f"site-{name}-sm.webp", 640, 400, q=QUAL.get(name, 76))

for name, src in PHONES.items():
    save(crop_ratio(Image.open(RAW / src), 390 / 844), f"phone-{name}.webp", 520, 1125)

for i, gid in enumerate(GERBS, 1):
    save(Image.open(RAW / "gerbs" / f"{gid}.webp"), f"gerb-{i}.webp", 560, 560)

for i, t in enumerate(TEMPLATES, 1):
    save(Image.open(RAW / "metrika" / f"{t}.webp"), f"tpl-{i}.webp", 420, 560)

for i, c in enumerate(COVERS, 1):
    save(Image.open(RAW / "lodki-ai" / f"{c}.jpg"), f"cover-{i}.webp", 560, 560)

for n in NOTES:
    im = crop_ratio(Image.open(RAW / "gen" / f"note-{n}.png"), 1200 / 630)
    save(im, f"note-{n}.webp", 1200, 630, q=62)
    save(im, f"note-{n}-sm.webp", 640, 336, q=62)

# Знак сайта: картинка первого экрана и иконки (без людей и аватаров)
hero = Image.open(BRAND / "hero-l.png").convert("RGB")
save(hero, "mark.webp", 880, 880, q=82)
save(hero, "mark-sm.webp", 440, 440)
shutil.copy(BRAND / "logo.svg", IMG / "logo.svg")

icon = Image.open(BRAND / "icon.png").convert("RGBA")  # скруглённый, прозрачные углы
flat = Image.open(BRAND / "icon-flat.png").convert("RGB")  # на весь квадрат: iOS скругляет сам
for size, name in ((32, "favicon-32.png"), (120, "favicon-120.png"), (192, "icon-192.png"), (512, "icon-512.png")):
    icon.resize((size, size), Image.LANCZOS).save(PUB / name, optimize=True)  # 120 × 120 Яндекс берёт в выдачу
icon.resize((256, 256), Image.LANCZOS).save(PUB / "favicon.ico", sizes=[(16, 16), (32, 32), (48, 48)])
flat.resize((180, 180), Image.LANCZOS).save(PUB / "apple-touch-icon.png", optimize=True)

# Убираем то, что скрипт больше не собирает
removed = [p.name for p in IMG.glob("*.webp") if p.name not in made]
for name in removed:
    (IMG / name).unlink()

total = sum((IMG / n).stat().st_size for n in made) // 1024
print(f"собрано {len(made)} картинок, {total} КБ; удалено лишних: {len(removed)}")
