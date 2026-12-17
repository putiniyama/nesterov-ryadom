"""Слой хранения SQLite, сидинг сверенных данных и детерминированная маршрутизация.

Используется только стандартная библиотека Python 3.
Все стартовые данные сверены с `public/app.js` (состояние на 15 декабря 2026 года).
"""

from __future__ import annotations

import base64
import binascii
from contextlib import contextmanager
from datetime import date, datetime, timedelta, timezone
import hmac
import hashlib
import time
import math
import os
from pathlib import Path
import re
import secrets
import sqlite3
import threading
from typing import Any, Iterator
from urllib.parse import quote, urlsplit

from .routing import predict


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DB_RELATIVE = Path("data") / "nesterov.db"

VALID_TICKET_STATUSES = ("new", "in_progress", "linked", "resolved", "archived")
OPEN_TICKET_STATUSES = ("new", "in_progress")
STATUS_SORT_ORDER = {"new": 0, "in_progress": 1, "linked": 2, "resolved": 3, "archived": 4}
VALID_TICKET_SORTS = ("newest", "oldest", "status", "department", "locality", "attachments")

VALID_AUTH_STUBS = ("", "gosuslugi_stub", "max_stub")
AUTH_STUB_LABELS = {
    "": "Без входа (гость)",
    "gosuslugi_stub": "Госуслуги (демо-заглушка)",
    "max_stub": "MAX (демо-заглушка)",
}

VALID_ATTACHMENT_KINDS = ("photo", "video_frame", "audio", "video")
ALLOWED_IMAGE_MIMES = ("image/jpeg", "image/webp", "image/png")
MAX_VIDEO_BYTES = 10 * 1024 * 1024
ALLOWED_VIDEO_MIMES = ("video/mp4", "video/webm", "video/quicktime")
ALLOWED_AUDIO_MIMES = ("audio/webm", "audio/ogg", "audio/mp4", "audio/mpeg", "audio/wav")
MIME_TO_EXT = {
    "image/jpeg": ".jpg",
    "image/webp": ".webp",
    "image/png": ".png",
    "video/webm": ".webm",
    "video/mp4": ".mp4",
    "video/quicktime": ".mov",
    "audio/webm": ".webm",
    "audio/ogg": ".ogg",
    "audio/mp4": ".m4a",
    "audio/mpeg": ".mp3",
    "audio/wav": ".wav",
}
MAX_ATTACHMENTS_PER_TICKET = 3
MAX_ATTACHMENT_BYTES = 800 * 1024

RUSSIAN_MONTHS_GENITIVE = (
    "",
    "января",
    "февраля",
    "марта",
    "апреля",
    "мая",
    "июня",
    "июля",
    "августа",
    "сентября",
    "октября",
    "ноября",
    "декабря",
)

SEED_UPDATED_AT = "2026-12-15T00:00:00Z"
IMPORT_16_UPDATED_AT = "2026-12-16T00:00:00Z"
IMPORT_16_MIGRATION_ID = "import_2026_12_16"
IMPORT_16_PUB_IDS = ("56157", "56119", "55956", "55947", "55840")
GUIDES_MIGRATION_ID = "seed_guides_2026_12_16"
GUIDE_PHOTOS_MIGRATION_ID = "guide_photos_2026_12_17"
BROADCAST_MIGRATION_ID = "seed_broadcast_2026_12_16"
VALID_BROADCAST_STATUSES = ("live", "scheduled", "archive", "hidden")
VALID_QUESTION_STATUSES = ("new", "answered", "hidden")
VALID_COMMENT_STATUSES = ("visible", "hidden")
DEFAULT_BROADCAST: dict[str, Any] = {
    "status": "archive",
    "title": "Прямая линия с Алексеем Родиным",
    "speaker": "Алексей Владимирович Родин · глава администрации",
    "scheduled_at": "7 августа 2026 года · 32 минуты 31 секунда · ЦУР Калининградской области",
    "summary": "Темы эфира — водоснабжение и ремонт дорог в Нестеровском муниципальном округе.",
    "stream_url": "https://ok.ru/nesterovonline/topic/158157030489559",
    "platform_label": "Одноклассники",
    "questions_open": 1,
}
SEED_GUIDES: tuple[dict[str, Any], ...] = (
    {
        "locality": "Весь округ",
        "title": "Железнодорожный мост у посёлка Токаревка",
        "spot": "Гид по муниципальному округу · Токаревка",
        "summary": "Арочный мост начала XX века через реку Красную. Действующий ж/д путь; подход и доступность маршрута не проверялись.",
        "note": "",
        "hero_hint": "Документы и контакты отделов доступны без регистрации.",
        "photo": "assets/tokarevka.jpg",
        "photo_alt": "Токаревский мост в осеннем лесу, вид сверху",
        "is_primary": 1,
        "sort_order": 0,
    },
    {
        "locality": "Нестеров",
        "title": "Исторический центр Нестерова",
        "spot": "г. Нестеров · центр муниципального округа",
        "summary": "Начните со сквера С. К. Нестерова, исторической застройки, пожарного депо и Школы креативных индустрий.",
        "note": "",
        "hero_hint": "Приёмная на ул. Черняховского, 20 · +7 (40144) 2-22-35. Постановление № 1526 по домам и ЖКХ.",
        "photo": "assets/photo-heritage.jpg",
        "photo_alt": "Историческое здание в центре Нестерова",
        "is_primary": 1,
        "sort_order": 1,
    },
    {
        "locality": "Краснолесье",
        "title": "Краснолесье и Роминтская пуща",
        "spot": "п. Краснолесье · река Красная",
        "summary": "Для прогулки по лесу заранее уточните открытые маршруты и правила посещения национального парка «Виштынецкий».",
        "note": "",
        "hero_hint": "Вопросы по дорогам и уличному освещению: отдел ЖКХ +7 (40144) 2-11-22.",
        "photo": "assets/krasnolesye.jpg",
        "photo_alt": "Река Красная и хвойно-лиственный лес у посёлка Краснолесье",
        "is_primary": 1,
        "sort_order": 2,
    },
    {
        "locality": "Ясная Поляна",
        "title": "Ясная Поляна",
        "spot": "п. Ясная Поляна · юг муниципального округа",
        "summary": "Для прогулки по посёлку уточните расположение и доступность местных природных и исторических памятников.",
        "note": "",
        "hero_hint": "Земельные вопросы — +7 (40144) 2-28-98. Благоустройство — постановление № 1495.",
        "photo": "assets/yasnaya-polyana.jpg",
        "photo_alt": "Парк в посёлке Ясная Поляна и памятник тракененскому жеребцу Темпельхютеру",
        "is_primary": 1,
        "sort_order": 3,
    },
    {
        "locality": "Токаревка",
        "title": "Железнодорожный мост у посёлка Токаревка",
        "spot": "п. Токаревка · река Красная",
        "summary": "Арочный мост начала XX века через реку Красную. Действующий ж/д путь; подход и доступность маршрута не проверялись.",
        "note": "",
        "hero_hint": "Управление по культуре и туризму: +7 (40144) 2-26-86. Условия подхода и доступность уточняйте заранее.",
        "photo": "assets/tokarevka.jpg",
        "photo_alt": "Арочный мост через Красную среди осеннего леса у Токаревки, вид сверху",
        "is_primary": 1,
        "sort_order": 4,
    },
    {
        "locality": "Чистые Пруды",
        "title": "Литературный музей в посёлке Чистые Пруды",
        "spot": "п. Чистые Пруды · Нестеровский муниципальный округ",
        "summary": "Филиал КОИХМ в здании бывшей лютеранской кирхи и пасторском доме (ранее — музей К. Донелайтиса). Перед поездкой уточняйте режим работы и условия доступности.",
        "note": "",
        "hero_hint": "Музей: +7 (40144) 9-32-27 · Культура и туризм: +7 (40144) 2-26-86.",
        "photo": "assets/chistye-prudy.jpg",
        "photo_alt": "Пасторский дом Литературного музея в посёлке Чистые Пруды",
        "is_primary": 1,
        "sort_order": 5,
    },
)
_RUSSIAN_MONTH_TO_NUM = {name: idx for idx, name in enumerate(RUSSIAN_MONTHS_GENITIVE) if idx > 0}

# 9 проверенных отделов из public/app.js (id 0..8)
SEED_DEPARTMENTS: tuple[tuple[int, str, str, str, str], ...] = (
    (
        0,
        "Приёмная администрации",
        "22235",
        "приёмная глава родин администрация",
        "ул. Черняховского, 20 · запись на личный приём главы: +7 (40144) 2-12-35",
    ),
    (
        1,
        "Отдел ЖКХ, капитального ремонта и дорожного хозяйства",
        "21122",
        "дорог ям фонар освещ жкх управляющ коммунальн ремонт",
        "ул. Черняховского, 20",
    ),
    (
        2,
        "Отдел земельных отношений и муниципального земельного контроля",
        "22898",
        "земел участок участк",
        "ул. Черняховского, 20, каб. 3 · приём заявлений: пн–пт 8:00–17:00 (обед 13:00–14:00)",
    ),
    (
        3,
        "Управление по культуре, молодёжной политике и туризму",
        "22686",
        "туризм культур молодёж",
        "ул. Черняховского, 8 (ГДК, 2-й этаж)",
    ),
    (
        4,
        "Управление социальной защиты населения",
        "21258",
        "соцзащит социальн льгот пособ",
        "ул. Черняховского, 11 · пн–пт 8:00–17:00, приём граждан 8:00–16:00 (обед 13:00–14:00)",
    ),
    (
        5,
        "Управление образования",
        "22856",
        "образован школ детсад",
        "ул. Черняховского, 14",
    ),
    (
        6,
        "Отдел архитектуры, строительства и газификации",
        "22891",
        "архитектур строит газификац",
        "ул. Черняховского, 20",
    ),
    (
        7,
        "Архивный отдел",
        "22094",
        "архив",
        "ул. Черняховского, 20",
    ),
    (
        8,
        "Отдел ЗАГС",
        "22560",
        "загс брак",
        "ул. Октябрьская, 7 · вт–сб 9:00–18:00 (обед 13:00–14:00), приём: вт–ср 9:00–17:30, пт 9:00–13:00",
    ),
)

# Проверенные постановления из public/app.js (docs + documentsByNumber + docEvidence)
SEED_DOCUMENTS: tuple[dict[str, Any], ...] = (
    {
        "num": "1526",
        "title": "Управляющие организации для многоквартирных домов",
        "doc_date": "1 декабря 2026",
        "summary": (
            "На странице 2 перечислены ООО «Коммунальное хозяйство» и ООО «УК Темп». "
            "В постановлении нет распределения домов по адресам. "
            "Уточнить, кто обслуживает ваш дом, можно в отделе ЖКХ."
        ),
        "source_url": "https://admnesterov.ru/?p=55975",
        "pdf_path": "files/1526-1.pdf",
        "pdf_size": "852 КБ",
        "pdf_pages": "2 страницы",
        "pub_date": "2 декабря 2026",
        "verified_pages": "стр. 2 PDF",
        "limit_note": (
            "Постановление № 1526 не распределяет конкретные дома по адресам — "
            "уточняйте обслуживание вашего дома в отделе ЖКХ."
        ),
        "department_id": 1,
    },
    {
        "num": "1495",
        "title": "Изменения в программе «Формирование комфортной городской среды»",
        "doc_date": "27 ноября 2026",
        "summary": (
            "Администрация обновила перечень дворов и общественных территорий в программе на 2025–2028 годы. "
            "На странице 3 начинается таблица с адресами, годами и стоимостью работ. "
            "В ней указан парк отдыха «Молодёжный» в Нестерове."
        ),
        "source_url": "https://admnesterov.ru/?p=55947",
        "pdf_path": "files/1495.pdf",
        "pdf_size": "1,7 МБ",
        "pdf_pages": "5 страниц",
        "pub_date": "28 ноября 2026",
        "verified_pages": "стр. 3–5 PDF",
        "limit_note": (
            "В таблице указаны планы программы на 2025–2028 годы, "
            "а не фактический статус выполнения работ."
        ),
        "department_id": None,
    },
    {
        "num": "1441",
        "title": "Безопасность на водных объектах зимой",
        "doc_date": "18 ноября 2026",
        "summary": (
            "На первой странице указаны ограничения на выход и выезд на лёд зимой 2026–2027 годов. "
            "Полный текст и приложения доступны в файле постановления."
        ),
        "source_url": "https://admnesterov.ru/?p=55961",
        "pdf_path": "files/1441.pdf",
        "pdf_size": "3,8 МБ",
        "pdf_pages": "8 страниц",
        "pub_date": "19 ноября 2026",
        "verified_pages": "стр. 1 PDF",
        "limit_note": (
            "Документ устанавливает зимние ограничения, но не отражает текущую "
            "толщину льда на конкретном водоёме."
        ),
        "department_id": None,
    },
    {
        "num": "1493",
        "title": "Программа «Эффективные финансы» на 2027–2029 годы",
        "doc_date": "26 ноября 2026",
        "summary": "Постановление утверждает муниципальную программу управления финансами округа на 2027–2029 годы. Текст программы приведён в приложении.",
        "source_url": "https://admnesterov.ru/?p=55956",
        "pdf_path": "files/1493.pdf",
        "pdf_size": "5,1 МБ",
        "pdf_pages": "12 страниц",
        "pub_date": "27 ноября 2026",
        "verified_pages": "стр. 1 PDF",
        "limit_note": "",
        "department_id": 0,
    },
    {
        "num": "1408",
        "title": "Капитальный ремонт многоквартирных домов",
        "doc_date": "16 ноября 2026",
        "summary": "В приложении перечислены дома, где общее имущество будут ремонтировать по решению администрации. Список относится к домам, где собственники сами не приняли решение о ремонте.",
        "source_url": "https://admnesterov.ru/?p=55927",
        "pdf_path": "files/1408.pdf",
        "pdf_size": "873 КБ",
        "pdf_pages": "2 страницы",
        "pub_date": "17 ноября 2026",
        "verified_pages": "стр. 1 PDF",
        "limit_note": "",
        "department_id": 1,
    },
    {
        "num": "1407",
        "title": "Меры поддержки волонтёров",
        "doc_date": "13 ноября 2026",
        "summary": "В приложении перечислены меры поддержки, которые администрация муниципального округа предоставляет участникам добровольческой деятельности.",
        "source_url": "https://admnesterov.ru/?p=55920",
        "pdf_path": "files/1407.pdf",
        "pdf_size": "3,4 МБ",
        "pdf_pages": "9 страниц",
        "pub_date": "14 ноября 2026",
        "verified_pages": "стр. 1 PDF",
        "limit_note": "",
        "department_id": 3,
    },
    {
        "num": "1224",
        "title": "Начало отопительного сезона 2026–2027 годов",
        "doc_date": "13 октября 2026",
        "summary": "Администрация установила дату начала отопительного сезона в муниципальном округе на 14 октября 2026 года. В постановлении указана дата перехода на круглосуточное отопление.",
        "source_url": "https://admnesterov.ru/?p=55377",
        "pdf_path": "files/1224.pdf",
        "pdf_size": "559 КБ",
        "pdf_pages": "1 страница",
        "pub_date": "14 октября 2026",
        "verified_pages": "стр. 1 PDF",
        "limit_note": "",
        "department_id": 1,
    },
    {
        "num": "1003",
        "title": "Норматив на горячее питание в детских садах",
        "doc_date": "28 августа 2026",
        "summary": "Документ устанавливает норматив на организацию горячего питания в муниципальных дошкольных учреждениях с 1 октября 2026 года.",
        "source_url": "https://admnesterov.ru/?p=54841",
        "pdf_path": "files/1003.pdf",
        "pdf_size": "1,1 МБ",
        "pdf_pages": "2 страницы",
        "pub_date": "29 августа 2026",
        "verified_pages": "стр. 1 PDF",
        "limit_note": "",
        "department_id": 5,
    },
    {
        "num": "170",
        "title": "Квоты на отдых для детей с инвалидностью и ОВЗ",
        "doc_date": "2 марта 2026",
        "summary": "В приложении указаны квоты на 2026 год для детей с инвалидностью и ограниченными возможностями здоровья в муниципальных организациях отдыха и оздоровления.",
        "source_url": "https://admnesterov.ru/?p=53206",
        "pdf_path": "files/170.pdf",
        "pdf_size": "2,8 МБ",
        "pdf_pages": "6 страниц",
        "pub_date": "3 марта 2026",
        "verified_pages": "стр. 1 PDF",
        "limit_note": "",
        "department_id": 5,
    },
)

# 11 проверенных публикаций из public/app.js (publications + docs/IMPORT-16.md)
SEED_PUBLICATIONS: tuple[dict[str, Any], ...] = (
    {
        "id": "56185",
        "pub_date": "11 декабря 2026",
        "category": "Извещение",
        "title": "Аренда участка на Шоссейной улице в Уварове",
        "summary": (
            "Администрация сообщила о предстоящей передаче в аренду участка для личного подсобного хозяйства. "
            "Площадь — 3 011 м², кадастровый номер 39:08:290001:176. "
            "Срок и порядок подачи заявлений указаны в извещении."
        ),
        "keywords": "аренд уваров земел заявлен участ",
        "valid_until": "2027-01-12",
        "published": 1,
        "sort_order": 10,
    },
    {
        "id": "56175",
        "pub_date": "10 декабря 2026",
        "category": "Леса",
        "title": "В области усилили охрану хвойных деревьев перед праздниками",
        "summary": (
            "Лесничества проводят рейды перед Новым годом и во время январских каникул. "
            "Администрация напоминает о запрете самовольной рубки хвойных деревьев."
        ),
        "keywords": "лес елк ель хвойн сосн дерев рубк новогод",
        "valid_until": None,
        "published": 1,
        "sort_order": 20,
    },
    {
        "id": "56162",
        "pub_date": "9 декабря 2026",
        "category": "Росреестр",
        "title": "Как проверить границы земельного участка",
        "summary": (
            "Областное управление Росреестра объясняет, какие сведения о границах участка хранятся в ЕГРН "
            "и что проверить перед оформлением документов."
        ),
        "keywords": "росреестр участ границ земел егрн межев",
        "valid_until": None,
        "published": 1,
        "sort_order": 30,
    },
    {
        "id": "56157",
        "pub_date": "9 декабря 2026",
        "category": "Извещение",
        "title": "Участки в Нестерове и Вознесенском",
        "summary": (
            "На Северной улице в Нестерове предусмотрен участок под строительство дома, "
            "в Молодёжном переулке посёлка Вознесенское — участки для личного подсобного хозяйства. "
            "Срок подачи уточняйте в отделе земельных отношений."
        ),
        "keywords": "56157 северн вознесенск молодежн лпх ижс аукцион извещен заявлен участк",
        "valid_until": None,
        "published": 1,
        "sort_order": 35,
    },
    {
        "id": "56119",
        "pub_date": "7 декабря 2026",
        "category": "Торги",
        "title": "Аукцион по аренде участка на Январской улице",
        "summary": (
            "На 14 января 2027 года назначены электронные торги за право аренды участка площадью 1 200 м² "
            "в Нестерове. Кадастровый номер 39:08:010003:247. Срок аренды — 20 лет."
        ),
        "keywords": "56119 торг аукцион аренд январск нестеров 39:08:010003:247",
        "valid_until": None,
        "published": 1,
        "sort_order": 38,
    },
    {
        "id": "56032",
        "pub_date": "4 декабря 2026",
        "category": "Кадастр",
        "title": "Обновлена кадастровая стоимость земельных участков",
        "summary": (
            "Правительство области утвердило результаты кадастровой оценки земли. "
            "В публикации указано, куда направить заявление, если в расчёте обнаружилась ошибка."
        ),
        "keywords": "кадастр оценк стоимост земел участ ошибк",
        "valid_until": None,
        "published": 1,
        "sort_order": 40,
    },
    {
        "id": "55975",
        "pub_date": "2 декабря 2026",
        "category": "ЖКХ",
        "title": "Какие организации могут управлять многоквартирными домами",
        "summary": (
            "Администрация опубликовала постановление № 1526 от 1 декабря. "
            "В приложении приведены две организации и их реквизиты."
        ),
        "keywords": "1526 жкх многоквартирн",
        "valid_until": None,
        "published": 1,
        "sort_order": 50,
    },
    {
        "id": "55940",
        "pub_date": "30 ноября 2026",
        "category": "Транспорт",
        "title": "Реестр общедоступных парковок муниципального округа",
        "summary": (
            "На сайте администрации опубликован реестр парковок общего пользования за 2026 год. "
            "Таблицу можно скачать на странице публикации."
        ),
        "keywords": "парков стоянк транспорт",
        "valid_until": None,
        "published": 1,
        "sort_order": 60,
    },
    {
        "id": "55956",
        "pub_date": "27 ноября 2026",
        "category": "Финансы",
        "title": "Утверждена программа «Эффективные финансы» на 2027–2029 годы",
        "summary": "Постановление администрации № 1493 принято 26 ноября 2026 года.",
        "keywords": "55956 финанс эффективн программ 1493 2027 2029",
        "valid_until": None,
        "published": 1,
        "sort_order": 70,
    },
    {
        "id": "55947",
        "pub_date": "27 ноября 2026",
        "category": "Благоустройство",
        "title": "Изменения в программе благоустройства на 2025–2028 годы",
        "summary": (
            "Администрация утвердила изменения в программе формирования комфортной городской среды "
            "на 2025–2028 годы. В перечне общественных территорий есть парк «Молодёжный»."
        ),
        "keywords": "55947 благоустрой программ сред парк молодежн 1495",
        "valid_until": None,
        "published": 1,
        "sort_order": 75,
    },
    {
        "id": "55840",
        "pub_date": "23 ноября 2026",
        "category": "Общественные слушания",
        "title": "Проект бюджета муниципального округа на 2027 год",
        "summary": (
            "Администрация опубликовала оповещение о публичных слушаниях по проекту бюджета "
            "на 2027 год и плановый период 2028 и 2029 годов."
        ),
        "keywords": "55840 бюджет слушан публичн проект 2027 2028 2029 оповещен",
        "valid_until": None,
        "published": 1,
        "sort_order": 80,
    },
)

