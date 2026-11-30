import json
from pathlib import Path
from rf_creditor.cli import main
from rf_creditor.ref import create

EX = Path(__file__).resolve().parents[1] / "examples"


def test_check_ok(capsys):
    assert main(["check", "RF55TEST"]) == 0
    assert "ok" in capsys.readouterr().out


def test_check_bad():
    assert main(["check", "RF00TEST"]) == 1


def test_make(capsys):
    assert main(["make", "INV2026A"]) == 0
    assert capsys.readouterr().out.strip() == create("INV2026A")


def test_csv_clean():
    assert main(["csv", str(EX / "refs-clean.csv")]) == 0


def test_csv_messy(capsys):
    assert main(["csv", str(EX / "refs.csv"), "--format", "json"]) == 1
    data = json.loads(capsys.readouterr().out)
    assert data["errors"] >= 2
    reasons = {r["reason"] for r in data["results"] if not r["ok"]}
    assert "bad-check" in reasons


def test_missing():
    assert main(["csv", "/no/refs.csv"]) == 2
