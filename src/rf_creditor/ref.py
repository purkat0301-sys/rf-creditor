"""ISO 11649 RF structured creditor references.

The check digits use ISO 7064 Mod 97-10, the same family of check as IBAN.
This code is written from the public standard, not copied from another library.
"""
from __future__ import annotations

import re
from dataclasses import dataclass

_ALNUM = re.compile(r"^[A-Z0-9]+$")


@dataclass(frozen=True)
class Result:
    raw: str
    compact: str
    ok: bool
    reason: str  # ok, empty, bad-format, bad-length, bad-check
    reference: str = ""  # the part after RF and the two check digits
    check_digits: str = ""


def compact(s: str) -> str:
    return re.sub(r"[\s\-]", "", s).upper()


def _mod97(s: str) -> int:
    acc = 0
    for ch in s:
        if ch.isdigit():
            acc = (acc * 10 + int(ch)) % 97
        elif "A" <= ch <= "Z":
            acc = (acc * 100 + (ord(ch) - 55)) % 97
        else:
            raise ValueError(ch)
    return acc


def check_digits_for(reference: str) -> str:
    """Two check digits to follow 'RF' for this creditor reference."""
    body = compact(reference)
    if body == "" or not _ALNUM.fullmatch(body) or len(body) > 21:
        raise ValueError("reference must be 1 to 21 letters or digits")
    return f"{(98 - _mod97(body + 'RF00')):02d}"


def create(reference: str) -> str:
    body = compact(reference)
    return "RF" + check_digits_for(body) + body


def format_rf(s: str) -> str:
    c = compact(s)
    # RF + groups of four
    parts = [c[:4]] + [c[i : i + 4] for i in range(4, len(c), 4)]
    return " ".join(p for p in parts if p)


def check(s: str) -> Result:
    raw = s
    c = compact(s)
    if c == "":
        return Result(raw, c, False, "empty")
    if not c.startswith("RF"):
        return Result(raw, c, False, "bad-format")
    if len(c) < 5 or len(c) > 25:
        return Result(raw, c, False, "bad-length")
    if not re.fullmatch(r"RF[0-9]{2}[A-Z0-9]+", c):
        return Result(raw, c, False, "bad-format")
    try:
        ok = _mod97(c[4:] + c[:4]) == 1
    except ValueError:
        return Result(raw, c, False, "bad-format")
    if not ok:
        return Result(raw, c, False, "bad-check", reference=c[4:], check_digits=c[2:4])
    return Result(raw, c, True, "ok", reference=c[4:], check_digits=c[2:4])
