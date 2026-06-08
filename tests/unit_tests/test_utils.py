from datetime import datetime

import pytest

from utils import parse_date


def test_parse_date_valid_format():
    date_str = "2024-12-31 23:59:59"
    expected = datetime(2024, 12, 31, 23, 59, 59)

    assert parse_date(date_str) == expected


def test_parse_date_invalid_format():
    with pytest.raises(ValueError, match="does not match format"):
        parse_date("31/12/2024")
