"""Command line for rf-creditor."""
from __future__ import annotations

import argparse
import csv
import io
import json
import sys
from pathlib import Path

from . import __version__
from .ref import Result, check, create, format_rf


def _open(path: Path) -> io.StringIO:
    data = path.read_bytes()
    if data.startswith((b"\xff\xfe", b"\xfe\xff")):
        return io.StringIO(data.decode("utf-16"))
    return io.StringIO(data.decode("utf-8-sig"))


def _col(headers: list[str], aliases: tuple[str, ...], explicit: str | None) -> str | None:
    lower = {h.lower().strip().replace(" ", "_"): h for h in headers}
    if explicit:
        return lower.get(explicit.lower().replace(" ", "_")) if explicit not in headers else explicit
    for a in aliases:
        if a in lower:
            return lower[a]
    return None


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(
        prog="rf-creditor",
        description="Check and create ISO 11649 RF structured creditor references.",
    )
    p.add_argument("--version", action="version", version=f"rf-creditor {__version__}")
    sub = p.add_subparsers(dest="cmd", required=True)

    c = sub.add_parser("check", help="check one reference")
    c.add_argument("value")
    c.add_argument("--format", choices=("text", "json"), default="text")

    m = sub.add_parser("make", help="build an RF reference from a creditor reference body")
    m.add_argument("reference")
    m.add_argument("--spaced", action="store_true", help="print in spaced groups of four")
    m.add_argument("--format", choices=("text", "json"), default="text")

    s = sub.add_parser("csv", help="check a column of references")
    s.add_argument("file")
    s.add_argument("--col", help="column name (default: reference, rf, creditor_ref, scor, payment_ref)")
    s.add_argument("--format", choices=("text", "json"), default="text")

    a = p.parse_args(argv)
    if a.cmd == "check":
        r = check(a.value)
        if a.format == "json":
            json.dump(r.__dict__, sys.stdout, indent=2)
            sys.stdout.write("\n")
        else:
            print(f"{r.compact or a.value}: {'ok' if r.ok else r.reason}")
        return 0 if r.ok else 1
    if a.cmd == "make":
        try:
            ident = create(a.reference)
        except ValueError as e:
            print(f"error: {e}", file=sys.stderr)
            return 2
        out = format_rf(ident) if a.spaced else ident
        if a.format == "json":
            json.dump({"reference": ident, "spaced": format_rf(ident)}, sys.stdout, indent=2)
            sys.stdout.write("\n")
        else:
            print(out)
        return 0

    path = Path(a.file)
    try:
        with _open(path) as fh:
            reader = csv.DictReader(fh)
            if not reader.fieldnames:
                raise ValueError(f"{path}: no header row")
            col = _col(
                list(reader.fieldnames),
                ("reference", "rf", "rf_reference", "creditor_ref", "creditor_reference", "scor", "payment_ref"),
                a.col,
            )
            if col is None:
                raise ValueError(f"{path}: no reference column (use --col)")
            rows: list[Result] = []
            locs: list[str] = []
            for n, rec in enumerate(reader, start=1):
                rows.append(check(rec.get(col) or ""))
                locs.append(f"row {n}")
    except (OSError, ValueError, UnicodeDecodeError) as e:
        print(f"error: {e}", file=sys.stderr)
        return 2
    bad = [r for r in rows if not r.ok]
    if a.format == "json":
        json.dump(
            {"rows": len(rows), "ok": len(rows) - len(bad), "errors": len(bad), "results": [r.__dict__ for r in rows]},
            sys.stdout,
            indent=2,
        )
        sys.stdout.write("\n")
    else:
        print(f"{len(rows)} reference(s): {len(rows) - len(bad)} ok, {len(bad)} error(s)")
        for loc, r in zip(locs, rows):
            if not r.ok:
                print(f"{loc}: {r.raw}: {r.reason}")
    return 1 if bad else 0
