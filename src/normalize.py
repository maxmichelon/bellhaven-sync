"""Turn messy text into comparable keys.

Streets are parsed with the usaddress library and each part is standardized with
USPS Publication 28 dictionaries (src/usps_abbrev.py). Every function is pure:
same input, same output, no I/O.
"""
import re

import usaddress

from src.usps_abbrev import DIRECTIONALS, SECONDARY_UNITS, SUFFIX_LOOKUP

# Website care labels -> CRM care_type labels.
CARE_MAP = {
    "Short-Term Rehabilitation & Nursing": "Skilled Nursing",
    "Memory Support": "Memory Care",
    "Assisted Living": "Assisted Living",
}

# The street key is built from these usaddress parts, in this order. Units are left out on purpose.
KEY_PARTS = [
    "AddressNumber",
    "StreetNamePreDirectional",
    "StreetNamePreModifier",
    "StreetNamePreType",
    "StreetName",
    "StreetNamePostType",
    "StreetNamePostDirectional",
]


def _clean(text):
    """Lowercase, turn punctuation into spaces, collapse spaces."""
    text = str(text or "").lower()
    text = re.sub(r"[^\w\s]", " ", text)
    return " ".join(text.split())


def _standardize(label, value):
    """Standardize one usaddress part with the Pub 28 dictionaries."""
    value = _clean(value)
    if label in ("StreetNamePreDirectional", "StreetNamePostDirectional"):
        return DIRECTIONALS.get(value, value)
    if label in ("StreetNamePostType", "StreetNamePreType"):
        return SUFFIX_LOOKUP.get(value, value)
    return value


def _fallback_key(street):
    """Old word-by-word approach, used only when usaddress can't parse the street."""
    words = _clean(street).split()
    # Drop a secondary unit and everything after it ("suite 200", "unit b").
    for i, w in enumerate(words):
        if w in SECONDARY_UNITS:
            words = words[:i]
            break
    words = [DIRECTIONALS.get(w, w) for w in words]
    if words:
        words[-1] = SUFFIX_LOOKUP.get(words[-1], words[-1])
    return " ".join(words)


def parse_street(street):
    """Return {'key': str, 'po_box': bool, 'fallback': bool}.

    key      = number + predirectional + street name + suffix + postdirectional (lowercase, no units)
    po_box   = True for a PO box; it is not a physical address, so the matcher treats it as "not comparable"
    fallback = True when usaddress could not parse it and the word-by-word approach was used
    """
    street = str(street or "").strip()
    if not street:
        return {"key": "", "po_box": False, "fallback": False}
    street = street.replace("#", " # ")  # lets usaddress see "#4" as a unit

    try:
        parts, address_type = usaddress.tag(street)
    except usaddress.RepeatedLabelError:
        return {"key": _fallback_key(street), "po_box": False, "fallback": True}

    if address_type == "PO Box" or "USPSBoxType" in parts:
        return {"key": "po box " + _clean(parts.get("USPSBoxID", "")), "po_box": True, "fallback": False}

    if address_type != "Street Address" or "AddressNumber" not in parts or "StreetName" not in parts:
        return {"key": _fallback_key(street), "po_box": False, "fallback": True}

    pieces = [_standardize(label, parts[label]) for label in KEY_PARTS if label in parts]
    return {"key": " ".join(p for p in pieces if p), "po_box": False, "fallback": False}


def normalize_street(street):
    """'1120 West Main Street, Suite 4' -> '1120 w main st'"""
    return parse_street(street)["key"]


def is_po_box(street):
    return parse_street(street)["po_box"]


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
