from duplicate_members import find_duplicates
from tests.builders import make_member_record


def _rows(*member_refs):
    return [make_member_record(member_ref=member_ref) for member_ref in member_refs]


def test_a_reference_on_two_rows_is_reported_once_with_its_count():
    assert find_duplicates(_rows("M900101", "M900102", "M900101")) == [("M900101", 2)]


def test_a_file_with_no_duplicate_gives_an_empty_list():
    assert find_duplicates(_rows("M900101", "M900102", "M900103")) == []


def test_duplicates_come_in_the_order_of_their_first_row():
    rows = _rows("M900102", "M900101", "M900102", "M900103", "M900101")
    assert find_duplicates(rows) == [("M900102", 2), ("M900101", 2)]


def test_the_result_holds_member_references_and_counts_only():
    result = find_duplicates(_rows("M900101", "M900101", "M900101"))
    assert [tuple(type(part) for part in item) for item in result] == [(str, int)]