# 2 стартовые учебные заявки без реальных персональных данных
SEED_TICKETS: tuple[dict[str, Any], ...] = (
    {
        "id": "УЧ-2026-0001",
        "text": "В Краснолесье у остановки третий вечер темно",
        "locality": "Краснолесье",
        "status": "new",
        "topic": "Уличное освещение",
        "department_id": 1,
        "routing_reason": (
            "Распознана тема уличного освещения → профильный отдел ЖКХ (+7 (40144) 2-11-22)."
        ),
        "linked_to_id": None,
        "staff_note": "Учебная заявка для демонстрации маршрутизации и выявления дублей.",
        "public_reply": "",
        "is_demo": 1,
        "created_at": "2026-12-14T10:15:00Z",
        "updated_at": "2026-12-14T10:15:00Z",
    },
    {
        "id": "УЧ-2026-0002",
        "text": "Большая яма на дороге возле школы № 1",
        "locality": "Нестеров",
        "status": "in_progress",
        "topic": "Дороги и тротуары",
        "department_id": 1,
        "routing_reason": (
            "Распознана дорожная тема (ориентиры отделены) → отдел ЖКХ и дорожного хозяйства. "
            "Отделён ориентир: «возле школы № 1»."
        ),
        "linked_to_id": None,
        "staff_note": "Учебная заявка: передана в работу для проверки дорожного покрытия.",
        "public_reply": "Учебная заявка принята в работу отделом ЖКХ и дорожного хозяйства.",
        "is_demo": 1,
        "created_at": "2026-12-14T14:30:00Z",
        "updated_at": "2026-12-14T15:00:00Z",
    },
)


def now_utc_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def today_utc_iso() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def format_russian_date(dt: date | None = None) -> str:
    d = dt or datetime.now(timezone.utc).date()
    return f"{d.day} {RUSSIAN_MONTHS_GENITIVE[d.month]} {d.year}"


def parse_display_date(raw: Any) -> int:
    """Разбирает русскую ('9 декабря 2026') или ISO-дату в ordinal (0 при ошибке)."""
    s = str(raw or "").strip().lower()
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", s):
        try:
            return date.fromisoformat(s).toordinal()
        except ValueError:
            return 0
    m = re.fullmatch(r"(\d{1,2})\s+([а-яё]+)\s+(\d{4})", s)
    if not m:
        return 0
    month = _RUSSIAN_MONTH_TO_NUM.get(m.group(2))
    if not month:
        return 0
    try:
        return date(int(m.group(3)), month, int(m.group(1))).toordinal()
    except ValueError:
        return 0


def default_db_path() -> Path:
    env_path = os.environ.get("NESTEROV_DB", "").strip()
    if env_path:
        return Path(env_path).expanduser()
    return PROJECT_ROOT / DEFAULT_DB_RELATIVE


def _normalize_mime(raw_mime: Any) -> str:
    if not isinstance(raw_mime, str):
        return ""
    return raw_mime.split(";", 1)[0].strip().lower()


def _check_magic_bytes(mime_type: str, raw: bytes) -> bool:
    if mime_type == "image/jpeg":
        return raw.startswith(b"\xff\xd8\xff")
    if mime_type == "image/png":
        return raw.startswith(b"\x89PNG\r\n\x1a\n")
    if mime_type == "image/webp":
        return len(raw) >= 12 and raw[:4] == b"RIFF" and raw[8:12] == b"WEBP"
    if mime_type in ("video/mp4", "video/quicktime"):
        return (len(raw) >= 16 and raw[4:8] == b"ftyp"
                and raw[8:12] in (b"qt  ", b"isom", b"avc1", b"mp41", b"mp42", b"M4V ", b"MSNV",
                                  b"iso2", b"iso4", b"iso5", b"iso6", b"iso8", b"dash"))
    if mime_type == "video/webm":
        return raw.startswith(b"\x1a\x45\xdf\xa3") and b"webm" in raw[:128]
    if mime_type == "audio/webm":
        return raw.startswith(b"\x1a\x45\xdf\xa3")
    if mime_type == "audio/ogg":
        return raw.startswith(b"OggS")
    if mime_type == "audio/mp4":
        return (
            len(raw) >= 12
            and raw[4:8] == b"ftyp"
            and raw[8:12] in (b"M4A ", b"M4B ", b"mp41", b"mp42", b"isom", b"iso2", b"iso5")
        )
    if mime_type == "audio/mpeg":
        if (
            len(raw) >= 10
            and raw[:3] == b"ID3"
            and raw[3] < 0xFF
            and raw[4] < 0xFF
            and all(b < 0x80 for b in raw[6:10])
        ):
            return True
        return (
            len(raw) >= 4
            and raw[0] == 0xFF
            and (raw[1] & 0xE0) == 0xE0
            and (raw[1] & 0x18) != 0x08
            and (raw[1] & 0x06) != 0x00
            and (raw[2] & 0xF0) != 0xF0
            and (raw[2] & 0x0C) != 0x0C
        )
    if mime_type == "audio/wav":
        return len(raw) >= 12 and raw[:4] == b"RIFF" and raw[8:12] == b"WAVE"
    return False


def _safe_display_filename(raw_name: Any, kind: str, mime_type: str) -> str:
    ext = MIME_TO_EXT.get(mime_type, "")
    base_name = ""
    if isinstance(raw_name, str):
        stripped = Path(raw_name.replace("\\", "/")).stem
        base_name = re.sub(r"[^0-9A-Za-zА-Яа-яЁё._ -]+", "", stripped).strip(" ._")[:60]
    if not base_name:
        base_name = {"photo": "photo", "video_frame": "video-frame", "audio": "voice", "video": "video"}[kind]
    return base_name + ext


def _ascii_download_filename(att_id: int, kind: str, mime_type: str) -> str:
    ext = MIME_TO_EXT.get(mime_type, ".bin")
    prefix = {"photo": "photo", "video_frame": "frame", "audio": "voice", "video": "video"}.get(kind, "file")
    return f"nesterov-{prefix}-{att_id}{ext}"


def format_phone(phone: str) -> tuple[str, str]:
    """Возвращает (читаемый телефон, tel:-ссылка) для 5-значного кода или произвольного номера."""
    raw = str(phone or "").strip()
    if re.fullmatch(r"\d{5}", raw):
        formatted = f"+7 (40144) {raw[0]}-{raw[1:3]}-{raw[3:]}"
        return formatted, f"tel:+740144{raw}"
    digits = re.sub(r"\D+", "", raw)
    if digits:
        href = f"tel:+{digits}" if raw.startswith("+") or digits.startswith("7") else f"tel:{digits}"
    else:
        href = ""
    return raw, href


# ---------------------------------------------------------------------------
# Детерминированный парсер и маршрутизатор обращений (порт правил public/app.js)
# ---------------------------------------------------------------------------

ROAD_LIGHT_STEMS = (
    "дорожн",
    "асфальт",
    "выбоин",
    "тротуар",
    "обочин",
    "фонар",
    "освещ",
)

ROAD_NOUN_FORMS_RE = re.compile(r"^дорог(а|и|е|у|ам|ами|ах|ою)$")

ROAD_CONTEXT_STEMS = (
    "ремонт",
    "уборк",
    "чистк",
    "состоян",
    "качеств",
    "содержан",
    "обслуживан",
    "яма",
    "ямы",
    "яму",
    "яме",
    "ямой",
    "ямах",
    "ямк",
    "освещ",
    "фонар",
    "отдел",
    "жкх",
    "посып",
    "грейдер",
    "асфальт",
    "тротуар",
    "выбоин",
    "снег",
    "гололед",
    "разбит",
    "проех",
    "улиц",
)

UTILITY_ISSUE_STEMS = (
    "крыш",
    "кровл",
    "отоплен",
    "теплосет",
    "водоснабж",
    "канализац",
    "подъезд",
    "мусор",
    "снег",
    "гололед",
)

POTHOLE_RE = re.compile(r"^ям(а|ы|у|е|ой|ою|ам|ами|ах|к[а-я]*)?$")

ROAD_GENITIVE_CONTEXT_RE = re.compile(
    r"(?:ремонт|уборк|состоян|качеств|содержан|обслуживан|освещ|ямы|ям|посып|чистк|отдел)"
    r"[а-я]*\s+дорог(?=$|[^а-яa-z0-9])"
)
ROAD_INSTRUMENTAL_PREP_RE = re.compile(
    r"(?:^|[^а-яa-z0-9])(?:с|над|под|за|перед|между)\s+дорогой(?=$|[^а-яa-z0-9])"
)

_LANDMARK_MOD = (
    r"(?:(?!(?:нас|меня|вас|них|в|во|на|по|о|об|не|нет|есть|жильц[а-я]*|собственник[а-я]*)"
    r"(?:$|[^а-яa-z0-9]))[а-я0-9-]+\s+)"
)
_LANDMARK_OBJECT = (
    r"(?:многоквартирн[а-я]*\s+дом(?:а|ов|у|ом|ам|ами|ах)?|"
    r"детск[а-я]*\s+сад(?:а|у|ом|ов)?|"
    r"дом(?:а|у|ом)?\s+культур[а-я]*|"
    r"школ(?:ы|ой|ою|у|е|ам|ами|ах)?|"
    r"детсад(?:а|у|ом|е|ов)?|"
    r"музе(?:я|ю|ем|е|ев)?|"
    r"библиотек(?:и|ой|ою|у|е)?|"
    r"загс(?:а|у|ом|е)?|"
    r"архив(?:а|у|ом|е)?|"
    r"парк(?:а|у|ом|е|ов)?|"
    r"стройк(?:и|ой|ою|у|е)?|подъезд(?:а|ом|ов|ами)?|"
    r"дом(?:а|ом|ов))"
)

LANDMARK_PREP_RE = re.compile(
    r"(?:^|\s)(?:возле|около|напротив|вблизи|недалеко\s+от|рядом\s+со?|перед|между|у)\s+"
    + _LANDMARK_MOD
    + r"{0,2}"
    + _LANDMARK_OBJECT
    + r"(?:\s*№?\s*\d+)?(?=$|\s|[^а-яa-z0-9])"
)

LANDMARK_BEHIND_RE = re.compile(
    r"(?:^|\s)за\s+"
    + _LANDMARK_MOD
    + r"{0,2}(?:многоквартирн[а-я]*\s+домом|детск[а-я]*\s+садом|домом\s+культур[а-я]*|"
    r"школой|детсадом|музеем|библиотекой|загсом|архивом|парком|стройкой|подъездом|домом)"
    r"(?:\s*№?\s*\d+)?(?=$|\s|[^а-яa-z0-9])"
)

ROAD_LANDMARK_RE = re.compile(
    r"(?:^|\s)(?:к|до|от|после|вдоль)\s+"
    + _LANDMARK_MOD
    + r"{0,2}"
    + _LANDMARK_OBJECT
    + r"(?:\s*№?\s*\d+)?(?=$|\s|[^а-яa-z0-9])"
)


def normalize_text(text: str | None) -> str:
    return str(text or "").lower().replace("ё", "е").strip()


def normalize_locality(locality: str | None) -> str:
    norm = normalize_text(locality)
    norm = re.sub(r"^(?:г\.|город|п\.|пос\.|поселок)\s+", "", norm)
    return re.sub(r"\s+", " ", norm).strip()


def tokenize(text: str) -> list[str]:
    return [w for w in re.split(r"[^а-яa-z0-9]+", normalize_text(text)) if w]


def has_any_stem(words: list[str], stems: tuple[str, ...]) -> bool:
    return any(w.startswith(stem) for w in words for stem in stems)


def has_any_exact(words: list[str], exacts: tuple[str, ...]) -> bool:
    exact_set = set(exacts)
    return any(w in exact_set for w in words)


def has_road_mention(norm: str, words: list[str]) -> bool:
    if any(ROAD_NOUN_FORMS_RE.match(w) or w.startswith("дорожн") for w in words):
        return True
    if has_any_exact(words, ("дорог",)) and (
        has_any_stem(words, ROAD_CONTEXT_STEMS) or bool(ROAD_GENITIVE_CONTEXT_RE.search(norm))
    ):
        return True
    if has_any_exact(words, ("дорогой",)) and (
        bool(ROAD_INSTRUMENTAL_PREP_RE.search(norm))
        or has_any_stem(words, ("ремонт", "асфальт", "выбоин", "тротуар", "фонар", "освещ"))
    ):
        return True
    return False


def is_road_or_light_query(norm: str, words: list[str]) -> bool:
    return (
        has_road_mention(norm, words)
        or has_any_stem(words, ROAD_LIGHT_STEMS)
        or any(POTHOLE_RE.match(w) for w in words)
    )


def parse_query(query: str) -> dict[str, Any]:
    raw_norm = normalize_text(query)
    raw_words = tokenize(raw_norm)
    road_or_light = is_road_or_light_query(raw_norm, raw_words)
    removed_landmarks: list[str] = []

    def strip_hit(match: re.Match[str]) -> str:
        cleaned = match.group(0).strip()
        if cleaned:
            removed_landmarks.append(cleaned)
        return " "

    topic_norm = LANDMARK_PREP_RE.sub(strip_hit, raw_norm)
    topic_norm = LANDMARK_BEHIND_RE.sub(strip_hit, topic_norm)
    if road_or_light:
        topic_norm = ROAD_LANDMARK_RE.sub(strip_hit, topic_norm)
    topic_norm = re.sub(r"\s+", " ", topic_norm).strip()
    topic_words = tokenize(topic_norm)
    return {
        "raw_norm": raw_norm,
        "raw_words": raw_words,
        "topic_norm": topic_norm,
        "topic_words": topic_words,
        "road_or_light": road_or_light,
        "removed_landmarks": removed_landmarks,
    }


def _matches_doc_1526(parsed: dict[str, Any]) -> bool:
    topic_norm: str = parsed["topic_norm"]
    topic_words: list[str] = parsed["topic_words"]
    road_or_light: bool = parsed["road_or_light"]
    strong = (
        has_any_exact(topic_words, ("1526", "ук", "тсж"))
        or any(re.match(r"^темп(а|у|ом|е)?$", w) for w in topic_words)
        or has_any_stem(topic_words, ("управляющ",))
        or bool(re.search(r"коммунальн[а-я]*\s+хозяйств", topic_norm))
        or bool(re.search(r"способ[а-я]*\s+управлен", topic_norm))
        or bool(
            re.search(
                r"(управлен[а-я]*|управля[а-я]*|обслужива[а-я]*)\s+"
                r"(наш[а-я]*\s+|эт[а-я]*\s+|мо[а-я]*\s+|многоквартирн[а-я]*\s+)?дом",
                topic_norm,
            )
        )
    )
    if strong:
        return True
    return (
        (has_any_exact(topic_words, ("жкх",)) or has_any_stem(topic_words, ("многоквартирн", "жилфонд")))
        and not road_or_light
        and not has_any_stem(topic_words, UTILITY_ISSUE_STEMS)
    )


def _matches_lighting(parsed: dict[str, Any]) -> bool:
    raw_norm: str = parsed["raw_norm"]
    raw_words: list[str] = parsed["raw_words"]
    return (
        has_any_stem(raw_words, ("фонар", "освещ"))
        or bool(re.search(r"не\s+горит\s+(фонар|свет|ламп)", raw_norm))
        or bool(re.search(r"нет\s+света\s+(на\s+улиц|у\s+останов|во\s+двор)", raw_norm))
        or bool(re.search(r"(улиц|останов|вечер|двор|дорог(?:а|и|е|у|ам|ами|ах))[а-я]*.*темн[а-я]*", raw_norm))
        or bool(re.search(r"темн[а-я]*.*(улиц|останов|вечер|двор|дорог(?:а|и|е|у|ам|ами|ах))", raw_norm))
    )


def _matches_gkh_general(parsed: dict[str, Any]) -> bool:
    topic_norm: str = parsed["topic_norm"]
    topic_words: list[str] = parsed["topic_words"]
    return (
        has_any_exact(topic_words, ("жкх", "ук", "тсж"))
        or has_any_stem(
            topic_words,
            (
                "управляющ",
                "многоквартирн",
                "коммунальн",
                "капремонт",
                "жилфонд",
                "подъезд",
                "крыш",
                "кровл",
                "отоплен",
                "теплосет",
                "водоснабж",
                "канализац",
            ),
        )
        or bool(re.search(r"капитальн[а-я]*\s+ремонт", topic_norm))
        or bool(
            re.search(
                r"ремонт[а-я]*\s+(?:дорог(?:и|а|у|е|ой|ою|ам|ами|ах)?|крыш|кровл|подъезд|дом|фасад|тротуар|двор)",
                topic_norm,
            )
        )
        or bool(
            re.search(
                r"(управлен[а-я]*|управля[а-я]*|обслужива[а-я]*)\s+"
                r"(наш[а-я]*\s+|эт[а-я]*\s+|мо[а-я]*\s+|многоквартирн[а-я]*\s+)?дом",
                topic_norm,
            )
        )
    )


def _matches_land(parsed: dict[str, Any]) -> bool:
    topic_norm: str = parsed["topic_norm"]
    topic_words: list[str] = parsed["topic_words"]
    return (
        has_any_stem(topic_words, ("земел", "межев", "кадастр"))
        or any(re.match(r"^земл(я|и|ю|е|ей)$", w) for w in topic_words)
        or bool(re.search(r"(земельн[а-я]*|границ[а-я]*|аренд[а-я]*)\s+участ", topic_norm))
        or bool(re.search(r"участ[а-я]*\s+земл", topic_norm))
    )


def _matches_culture(parsed: dict[str, Any]) -> bool:
    topic_words: list[str] = parsed["topic_words"]
    return has_any_stem(
        topic_words,
        ("туризм", "турист", "культур", "молодеж", "музе", "библиотек", "экскурс"),
    )


def _matches_social(parsed: dict[str, Any]) -> bool:
    topic_words: list[str] = parsed["topic_words"]
    return has_any_stem(
        topic_words,
        ("соцзащит", "социальн", "льгот", "пособ", "субсид", "малоимущ", "инвалид"),
    )


def _matches_education(parsed: dict[str, Any]) -> bool:
    topic_norm: str = parsed["topic_norm"]
    topic_words: list[str] = parsed["topic_words"]
    road_or_light: bool = parsed["road_or_light"]
    if has_any_stem(topic_words, ("школ", "детсад", "дошкольн")) or bool(
        re.search(r"детск[а-я]*\s+сад", topic_norm)
    ):
        return True
    non_edu_formation = bool(
        re.search(r"образован[а-я]*\s+(?:налед|ям|луж|трещин|свалк|мусор|льд|плесен|сосул)", topic_norm)
    ) or (
        road_or_light
        and not has_any_stem(topic_words, ("учеб", "ученик", "учител", "управлен", "отдел"))
    )
    return has_any_stem(topic_words, ("образован",)) and not non_edu_formation


def _matches_architecture(parsed: dict[str, Any]) -> bool:
    topic_words: list[str] = parsed["topic_words"]
    return has_any_stem(
        topic_words,
        ("архитектур", "строитель", "стройк", "застрой", "газификац", "градостроит", "перепланиров"),
    )


def _matches_archive(parsed: dict[str, Any]) -> bool:
    return has_any_stem(parsed["topic_words"], ("архив",))


def _matches_zags(parsed: dict[str, Any]) -> bool:
    topic_norm: str = parsed["topic_norm"]
    topic_words: list[str] = parsed["topic_words"]
    road_or_light: bool = parsed["road_or_light"]
    return (
        has_any_stem(topic_words, ("загс", "развод"))
        or bool(re.search(r"свидетельств[а-я]*\s+о\s+(брак|рожден|смерт|развод)", topic_norm))
        or bool(re.search(r"(?:регистрац|заключен|расторжен|вступ)[а-я]*\s+(?:в\s+)?брак", topic_norm))
        or (
            len(topic_words) <= 2
            and any(re.match(r"^брак(а|у|е|ом)?$", w) for w in topic_words)
            and not road_or_light
        )
    )


