"""Turn messy text into comparable keys.

Every function here is pure: same input, same output, no I/O.
"""
import re

# One spelling per street word. Left side = any spelling we see, right side = the one we keep.
STREET_WORDS = {
    "street": "st", "st": "st",
    "avenue": "ave", "ave": "ave", "av": "ave",
    "road": "rd", "rd": "rd",
    "lane": "ln", "ln": "ln",
    "drive": "dr", "dr": "dr",
    "pike": "pike", "pk": "pike", "pke": "pike",
    "boulevard": "blvd", "blvd": "blvd",
    "court": "ct", "ct": "ct",
    "place": "pl", "pl": "pl",
    "parkway": "pkwy", "pkwy": "pkwy",
    "highway": "hwy", "hwy": "hwy",
    "circle": "cir", "cir": "cir",
    "north": "n", "n": "n",
    "south": "s", "s": "s",
    "east": "e", "e": "e",
    "west": "w", "w": "w",
    "northwest": "nw", "nw": "nw",
    "northeast": "ne", "ne": "ne",
    "southwest": "sw", "sw": "sw",
    "southeast": "se", "se": "se",
}

# Everything from a suite/unit marker to the end of the string is dropped.
SUITE_PATTERN = re.compile(r"(\b(suite|ste|unit|apt|bldg|building)\b|#).*$")

# Website care labels -> CRM care_type labels.
CARE_MAP = {
    "Short-Term Rehabilitation & Nursing": "Skilled Nursing",
    "Memory Support": "Memory Care",
    "Assisted Living": "Assisted Living",
}


def _clean(text):
    """Lowercase, turn punctuation into spaces, collapse spaces."""
    text = str(text or "").lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def normalize_street(street):
    """'1120 West Main Street, Suite 4' -> '1120 w main st'"""
    text = SUITE_PATTERN.sub("", str(street or "").lower())
    words = _clean(text).split()
    return " ".join(STREET_WORDS.get(w, w) for w in words)


def is_po_box(street):
    """True for 'PO Box 517', 'P.O. Box 9', 'Post Office Box 1'. A PO box is not a physical address."""
    return bool(re.match(r"^(p\s*o|post office)\s*box\b", _clean(street)))


def split_street(normalized_street):
    """'1120 w main st' -> ('1120', 'w main st'). Number is '' if there isn't one."""
    parts = normalized_street.split(" ", 1)
    if parts and parts[0].isdigit():
        return parts[0], parts[1] if len(parts) > 1 else ""
    return "", normalized_street


def normalize_name(name):
    """'The Arbors at Bellhaven - Dayton' -> 'arbors at bellhaven dayton'"""
    text = str(name or "").lower().replace("&", " and ")
    words = _clean(text).split()
    words = ["rehabilitation" if w == "rehab" else w for w in words]
    words = ["center" if w == "centre" else w for w in words]
    text = " ".join(words).replace("health care", "healthcare")
    if text.startswith("the "):
        text = text[4:]
    return text


def normalize_zip(zip_code):
    """'44870-1234' -> '44870'. Keeps only digits, first 5."""
    return re.sub(r"\D", "", str(zip_code or ""))[:5]


def normalize_phone(phone):
    """'(614) 250-9447' -> '6142509447'"""
    return re.sub(r"\D", "", str(phone or ""))


def map_care_offerings(offerings):
    """'Assisted Living; Memory Support' -> ['Assisted Living', 'Memory Care'] (sorted)."""
    labels = [o.strip() for o in str(offerings or "").split(";") if o.strip()]
    return sorted({CARE_MAP.get(label, label) for label in labels})
