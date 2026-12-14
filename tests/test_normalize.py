import pytest

from src.normalize import (
    map_care_offerings,
    normalize_name,
    normalize_street,
    normalize_zip,
    parse_street,
)


@pytest.mark.parametrize("a, b", [
    ("1120 West Main Street", "1120 W Main St"),
    ("3313 Wilmington Pk", "3313 Wilmington Pike"),
    ("1250 NW Franklin Street", "1250 Northwest Franklin St"),
    ("750 Stewart Road", "750 Stewart Rd"),
    ("199 Barks Road West", "199 Barks Rd W"),
])
def test_same_street_written_two_ways(a, b):
    assert normalize_street(a) == normalize_street(b)


def test_units_and_suites_are_dropped():
    assert normalize_street("750 Stewart Rd., Suite 200") == "750 stewart rd"
    assert normalize_street("750 Stewart Road #4") == "750 stewart rd"
    assert normalize_street("750 Stewart Rd Apt 3B") == "750 stewart rd"


def test_po_box_is_flagged_not_comparable():
    assert parse_street("PO Box 517")["po_box"] is True
    assert parse_street("P.O. Box 9")["po_box"] is True
    assert parse_street("517 Box Elder Rd")["po_box"] is False


def test_unparseable_street_uses_fallback():
    result = parse_street("Building 4 Main Campus")
    assert result["fallback"] is True


def test_name_rules():
    assert normalize_name("Bellhaven Rehab & Nursing") == "bellhaven rehabilitation and nursing"
    assert normalize_name("Bellhaven Healthcare Centre of Ashland") == normalize_name(
        "Bellhaven Health Care Center of Ashland")
    assert normalize_name("The Arbors at Bellhaven - Dayton") == normalize_name("Arbors at Bellhaven Dayton")


def test_zip_and_care():
    assert normalize_zip("44870-1234") == "44870"
    assert map_care_offerings("Short-Term Rehabilitation & Nursing; Memory Support") == ["Memory Care", "Skilled Nursing"]