def route_report(text: str, *, use_model: bool = True) -> dict[str, Any]:
    """Prefer explicit rules. Suggest an example-based match only on abstention."""
    parsed = parse_query(text)
    removed = parsed["removed_landmarks"]

    if _matches_doc_1526(parsed):
        topic = "Управляющие компании и ЖКХ (№ 1526)"
        department_id = 1
        reason = (
            "Сработало правило по теме УК / многоквартирный дом "
            "(привязано постановление № 1526, стр. 2 PDF)."
        )
    elif _matches_lighting(parsed):
        topic = "Уличное освещение"
        department_id = 1
        reason = "Распознана тема уличного освещения → профильный отдел ЖКХ (+7 (40144) 2-11-22)."
    elif parsed["road_or_light"]:
        topic = "Дороги и тротуары"
        department_id = 1
        reason = "Распознана дорожная тема (ориентиры отделены) → отдел ЖКХ и дорожного хозяйства."
    elif _matches_land(parsed):
        topic = "Земельные отношения"
        department_id = 2
        reason = "Распознана земельная тема → отдел земельных отношений (каб. 3)."
    elif _matches_education(parsed):
        topic = "Образование"
        department_id = 5
        reason = "Распознана тема образования → управление образования."
    elif _matches_social(parsed):
        topic = "Социальная защита и льготы"
        department_id = 4
        reason = "Распознана тема социальной поддержки → управление социальной защиты населения."
    elif _matches_architecture(parsed):
        topic = "Архитектура, строительство и газификация"
        department_id = 6
        reason = "Распознана тема строительства / газификации → отдел архитектуры и газификации."
    elif _matches_culture(parsed):
        topic = "Культура, молодёжная политика и туризм"
        department_id = 3
        reason = "Распознана тема культуры / туризма → управление по культуре и туризму."
    elif _matches_archive(parsed):
        topic = "Архивные справки"
        department_id = 7
        reason = "Распознана архивная тема → архивный отдел."
    elif _matches_zags(parsed):
        topic = "ЗАГС"
        department_id = 8
        reason = "Распознана тема регистрации актов гражданского состояния → отдел ЗАГС."
    elif _matches_gkh_general(parsed):
        topic = "ЖКХ и содержание жилья"
        department_id = 1
        reason = "Распознана тема ЖКХ / ремонта → отдел ЖКХ."
    elif use_model and (match := predict(text)):
        topic = match["topic"]
        department_id = match["departmentId"]
        reason = f'{match["reason"]} Пример из учебной выборки — «{match["example"]}».'
    else:
        topic = "Уточнить в приёмной администрации"
        department_id = 0
        reason = "Точного совпадения по правилам нет — требуется ручная проверка в приёмной."

    if removed:
        reason += " Отделён ориентир: «" + "», «".join(removed) + "»."

    return {
        "topic": topic,
        "department_id": department_id,
        "routing_reason": reason,
        "removed_landmarks": removed,
    }


# ---------------------------------------------------------------------------
# Слой работы с SQLite
# ---------------------------------------------------------------------------

TICKETS_SQL = """CREATE TABLE IF NOT EXISTS tickets (
    id TEXT PRIMARY KEY,
    track_token TEXT NOT NULL,
    idempotency_key TEXT UNIQUE,
    text TEXT NOT NULL,
    locality TEXT NOT NULL DEFAULT 'Весь округ',
    status TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'in_progress', 'linked', 'resolved', 'archived')),
    topic TEXT NOT NULL,
    department_id INTEGER REFERENCES departments(id) ON DELETE SET NULL,
    routing_reason TEXT NOT NULL DEFAULT '',
    linked_to_id TEXT REFERENCES tickets(id) ON DELETE SET NULL,
    staff_note TEXT NOT NULL DEFAULT '',
    public_reply TEXT NOT NULL DEFAULT '',
    auth_stub TEXT NOT NULL DEFAULT '',
    latitude REAL,
    longitude REAL,
    is_demo INTEGER NOT NULL DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
)"""

ATTACHMENTS_SQL = """CREATE TABLE IF NOT EXISTS ticket_attachments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id TEXT NOT NULL REFERENCES tickets(id) ON DELETE CASCADE,
    idempotency_key TEXT,
    kind TEXT NOT NULL CHECK (kind IN ('photo', 'video_frame', 'audio', 'video')),
    filename TEXT NOT NULL,
    mime_type TEXT NOT NULL,
    size_bytes INTEGER NOT NULL,
    original_size_bytes INTEGER,
    exif_stripped INTEGER NOT NULL DEFAULT 0,
    duration_sec INTEGER,
    transcript TEXT NOT NULL DEFAULT '',
    data_b64 TEXT NOT NULL,
    created_at TEXT NOT NULL
)"""

SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS departments (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    phone TEXT NOT NULL,
    keys TEXT NOT NULL DEFAULT '',
    meta TEXT NOT NULL DEFAULT '',
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS documents (
    num TEXT PRIMARY KEY,
    title TEXT NOT NULL,
    doc_date TEXT NOT NULL,
    summary TEXT NOT NULL,
    source_url TEXT NOT NULL,
    pdf_path TEXT NOT NULL,
    pdf_size TEXT NOT NULL,
    pdf_pages TEXT NOT NULL,
    pub_date TEXT NOT NULL,
    verified_pages TEXT NOT NULL DEFAULT '',
    limit_note TEXT NOT NULL DEFAULT '',
    department_id INTEGER REFERENCES departments(id) ON DELETE SET NULL,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS publications (
    id TEXT PRIMARY KEY,
    pub_date TEXT NOT NULL,
    category TEXT NOT NULL,
    title TEXT NOT NULL,
    summary TEXT NOT NULL,
    keywords TEXT NOT NULL DEFAULT '',
    valid_until TEXT,
    published INTEGER NOT NULL DEFAULT 1,
    sort_order INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS guides (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    locality TEXT NOT NULL,
    title TEXT NOT NULL,
    spot TEXT NOT NULL DEFAULT '',
    summary TEXT NOT NULL,
    note TEXT NOT NULL DEFAULT '',
    hero_hint TEXT NOT NULL DEFAULT '',
    photo TEXT NOT NULL DEFAULT '',
    photo_alt TEXT NOT NULL DEFAULT '',
    is_primary INTEGER NOT NULL DEFAULT 0,
    published INTEGER NOT NULL DEFAULT 1,
    sort_order INTEGER NOT NULL DEFAULT 0,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS broadcast_config (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    status TEXT NOT NULL DEFAULT 'archive' CHECK (status IN ('live', 'scheduled', 'archive', 'hidden')),
    title TEXT NOT NULL,
    speaker TEXT NOT NULL DEFAULT '',
    scheduled_at TEXT NOT NULL DEFAULT '',
    summary TEXT NOT NULL DEFAULT '',
    stream_url TEXT NOT NULL DEFAULT '',
    platform_label TEXT NOT NULL DEFAULT '',
    questions_open INTEGER NOT NULL DEFAULT 1,
    updated_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS broadcast_recordings (
    hidden INTEGER NOT NULL DEFAULT 0,
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    stream_url TEXT NOT NULL UNIQUE,
    scheduled_at TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS broadcast_questions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    author_name TEXT NOT NULL DEFAULT '',
    locality TEXT NOT NULL DEFAULT 'Весь округ',
    question TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'new' CHECK (status IN ('new', 'answered', 'hidden')),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS broadcast_comments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    author_name TEXT NOT NULL DEFAULT '',
    locality TEXT NOT NULL DEFAULT 'Весь округ',
    body TEXT NOT NULL,
    is_staff INTEGER NOT NULL DEFAULT 0,
    status TEXT NOT NULL DEFAULT 'visible' CHECK (status IN ('visible', 'hidden')),
    created_at TEXT NOT NULL
);

""" + TICKETS_SQL + """;

""" + ATTACHMENTS_SQL + """;

CREATE TABLE IF NOT EXISTS ticket_history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticket_id TEXT NOT NULL REFERENCES tickets(id) ON DELETE CASCADE,
    actor TEXT NOT NULL,
    action TEXT NOT NULL,
    details TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS audit_log (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    actor TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id TEXT NOT NULL,
    action TEXT NOT NULL,
    details TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS admin_sessions (
    token TEXT PRIMARY KEY,
    role TEXT NOT NULL,
    created_at TEXT NOT NULL,
    expires_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_ticket_history_ticket_id ON ticket_history(ticket_id, id);
CREATE INDEX IF NOT EXISTS idx_ticket_attachments_ticket_id ON ticket_attachments(ticket_id, id);
CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status);
CREATE INDEX IF NOT EXISTS idx_publications_order ON publications(published, sort_order, updated_at);
CREATE INDEX IF NOT EXISTS idx_guides_locality ON guides(locality, published, is_primary DESC, sort_order, id);
CREATE INDEX IF NOT EXISTS idx_broadcast_questions_id ON broadcast_questions(id DESC);
CREATE INDEX IF NOT EXISTS idx_broadcast_comments_id ON broadcast_comments(id DESC);
CREATE INDEX IF NOT EXISTS idx_audit_log_id ON audit_log(id DESC);
"""


class ValidationError(ValueError):
    """Ошибка входных данных (HTTP 400)."""


class NotFoundError(KeyError):
    """Сущность не найдена (HTTP 404)."""


class ConflictError(RuntimeError):
    """Конфликт уникальности (HTTP 409)."""


def upcoming_broadcast(value: str) -> bool:
    """Local wall time entered by the municipal editor in Kaliningrad."""
    try:
        start = datetime.strptime(value, "%Y-%m-%dT%H:%M")
    except (TypeError, ValueError):
        return False
    return start.replace(tzinfo=timezone(timedelta(hours=2))) > datetime.now(timezone.utc)


def accepts_questions(row: sqlite3.Row) -> bool:
    return bool(row["status"] == "scheduled" and row["questions_open"]
                and row["title"].strip() and upcoming_broadcast(row["scheduled_at"]))


class Database:
    """Потокобезопасная обёртка над SQLite с WAL, FK и параметризованными запросами."""

    def __init__(self, db_path: str | Path | None = None) -> None:
        self.db_path = Path(db_path) if db_path is not None else default_db_path()
        self._lock = threading.RLock()
        self._recent_reports: dict[bytes, float] = {}
        self.init_db()

    @contextmanager
    def connect(self) -> Iterator[sqlite3.Connection]:
        if str(self.db_path) != ":memory:":
            self.db_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(str(self.db_path), timeout=10.0)
        conn.row_factory = sqlite3.Row
        try:
            conn.execute("PRAGMA foreign_keys = ON")
            conn.execute("PRAGMA busy_timeout = 5000")
            if str(self.db_path) != ":memory:":
                conn.execute("PRAGMA journal_mode = WAL")
                conn.execute("PRAGMA synchronous = NORMAL")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _migrate_tickets_check_if_needed(self) -> None:
        """Безопасно расширяет CHECK(status) таблицы tickets на 'archived' без потери FK-связей и записей."""
        if str(self.db_path) == ":memory:" or not self.db_path.exists():
            return
        conn = sqlite3.connect(str(self.db_path), timeout=10.0, isolation_level=None)
        conn.row_factory = sqlite3.Row
        try:
            row = conn.execute(
                "SELECT sql FROM sqlite_master WHERE type='table' AND name='tickets'"
            ).fetchone()
            if row is None or "'archived'" in (row["sql"] or ""):
                return
            conn.execute("PRAGMA busy_timeout = 5000")
            conn.execute("PRAGMA foreign_keys = OFF")
            conn.execute("PRAGMA legacy_alter_table = ON")
            conn.execute("BEGIN IMMEDIATE")
            try:
                conn.execute("ALTER TABLE tickets RENAME TO old_tickets")
                conn.execute(TICKETS_SQL)
                old_cols = {
                    r["name"] for r in conn.execute("PRAGMA table_info(old_tickets)").fetchall()
                }
                new_cols = [
                    r["name"] for r in conn.execute("PRAGMA table_info(tickets)").fetchall()
                ]
                common = ", ".join(c for c in new_cols if c in old_cols)
                conn.execute(f"INSERT INTO tickets ({common}) SELECT {common} FROM old_tickets")
                conn.execute("DROP TABLE old_tickets")
                conn.execute("CREATE INDEX IF NOT EXISTS idx_tickets_status ON tickets(status)")
                conn.execute("COMMIT")
            except Exception:
                conn.execute("ROLLBACK")
                raise
            finally:
                conn.execute("PRAGMA legacy_alter_table = OFF")
                conn.execute("PRAGMA foreign_keys = ON")
            fk_issues = conn.execute("PRAGMA foreign_key_check").fetchall()
            if fk_issues:
                raise RuntimeError(f"Нарушение внешних ключей после миграции tickets: {fk_issues[:5]}")
        finally:
            conn.close()

    def init_db(self) -> None:
        with self._lock:
            self._migrate_tickets_check_if_needed()
            with self.connect() as conn:
                conn.executescript(SCHEMA_SQL)
                conn.execute("BEGIN IMMEDIATE")
                # Мягкая миграция существующей БД без потери записей
                cols = {row["name"] for row in conn.execute("PRAGMA table_info(tickets)").fetchall()}
                if "auth_stub" not in cols:
                    conn.execute("ALTER TABLE tickets ADD COLUMN auth_stub TEXT NOT NULL DEFAULT ''")
                for coord in ("latitude", "longitude"):
                    if coord not in cols:
                        conn.execute(f"ALTER TABLE tickets ADD COLUMN {coord} REAL")
                att_cols = {row["name"] for row in conn.execute("PRAGMA table_info(ticket_attachments)").fetchall()}
                if "idempotency_key" not in att_cols:
                    conn.execute("ALTER TABLE ticket_attachments ADD COLUMN idempotency_key TEXT")
                if "transcript" not in att_cols:
                    conn.execute("ALTER TABLE ticket_attachments ADD COLUMN transcript TEXT NOT NULL DEFAULT ''")
                # SQLite требует пересоздания таблицы для расширения CHECK(kind).
                schema = conn.execute("SELECT sql FROM sqlite_master WHERE type='table' AND name='ticket_attachments'").fetchone()[0]
                if "'video'" not in schema:
                    conn.execute("ALTER TABLE ticket_attachments RENAME TO old_attachments")
                    conn.execute(ATTACHMENTS_SQL)
                    names = ", ".join(r["name"] for r in conn.execute("PRAGMA table_info(ticket_attachments)"))
                    conn.execute(f"INSERT INTO ticket_attachments ({names}) SELECT {names} FROM old_attachments")
                    conn.execute("DROP TABLE old_attachments")
                    conn.execute("CREATE INDEX idx_ticket_attachments_ticket_id ON ticket_attachments(ticket_id, id)")
                conn.execute(
                    """
                    CREATE UNIQUE INDEX IF NOT EXISTS idx_ticket_attachments_idem
                    ON ticket_attachments(ticket_id, idempotency_key)
                    WHERE idempotency_key IS NOT NULL
                    """
                )
                dept_count = conn.execute("SELECT COUNT(*) FROM departments").fetchone()[0]
                if dept_count == 0:
                    self._seed_initial_data(conn)
                self._ensure_documents(conn)
                self._ensure_import_16_publications(conn)
                self._ensure_seed_guides(conn)
                self._ensure_guide_photos_2026_12_17(conn)
                # Update only the exact old seed, preserving descriptions edited in the CMS.
                conn.execute(
                    "UPDATE guides SET summary=?, updated_at=? WHERE locality=? AND title=? AND summary=?",
                    ("Начните со сквера С. К. Нестерова, исторической застройки, пожарного депо и Школы креативных индустрий.", now_utc_iso(),
                     "Нестеров", "Исторический центр Нестерова", "Начните со сквера С. К. Нестерова, исторической застройки, пожарного депо и центра «ПлатФорма»."),
                )
                self._ensure_seed_broadcast(conn)
                # До появления управляемого архива августовская запись выводилась в JS.
                if not conn.execute("SELECT 1 FROM audit_log WHERE entity_type='migration' AND entity_id='broadcast_recordings'").fetchone():
                    cfg = conn.execute("SELECT * FROM broadcast_config WHERE id=1").fetchone()
                    if cfg["stream_url"] == DEFAULT_BROADCAST["stream_url"] and cfg["status"] in ("archive", "hidden"):
                        conn.execute("""INSERT OR IGNORE INTO broadcast_recordings(title, stream_url, scheduled_at, hidden)
                                        VALUES (?,?,?,1)""", (cfg["title"], cfg["stream_url"], cfg["scheduled_at"]))
                        conn.execute("""UPDATE broadcast_config SET title='', speaker='', summary='', scheduled_at='',
                                      stream_url='', platform_label='', updated_at=? WHERE id=1""", (now_utc_iso(),))
                    self._write_audit(conn, actor="system", entity_type="migration", entity_id="broadcast_recordings",
                                      action="create", details="Создан архив эфиров.", created_at=now_utc_iso())

    def _ensure_seed_broadcast(self, conn: sqlite3.Connection) -> None:
        """Гарантирует наличие единственной записи настроек эфира/ВКС без перезаписи правок."""
        row = conn.execute("SELECT 1 FROM broadcast_config WHERE id = 1").fetchone()
        if row is not None:
            return
        conn.execute(
            """
            INSERT INTO broadcast_config (
                id, status, title, speaker, scheduled_at, summary,
                stream_url, platform_label, questions_open, updated_at
            )
            VALUES (1, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                DEFAULT_BROADCAST["status"],
                DEFAULT_BROADCAST["title"],
                DEFAULT_BROADCAST["speaker"],
                DEFAULT_BROADCAST["scheduled_at"],
                DEFAULT_BROADCAST["summary"],
                DEFAULT_BROADCAST["stream_url"],
                DEFAULT_BROADCAST["platform_label"],
                DEFAULT_BROADCAST["questions_open"],
                SEED_UPDATED_AT,
            ),
        )
        done = conn.execute(
            "SELECT 1 FROM audit_log WHERE entity_type = 'migration' AND entity_id = ? LIMIT 1",
            (BROADCAST_MIGRATION_ID,),
        ).fetchone()
        if done is None:
            self._write_audit(
                conn,
                actor="system",
                entity_type="migration",
                entity_id=BROADCAST_MIGRATION_ID,
                action="seed",
                details="Инициализация блока прямых эфиров и видеоконференций.",
                created_at=IMPORT_16_UPDATED_AT,
            )

    def _ensure_seed_guides(self, conn: sqlite3.Connection) -> None:
        """Однократно заполняет стартовые 6 карточек гида без перезаписи правок CMS."""
        done = conn.execute(
            """
            SELECT 1 FROM audit_log
            WHERE entity_type = 'migration' AND entity_id = ?
            LIMIT 1
            """,
            (GUIDES_MIGRATION_ID,),
        ).fetchone()
        if done is not None:
            return
        existing = conn.execute("SELECT COUNT(*) FROM guides").fetchone()[0]
        added = 0
        if existing == 0:
            for item in SEED_GUIDES:
                conn.execute(
                    """
                    INSERT INTO guides (
                        locality, title, spot, summary, note, hero_hint,
                        photo, photo_alt, is_primary, published, sort_order, updated_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 1, ?, ?)
                    """,
                    (
                        item["locality"],
                        item["title"],
                        item["spot"],
                        item["summary"],
                        item["note"],
                        item["hero_hint"],
                        item["photo"],
                        item["photo_alt"],
                        item["is_primary"],
                        item["sort_order"],
                        SEED_UPDATED_AT,
                    ),
                )
                added += 1
        self._write_audit(
            conn,
            actor="system",
            entity_type="migration",
            entity_id=GUIDES_MIGRATION_ID,
            action="seed",
            details=f"Инициализация карточек гида по округу (добавлено записей: {added}).",
            created_at=IMPORT_16_UPDATED_AT,
        )

    def _ensure_guide_photos_2026_12_17(self, conn: sqlite3.Connection) -> None:
        """Однократно заполняет пустые фото основных карточек гида (Краснолесье, Ясная Поляна, Чистые Пруды)."""
        done = conn.execute(
            """
            SELECT 1 FROM audit_log
            WHERE entity_type = 'migration' AND entity_id = ?
            LIMIT 1
            """,
            (GUIDE_PHOTOS_MIGRATION_ID,),
        ).fetchone()
        if done is not None:
            return
        now = now_utc_iso()
        updated = 0
        for item in SEED_GUIDES:
            if item["locality"] not in ("Краснолесье", "Ясная Поляна", "Чистые Пруды"):
                continue
            cur = conn.execute(
                """
                UPDATE guides
                SET photo = ?, photo_alt = ?, updated_at = ?
                WHERE locality = ? AND is_primary = 1 AND trim(photo) = ''
                """,
                (item["photo"], item["photo_alt"], now, item["locality"]),
            )
            updated += cur.rowcount
        self._write_audit(
            conn,
            actor="system",
            entity_type="migration",
            entity_id=GUIDE_PHOTOS_MIGRATION_ID,
            action="update",
            details=f"Добавлены реальные фото основных карточек гида (обновлено записей: {updated}).",
            created_at=now,
        )

    def _ensure_import_16_publications(self, conn: sqlite3.Connection) -> None:
        """Однократно добавляет 5 публикаций из docs/IMPORT-16.md без перезаписи правок CMS."""
        done = conn.execute(
            """
            SELECT 1 FROM audit_log
            WHERE entity_type = 'migration' AND entity_id = ?
            LIMIT 1
            """,
            (IMPORT_16_MIGRATION_ID,),
        ).fetchone()
        if done is not None:
            return
        added = 0
        for pub in SEED_PUBLICATIONS:
            if pub["id"] not in IMPORT_16_PUB_IDS:
                continue
            cur = conn.execute(
                """
                INSERT OR IGNORE INTO publications (
                    id, pub_date, category, title, summary,
                    keywords, valid_until, published, sort_order, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    pub["id"],
                    pub["pub_date"],
                    pub["category"],
                    pub["title"],
                    pub["summary"],
                    pub["keywords"],
                    pub["valid_until"],
                    pub["published"],
                    pub["sort_order"],
                    IMPORT_16_UPDATED_AT,
                ),
            )
            if cur.rowcount and cur.rowcount > 0:
                added += 1
        self._write_audit(
            conn,
            actor="system",
            entity_type="migration",
            entity_id=IMPORT_16_MIGRATION_ID,
            action="seed",
            details=f"Импорт публикаций из docs/IMPORT-16.md (добавлено записей: {added}).",
            created_at=IMPORT_16_UPDATED_AT,
        )

    def _ensure_documents(self, conn: sqlite3.Connection) -> None:
        """Дополняет существующий каталог, сохраняя правки сотрудников."""
        conn.executemany(
            """
            INSERT INTO documents (
                num, title, doc_date, summary, source_url,
                pdf_path, pdf_size, pdf_pages, pub_date,
                verified_pages, limit_note, department_id, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(num) DO NOTHING
            """,
            [
                (
                    doc["num"],
                    doc["title"],
                    doc["doc_date"],
                    doc["summary"],
                    doc["source_url"],
                    doc["pdf_path"],
                    doc["pdf_size"],
                    doc["pdf_pages"],
                    doc["pub_date"],
                    doc["verified_pages"],
                    doc["limit_note"],
                    doc["department_id"],
                    SEED_UPDATED_AT,
                )
                for doc in SEED_DOCUMENTS
            ],
        )

    def _seed_initial_data(self, conn: sqlite3.Connection) -> None:
        conn.executemany(
            """
            INSERT INTO departments (id, name, phone, keys, meta, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            [
                (dept_id, name, phone, keys, meta, SEED_UPDATED_AT)
                for dept_id, name, phone, keys, meta in SEED_DEPARTMENTS
            ],
        )

        conn.executemany(
            """
            INSERT INTO publications (
                id, pub_date, category, title, summary,
                keywords, valid_until, published, sort_order, updated_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            [
                (
                    pub["id"],
                    pub["pub_date"],
                    pub["category"],
                    pub["title"],
                    pub["summary"],
                    pub["keywords"],
                    pub["valid_until"],
                    pub["published"],
                    pub["sort_order"],
                    SEED_UPDATED_AT,
                )
                for pub in SEED_PUBLICATIONS
            ],
        )

        for ticket in SEED_TICKETS:
            token = secrets.token_urlsafe(12)
            conn.execute(
                """
                INSERT INTO tickets (
                    id, track_token, idempotency_key, text, locality,
                    status, topic, department_id, routing_reason,
                    linked_to_id, staff_note, public_reply, is_demo,
                    created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    ticket["id"],
                    token,
                    None,
                    ticket["text"],
                    ticket["locality"],
                    ticket["status"],
                    ticket["topic"],
                    ticket["department_id"],
                    ticket["routing_reason"],
                    ticket["linked_to_id"],
                    ticket["staff_note"],
                    ticket["public_reply"],
                    ticket["is_demo"],
                    ticket["created_at"],
                    ticket["updated_at"],
                ),
            )
            conn.execute(
                """
                INSERT INTO ticket_history (ticket_id, actor, action, details, created_at)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    ticket["id"],
                    "system",
                    "created",
                    f"Учебная заявка добавлена ({ticket['locality']}). Тема: «{ticket['topic']}».",
                    ticket["created_at"],
                ),
            )
            if ticket["status"] == "in_progress":
                conn.execute(
                    """
                    INSERT INTO ticket_history (ticket_id, actor, action, details, created_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (
                        ticket["id"],
                        "staff",
                        "update",
                        "Статус: new → in_progress. Заявка взята в работу отделом ЖКХ.",
                        ticket["updated_at"],
                    ),
                )

        conn.execute(
            """
            INSERT INTO audit_log (actor, entity_type, entity_id, action, details, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                "system",
                "database",
                "seed",
                "init",
                "Инициализация БД сверенными данными (9 отделов, 3 постановления, 11 публикаций, 2 учебные заявки).",
                SEED_UPDATED_AT,
            ),
        )

    def health_check(self) -> bool:
        with self.connect() as conn:
            row = conn.execute("SELECT 1").fetchone()
            return row is not None and row[0] == 1

    # ------------------------------------------------------------------
    # Сериализация записей
    # ------------------------------------------------------------------

    @staticmethod
    def _serialize_department(row: sqlite3.Row) -> dict[str, Any]:
        phone_formatted, tel_href = format_phone(row["phone"])
        return {
            "id": int(row["id"]),
            "name": row["name"],
            "phone": row["phone"],
            "phoneFormatted": phone_formatted,
            "telHref": tel_href,
            "keys": row["keys"],
            "meta": row["meta"],
            "updatedAt": row["updated_at"],
        }

    @staticmethod
    def _serialize_document(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "num": row["num"],
            "title": row["title"],
            "docDate": row["doc_date"],
            "summary": row["summary"],
            "sourceUrl": row["source_url"],
            "pdfPath": row["pdf_path"],
            "pdfSize": row["pdf_size"],
            "pdfPages": row["pdf_pages"],
            "pubDate": row["pub_date"],
            "verifiedPages": row["verified_pages"],
            "limitNote": row["limit_note"],
            "departmentId": row["department_id"],
            "updatedAt": row["updated_at"],
        }

    @staticmethod
    def _serialize_publication(row: sqlite3.Row, today_iso: str | None = None) -> dict[str, Any]:
        today = today_iso or today_utc_iso()
        valid_until = row["valid_until"]
        expired = bool(valid_until and today > str(valid_until))
        return {
            "id": row["id"],
            "pubDate": row["pub_date"],
            "category": row["category"],
            "title": row["title"],
            "summary": row["summary"],
            "keywords": row["keywords"],
            "validUntil": valid_until,
            "expired": expired,
            "published": bool(row["published"]),
            "sortOrder": int(row["sort_order"]),
            "updatedAt": row["updated_at"],
        }

    @staticmethod
    def _serialize_guide(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": int(row["id"]),
            "locality": row["locality"],
            "title": row["title"],
            "spot": row["spot"],
            "summary": row["summary"],
            "note": row["note"],
            "heroHint": row["hero_hint"],
            "photo": row["photo"],
            "photoAlt": row["photo_alt"],
            "isPrimary": bool(row["is_primary"]),
            "published": bool(row["published"]),
            "sortOrder": int(row["sort_order"]),
            "updatedAt": row["updated_at"],
        }

    @staticmethod
    def _serialize_broadcast(row: sqlite3.Row | None) -> dict[str, Any]:
        if row is None:
            return {
                "status": DEFAULT_BROADCAST["status"],
                "title": DEFAULT_BROADCAST["title"],
                "speaker": DEFAULT_BROADCAST["speaker"],
                "scheduledAt": DEFAULT_BROADCAST["scheduled_at"],
                "summary": DEFAULT_BROADCAST["summary"],
                "streamUrl": DEFAULT_BROADCAST["stream_url"],
                "platformLabel": DEFAULT_BROADCAST["platform_label"],
                "questionsOpen": False,
                "updatedAt": SEED_UPDATED_AT,
            }
        return {
            "status": row["status"],
            "title": row["title"],
            "speaker": row["speaker"],
            "scheduledAt": row["scheduled_at"],
            "summary": row["summary"],
            "streamUrl": row["stream_url"],
            "platformLabel": row["platform_label"],
            "questionsOpen": accepts_questions(row),
            "updatedAt": row["updated_at"],
        }

    @staticmethod
    def _serialize_broadcast_comment(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": int(row["id"]),
            "authorName": row["author_name"],
            "locality": row["locality"],
            "body": row["body"],
            "isStaff": bool(row["is_staff"]),
            "status": row["status"],
            "createdAt": row["created_at"],
        }

    @staticmethod
    def _serialize_broadcast_question(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": int(row["id"]),
            "authorName": row["author_name"],
            "locality": row["locality"],
            "question": row["question"],
            "status": row["status"],
            "createdAt": row["created_at"],
        }

    @staticmethod
    def _serialize_audit_entry(row: sqlite3.Row) -> dict[str, Any]:
        return {
            "id": int(row["id"]),
            "actor": row["actor"],
            "entityType": row["entity_type"],
            "entityId": row["entity_id"],
            "action": row["action"],
            "details": row["details"],
            "createdAt": row["created_at"],
        }

    @staticmethod
    def _write_audit(
        conn: sqlite3.Connection,
        actor: str,
        entity_type: str,
        entity_id: str,
        action: str,
        details: str,
        created_at: str | None = None,
    ) -> None:
        conn.execute(
            """
            INSERT INTO audit_log (actor, entity_type, entity_id, action, details, created_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (actor, entity_type, entity_id, action, details, created_at or now_utc_iso()),
        )

    # ------------------------------------------------------------------
    # Публичный каталог
    # ------------------------------------------------------------------

    def get_catalog(self) -> dict[str, Any]:
        today = today_utc_iso()
        with self.connect() as conn:
            dept_rows = conn.execute("SELECT * FROM departments ORDER BY id ASC").fetchall()
            doc_rows = conn.execute(
                "SELECT * FROM documents ORDER BY CAST(num AS INTEGER) DESC, num DESC"
            ).fetchall()
            pub_rows = conn.execute(
                """
                SELECT * FROM publications
                WHERE published = 1
                ORDER BY sort_order ASC, updated_at DESC, CAST(id AS INTEGER) DESC, id DESC
                """
            ).fetchall()
            guide_rows = conn.execute(
                """
                SELECT * FROM guides
                WHERE published = 1
                ORDER BY is_primary DESC, sort_order ASC, id ASC
                """
            ).fetchall()
            bcast_row = conn.execute("SELECT * FROM broadcast_config WHERE id = 1").fetchone()

        pub_rows.sort(
            key=lambda r: (
                -parse_display_date(r["pub_date"]),
                int(r["sort_order"]),
                -(int(str(r["id"])) if str(r["id"]).isdigit() else 0),
                str(r["id"]),
            )
        )
        departments = [self._serialize_department(r) for r in dept_rows]
        documents = [self._serialize_document(r) for r in doc_rows]
        publications = [self._serialize_publication(r, today) for r in pub_rows]
        guides = [self._serialize_guide(r) for r in guide_rows]
        broadcast = self._serialize_broadcast(bcast_row)

        all_timestamps = (
            [d["updatedAt"] for d in departments]
            + [d["updatedAt"] for d in documents]
            + [p["updatedAt"] for p in publications]
            + [g["updatedAt"] for g in guides]
            + [broadcast["updatedAt"]]
        )
        updated_at = max(all_timestamps) if all_timestamps else SEED_UPDATED_AT
        return {
            "departments": departments,
            "documents": documents,
            "publications": publications,
            "guides": guides,
            "broadcast": broadcast,
            "updatedAt": updated_at,
        }

    # ------------------------------------------------------------------
    # Заявки граждан (публичный приём и проверка статуса по токену)
    # ------------------------------------------------------------------

    def _resolve_duplicate_root(self, conn: sqlite3.Connection, ticket_id: str) -> str:
        """Возвращает корневую (основную) заявку в цепочке дублей с защитой от циклов."""
        cur = ticket_id
        seen: set[str] = set()
        while cur and cur not in seen:
            seen.add(cur)
            row = conn.execute(
                "SELECT linked_to_id FROM tickets WHERE id = ?",
                (cur,),
            ).fetchone()
            if row is None or not row["linked_to_id"]:
                return cur
            parent = str(row["linked_to_id"]).strip()
            if not parent or parent in seen:
                return cur
            cur = parent
        return cur

    def _collect_duplicate_descendants(self, conn: sqlite3.Connection, ticket_id: str) -> list[str]:
        """Возвращает все заявки, прямо или транзитивно привязанные к ticket_id (без самой ticket_id)."""
        result: list[str] = []
        seen: set[str] = {ticket_id}
        queue: list[str] = [ticket_id]
        while queue:
            parent = queue.pop(0)
            rows = conn.execute(
                "SELECT id FROM tickets WHERE linked_to_id = ? ORDER BY created_at ASC, id ASC",
                (parent,),
            ).fetchall()
            for r in rows:
                cid = str(r["id"])
                if cid not in seen:
                    seen.add(cid)
                    result.append(cid)
                    queue.append(cid)
        return result

    def _find_duplicate_candidate(
        self,
        conn: sqlite3.Connection,
        locality: str,
        topic: str,
        exclude_id: str | None = None,
    ) -> str | None:
        target_loc = normalize_locality(locality)
        rows = conn.execute(
            """
            SELECT id, locality FROM tickets
            WHERE status IN ('new', 'in_progress') AND linked_to_id IS NULL AND topic = ?
            ORDER BY created_at ASC, id ASC
            """,
            (topic,),
        ).fetchall()
        for row in rows:
            if exclude_id and row["id"] == exclude_id:
                continue
            if normalize_locality(row["locality"]) == target_loc:
                return str(row["id"])
        return None

    def _next_ticket_id(self, conn: sqlite3.Connection) -> str:
        year = datetime.now(timezone.utc).year
        prefix = f"УЧ-{year}-"
        rows = conn.execute(
            """SELECT id FROM tickets WHERE id LIKE ?
               UNION ALL SELECT entity_id FROM audit_log
               WHERE entity_type='ticket' AND action='delete' AND entity_id LIKE ?""",
            (prefix + "%", prefix + "%"),
        ).fetchall()
        max_seq = 0
        for row in rows:
            suffix = str(row["id"])[len(prefix):]
            if suffix.isdigit():
                max_seq = max(max_seq, int(suffix))
        return f"{prefix}{max_seq + 1:04d}"

    def _get_department_dict(
        self, conn: sqlite3.Connection, department_id: int | None
    ) -> dict[str, Any] | None:
        if department_id is None:
            return None
        row = conn.execute(
            "SELECT * FROM departments WHERE id = ?",
            (department_id,),
        ).fetchone()
        return self._serialize_department(row) if row else None

    @staticmethod
    def _serialize_attachment_meta(
        row: sqlite3.Row,
        *,
        is_admin: bool,
        track_token: str | None = None,
    ) -> dict[str, Any]:
        att_id = int(row["id"])
        if is_admin:
            url = f"/api/admin/attachments/{att_id}"
        else:
            tid_enc = quote(str(row["ticket_id"]), safe="")
            tok_enc = quote(str(track_token or ""), safe="")
            url = f"/api/reports/{tid_enc}/attachments/{att_id}?token={tok_enc}"
        return {
            "id": att_id,
            "kind": row["kind"],
            "filename": row["filename"],
            "mimeType": row["mime_type"],
            "sizeBytes": int(row["size_bytes"]),
            "originalSizeBytes": (
                int(row["original_size_bytes"]) if row["original_size_bytes"] is not None else None
            ),
            "exifStripped": bool(row["exif_stripped"]),
            "durationSec": int(row["duration_sec"]) if row["duration_sec"] is not None else None,
            "transcript": str(row["transcript"] or "") if "transcript" in row.keys() else "",
            "url": url,
            "createdAt": row["created_at"],
        }

    def _load_admin_attachments_map(
        self,
        conn: sqlite3.Connection,
        ticket_id: str | None = None,
    ) -> dict[str, list[dict[str, Any]]]:
        if ticket_id is not None:
            rows = conn.execute(
                """
                SELECT id, ticket_id, kind, filename, mime_type, size_bytes,
                       original_size_bytes, exif_stripped, duration_sec, transcript, created_at
                FROM ticket_attachments
                WHERE ticket_id = ?
                ORDER BY id ASC
                """,
                (ticket_id,),
            ).fetchall()
        else:
            rows = conn.execute(
                """
                SELECT id, ticket_id, kind, filename, mime_type, size_bytes,
                       original_size_bytes, exif_stripped, duration_sec, transcript, created_at
                FROM ticket_attachments
                ORDER BY id ASC
                """
            ).fetchall()
        result: dict[str, list[dict[str, Any]]] = {}
        for r in rows:
            result.setdefault(r["ticket_id"], []).append(
                self._serialize_attachment_meta(r, is_admin=True)
            )
        return result

    def create_report(
        self,
        *,
        text: str,
        locality: str | None = None,
        location: dict | None = None,
        idempotency_key: str | None = None,
        auth_stub: str | None = None,
        form_session: str = "",
        media_fingerprint: str = "",
    ) -> tuple[dict[str, Any], bool]:
        """Создаёт учебную заявку или возвращает существующую при повторе idempotencyKey.

        Возвращает `(payload, created)` где `created=True` → HTTP 201, `False` → HTTP 200.
        """
        if not isinstance(text, str):
            raise ValidationError("Поле text должно быть строкой.")
        clean_text = re.sub(r"\s+", " ", text).strip()
        if len(clean_text) < 5 or len(clean_text) > 2000:
            raise ValidationError("Текст обращения должен содержать от 5 до 2000 символов.")

        lat = lon = None
        if location is not None:
            if not isinstance(location, dict):
                raise ValidationError("Ожидались координаты места.")
            lat, lon = location.get("lat"), location.get("lon")
            if not all(type(n) in (float, int) and -limit <= n <= limit
                       for n, limit in ((lat, 90), (lon, 180))):
                raise ValidationError("Проверьте широту и долготу.")
            lat, lon = round(lat, 6), round(lon, 6)
        clean_locality = "Весь округ"
        if locality is not None:
            if not isinstance(locality, str):
                raise ValidationError("Поле locality должно быть строкой.")
            trimmed_loc = re.sub(r"\s+", " ", locality).strip()
            if len(trimmed_loc) > 120:
                raise ValidationError("Название населённого пункта не должно превышать 120 символов.")
            if trimmed_loc:
                clean_locality = trimmed_loc

        clean_idem: str | None = None
        if idempotency_key is not None:
            if not isinstance(idempotency_key, str):
                raise ValidationError("Поле idempotencyKey должно быть строкой.")
            trimmed_idem = idempotency_key.strip()
            if len(trimmed_idem) > 128:
                raise ValidationError("Поле idempotencyKey не должно превышать 128 символов.")
            if trimmed_idem:
                clean_idem = trimmed_idem

        clean_auth_stub = ""
        if auth_stub is not None:
            if not isinstance(auth_stub, str):
                raise ValidationError("Поле authStub должно быть строкой.")
            clean_auth_stub = auth_stub.strip()
            if clean_auth_stub not in VALID_AUTH_STUBS:
                raise ValidationError("Недопустимое значение поля authStub.")

        demo_notice = (
            "Учебная заявка сохранена в локальной базе прототипа "
            "(без отправки в официальную приёмную и без реальных ПДн). "
            "Сохраните номер заявки и код для проверки статуса."
        )

        with self._lock, self.connect() as conn:
            if clean_idem is not None:
                existing = conn.execute(
                    "SELECT * FROM tickets WHERE idempotency_key = ?",
                    (clean_idem,),
                ).fetchone()
                if existing is not None:
                    dept = self._get_department_dict(conn, existing["department_id"])
                    dup_id = self._find_duplicate_candidate(
                        conn,
                        existing["locality"],
                        existing["topic"],
                        exclude_id=existing["id"],
                    )
                    return (
                        {
                            "id": existing["id"],
                            "trackToken": existing["track_token"],
                            "status": existing["status"],
                            "topic": existing["topic"],
                            "locality": existing["locality"],
                            "departmentId": existing["department_id"],
                            "department": dept,
                            "routingReason": existing["routing_reason"],
                            "duplicateCandidateId": dup_id,
                            "authStub": existing["auth_stub"],
                            "authStubLabel": AUTH_STUB_LABELS.get(existing["auth_stub"], ""),
                            "demoNotice": demo_notice,
                            "idempotentReplay": True,
                            "createdAt": existing["created_at"],
                            "updatedAt": existing["updated_at"],
                        },
                        False,
                    )

            # Compare only submissions from this browser. A retry of the same
            # idempotency key already returned above, including after a failed upload.
            fingerprint = None
            if form_session:
                if not isinstance(media_fingerprint, str) or not re.fullmatch(r"(?:[a-f0-9]{64})?", media_fingerprint):
                    raise ValidationError("Некорректный идентификатор вложений.")
                parts = (form_session, clean_text.casefold().rstrip(" .!?"), clean_locality.casefold(),
                         lat, lon, media_fingerprint)
                fingerprint = hashlib.sha256(repr(parts).encode("utf-8")).digest()
                stamp = time.monotonic()
                while self._recent_reports:
                    first = next(iter(self._recent_reports))
                    if self._recent_reports[first] > stamp - 60 and len(self._recent_reports) < 4096:
                        break
                    del self._recent_reports[first]
                if fingerprint in self._recent_reports:
                    raise ConflictError("Такое обращение уже принято. Проверьте список в личном кабинете.")

            routed = route_report(clean_text)
            topic = routed["topic"]
            department_id = routed["department_id"]
            routing_reason = routed["routing_reason"]

            duplicate_candidate_id = self._find_duplicate_candidate(conn, clean_locality, topic)
            ticket_id = self._next_ticket_id(conn)
            track_token = secrets.token_urlsafe(12)
            now = now_utc_iso()

            conn.execute(
                """
                INSERT INTO tickets (
                    id, track_token, idempotency_key, text, locality,
                    status, topic, department_id, routing_reason,
                    linked_to_id, staff_note, public_reply, auth_stub, is_demo,
                    latitude, longitude, created_at, updated_at
                )
                VALUES (?, ?, ?, ?, ?, 'new', ?, ?, ?, NULL, '', '', ?, 1, ?, ?, ?, ?)
                """,
                (
                    ticket_id,
                    track_token,
                    clean_idem,
                    clean_text,
                    clean_locality,
                    topic,
                    department_id,
                    routing_reason,
                    clean_auth_stub,
                    lat, lon,
                    now,
                    now,
                ),
            )
            auth_label = AUTH_STUB_LABELS.get(clean_auth_stub, "")
            auth_note = f" Вход: {auth_label}." if clean_auth_stub else ""
            history_details = (
                f"Создана учебная заявка ({clean_locality}).{auth_note} "
                f"Тема: «{topic}». {routing_reason}"
            )
            conn.execute(
                """
                INSERT INTO ticket_history (ticket_id, actor, action, details, created_at)
                VALUES (?, 'resident', 'created', ?, ?)
                """,
                (ticket_id, history_details, now),
            )
            dept = self._get_department_dict(conn, department_id)
            if fingerprint is not None:
                conn.commit()
                self._recent_reports[fingerprint] = stamp

        return (
            {
                "id": ticket_id,
                "trackToken": track_token,
                "status": "new",
                "topic": topic,
                "locality": clean_locality,
                "departmentId": department_id,
                "department": dept,
                "routingReason": routing_reason,
                "duplicateCandidateId": duplicate_candidate_id,
                "authStub": clean_auth_stub,
                "authStubLabel": auth_label,
                "demoNotice": demo_notice,
                "createdAt": now,
                "updatedAt": now,
            },
            True,
        )

    def add_report_attachment(
        self,
        ticket_id: str,
        track_token: str | None,
        *,
        kind: Any,
        filename: Any,
        mime_type: Any,
        data_b64: Any,
        original_size_bytes: Any = None,
        exif_stripped: Any = False,
        duration_sec: Any = None,
        transcript: Any = None,
        idempotency_key: str | None = None,
    ) -> tuple[dict[str, Any], bool]:
        """Добавляет закодированное вложение (фото, видео, кадр или голосовое) к учебной заявке.

        Возвращает `(meta, created)`, где `created=True` → HTTP 201, `False` → HTTP 200.
        """
        provided = track_token.strip() if isinstance(track_token, str) else ""
        clean_idem: str | None = None

        # Быстрая предварительная проверка до декодирования/кодирования base64
        with self.connect() as conn:
            ticket = conn.execute(
                "SELECT id, track_token, status FROM tickets WHERE id = ?",
                (ticket_id,),
            ).fetchone()
            if ticket is None:
                raise NotFoundError(f"Заявка {ticket_id} не найдена.")
            expected = str(ticket["track_token"])
            if not provided or not hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8")):
                raise PermissionError("Неверный код доступа к заявке.")
            if ticket["status"] in ("resolved", "linked", "archived"):
                raise ValidationError("Нельзя добавлять вложения к закрытой или связанной заявке.")
            if idempotency_key is not None:
                if not isinstance(idempotency_key, str):
                    raise ValidationError("Поле idempotencyKey должно быть строкой.")
                trimmed_idem = idempotency_key.strip()
                if len(trimmed_idem) > 128:
                    raise ValidationError("Поле idempotencyKey не должно превышать 128 символов.")
                if trimmed_idem:
                    clean_idem = trimmed_idem
            if clean_idem is not None:
                existing = conn.execute(
                    """
                    SELECT id, ticket_id, kind, filename, mime_type, size_bytes,
                           original_size_bytes, exif_stripped, duration_sec, transcript, created_at
                    FROM ticket_attachments
                    WHERE ticket_id = ? AND idempotency_key = ?
                    """,
                    (ticket_id, clean_idem),
                ).fetchone()
                if existing is not None:
                    return (
                        self._serialize_attachment_meta(existing, is_admin=False, track_token=provided),
                        False,
                    )
            count = conn.execute(
                "SELECT COUNT(*) FROM ticket_attachments WHERE ticket_id = ?",
                (ticket_id,),
            ).fetchone()[0]
            if kind == "video" and conn.execute(
                "SELECT 1 FROM ticket_attachments WHERE ticket_id=? AND kind='video'", (ticket_id,)
            ).fetchone():
                raise ValidationError("Видео уже прикреплено.")
            if count >= MAX_ATTACHMENTS_PER_TICKET:
                raise ValidationError(
                    f"К одной учебной заявке можно прикрепить не более {MAX_ATTACHMENTS_PER_TICKET} файлов."
                )

        if not isinstance(kind, str) or kind not in VALID_ATTACHMENT_KINDS:
            raise ValidationError("Допустимые типы вложений: photo, video_frame, audio, video.")
        clean_mime = _normalize_mime(mime_type)
        allowed = {"audio": ALLOWED_AUDIO_MIMES, "video": ALLOWED_VIDEO_MIMES}.get(kind, ALLOWED_IMAGE_MIMES)
        limit = MAX_VIDEO_BYTES if kind == "video" else MAX_ATTACHMENT_BYTES
        limit_text = "10 МБ" if kind == "video" else "800 КБ"
        if clean_mime not in allowed:
            raise ValidationError(
                f"Недопустимый формат файла ({clean_mime or 'не указан'}). "
                f"Разрешены: {', '.join(allowed)}."
            )
        if not isinstance(data_b64, str) or not data_b64.strip():
            raise ValidationError("Отсутствуют данные файла (dataBase64).")
        payload_b64 = data_b64.strip()
        if payload_b64.startswith("data:"):
            comma = payload_b64.find(",")
            if comma < 0:
                raise ValidationError("Некорректный формат data URL.")
            payload_b64 = payload_b64[comma + 1 :]
        if len(payload_b64) > (limit * 4 // 3) + 16:
            raise ValidationError(f"Размер файла превышает допустимый лимит {limit_text}.")
        try:
            raw_bytes = base64.b64decode(payload_b64, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ValidationError("Некорректная кодировка base64.") from exc
        if len(raw_bytes) == 0 or len(raw_bytes) > limit:
            raise ValidationError(f"Размер файла должен быть от 1 байта до {limit_text}.")
        if not _check_magic_bytes(clean_mime, raw_bytes):
            raise ValidationError("Содержимое файла не соответствует заявленному формату.")

        clean_orig: int | None = None
        if original_size_bytes is not None and not isinstance(original_size_bytes, bool):
            try:
                orig_float = float(original_size_bytes)
                if math.isfinite(orig_float):
                    val = int(original_size_bytes)
                    if 0 < val <= 100 * 1024 * 1024:
                        clean_orig = val
            except (TypeError, ValueError, OverflowError):
                pass
        clean_dur: int | None = None
        if duration_sec is not None and not isinstance(duration_sec, bool):
            try:
                dur_float = float(duration_sec)
                if math.isfinite(dur_float):
                    val = int(round(dur_float))
                    if 0 <= val <= 300:
                        clean_dur = val
            except (TypeError, ValueError, OverflowError):
                pass
        clean_exif = 1 if (exif_stripped and kind in ("photo", "video_frame")) else 0
        clean_name = _safe_display_filename(filename, kind, clean_mime)
        canonical_b64 = base64.b64encode(raw_bytes).decode("ascii")
        now = now_utc_iso()

        with self._lock, self.connect() as conn:
            ticket = conn.execute(
                "SELECT id, track_token, status FROM tickets WHERE id = ?",
                (ticket_id,),
            ).fetchone()
            if ticket is None:
                raise NotFoundError(f"Заявка {ticket_id} не найдена.")
            expected = str(ticket["track_token"])
            if not provided or not hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8")):
                raise PermissionError("Неверный код доступа к заявке.")
            if ticket["status"] in ("resolved", "linked", "archived"):
                raise ValidationError("Нельзя добавлять вложения к закрытой или связанной заявке.")
            if clean_idem is not None:
                existing = conn.execute(
                    """
                    SELECT id, ticket_id, kind, filename, mime_type, size_bytes,
                           original_size_bytes, exif_stripped, duration_sec, transcript, created_at
                    FROM ticket_attachments
                    WHERE ticket_id = ? AND idempotency_key = ?
                    """,
                    (ticket_id, clean_idem),
                ).fetchone()
                if existing is not None:
                    return (
                        self._serialize_attachment_meta(existing, is_admin=False, track_token=provided),
                        False,
                    )
            count = conn.execute(
                "SELECT COUNT(*) FROM ticket_attachments WHERE ticket_id = ?",
                (ticket_id,),
            ).fetchone()[0]
            if kind == "video" and conn.execute(
                "SELECT 1 FROM ticket_attachments WHERE ticket_id=? AND kind='video'", (ticket_id,)
            ).fetchone():
                raise ValidationError("Видео уже прикреплено.")
            if count >= MAX_ATTACHMENTS_PER_TICKET:
                raise ValidationError(
                    f"К одной учебной заявке можно прикрепить не более {MAX_ATTACHMENTS_PER_TICKET} файлов."
                )
            clean_transcript = ""
            if kind == "audio" and isinstance(transcript, str):
                clean_transcript = re.sub(r"\s+", " ", transcript).strip()[:4000]
            try:
                cur = conn.execute(
                    """
                    INSERT INTO ticket_attachments (
                        ticket_id, idempotency_key, kind, filename, mime_type, size_bytes,
                        original_size_bytes, exif_stripped, duration_sec, transcript, data_b64, created_at
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        ticket_id,
                        clean_idem,
                        kind,
                        clean_name,
                        clean_mime,
                        len(raw_bytes),
                        clean_orig,
                        clean_exif,
                        clean_dur,
                        clean_transcript,
                        canonical_b64,
                        now,
                    ),
                )
            except sqlite3.IntegrityError:
                if clean_idem is not None:
                    existing = conn.execute(
                        """
                        SELECT id, ticket_id, kind, filename, mime_type, size_bytes,
                               original_size_bytes, exif_stripped, duration_sec, transcript, created_at
                        FROM ticket_attachments
                        WHERE ticket_id = ? AND idempotency_key = ?
                        """,
                        (ticket_id, clean_idem),
                    ).fetchone()
                    if existing is not None:
                        return (
                            self._serialize_attachment_meta(existing, is_admin=False, track_token=provided),
                            False,
                        )
                raise
            att_id = int(cur.lastrowid)
            kind_label = {"photo": "фото", "video_frame": "кадр из видео", "audio": "голосовое", "video": "видео"}[kind]
            size_kb = max(1, round(len(raw_bytes) / 1024))
            details = f"Добавлено вложение ({kind_label}): {clean_name} ({size_kb} КБ)."
            if clean_exif:
                details += " Перекодировано, EXIF удалён."
            conn.execute(
                """
                INSERT INTO ticket_history (ticket_id, actor, action, details, created_at)
                VALUES (?, 'resident', 'attachment_added', ?, ?)
                """,
                (ticket_id, details, now),
            )
            conn.execute(
                "UPDATE tickets SET updated_at = ? WHERE id = ?",
                (now, ticket_id),
            )
            row = conn.execute(
                """
                SELECT id, ticket_id, kind, filename, mime_type, size_bytes,
                       original_size_bytes, exif_stripped, duration_sec, transcript, created_at
                FROM ticket_attachments WHERE id = ?
                """,
                (att_id,),
            ).fetchone()

        return self._serialize_attachment_meta(row, is_admin=False, track_token=provided), True

    @staticmethod
    def decode_and_validate_audio_b64(mime_type: Any, data_b64: Any) -> tuple[bytes, str]:
        """Проверяет MIME, размер, base64 и magic bytes аудиофайла перед локальной STT."""
        clean_mime = _normalize_mime(mime_type)
        if clean_mime not in ALLOWED_AUDIO_MIMES:
            raise ValidationError(
                f"Недопустимый формат аудио ({clean_mime or 'не указан'}). "
                f"Разрешены: {', '.join(ALLOWED_AUDIO_MIMES)}."
            )
        if not isinstance(data_b64, str) or not data_b64.strip():
            raise ValidationError("Отсутствуют данные аудиофайла (dataBase64).")
        payload_b64 = data_b64.strip()
        if payload_b64.startswith("data:"):
            comma = payload_b64.find(",")
            if comma < 0:
                raise ValidationError("Некорректный формат data URL.")
            payload_b64 = payload_b64[comma + 1 :]
        if len(payload_b64) > (MAX_ATTACHMENT_BYTES * 4 // 3) + 16:
            raise ValidationError("Размер аудиофайла превышает допустимый лимит 800 КБ.")
        try:
            raw_bytes = base64.b64decode(payload_b64, validate=True)
        except (binascii.Error, ValueError) as exc:
            raise ValidationError("Некорректная кодировка base64.") from exc
        if len(raw_bytes) == 0 or len(raw_bytes) > MAX_ATTACHMENT_BYTES:
            raise ValidationError("Размер аудиофайла должен быть от 1 байта до 800 КБ.")
        if not _check_magic_bytes(clean_mime, raw_bytes):
            raise ValidationError("Содержимое аудиофайла не соответствует заявленному формату.")
        return raw_bytes, clean_mime

    def set_attachment_transcript(
        self,
        att_id: int,
        transcript: str,
        *,
        actor: str = "staff",
    ) -> dict[str, Any]:
        """Сохраняет расшифровку аудиовложения и пишет запись в историю и аудит."""
        clean = re.sub(r"\s+", " ", str(transcript or "")).strip()[:4000]
        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            row = conn.execute(
                "SELECT id, ticket_id, kind, filename FROM ticket_attachments WHERE id = ?",
                (att_id,),
            ).fetchone()
            if row is None:
                raise NotFoundError("Вложение не найдено.")
            if row["kind"] != "audio":
                raise ValidationError("Расшифровка доступна только для аудиовложений.")
            conn.execute(
                "UPDATE ticket_attachments SET transcript = ? WHERE id = ?",
                (clean, att_id),
            )
            conn.execute(
                "UPDATE tickets SET updated_at = ? WHERE id = ?",
                (now, row["ticket_id"]),
            )
            conn.execute(
                """
                INSERT INTO ticket_history (ticket_id, actor, action, details, created_at)
                VALUES (?, ?, 'attachment_transcribed', ?, ?)
                """,
                (
                    row["ticket_id"],
                    actor,
                    f"Выполнена локальная расшифровка аудио ({row['filename']}, {len(clean)} симв.).",
                    now,
                ),
            )
            self._write_audit(
                conn,
                actor=actor,
                entity_type="ticket",
                entity_id=row["ticket_id"],
                action="transcribe_audio",
                details=f"Вложение #{att_id} ({row['filename']})",
                created_at=now,
            )
            updated = conn.execute(
                """
                SELECT id, ticket_id, kind, filename, mime_type, size_bytes,
                       original_size_bytes, exif_stripped, duration_sec, transcript, created_at
                FROM ticket_attachments WHERE id = ?
                """,
                (att_id,),
            ).fetchone()
        return self._serialize_attachment_meta(updated, is_admin=True)

    def get_attachment_blob(
        self,
        att_id: int,
        *,
        ticket_id: str | None = None,
        track_token: str | None = None,
        is_admin: bool = False,
    ) -> tuple[bytes, str, str]:
        """Возвращает (raw_bytes, mime_type, ascii_filename) с проверкой прав доступа."""
        with self.connect() as conn:
            row = conn.execute(
                """
                SELECT a.id, a.ticket_id, a.kind, a.mime_type, a.data_b64, t.track_token
                FROM ticket_attachments a
                JOIN tickets t ON t.id = a.ticket_id
                WHERE a.id = ?
                """,
                (att_id,),
            ).fetchone()
            if row is None:
                raise NotFoundError("Вложение не найдено.")
            if not is_admin:
                if ticket_id is None or row["ticket_id"] != ticket_id:
                    raise NotFoundError("Вложение не найдено.")
                provided = (track_token or "").strip()
                expected = str(row["track_token"])
                if not provided or not hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8")):
                    raise PermissionError("Неверный код доступа к вложению.")
            raw_bytes = base64.b64decode(row["data_b64"])
            ascii_name = _ascii_download_filename(int(row["id"]), row["kind"], row["mime_type"])
            return raw_bytes, row["mime_type"], ascii_name

    def check_report_history(self, entries: Any) -> list[bool]:
        """Validate saved ticket/code pairs in one read. Never list any other tickets."""
        if not isinstance(entries, list) or not 1 <= len(entries) <= 20:
            raise ValidationError("Можно проверить от 1 до 20 заявок.")
        results = []
        with self.connect() as conn:
            for item in entries:
                if not isinstance(item, dict) or not all(
                    isinstance(item.get(k), str) and 0 < len(item[k]) <= 128 for k in ("id", "trackToken")
                ):
                    raise ValidationError("Укажите номер и код заявки.")
                row = conn.execute("SELECT track_token FROM tickets WHERE id=?", (item["id"],)).fetchone()
                results.append(bool(row and hmac.compare_digest(
                    row["track_token"].encode(), item["trackToken"].encode()
                )))
        return results

    def get_public_report(self, ticket_id: str, track_token: str | None) -> dict[str, Any]:
        """Возвращает безопасные публичные поля заявки при совпадении trackToken.

        Бросает NotFoundError (404) если заявки нет, PermissionError (403) если токен неверный.
        """
        with self.connect() as conn:
            row = conn.execute(
                "SELECT * FROM tickets WHERE id = ?",
                (ticket_id,),
            ).fetchone()
            if row is None:
                raise NotFoundError(f"Заявка {ticket_id} не найдена.")

            provided = (track_token or "").strip()
            expected = str(row["track_token"])
            if not provided or not hmac.compare_digest(provided.encode("utf-8"), expected.encode("utf-8")):
                raise PermissionError("Неверный код доступа к заявке.")

            dept = self._get_department_dict(conn, row["department_id"])
            hist_rows = conn.execute(
                """
                SELECT action, details, created_at FROM ticket_history
                WHERE ticket_id = ? AND action != 'staff_note_updated'
                ORDER BY id ASC
                """,
                (ticket_id,),
            ).fetchall()
            att_rows = conn.execute(
                """
                SELECT id, ticket_id, kind, filename, mime_type, size_bytes,
                       original_size_bytes, exif_stripped, duration_sec, transcript, created_at
                FROM ticket_attachments
                WHERE ticket_id = ?
                ORDER BY id ASC
                """,
                (ticket_id,),
            ).fetchall()

        return {
            "id": row["id"],
            "status": row["status"],
            "topic": row["topic"],
            "locality": row["locality"],
            "location": ({"lat": row["latitude"], "lon": row["longitude"]}
                         if row["latitude"] is not None else None),
            "departmentId": row["department_id"],
            "department": dept,
            "publicReply": row["public_reply"],
            "linkedToId": row["linked_to_id"],
            "authStub": row["auth_stub"],
            "authStubLabel": AUTH_STUB_LABELS.get(row["auth_stub"], ""),
            "attachments": [
                self._serialize_attachment_meta(a, is_admin=False, track_token=provided)
                for a in att_rows
            ],
            "createdAt": row["created_at"],
            "updatedAt": row["updated_at"],
            "history": [
                {
                    "action": h["action"],
                    "details": h["details"],
                    "createdAt": h["created_at"],
                }
                for h in hist_rows
            ],
        }

    # ------------------------------------------------------------------
    # Сессии администратора
    # ------------------------------------------------------------------

    def create_admin_session(self, role: str = "staff", ttl_hours: int = 24) -> dict[str, str]:
        now_dt = datetime.now(timezone.utc)
        created_at = now_dt.strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        expires_at = (now_dt + timedelta(hours=ttl_hours)).strftime("%Y-%m-%dT%H:%M:%S.%fZ")
        token = secrets.token_urlsafe(32)
        with self._lock, self.connect() as conn:
            conn.execute("DELETE FROM admin_sessions WHERE expires_at <= ?", (created_at,))
            conn.execute(
                """
                INSERT INTO admin_sessions (token, role, created_at, expires_at)
                VALUES (?, ?, ?, ?)
                """,
                (token, role, created_at, expires_at),
            )
            self._write_audit(
                conn,
                actor=role,
                entity_type="session",
                entity_id=token[:8],
                action="login",
                details="Вход сотрудника в локальную CRM/CMS.",
                created_at=created_at,
            )
        return {"token": token, "role": role, "createdAt": created_at, "expiresAt": expires_at}

    def get_admin_session(self, token: str | None) -> dict[str, Any] | None:
        clean = (token or "").strip()
        if not clean:
            return None
        now = now_utc_iso()
        with self.connect() as conn:
            row = conn.execute(
                "SELECT token, role, created_at, expires_at FROM admin_sessions WHERE token = ?",
                (clean,),
            ).fetchone()
            if row is None:
                return None
            if row["expires_at"] <= now:
                conn.execute("DELETE FROM admin_sessions WHERE token = ?", (clean,))
                return None
            return {
                "token": row["token"],
                "role": row["role"],
                "createdAt": row["created_at"],
                "expiresAt": row["expires_at"],
            }

    def delete_admin_session(self, token: str) -> bool:
        clean = (token or "").strip()
        if not clean:
            return False
        with self._lock, self.connect() as conn:
            row = conn.execute(
                "SELECT role FROM admin_sessions WHERE token = ?",
                (clean,),
            ).fetchone()
            if row is None:
                return False
            conn.execute("DELETE FROM admin_sessions WHERE token = ?", (clean,))
            self._write_audit(
                conn,
                actor=row["role"],
                entity_type="session",
                entity_id=clean[:8],
                action="logout",
                details="Выход сотрудника из локальной CRM/CMS.",
            )
            return True

    # ------------------------------------------------------------------
    # CRM: заявки и их обработка сотрудником
    # ------------------------------------------------------------------

    def _serialize_admin_ticket(
        self,
        row: sqlite3.Row,
        dept_map: dict[int, sqlite3.Row],
        history_map: dict[str, list[dict[str, Any]]],
        attachments_map: dict[str, list[dict[str, Any]]] | None = None,
        dup_map: dict[str, str | None] | None = None,
        children_map: dict[str, list[str]] | None = None,
    ) -> dict[str, Any]:
        dept_id = row["department_id"]
        dept_row = dept_map.get(dept_id) if dept_id is not None else None
        dept_name = dept_row["name"] if dept_row is not None else ""
        dept_phone = format_phone(dept_row["phone"])[0] if dept_row is not None else ""
        attachments = (attachments_map or {}).get(row["id"], [])
        duplicate_ids = list((children_map or {}).get(row["id"], []))
        auth_stub = row["auth_stub"] or ""
        return {
            "id": row["id"],
            "text": row["text"],
            "locality": row["locality"],
            "location": ({"lat": row["latitude"], "lon": row["longitude"]}
                         if row["latitude"] is not None else None),
            "status": row["status"],
            "topic": row["topic"],
            "departmentId": dept_id,
            "departmentName": dept_name,
            "departmentPhone": dept_phone,
            "routingReason": row["routing_reason"],
            "linkedToId": row["linked_to_id"],
            "duplicateIds": duplicate_ids,
            "duplicateCount": len(duplicate_ids),
            "duplicateCandidateId": (dup_map or {}).get(row["id"]),
            "staffNote": row["staff_note"],
            "publicReply": row["public_reply"],
            "authStub": auth_stub,
            "authStubLabel": AUTH_STUB_LABELS.get(auth_stub, ""),
            "attachments": attachments,
            "attachmentCount": len(attachments),
            "isDemo": bool(row["is_demo"]),
            "createdAt": row["created_at"],
            "updatedAt": row["updated_at"],
            "history": history_map.get(row["id"], []),
        }

    def list_admin_tickets(
        self,
        *,
        status: str | None = None,
        department_id: int | None = None,
        q: str | None = None,
        sort: str | None = None,
    ) -> dict[str, Any]:
        if status and status != "active" and status not in VALID_TICKET_STATUSES:
            raise ValidationError(
                f"Недопустимый статус «{status}». Допустимые: active, {', '.join(VALID_TICKET_STATUSES)}."
            )
        clean_sort = (sort or "newest").strip().lower() or "newest"
        if clean_sort not in VALID_TICKET_SORTS:
            raise ValidationError(
                f"Недопустимая сортировка «{clean_sort}». Допустимые: {', '.join(VALID_TICKET_SORTS)}."
            )

        with self.connect() as conn:
            all_rows = conn.execute(
                "SELECT * FROM tickets ORDER BY created_at DESC, id DESC"
            ).fetchall()
            dept_rows = conn.execute("SELECT * FROM departments").fetchall()
            hist_rows = conn.execute(
                "SELECT * FROM ticket_history ORDER BY id ASC"
            ).fetchall()
            attachments_map = self._load_admin_attachments_map(conn)
            dup_map: dict[str, str | None] = {}
            children_map: dict[str, list[str]] = {}
            for row in sorted(all_rows, key=lambda r: (r["created_at"], r["id"])):
                if row["linked_to_id"]:
                    children_map.setdefault(str(row["linked_to_id"]), []).append(str(row["id"]))
            for row in all_rows:
                if row["status"] in OPEN_TICKET_STATUSES and row["linked_to_id"] is None:
                    dup_map[row["id"]] = self._find_duplicate_candidate(
                        conn,
                        row["locality"],
                        row["topic"],
                        exclude_id=row["id"],
                    )
                else:
                    dup_map[row["id"]] = None

        dept_map = {int(r["id"]): r for r in dept_rows}
        history_map: dict[str, list[dict[str, Any]]] = {}
        for h in hist_rows:
            history_map.setdefault(h["ticket_id"], []).append(
                {
                    "id": int(h["id"]),
                    "actor": h["actor"],
                    "action": h["action"],
                    "details": h["details"],
                    "createdAt": h["created_at"],
                }
            )

        counts = {s: 0 for s in VALID_TICKET_STATUSES}
        for row in all_rows:
            if row["status"] in counts:
                counts[row["status"]] += 1
        counts["total"] = len(all_rows)
        counts["active"] = len(all_rows) - counts.get("archived", 0)

        norm_q = normalize_text(q) if q else ""
        filtered: list[dict[str, Any]] = []
        for row in all_rows:
            if status == "active":
                if row["status"] == "archived":
                    continue
            elif status and row["status"] != status:
                continue
            if department_id is not None and row["department_id"] != department_id:
                continue
            if norm_q:
                dept_name = dept_map[row["department_id"]]["name"] if row["department_id"] in dept_map else ""
                haystack = normalize_text(
                    " ".join(
                        [
                            row["id"],
                            row["text"],
                            row["locality"],
                            row["topic"],
                            row["staff_note"],
                            row["public_reply"],
                            dept_name,
                        ]
                    )
                )
                if norm_q not in haystack:
                    continue
            filtered.append(
                self._serialize_admin_ticket(
                    row, dept_map, history_map, attachments_map, dup_map, children_map
                )
            )

        # Сортировка (стабильная поверх базового порядка created_at DESC, id DESC)
        if clean_sort == "oldest":
            filtered.sort(key=lambda item: (item["createdAt"], item["id"]))
        elif clean_sort == "status":
            filtered.sort(key=lambda item: STATUS_SORT_ORDER.get(item["status"], 99))
        elif clean_sort == "department":
            filtered.sort(
                key=lambda item: (
                    (item["departmentName"] or "\uffff").lower().replace("ё", "е"),
                    STATUS_SORT_ORDER.get(item["status"], 99),
                )
            )
        elif clean_sort == "locality":
            filtered.sort(
                key=lambda item: (
                    (item["locality"] or "\uffff").lower().replace("ё", "е"),
                    STATUS_SORT_ORDER.get(item["status"], 99),
                )
            )
        elif clean_sort == "attachments":
            filtered.sort(key=lambda item: -int(item["attachmentCount"]))

        return {"tickets": filtered, "counts": counts, "sort": clean_sort}

    def delete_ticket(self, ticket_id: str, actor: str = "staff") -> None:
        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            if not conn.execute("SELECT 1 FROM tickets WHERE id=?", (ticket_id,)).fetchone():
                raise NotFoundError("Заявка не найдена.")
            conn.execute("""INSERT INTO ticket_history(ticket_id, actor, action, details, created_at)
                            SELECT id, ?, 'update', 'Связь с удалённой заявкой снята.', ?
                            FROM tickets WHERE linked_to_id=?""", (actor, now, ticket_id))
            conn.execute("""UPDATE tickets SET linked_to_id=NULL, updated_at=?,
                            status=CASE WHEN status='linked' THEN 'new' ELSE status END
                            WHERE linked_to_id=?""", (now, ticket_id))
            # Вложения и хронология удаляются каскадно. Номер остаётся зарезервирован в журнале.
            conn.execute("DELETE FROM tickets WHERE id=?", (ticket_id,))
            self._write_audit(conn, actor=actor, entity_type="ticket", entity_id=ticket_id,
                              action="delete", details="Заявка удалена вместе с вложениями.", created_at=now)

    def delete_attachment(self, attachment_id: int, actor: str = "staff") -> None:
        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("SELECT ticket_id FROM ticket_attachments WHERE id=?", (attachment_id,)).fetchone()
            if not row:
                raise NotFoundError("Файл не найден.")
            conn.execute("DELETE FROM ticket_attachments WHERE id=?", (attachment_id,))
            conn.execute("UPDATE tickets SET updated_at=? WHERE id=?", (now, row["ticket_id"]))
            conn.execute("""INSERT INTO ticket_history(ticket_id, actor, action, details, created_at)
                            VALUES (?, ?, 'attachment_deleted', 'Удалено вложение.', ?)""",
                         (row["ticket_id"], actor, now))
            self._write_audit(conn, actor=actor, entity_type="ticket", entity_id=row["ticket_id"],
                              action="delete_attachment", details=f"Удалено вложение № {attachment_id}.", created_at=now)

    def update_ticket(
        self,
        ticket_id: str,
        updates: dict[str, Any],
        actor: str = "staff",
    ) -> dict[str, Any]:
        with self._lock, self.connect() as conn:
            current = conn.execute(
                "SELECT * FROM tickets WHERE id = ?",
                (ticket_id,),
            ).fetchone()
            if current is None:
                raise NotFoundError(f"Заявка {ticket_id} не найдена.")

            dept_rows = conn.execute("SELECT * FROM departments").fetchall()
            dept_map = {int(r["id"]): r for r in dept_rows}

            new_status = current["status"]
            new_topic = current["topic"]
            new_dept_id = current["department_id"]
            new_linked = current["linked_to_id"]
            new_staff_note = current["staff_note"]
            new_public_reply = current["public_reply"]

            public_changes: list[str] = []
            audit_changes: list[str] = []
            staff_note_changed = False
            touched = False

            if "status" in updates:
                val = updates["status"]
                if not isinstance(val, str) or val not in VALID_TICKET_STATUSES:
                    raise ValidationError(
                        f"Статус должен быть одним из: {', '.join(VALID_TICKET_STATUSES)}."
                    )
                touched = True
                if val != new_status:
                    msg = f"Статус: {new_status} → {val}"
                    public_changes.append(msg)
                    audit_changes.append(msg)
                    new_status = val

            if "topic" in updates:
                val = updates["topic"]
                if not isinstance(val, str) or not val.strip() or len(val.strip()) > 200:
                    raise ValidationError("Тема обращения должна быть непустой строкой до 200 символов.")
                clean_val = val.strip()
                touched = True
                if clean_val != new_topic:
                    msg = f"Тема: «{new_topic}» → «{clean_val}»"
                    public_changes.append(msg)
                    audit_changes.append(msg)
                    new_topic = clean_val

            dept_key = "departmentId" if "departmentId" in updates else (
                "department_id" if "department_id" in updates else None
            )
            if dept_key is not None:
                val = updates[dept_key]
                if isinstance(val, bool) or not isinstance(val, int) or val not in dept_map:
                    raise ValidationError("Указан несуществующий departmentId.")
                touched = True
                if val != new_dept_id:
                    old_name = dept_map[new_dept_id]["name"] if new_dept_id in dept_map else "—"
                    new_name = dept_map[val]["name"]
                    msg = f"Отдел: «{old_name}» → «{new_name}»"
                    public_changes.append(msg)
                    audit_changes.append(msg)
                    new_dept_id = val

            link_key = "linkedToId" if "linkedToId" in updates else (
                "linked_to_id" if "linked_to_id" in updates else None
            )
            relinked_children: list[str] = []
            if link_key is not None:
                val = updates[link_key]
                requested_link: str | None = None
                if val is None or val == "":
                    clean_link = None
                elif isinstance(val, str):
                    requested_link = val.strip()
                    if requested_link == ticket_id:
                        raise ValidationError("Нельзя связать заявку саму с собой.")
                    target = conn.execute(
                        "SELECT id FROM tickets WHERE id = ?",
                        (requested_link,),
                    ).fetchone()
                    if target is None:
                        raise ValidationError(
                            f"Целевая заявка для связывания ({requested_link}) не найдена."
                        )
                    descendants = self._collect_duplicate_descendants(conn, ticket_id)
                    root_id = self._resolve_duplicate_root(conn, requested_link)
                    if root_id == ticket_id or requested_link in descendants:
                        raise ValidationError(
                            "Нельзя создать замкнутую цепочку дублей: эта заявка уже связана с текущей."
                        )
                    clean_link = root_id
                    relinked_children = descendants
                else:
                    raise ValidationError("Поле linkedToId должно быть строкой или null.")
                touched = True
                if clean_link != new_linked:
                    if clean_link and requested_link and clean_link != requested_link:
                        msg = f"Связана с основной заявкой {clean_link} (через дубль {requested_link})"
                    elif clean_link:
                        msg = f"Связана с заявкой {clean_link}"
                    else:
                        msg = f"Связь с заявкой {new_linked} снята"
                    if clean_link and relinked_children:
                        msg += f"; ещё {len(relinked_children)} связанных дублей переведены к {clean_link}"
                    public_changes.append(msg)
                    audit_changes.append(msg)
                    new_linked = clean_link
                else:
                    relinked_children = []

            note_key = "staffNote" if "staffNote" in updates else (
                "staff_note" if "staff_note" in updates else None
            )
            if note_key is not None:
                val = updates[note_key]
                if val is None:
                    val = ""
                if not isinstance(val, str) or len(val) > 2000:
                    raise ValidationError("Поле staffNote должно быть строкой до 2000 символов.")
                clean_note = val.strip()
                touched = True
                if clean_note != new_staff_note:
                    staff_note_changed = True
                    audit_changes.append("Обновлена внутренняя заметка сотрудника")
                    new_staff_note = clean_note

            reply_key = "publicReply" if "publicReply" in updates else (
                "public_reply" if "public_reply" in updates else None
            )
            if reply_key is not None:
                val = updates[reply_key]
                if val is None:
                    val = ""
                if not isinstance(val, str) or len(val) > 2000:
                    raise ValidationError("Поле publicReply должно быть строкой до 2000 символов.")
                clean_reply = val.strip()
                touched = True
                if clean_reply != new_public_reply:
                    msg = (
                        "Добавлен или обновлён публичный ответ жителю"
                        if clean_reply
                        else "Публичный ответ очищен"
                    )
                    public_changes.append(msg)
                    audit_changes.append(msg)
                    new_public_reply = clean_reply

            if not touched:
                raise ValidationError("Не переданы поля для обновления заявки.")

            now = now_utc_iso()
            conn.execute(
                """
                UPDATE tickets
                SET status = ?, topic = ?, department_id = ?, linked_to_id = ?,
                    staff_note = ?, public_reply = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    new_status,
                    new_topic,
                    new_dept_id,
                    new_linked,
                    new_staff_note,
                    new_public_reply,
                    now,
                    ticket_id,
                ),
            )

            if relinked_children and new_linked:
                for child_id in relinked_children:
                    conn.execute(
                        "UPDATE tickets SET linked_to_id = ?, updated_at = ? WHERE id = ?",
                        (new_linked, now, child_id),
                    )
                    conn.execute(
                        """
                        INSERT INTO ticket_history (ticket_id, actor, action, details, created_at)
                        VALUES (?, ?, 'update', ?, ?)
                        """,
                        (
                            child_id,
                            actor,
                            f"Перепривязана к основной заявке {new_linked} при объединении дублей через {ticket_id}",
                            now,
                        ),
                    )

            if public_changes:
                conn.execute(
                    """
                    INSERT INTO ticket_history (ticket_id, actor, action, details, created_at)
                    VALUES (?, ?, 'update', ?, ?)
                    """,
                    (ticket_id, actor, "; ".join(public_changes), now),
                )
            if staff_note_changed:
                conn.execute(
                    """
                    INSERT INTO ticket_history (ticket_id, actor, action, details, created_at)
                    VALUES (?, ?, 'staff_note_updated', ?, ?)
                    """,
                    (ticket_id, actor, "Обновлена внутренняя заметка сотрудника.", now),
                )
            if audit_changes:
                self._write_audit(
                    conn,
                    actor=actor,
                    entity_type="ticket",
                    entity_id=ticket_id,
                    action="update",
                    details="; ".join(audit_changes),
                    created_at=now,
                )

            updated_row = conn.execute(
                "SELECT * FROM tickets WHERE id = ?",
                (ticket_id,),
            ).fetchone()
            hist_rows = conn.execute(
                "SELECT * FROM ticket_history WHERE ticket_id = ? ORDER BY id ASC",
                (ticket_id,),
            ).fetchall()
            attachments_map = self._load_admin_attachments_map(conn, ticket_id=ticket_id)
            dup_id: str | None = None
            if updated_row["status"] in OPEN_TICKET_STATUSES and updated_row["linked_to_id"] is None:
                dup_id = self._find_duplicate_candidate(
                    conn,
                    updated_row["locality"],
                    updated_row["topic"],
                    exclude_id=updated_row["id"],
                )
            dup_map = {ticket_id: dup_id}
            child_rows = conn.execute(
                "SELECT id FROM tickets WHERE linked_to_id = ? ORDER BY created_at ASC, id ASC",
                (ticket_id,),
            ).fetchall()
            children_map = {ticket_id: [str(r["id"]) for r in child_rows]}

        history_map = {
            ticket_id: [
                {
                    "id": int(h["id"]),
                    "actor": h["actor"],
                    "action": h["action"],
                    "details": h["details"],
                    "createdAt": h["created_at"],
                }
                for h in hist_rows
            ]
        }
        return self._serialize_admin_ticket(
            updated_row, dept_map, history_map, attachments_map, dup_map, children_map
        )

    # ------------------------------------------------------------------
    # CMS: управление публикациями, постановлениями и отделами
    # ------------------------------------------------------------------

    def get_admin_content(self) -> dict[str, Any]:
        today = today_utc_iso()
        with self.connect() as conn:
            pub_rows = conn.execute(
                """
                SELECT * FROM publications
                ORDER BY sort_order ASC, updated_at DESC, CAST(id AS INTEGER) DESC, id DESC
                """
            ).fetchall()
            doc_rows = conn.execute(
                "SELECT * FROM documents ORDER BY CAST(num AS INTEGER) DESC, num DESC"
            ).fetchall()
            dept_rows = conn.execute("SELECT * FROM departments ORDER BY id ASC").fetchall()
            guide_rows = conn.execute(
                """
                SELECT * FROM guides
                ORDER BY
                    CASE WHEN locality = 'Весь округ' THEN 0 ELSE 1 END,
                    locality COLLATE NOCASE ASC,
                    is_primary DESC,
                    sort_order ASC,
                    id ASC
                """
            ).fetchall()
            bcast_row = conn.execute("SELECT * FROM broadcast_config WHERE id = 1").fetchone()
            bq_rows = conn.execute(
                "SELECT * FROM broadcast_questions ORDER BY id DESC LIMIT 200"
            ).fetchall()
            bc_rows = conn.execute(
                "SELECT * FROM broadcast_comments ORDER BY id DESC LIMIT 200"
            ).fetchall()
            audit_rows = conn.execute(
                "SELECT * FROM audit_log ORDER BY id DESC LIMIT 50"
            ).fetchall()

        pub_rows.sort(
            key=lambda r: (
                -parse_display_date(r["pub_date"]),
                int(r["sort_order"]),
                -(int(str(r["id"])) if str(r["id"]).isdigit() else 0),
                str(r["id"]),
            )
        )
        return {
            "publications": [self._serialize_publication(r, today) for r in pub_rows],
            "documents": [self._serialize_document(r) for r in doc_rows],
            "departments": [self._serialize_department(r) for r in dept_rows],
            "guides": [self._serialize_guide(r) for r in guide_rows],
            "broadcast": self._serialize_broadcast(bcast_row),
            "broadcastQuestions": [self._serialize_broadcast_question(r) for r in bq_rows],
            "broadcastComments": [self._serialize_broadcast_comment(r) for r in bc_rows],
            "auditLog": [self._serialize_audit_entry(r) for r in audit_rows],
        }

    @staticmethod
    def _validate_valid_until(val: Any) -> str | None:
        if val is None or val == "":
            return None
        if not isinstance(val, str):
            raise ValidationError("Поле validUntil должно быть датой в формате YYYY-MM-DD или null.")
        clean = val.strip()
        if not clean:
            return None
        if not re.fullmatch(r"\d{4}-\d{2}-\d{2}", clean):
            raise ValidationError("Поле validUntil должно быть в формате YYYY-MM-DD.")
        try:
            date.fromisoformat(clean)
        except ValueError as exc:
            raise ValidationError("Некорректная календарная дата в validUntil.") from exc
        return clean

    @staticmethod
    def _validate_published(val: Any) -> int:
        if isinstance(val, bool):
            return 1 if val else 0
        if isinstance(val, int) and val in (0, 1):
            return val
        raise ValidationError("Поле published должно быть 0, 1 или boolean.")

    @staticmethod
    def _validate_source_url(val: Any) -> str:
        if not isinstance(val, str):
            raise ValidationError("Поле sourceUrl должно быть корректной http/https ссылкой.")
        if any(ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F for ch in val):
            raise ValidationError("Поле sourceUrl содержит недопустимые управляющие символы.")
        clean = val.strip()
        if not clean or len(clean) > 2000:
            raise ValidationError("Поле sourceUrl должно быть корректной http/https ссылкой (до 2000 символов).")
        if any(ch in "\"'<>" or ch.isspace() for ch in clean):
            raise ValidationError(
                "Поле sourceUrl не должно содержать кавычки, угловые скобки, пробелы или управляющие символы."
            )
        if not re.fullmatch(r"https?://\S+", clean):
            raise ValidationError("Поле sourceUrl должно быть корректной http/https ссылкой.")
        try:
            parts = urlsplit(clean)
        except ValueError as exc:
            raise ValidationError("Поле sourceUrl должно быть корректной http/https ссылкой.") from exc
        if not parts.netloc:
            raise ValidationError("Поле sourceUrl должно быть корректной http/https ссылкой.")
        return clean

    def create_publication(self, data: dict[str, Any], actor: str = "staff") -> dict[str, Any]:
        raw_id = data.get("id")
        if raw_id is not None and str(raw_id).strip():
            pub_id = str(raw_id).strip()
            if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", pub_id):
                raise ValidationError("ID публикации может содержать только латиницу, цифры, '-' и '_'.")
        else:
            pub_id = f"cms-{secrets.token_hex(4)}"

        pub_date_raw = data.get("pubDate", data.get("pub_date"))
        if pub_date_raw is None or (isinstance(pub_date_raw, str) and not pub_date_raw.strip()):
            pub_date = format_russian_date()
        elif isinstance(pub_date_raw, str) and len(pub_date_raw.strip()) <= 64:
            pub_date = pub_date_raw.strip()
        else:
            raise ValidationError("Поле pubDate должно быть строкой до 64 символов.")

        category = data.get("category")
        if not isinstance(category, str) or not category.strip() or len(category.strip()) > 80:
            raise ValidationError("Поле category обязательно (1–80 символов).")
        category = category.strip()

        title = data.get("title")
        if not isinstance(title, str) or len(title.strip()) < 3 or len(title.strip()) > 300:
            raise ValidationError("Поле title обязательно (3–300 символов).")
        title = title.strip()

        summary = data.get("summary")
        if not isinstance(summary, str) or len(summary.strip()) < 3 or len(summary.strip()) > 2000:
            raise ValidationError("Поле summary обязательно (3–2000 символов).")
        summary = summary.strip()

        keywords = data.get("keywords", "")
        if keywords is None:
            keywords = ""
        if not isinstance(keywords, str) or len(keywords) > 500:
            raise ValidationError("Поле keywords должно быть строкой до 500 символов.")
        keywords = keywords.strip()

        valid_until = self._validate_valid_until(data.get("validUntil", data.get("valid_until")))
        published = self._validate_published(data.get("published", 1))

        sort_order = data.get("sortOrder", data.get("sort_order", 0))
        if isinstance(sort_order, bool) or not isinstance(sort_order, int):
            raise ValidationError("Поле sortOrder должно быть целым числом.")

        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            exists = conn.execute("SELECT 1 FROM publications WHERE id = ?", (pub_id,)).fetchone()
            if exists is not None:
                raise ConflictError(f"Публикация с id «{pub_id}» уже существует.")
            conn.execute(
                """
                INSERT INTO publications (
                    id, pub_date, category, title, summary,
                    keywords, valid_until, published, sort_order, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    pub_id,
                    pub_date,
                    category,
                    title,
                    summary,
                    keywords,
                    valid_until,
                    published,
                    sort_order,
                    now,
                ),
            )
            self._write_audit(
                conn,
                actor=actor,
                entity_type="publication",
                entity_id=pub_id,
                action="create",
                details=f"Создана публикация «{title}» ({category}, published={published}).",
                created_at=now,
            )
            row = conn.execute("SELECT * FROM publications WHERE id = ?", (pub_id,)).fetchone()
        return self._serialize_publication(row)

    def update_publication(
        self, pub_id: str, updates: dict[str, Any], actor: str = "staff"
    ) -> dict[str, Any]:
        with self._lock, self.connect() as conn:
            current = conn.execute("SELECT * FROM publications WHERE id = ?", (pub_id,)).fetchone()
            if current is None:
                raise NotFoundError(f"Публикация {pub_id} не найдена.")

            new_pub_date = current["pub_date"]
            new_category = current["category"]
            new_title = current["title"]
            new_summary = current["summary"]
            new_keywords = current["keywords"]
            new_valid_until = current["valid_until"]
            new_published = int(current["published"])
            new_sort_order = int(current["sort_order"])
            changes: list[str] = []
            touched = False

            date_key = "pubDate" if "pubDate" in updates else ("pub_date" if "pub_date" in updates else None)
            if date_key is not None:
                val = updates[date_key]
                if not isinstance(val, str) or not val.strip() or len(val.strip()) > 64:
                    raise ValidationError("Поле pubDate должно быть непустой строкой до 64 символов.")
                touched = True
                if val.strip() != new_pub_date:
                    new_pub_date = val.strip()
                    changes.append("дата публикации")

            if "category" in updates:
                val = updates["category"]
                if not isinstance(val, str) or not val.strip() or len(val.strip()) > 80:
                    raise ValidationError("Поле category должно быть непустой строкой до 80 символов.")
                touched = True
                if val.strip() != new_category:
                    new_category = val.strip()
                    changes.append("рубрика")

            if "title" in updates:
                val = updates["title"]
                if not isinstance(val, str) or len(val.strip()) < 3 or len(val.strip()) > 300:
                    raise ValidationError("Поле title должно быть строкой 3–300 символов.")
                touched = True
                if val.strip() != new_title:
                    new_title = val.strip()
                    changes.append("заголовок")

            if "summary" in updates:
                val = updates["summary"]
                if not isinstance(val, str) or len(val.strip()) < 3 or len(val.strip()) > 2000:
                    raise ValidationError("Поле summary должно быть строкой 3–2000 символов.")
                touched = True
                if val.strip() != new_summary:
                    new_summary = val.strip()
                    changes.append("краткий текст")

            if "keywords" in updates:
                val = updates["keywords"]
                if val is None:
                    val = ""
                if not isinstance(val, str) or len(val) > 500:
                    raise ValidationError("Поле keywords должно быть строкой до 500 символов.")
                touched = True
                if val.strip() != new_keywords:
                    new_keywords = val.strip()
                    changes.append("ключевые слова")

            vu_key = "validUntil" if "validUntil" in updates else (
                "valid_until" if "valid_until" in updates else None
            )
            if vu_key is not None:
                clean_vu = self._validate_valid_until(updates[vu_key])
                touched = True
                if clean_vu != new_valid_until:
                    new_valid_until = clean_vu
                    changes.append(f"срок актуальности → {clean_vu or 'снят'}")

            if "published" in updates:
                clean_pub = self._validate_published(updates["published"])
                touched = True
                if clean_pub != new_published:
                    new_published = clean_pub
                    changes.append("опубликовано" if clean_pub else "скрыто с витрины")

            so_key = "sortOrder" if "sortOrder" in updates else (
                "sort_order" if "sort_order" in updates else None
            )
            if so_key is not None:
                val = updates[so_key]
                if isinstance(val, bool) or not isinstance(val, int):
                    raise ValidationError("Поле sortOrder должно быть целым числом.")
                touched = True
                if val != new_sort_order:
                    new_sort_order = val
                    changes.append(f"порядок → {val}")

            if not touched:
                raise ValidationError("Не переданы поля для обновления публикации.")

            now = now_utc_iso()
            conn.execute(
                """
                UPDATE publications
                SET pub_date = ?, category = ?, title = ?, summary = ?,
                    keywords = ?, valid_until = ?, published = ?, sort_order = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    new_pub_date,
                    new_category,
                    new_title,
                    new_summary,
                    new_keywords,
                    new_valid_until,
                    new_published,
                    new_sort_order,
                    now,
                    pub_id,
                ),
            )
            self._write_audit(
                conn,
                actor=actor,
                entity_type="publication",
                entity_id=pub_id,
                action="update",
                details=(
                    f"Обновлена публикация «{new_title}» ({', '.join(changes)})."
                    if changes
                    else f"Подтверждена публикация «{new_title}»."
                ),
                created_at=now,
            )
            row = conn.execute("SELECT * FROM publications WHERE id = ?", (pub_id,)).fetchone()
        return self._serialize_publication(row)

    def delete_publication(self, pub_id: str, actor: str = "staff") -> str:
        with self._lock, self.connect() as conn:
            current = conn.execute("SELECT title FROM publications WHERE id = ?", (pub_id,)).fetchone()
            if current is None:
                raise NotFoundError(f"Публикация {pub_id} не найдена.")
            conn.execute("DELETE FROM publications WHERE id = ?", (pub_id,))
            self._write_audit(
                conn,
                actor=actor,
                entity_type="publication",
                entity_id=pub_id,
                action="delete",
                details=f"Удалена публикация «{current['title']}».",
            )
        return pub_id

    def update_document(
        self, num: str, updates: dict[str, Any], actor: str = "staff"
    ) -> dict[str, Any]:
        with self._lock, self.connect() as conn:
            current = conn.execute("SELECT * FROM documents WHERE num = ?", (num,)).fetchone()
            if current is None:
                raise NotFoundError(f"Постановление № {num} не найдено.")

            new_title = current["title"]
            new_summary = current["summary"]
            new_verified_pages = current["verified_pages"]
            new_limit_note = current["limit_note"]
            new_source_url = current["source_url"]
            new_doc_date = current["doc_date"]
            changes: list[str] = []
            touched = False

            if "title" in updates:
                val = updates["title"]
                if not isinstance(val, str) or len(val.strip()) < 3 or len(val.strip()) > 300:
                    raise ValidationError("Поле title должно быть строкой 3–300 символов.")
                touched = True
                if val.strip() != new_title:
                    new_title = val.strip()
                    changes.append("заголовок")

            if "summary" in updates:
                val = updates["summary"]
                if not isinstance(val, str) or len(val.strip()) < 3 or len(val.strip()) > 2000:
                    raise ValidationError("Поле summary должно быть строкой 3–2000 символов.")
                touched = True
                if val.strip() != new_summary:
                    new_summary = val.strip()
                    changes.append("краткое описание")

            vp_key = "verifiedPages" if "verifiedPages" in updates else (
                "verified_pages" if "verified_pages" in updates else None
            )
            if vp_key is not None:
                val = updates[vp_key]
                if val is None:
                    val = ""
                if not isinstance(val, str) or len(val) > 120:
                    raise ValidationError("Поле verifiedPages должно быть строкой до 120 символов.")
                touched = True
                if val.strip() != new_verified_pages:
                    new_verified_pages = val.strip()
                    changes.append("сверенные страницы")

            ln_key = "limitNote" if "limitNote" in updates else (
                "limit_note" if "limit_note" in updates else None
            )
            if ln_key is not None:
                val = updates[ln_key]
                if val is None:
                    val = ""
                if not isinstance(val, str) or len(val) > 1000:
                    raise ValidationError("Поле limitNote должно быть строкой до 1000 символов.")
                touched = True
                if val.strip() != new_limit_note:
                    new_limit_note = val.strip()
                    changes.append("ограничения документа")

            su_key = "sourceUrl" if "sourceUrl" in updates else (
                "source_url" if "source_url" in updates else None
            )
            if su_key is not None:
                clean_url = self._validate_source_url(updates[su_key])
                touched = True
                if clean_url != new_source_url:
                    new_source_url = clean_url
                    changes.append("ссылка на источник")

            dd_key = "docDate" if "docDate" in updates else (
                "doc_date" if "doc_date" in updates else None
            )
            if dd_key is not None:
                val = updates[dd_key]
                if not isinstance(val, str) or not val.strip() or len(val.strip()) > 64:
                    raise ValidationError("Поле docDate должно быть непустой строкой до 64 символов.")
                touched = True
                if val.strip() != new_doc_date:
                    new_doc_date = val.strip()
                    changes.append("дата документа")

            if not touched:
                raise ValidationError("Не переданы поля для обновления документа.")

            now = now_utc_iso()
            conn.execute(
                """
                UPDATE documents
                SET title = ?, doc_date = ?, summary = ?, source_url = ?,
                    verified_pages = ?, limit_note = ?, updated_at = ?
                WHERE num = ?
                """,
                (
                    new_title,
                    new_doc_date,
                    new_summary,
                    new_source_url,
                    new_verified_pages,
                    new_limit_note,
                    now,
                    num,
                ),
            )
            self._write_audit(
                conn,
                actor=actor,
                entity_type="document",
                entity_id=num,
                action="update",
                details=(
                    f"Обновлено постановление № {num} ({', '.join(changes)})."
                    if changes
                    else f"Подтверждено постановление № {num}."
                ),
                created_at=now,
            )
            row = conn.execute("SELECT * FROM documents WHERE num = ?", (num,)).fetchone()
        return self._serialize_document(row)

    def update_department(
        self, dept_id: int, updates: dict[str, Any], actor: str = "staff"
    ) -> dict[str, Any]:
        with self._lock, self.connect() as conn:
            current = conn.execute("SELECT * FROM departments WHERE id = ?", (dept_id,)).fetchone()
            if current is None:
                raise NotFoundError(f"Отдел #{dept_id} не найден.")

            new_name = current["name"]
            new_phone = current["phone"]
            new_meta = current["meta"]
            new_keys = current["keys"]
            changes: list[str] = []
            touched = False

            if "name" in updates:
                val = updates["name"]
                if not isinstance(val, str) or not val.strip() or len(val.strip()) > 200:
                    raise ValidationError("Поле name должно быть непустой строкой до 200 символов.")
                touched = True
                if val.strip() != new_name:
                    new_name = val.strip()
                    changes.append("название")

            if "phone" in updates:
                val = updates["phone"]
                if not isinstance(val, str) or not val.strip() or len(val.strip()) > 64:
                    raise ValidationError("Поле phone должно быть непустой строкой до 64 символов.")
                touched = True
                if val.strip() != new_phone:
                    new_phone = val.strip()
                    changes.append(f"телефон → {new_phone}")

            if "meta" in updates:
                val = updates["meta"]
                if val is None:
                    val = ""
                if not isinstance(val, str) or len(val) > 500:
                    raise ValidationError("Поле meta должно быть строкой до 500 символов.")
                touched = True
                if val.strip() != new_meta:
                    new_meta = val.strip()
                    changes.append("адрес и режим работы")

            if "keys" in updates:
                val = updates["keys"]
                if val is None:
                    val = ""
                if not isinstance(val, str) or len(val) > 500:
                    raise ValidationError("Поле keys должно быть строкой до 500 символов.")
                touched = True
                if val.strip() != new_keys:
                    new_keys = val.strip()
                    changes.append("ключевые слова")

            if not touched:
                raise ValidationError("Не переданы поля для обновления отдела.")

            now = now_utc_iso()
            conn.execute(
                """
                UPDATE departments
                SET name = ?, phone = ?, keys = ?, meta = ?, updated_at = ?
                WHERE id = ?
                """,
                (new_name, new_phone, new_keys, new_meta, now, dept_id),
            )
            self._write_audit(
                conn,
                actor=actor,
                entity_type="department",
                entity_id=str(dept_id),
                action="update",
                details=(
                    f"Обновлён отдел «{new_name}» ({', '.join(changes)})."
                    if changes
                    else f"Подтверждён отдел «{new_name}»."
                ),
                created_at=now,
            )
            row = conn.execute("SELECT * FROM departments WHERE id = ?", (dept_id,)).fetchone()
        return self._serialize_department(row)

    @staticmethod
    def _validate_guide_photo(val: Any) -> str:
        if val is None or val == "":
            return ""
        if not isinstance(val, str):
            raise ValidationError("Поле photo должно быть строкой вида assets/<файл>.")
        clean = val.strip()
        if not clean:
            return ""
        if ".." in clean or not re.fullmatch(r"assets/[A-Za-z0-9._-]+\.(?:jpg|jpeg|png|webp)", clean):
            raise ValidationError("Разрешены только локальные изображения из папки assets/ (jpg, png, webp).")
        return clean

    def create_guide(self, data: dict[str, Any], actor: str = "staff") -> dict[str, Any]:
        locality = data.get("locality")
        if not isinstance(locality, str) or not locality.strip() or len(locality.strip()) > 120:
            raise ValidationError("Укажите населённый пункт (1–120 символов).")
        locality = locality.strip()

        title = data.get("title")
        if not isinstance(title, str) or len(title.strip()) < 2 or len(title.strip()) > 200:
            raise ValidationError("Заголовок карточки гида обязателен (2–200 символов).")
        title = title.strip()

        summary = data.get("summary")
        if not isinstance(summary, str) or len(summary.strip()) < 3 or len(summary.strip()) > 2000:
            raise ValidationError("Описание карточки гида обязательно (3–2000 символов).")
        summary = summary.strip()

        spot = data.get("spot", "")
        if spot is None:
            spot = ""
        if not isinstance(spot, str) or len(spot.strip()) > 160:
            raise ValidationError("Подпись места должна быть строкой до 160 символов.")
        spot = spot.strip() or (f"Гид по муниципальному округу · {locality}" if locality != "Весь округ" else "Гид по муниципальному округу")

        note = data.get("note", "")
        if note is None:
            note = ""
        if not isinstance(note, str) or len(note.strip()) > 600:
            raise ValidationError("Памятка должна быть строкой до 600 символов.")
        note = note.strip()

        hero_hint = data.get("heroHint", data.get("hero_hint", ""))
        if hero_hint is None:
            hero_hint = ""
        if not isinstance(hero_hint, str) or len(hero_hint.strip()) > 300:
            raise ValidationError("Краткая подсказка на главной должна быть строкой до 300 символов.")
        hero_hint = hero_hint.strip()

        photo = self._validate_guide_photo(data.get("photo", ""))
        photo_alt = data.get("photoAlt", data.get("photo_alt", ""))
        if photo_alt is None:
            photo_alt = ""
        if not isinstance(photo_alt, str) or len(photo_alt.strip()) > 220:
            raise ValidationError("Описание фото (alt) должно быть строкой до 220 символов.")
        photo_alt = photo_alt.strip() if photo else ""
        if photo and not photo_alt:
            photo_alt = title

        is_primary = self._validate_published(data.get("isPrimary", data.get("is_primary", 0)))
        published = self._validate_published(data.get("published", 1))
        sort_order = data.get("sortOrder", data.get("sort_order", 10))
        if isinstance(sort_order, bool) or not isinstance(sort_order, int):
            raise ValidationError("Поле sortOrder должно быть целым числом.")

        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            if is_primary:
                conn.execute("UPDATE guides SET is_primary = 0 WHERE locality = ?", (locality,))
            cur = conn.execute(
                """
                INSERT INTO guides (
                    locality, title, spot, summary, note, hero_hint,
                    photo, photo_alt, is_primary, published, sort_order, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    locality, title, spot, summary, note, hero_hint,
                    photo, photo_alt, is_primary, published, sort_order, now,
                ),
            )
            guide_id = int(cur.lastrowid)
            self._write_audit(
                conn,
                actor=actor,
                entity_type="guide",
                entity_id=str(guide_id),
                action="create",
                details=f"Добавлена карточка гида «{title}» ({locality}, primary={is_primary}, published={published}).",
                created_at=now,
            )
            row = conn.execute("SELECT * FROM guides WHERE id = ?", (guide_id,)).fetchone()
        return self._serialize_guide(row)

    def update_guide(self, guide_id: int, updates: dict[str, Any], actor: str = "staff") -> dict[str, Any]:
        with self._lock, self.connect() as conn:
            existing = conn.execute("SELECT * FROM guides WHERE id = ?", (guide_id,)).fetchone()
            if existing is None:
                raise NotFoundError(f"Карточка гида #{guide_id} не найдена.")

            new_locality = existing["locality"]
            new_title = existing["title"]
            new_spot = existing["spot"]
            new_summary = existing["summary"]
            new_note = existing["note"]
            new_hero_hint = existing["hero_hint"]
            new_photo = existing["photo"]
            new_photo_alt = existing["photo_alt"]
            new_is_primary = int(existing["is_primary"])
            new_published = int(existing["published"])
            new_sort_order = int(existing["sort_order"])
            touched = False
            changes: list[str] = []

            if "locality" in updates:
                val = updates["locality"]
                if not isinstance(val, str) or not val.strip() or len(val.strip()) > 120:
                    raise ValidationError("Укажите населённый пункт (1–120 символов).")
                touched = True
                if val.strip() != new_locality:
                    new_locality = val.strip()
                    changes.append("населённый пункт")

            if "title" in updates:
                val = updates["title"]
                if not isinstance(val, str) or len(val.strip()) < 2 or len(val.strip()) > 200:
                    raise ValidationError("Заголовок карточки гида обязателен (2–200 символов).")
                touched = True
                if val.strip() != new_title:
                    new_title = val.strip()
                    changes.append("заголовок")

            if "spot" in updates:
                val = updates["spot"] or ""
                if not isinstance(val, str) or len(val.strip()) > 160:
                    raise ValidationError("Подпись места должна быть строкой до 160 символов.")
                touched = True
                clean = val.strip() or (f"Гид по муниципальному округу · {new_locality}" if new_locality != "Весь округ" else "Гид по муниципальному округу")
                if clean != new_spot:
                    new_spot = clean
                    changes.append("подпись")

            if "summary" in updates:
                val = updates["summary"]
                if not isinstance(val, str) or len(val.strip()) < 3 or len(val.strip()) > 2000:
                    raise ValidationError("Описание карточки гида обязательно (3–2000 символов).")
                touched = True
                if val.strip() != new_summary:
                    new_summary = val.strip()
                    changes.append("описание")

            if "note" in updates:
                val = updates["note"] or ""
                if not isinstance(val, str) or len(val.strip()) > 600:
                    raise ValidationError("Памятка должна быть строкой до 600 символов.")
                touched = True
                if val.strip() != new_note:
                    new_note = val.strip()
                    changes.append("памятка")

            hint_key = "heroHint" if "heroHint" in updates else ("hero_hint" if "hero_hint" in updates else None)
            if hint_key is not None:
                val = updates[hint_key] or ""
                if not isinstance(val, str) or len(val.strip()) > 300:
                    raise ValidationError("Краткая подсказка должна быть строкой до 300 символов.")
                touched = True
                if val.strip() != new_hero_hint:
                    new_hero_hint = val.strip()
                    changes.append("подсказка")

            if "photo" in updates:
                clean_photo = self._validate_guide_photo(updates["photo"])
                touched = True
                if clean_photo != new_photo:
                    new_photo = clean_photo
                    changes.append("фото")
                if not new_photo:
                    new_photo_alt = ""

            alt_key = "photoAlt" if "photoAlt" in updates else ("photo_alt" if "photo_alt" in updates else None)
            if alt_key is not None:
                val = updates[alt_key] or ""
                if not isinstance(val, str) or len(val.strip()) > 220:
                    raise ValidationError("Описание фото (alt) должно быть строкой до 220 символов.")
                touched = True
                clean_alt = val.strip() if new_photo else ""
                if clean_alt != new_photo_alt:
                    new_photo_alt = clean_alt
                    changes.append("подпись фото")

            if new_photo and not new_photo_alt:
                new_photo_alt = new_title

            prim_key = "isPrimary" if "isPrimary" in updates else ("is_primary" if "is_primary" in updates else None)
            if prim_key is not None:
                clean_prim = self._validate_published(updates[prim_key])
                touched = True
                if clean_prim != new_is_primary:
                    new_is_primary = clean_prim
                    changes.append("основная" if clean_prim else "дополнительная")

            if "published" in updates:
                clean_pub = self._validate_published(updates["published"])
                touched = True
                if clean_pub != new_published:
                    new_published = clean_pub
                    changes.append("опубликована" if clean_pub else "скрыта")

            sort_key = "sortOrder" if "sortOrder" in updates else ("sort_order" if "sort_order" in updates else None)
            if sort_key is not None:
                val = updates[sort_key]
                if isinstance(val, bool) or not isinstance(val, int):
                    raise ValidationError("Поле sortOrder должно быть целым числом.")
                touched = True
                if val != new_sort_order:
                    new_sort_order = val
                    changes.append("порядок")

            if not touched:
                raise ValidationError("Не переданы поля для обновления карточки гида.")

            now = now_utc_iso()
            if new_is_primary:
                conn.execute(
                    "UPDATE guides SET is_primary = 0 WHERE locality = ? AND id != ?",
                    (new_locality, guide_id),
                )
            conn.execute(
                """
                UPDATE guides
                SET locality = ?, title = ?, spot = ?, summary = ?, note = ?, hero_hint = ?,
                    photo = ?, photo_alt = ?, is_primary = ?, published = ?, sort_order = ?, updated_at = ?
                WHERE id = ?
                """,
                (
                    new_locality, new_title, new_spot, new_summary, new_note, new_hero_hint,
                    new_photo, new_photo_alt, new_is_primary, new_published, new_sort_order, now, guide_id,
                ),
            )
            self._write_audit(
                conn,
                actor=actor,
                entity_type="guide",
                entity_id=str(guide_id),
                action="update",
                details=(
                    f"Обновлена карточка гида «{new_title}» ({new_locality}: {', '.join(changes)})."
                    if changes
                    else f"Подтверждена карточка гида «{new_title}» ({new_locality})."
                ),
                created_at=now,
            )
            row = conn.execute("SELECT * FROM guides WHERE id = ?", (guide_id,)).fetchone()
        return self._serialize_guide(row)

    def delete_guide(self, guide_id: int, actor: str = "staff") -> int:
        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            existing = conn.execute("SELECT id, title, locality FROM guides WHERE id = ?", (guide_id,)).fetchone()
            if existing is None:
                raise NotFoundError(f"Карточка гида #{guide_id} не найдена.")
            conn.execute("DELETE FROM guides WHERE id = ?", (guide_id,))
            self._write_audit(
                conn,
                actor=actor,
                entity_type="guide",
                entity_id=str(guide_id),
                action="delete",
                details=f"Удалена карточка гида «{existing['title']}» ({existing['locality']}).",
                created_at=now,
            )
        return guide_id

    # ------------------------------------------------------------------
    # Прямые эфиры, видеоконференции и вопросы жителей
    # ------------------------------------------------------------------

    def list_recordings(self, *, include_hidden: bool = False) -> list[dict[str, Any]]:
        with self.connect() as conn:
            return [dict(row) for row in conn.execute(
                """SELECT id, title, stream_url AS streamUrl, scheduled_at AS scheduledAt, hidden
                   FROM broadcast_recordings WHERE hidden=0 OR ? ORDER BY id DESC""", (include_hidden,)
            )]

    def remove_broadcast(self, *, archive: bool, actor: str) -> None:
        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            conn.execute("BEGIN IMMEDIATE")
            row = conn.execute("SELECT * FROM broadcast_config WHERE id=1").fetchone()
            if not row or not (row["title"] or row["stream_url"]):
                raise NotFoundError("Запись уже удалена.")
            if row["status"] == "live":
                raise ConflictError("Сначала завершите прямой эфир.")
            if archive:
                if not row["stream_url"] or row["status"] != "archive":
                    raise ValidationError("В архив можно перенести только запись со ссылкой.")
                conn.execute("""INSERT INTO broadcast_recordings(title, stream_url, scheduled_at) VALUES (?,?,?)
                                ON CONFLICT(stream_url) DO UPDATE SET title=excluded.title, scheduled_at=excluded.scheduled_at, hidden=0""",
                             (row["title"], row["stream_url"], row["scheduled_at"]))
            else:
                conn.execute("DELETE FROM broadcast_recordings WHERE stream_url=?", (row["stream_url"],))
            # Пустые настройки не дают начальным данным вернуться при перезапуске.
            conn.execute("""UPDATE broadcast_config SET status='hidden', title='', speaker='', scheduled_at='',
                            summary='', stream_url='', platform_label='', questions_open=0, updated_at=? WHERE id=1""", (now,))
            self._write_audit(conn, actor=actor, entity_type="broadcast", entity_id="1",
                              action="archive" if archive else "delete",
                              details="Запись перенесена в архив." if archive else "Запись удалена.", created_at=now)

    def delete_recording(self, recording_id: int, actor: str) -> None:
        with self._lock, self.connect() as conn:
            if not conn.execute("DELETE FROM broadcast_recordings WHERE id=?", (recording_id,)).rowcount:
                raise NotFoundError("Запись не найдена.")
            self._write_audit(conn, actor=actor, entity_type="broadcast", entity_id=str(recording_id),
                              action="delete", details="Удалена запись из архива.", created_at=now_utc_iso())

    def get_broadcast(self) -> dict[str, Any]:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM broadcast_config WHERE id = 1").fetchone()
        return self._serialize_broadcast(row)

    @staticmethod
    def _validate_stream_url(val: Any) -> str:
        if val is None or val == "":
            return ""
        if not isinstance(val, str):
            raise ValidationError("Ссылка на эфир должна быть строкой https:// или пустой.")
        if any(ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F for ch in val):
            raise ValidationError("Ссылка на эфир содержит недопустимые символы.")
        clean = val.strip()
        if not clean:
            return ""
        if len(clean) > 2000 or any(ch in "\"'<>" or ch.isspace() for ch in clean):
            raise ValidationError("Некорректная ссылка на эфир (используйте https:// без пробелов и кавычек).")
        parts = urlsplit(clean)
        if parts.scheme.lower() != "https" or not parts.netloc:
            raise ValidationError("Ссылка на эфир должна начинаться с https://.")
        return clean

    def update_broadcast(self, updates: dict[str, Any], actor: str = "staff") -> dict[str, Any]:
        with self._lock, self.connect() as conn:
            self._ensure_seed_broadcast(conn)
            cur = conn.execute("SELECT * FROM broadcast_config WHERE id = 1").fetchone()
            new_status = cur["status"]
            new_title = cur["title"]
            new_speaker = cur["speaker"]
            new_scheduled = cur["scheduled_at"]
            new_summary = cur["summary"]
            new_url = cur["stream_url"]
            new_platform = cur["platform_label"]
            new_q_open = int(cur["questions_open"])
            touched = False
            changes: list[str] = []

            if "status" in updates:
                val = str(updates["status"] or "").strip()
                if val not in VALID_BROADCAST_STATUSES:
                    raise ValidationError("Недопустимый статус эфира (live, scheduled, archive, hidden).")
                touched = True
                if val != new_status:
                    new_status = val
                    changes.append(f"статус={val}")

            if "title" in updates:
                val = updates["title"]
                if not isinstance(val, str) or len(val.strip()) < 3 or len(val.strip()) > 200:
                    raise ValidationError("Заголовок эфира обязателен (3–200 символов).")
                touched = True
                if val.strip() != new_title:
                    new_title = val.strip()
                    changes.append("заголовок")

            if "speaker" in updates:
                val = updates["speaker"] or ""
                if not isinstance(val, str) or len(val.strip()) > 200:
                    raise ValidationError("Поле спикера должно быть строкой до 200 символов.")
                touched = True
                if val.strip() != new_speaker:
                    new_speaker = val.strip()
                    changes.append("спикер")

            sched_key = "scheduledAt" if "scheduledAt" in updates else ("scheduled_at" if "scheduled_at" in updates else None)
            if sched_key is not None:
                val = updates[sched_key] or ""
                if not isinstance(val, str) or len(val.strip()) > 200:
                    raise ValidationError("Поле даты/времени должно быть строкой до 200 символов.")
                touched = True
                if val.strip() != new_scheduled:
                    new_scheduled = val.strip()
                    changes.append("дата/время")

            if "summary" in updates:
                val = updates["summary"] or ""
                if not isinstance(val, str) or len(val.strip()) > 1000:
                    raise ValidationError("Описание эфира должно быть строкой до 1000 символов.")
                touched = True
                if val.strip() != new_summary:
                    new_summary = val.strip()
                    changes.append("описание")

            url_key = "streamUrl" if "streamUrl" in updates else ("stream_url" if "stream_url" in updates else None)
            if url_key is not None:
                clean_url = self._validate_stream_url(updates[url_key])
                touched = True
                if clean_url != new_url:
                    new_url = clean_url
                    changes.append("ссылка")

            plat_key = "platformLabel" if "platformLabel" in updates else ("platform_label" if "platform_label" in updates else None)
            if plat_key is not None:
                val = updates[plat_key] or ""
                if not isinstance(val, str) or len(val.strip()) > 80:
                    raise ValidationError("Название площадки должно быть строкой до 80 символов.")
                touched = True
                if val.strip() != new_platform:
                    new_platform = val.strip()
                    changes.append("площадка")

            q_key = "questionsOpen" if "questionsOpen" in updates else ("questions_open" if "questions_open" in updates else None)
            if q_key is not None:
                clean_q = self._validate_published(updates[q_key])
                touched = True
                if clean_q != new_q_open:
                    new_q_open = clean_q
                    changes.append("вопросы=" + ("открыты" if clean_q else "закрыты"))

            if new_status == "scheduled":
                if len(new_title.strip()) < 3 or not upcoming_broadcast(new_scheduled):
                    raise ValidationError("Укажите тему и будущие дату и время встречи по Калининграду.")
            else:
                new_q_open = 0
            if not touched:
                raise ValidationError("Не переданы поля для обновления настроек эфира.")

            now = now_utc_iso()
            conn.execute(
                """
                UPDATE broadcast_config
                SET status = ?, title = ?, speaker = ?, scheduled_at = ?, summary = ?,
                    stream_url = ?, platform_label = ?, questions_open = ?, updated_at = ?
                WHERE id = 1
                """,
                (
                    new_status, new_title, new_speaker, new_scheduled, new_summary,
                    new_url, new_platform, new_q_open, now,
                ),
            )
            self._write_audit(
                conn,
                actor=actor,
                entity_type="broadcast",
                entity_id="1",
                action="update",
                details=(
                    f"Обновлён блок эфира/ВКС ({', '.join(changes)})."
                    if changes
                    else "Подтверждены настройки блока эфира/ВКС."
                ),
                created_at=now,
            )
            row = conn.execute("SELECT * FROM broadcast_config WHERE id = 1").fetchone()
        return self._serialize_broadcast(row)

    def close_broadcast_questions(
        self,
        *,
        actor: str = "staff",
        reason: str = "Приём вопросов закрыт после запуска студии эфира.",
    ) -> dict[str, Any]:
        """Persist closing of broadcast questions without altering status or validating expired dates."""
        with self._lock, self.connect() as conn:
            self._ensure_seed_broadcast(conn)
            row = conn.execute("SELECT * FROM broadcast_config WHERE id = 1").fetchone()
            if row and int(row["questions_open"]):
                now = now_utc_iso()
                conn.execute(
                    "UPDATE broadcast_config SET questions_open = 0, updated_at = ? WHERE id = 1",
                    (now,),
                )
                self._write_audit(
                    conn,
                    actor=actor,
                    entity_type="broadcast",
                    entity_id="1",
                    action="update",
                    details=reason,
                    created_at=now,
                )
                row = conn.execute("SELECT * FROM broadcast_config WHERE id = 1").fetchone()
        return self._serialize_broadcast(row)

    def create_broadcast_question(
        self,
        *,
        question: str,
        locality: str = "Весь округ",
        author_name: str = "",
    ) -> dict[str, Any]:
        if not isinstance(question, str):
            raise ValidationError("Введите текст вопроса.")
        clean_q = question.strip()
        if len(clean_q) < 5 or len(clean_q) > 1000:
            raise ValidationError("Текст вопроса должен содержать от 5 до 1000 символов.")
        clean_loc = (locality or "Весь округ").strip() if isinstance(locality, str) else "Весь округ"
        if not clean_loc:
            clean_loc = "Весь округ"
        if len(clean_loc) > 120:
            raise ValidationError("Название населённого пункта слишком длинное.")
        clean_author = (author_name or "").strip() if isinstance(author_name, str) else ""
        if len(clean_author) > 100:
            raise ValidationError("Имя должно быть не длиннее 100 символов.")

        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            self._ensure_seed_broadcast(conn)
            cfg = conn.execute("SELECT questions_open, status, title, scheduled_at FROM broadcast_config WHERE id = 1").fetchone()
            if not cfg or not accepts_questions(cfg):
                raise ConflictError("Приём вопросов к эфиру сейчас закрыт.")
            cur = conn.execute(
                """
                INSERT INTO broadcast_questions (author_name, locality, question, status, created_at)
                VALUES (?, ?, ?, 'new', ?)
                """,
                (clean_author, clean_loc, clean_q, now),
            )
            qid = int(cur.lastrowid)
        return {
            "id": qid,
            "locality": clean_loc,
            "createdAt": now,
        }

    def update_broadcast_question(self, qid: int, status: str, actor: str = "staff") -> dict[str, Any]:
        clean = str(status or "").strip()
        if clean not in VALID_QUESTION_STATUSES:
            raise ValidationError("Недопустимый статус вопроса (new, answered, hidden).")
        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            existing = conn.execute("SELECT id, status FROM broadcast_questions WHERE id = ?", (qid,)).fetchone()
            if existing is None:
                raise NotFoundError(f"Вопрос #{qid} не найден.")
            conn.execute("UPDATE broadcast_questions SET status = ? WHERE id = ?", (clean, qid))
            self._write_audit(
                conn,
                actor=actor,
                entity_type="broadcast_question",
                entity_id=str(qid),
                action="update",
                details=f"Статус вопроса к эфиру #{qid}: {existing['status']} → {clean}.",
                created_at=now,
            )
            row = conn.execute("SELECT * FROM broadcast_questions WHERE id = ?", (qid,)).fetchone()
        return self._serialize_broadcast_question(row)

    def delete_broadcast_question(self, qid: int, actor: str = "staff") -> int:
        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            existing = conn.execute("SELECT id FROM broadcast_questions WHERE id = ?", (qid,)).fetchone()
            if existing is None:
                raise NotFoundError(f"Вопрос #{qid} не найден.")
            conn.execute("DELETE FROM broadcast_questions WHERE id = ?", (qid,))
            self._write_audit(
                conn,
                actor=actor,
                entity_type="broadcast_question",
                entity_id=str(qid),
                action="delete",
                details=f"Удалён вопрос к эфиру #{qid}.",
                created_at=now,
            )
        return qid

    def list_broadcast_comments(
        self,
        *,
        include_hidden: bool = False,
        limit: int = 100,
    ) -> list[dict[str, Any]]:
        safe_limit = max(1, min(int(limit), 200))
        with self.connect() as conn:
            if include_hidden:
                rows = conn.execute(
                    "SELECT * FROM broadcast_comments ORDER BY id DESC LIMIT ?",
                    (safe_limit,),
                ).fetchall()
                return [self._serialize_broadcast_comment(r) for r in rows]
            rows = conn.execute(
                "SELECT * FROM broadcast_comments WHERE status = 'visible' ORDER BY id DESC LIMIT ?",
                (safe_limit,),
            ).fetchall()
        # Публичный чат отдаётся в хронологическом порядке (старые сверху, новые снизу).
        return [self._serialize_broadcast_comment(r) for r in reversed(rows)]

    def create_broadcast_comment(
        self,
        *,
        body: Any,
        locality: Any = "Весь округ",
        author_name: Any = "",
        is_staff: bool = False,
    ) -> dict[str, Any]:
        if not isinstance(body, str):
            raise ValidationError("Введите текст комментария.")
        normalized = body.replace("\r\n", "\n").replace("\r", "\n").strip()
        if any((ord(ch) < 0x20 and ch != "\n") or 0x7F <= ord(ch) <= 0x9F for ch in normalized):
            raise ValidationError("Комментарий содержит недопустимые управляющие символы.")
        if len(normalized) < 2 or len(normalized) > 400:
            raise ValidationError("Комментарий должен содержать от 2 до 400 символов.")
        clean_author = (author_name or "").strip() if isinstance(author_name, str) else ""
        if any(ord(ch) < 0x20 or 0x7F <= ord(ch) <= 0x9F for ch in clean_author):
            raise ValidationError("Имя содержит недопустимые символы.")
        if len(clean_author) > 60:
            raise ValidationError("Имя должно быть не длиннее 60 символов.")
        if is_staff and not clean_author:
            clean_author = "Администрация"
        clean_loc = (locality or "Весь округ").strip() if isinstance(locality, str) else "Весь округ"
        if not clean_loc or is_staff:
            clean_loc = "Весь округ"
        if len(clean_loc) > 120:
            raise ValidationError("Название населённого пункта слишком длинное.")

        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            cur = conn.execute(
                """
                INSERT INTO broadcast_comments (author_name, locality, body, is_staff, status, created_at)
                VALUES (?, ?, ?, ?, 'visible', ?)
                """,
                (clean_author, clean_loc, normalized, 1 if is_staff else 0, now),
            )
            cid = int(cur.lastrowid)
            row = conn.execute("SELECT * FROM broadcast_comments WHERE id = ?", (cid,)).fetchone()
        return self._serialize_broadcast_comment(row)

    def update_broadcast_comment(self, cid: int, status: Any, actor: str = "staff") -> dict[str, Any]:
        clean = str(status or "").strip()
        if clean not in VALID_COMMENT_STATUSES:
            raise ValidationError("Недопустимый статус комментария (visible, hidden).")
        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            existing = conn.execute("SELECT id, status FROM broadcast_comments WHERE id = ?", (cid,)).fetchone()
            if existing is None:
                raise NotFoundError(f"Комментарий #{cid} не найден.")
            conn.execute("UPDATE broadcast_comments SET status = ? WHERE id = ?", (clean, cid))
            self._write_audit(
                conn,
                actor=actor,
                entity_type="broadcast_comment",
                entity_id=str(cid),
                action="update",
                details=f"Статус комментария эфира #{cid}: {existing['status']} → {clean}.",
                created_at=now,
            )
            row = conn.execute("SELECT * FROM broadcast_comments WHERE id = ?", (cid,)).fetchone()
        return self._serialize_broadcast_comment(row)

    def delete_broadcast_comment(self, cid: int, actor: str = "staff") -> int:
        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            existing = conn.execute("SELECT id FROM broadcast_comments WHERE id = ?", (cid,)).fetchone()
            if existing is None:
                raise NotFoundError(f"Комментарий #{cid} не найден.")
            conn.execute("DELETE FROM broadcast_comments WHERE id = ?", (cid,))
            self._write_audit(
                conn,
                actor=actor,
                entity_type="broadcast_comment",
                entity_id=str(cid),
                action="delete",
                details=f"Удалён комментарий эфира #{cid}.",
                created_at=now,
            )
        return cid

    def clear_broadcast_comments(self, actor: str = "staff") -> int:
        now = now_utc_iso()
        with self._lock, self.connect() as conn:
            cur = conn.execute("DELETE FROM broadcast_comments")
            deleted = int(cur.rowcount or 0)
            self._write_audit(
                conn,
                actor=actor,
                entity_type="broadcast_comment",
                entity_id="all",
                action="delete",
                details=f"Очищен чат прямого эфира (удалено комментариев: {deleted}).",
                created_at=now,
            )
        return deleted
