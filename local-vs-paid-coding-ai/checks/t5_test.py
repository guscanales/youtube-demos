"""Hidden acceptance tests for T5 (natural_list conjunction / oxford_comma)."""
from humanize import natural_list

def test_default_unchanged():
    assert natural_list(["a", "b", "c"]) == "a, b and c"
    assert natural_list(["a", "b"]) == "a and b"
    assert natural_list(["a"]) == "a"
    assert natural_list([]) == ""

def test_or():
    assert natural_list(["a", "b", "c"], conjunction="or") == "a, b or c"
    assert natural_list(["a", "b"], conjunction="or") == "a or b"

def test_oxford():
    assert natural_list(["a", "b", "c"], oxford_comma=True) == "a, b, and c"
    assert natural_list(["a", "b"], oxford_comma=True) == "a and b"
    assert natural_list(["a", "b", "c", "d"], conjunction="or", oxford_comma=True) == "a, b, c, or d"

def test_non_strings():
    assert natural_list([1, 2, 3], conjunction="or") == "1, 2 or 3"
