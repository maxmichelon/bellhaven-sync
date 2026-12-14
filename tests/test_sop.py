import pytest

from src.match import sop_path


@pytest.mark.parametrize("revenue, ar, expected", [
    (100, 50, "CHOW"),
    (100, 0, "REPARENT"),
    (0, 50, "REPARENT"),
    (None, None, "REPARENT"),
])
def test_sop_path(revenue, ar, expected):
    assert sop_path(revenue, ar) == expected
