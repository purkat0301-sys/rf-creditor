from rf_creditor.ref import check, check_digits_for, compact, create, format_rf


def test_known_example():
    # Widely cited worked example for ISO 11649 (body 539007547034, check 18).
    r = check("RF18 5390 0754 7034")
    assert r.ok and r.compact == "RF18539007547034" and r.reference == "539007547034"


def test_create_roundtrip():
    ident = create("INV2026A")
    assert ident.startswith("RF") and check(ident).ok
    assert check(ident).reference == "INV2026A"
    assert create("inv2026a") == ident


def test_format():
    assert format_rf("RF18539007547034") == "RF18 5390 0754 7034"
    assert compact("rf18-5390-0754-7034") == "RF18539007547034"


def test_bad():
    assert check("").reason == "empty"
    assert check("INV2026A").reason == "bad-format"
    assert check("RF1").reason == "bad-length"
    assert check("RF00TEST").reason == "bad-check"
    assert check("RF55TEST").ok


def test_check_digits_reject_long():
    try:
        check_digits_for("A" * 22)
        assert False
    except ValueError:
        pass
