"""Hidden check for T1: the regression cases from the real fix, PR #479 (python-humanize/humanize)."""
import datetime as dt
import pytest
from freezegun import freeze_time
import humanize

FROZEN_DATE = "2010-02-02"   # same frozen "now" as tests/test_time.py

@freeze_time(FROZEN_DATE)
@pytest.mark.parametrize("value, expected", [
    (dt.datetime(9999, 12, 31), "7,995 years from now"),
    (dt.timedelta(days=-800_000), "2,192 years from now"),
])
def test_naturaltime_far_future(value, expected):
    assert humanize.naturaltime(value) == expected

def test_precisedelta_far_future():
    assert humanize.precisedelta(dt.timedelta(days=-800_000), minimum_unit="seconds") == "2,191 years, 9 months and 10 days"
