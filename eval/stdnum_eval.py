#!/usr/bin/env python3
"""Compare rf-creditor with python-stdnum's iso11649 module (eval oracle only)."""
from __future__ import annotations
import random, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from rf_creditor.ref import check, create

try:
    from stdnum import iso11649
except ImportError:
    print("python-stdnum is not installed; pip install python-stdnum to run this eval")
    sys.exit(2)

def main() -> int:
    rng = random.Random(20261201)
    rows = []
    # known example
    rows.append(("RF18539007547034", check("RF18539007547034").ok, iso11649.is_valid("RF18539007547034")))
    alphabet = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"
    for n in range(1, 22):
        for _ in range(20):
            body = "".join(rng.choice(alphabet) for _ in range(n))
            ident = create(body)
            if rng.random() < 0.3:
                # break the check digits
                d0 = (int(ident[2]) + 1) % 10
                ident = ident[:2] + str(d0) + ident[3:]
            rows.append((ident, check(ident).ok, iso11649.is_valid(ident)))
    disagree = [r for r in rows if r[1] != r[2]]
    print(f"compared {len(rows)} references; disagreements: {len(disagree)}")
    for ident, ours, theirs in disagree[:20]:
        print(f"  {ident}: rf-creditor={ours} stdnum={theirs}")
    return 1 if disagree else 0

if __name__ == "__main__":
    raise SystemExit(main())
