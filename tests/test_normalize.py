from src.normalize import (
    is_po_box,
    map_care_offerings,
    normalize_name,
    normalize_street,
    normalize_zip,
)


def test_street_abbreviations_collapse_to_one_form():
    assert normalize_street("1120 West Main Street") == normalize_street("1120 W Main St") == "1120 w main st"
    assert normalize_street("3313 Wilmington Pk") == normalize_street("3313 Wilmington Pike")
    assert normalize_street("1250 Northwest Franklin St") == normalize_street("1250 NW Franklin Street")


def test_street_drops_suite_and_punctuation():
    assert normalize_street("750 Stewart Rd., Suite 200") == "750 stewart rd"
    assert normalize_street("750 Stewart Road #4") == "750 stewart rd"


def test_name_rules():
    assert normalize_name("Bellhaven Rehab & Nursing") == "bellhaven rehabilitation and nursing"
    assert normalize_name("Bellhaven Healthcare Centre of Ashland") == normalize_name(
        "Bellhaven Health Care Center of Ashland")
    assert normalize_name("The Arbors at Bellhaven - Dayton") == normalize_name("Arbors at Bellhaven Dayton")


def test_zip_and_care_and_po_box():
    assert normalize_zip("44870-1234") == "44870"
    assert map_care_offerings("Short-Term Rehabilitation & Nursing; Memory Support") == ["Memory Care", "Skilled Nursing"]
    assert is_po_box("PO Box 517") and is_po_box("P.O. Box 9")
    assert not is_po_box("517 Box Elder Rd")
