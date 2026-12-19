import re

SPECIES_RU = {
    "apple": "Яблоня",
    "blueberry": "Голубика",
    "cherry": "Вишня",
    "corn": "Кукуруза",
    "grape": "Виноград",
    "orange": "Апельсин",
    "peach": "Персик",
    "pepper": "Перец",
    "potato": "Картофель",
    "raspberry": "Малина",
    "soybean": "Соя",
    "squash": "Тыква",
    "strawberry": "Клубника",
    "tomato": "Томат",
}

DISEASE_RU = {
    "apple scab": "парша",
    "black rot": "чёрная гниль",
    "cedar apple rust": "ржавчина",
    "powdery mildew": "мучнистая роса",
    "cercospora leaf spot": "церкоспороз",
    "common rust": "обыкновенная ржавчина",
    "northern leaf blight": "северная пятнистость листьев",
    "esca": "эска",
    "black measles": "эска",
    "leaf blight": "пятнистость листьев",
    "isariopsis leaf spot": "пятнистость листьев",
    "haunglongbing": "цитрусовое позеленение",
    "bacterial spot": "бактериальная пятнистость",
    "early blight": "альтернариоз",
    "late blight": "фитофтороз",
    "leaf scorch": "ожог листьев",
    "leaf mold": "бурая пятнистость",
    "septoria leaf spot": "септориоз",
    "spider mites": "паутинный клещ",
    "two-spotted spider mite": "паутинный клещ",
    "target spot": "бурая пятнистость",
    "yellow leaf curl virus": "вирус жёлтой курчавости",
    "mosaic virus": "вирус мозаики",
}

_SPECIES_PREFIXES = [
    ("corn (maize)", "corn"),
    ("cherry (including sour)", "cherry"),
    ("pepper, bell", "pepper"),
]


def split_label(label: str):
    low = (label or "").strip().lower()
    for prefix, key in _SPECIES_PREFIXES:
        if low.startswith(prefix):
            return key, low[len(prefix):].strip()
    parts = low.split(" ", 1)
    return parts[0], (parts[1].strip() if len(parts) > 1 else "")


def _translate_disease(raw: str) -> str:
    found = []
    for key, ru in sorted(DISEASE_RU.items(), key=lambda kv: -len(kv[0])):
        if key in raw and ru not in found:
            found.append(ru)
            raw = raw.replace(key, " ")
    return ", ".join(found)


def localized_name(label: str) -> str:
    species_key, rest = split_label(label)
    species = SPECIES_RU.get(species_key, species_key.title())
    if not rest or rest == "healthy":
        return f"{species} (здоровое растение)"
    rest = re.sub(r"\([^)]*\)", " ", rest) if not _translate_disease(rest) else rest
    disease = _translate_disease(rest)
    return f"{species}: {disease}" if disease else species


def image_for(label: str) -> str:
    species_key, _ = split_label(label)
    if species_key in SPECIES_RU:
        return f"/static/plants/{species_key}.jpg"
    return "/static/placeholder.png"
