from ma_khuyen_mai import clean_codes, new_codes


def test_clean_empty_batch():
    assert clean_codes([]) == []


def test_clean_only_whitespace():
    assert clean_codes(["", "   ", "\t\n"]) == []


def test_clean_same_code_three_styles():
    assert clean_codes(["giam20", " GIAM20 ", "Giam20"]) == ["GIAM20"]


def test_new_codes_case_insensitive_duplicate():
    assert new_codes(["GIAM20", "sanbay"], ["giam20", "SanBay ", "TET2026"]) == ["TET2026"]


def test_new_codes_none_new():
    assert new_codes(["A1", "B2"], ["a1", " b2 "]) == []