> **Need to check an ISO 11649 RF creditor reference before you send a SEPA payment? Start here.**
> rf-creditor checks the Mod 97-10 check digits on one structured creditor reference or a CSV column, and can build a valid `RF` number from a reference body.

<div align="center">

# rf-creditor

**Do these RF structured creditor references have valid check digits?**

[![CI](https://github.com/purkat0301-sys/rf-creditor/actions/workflows/ci.yml/badge.svg)](https://github.com/purkat0301-sys/rf-creditor/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](pyproject.toml)
[![Dependencies: 0](https://img.shields.io/badge/dependencies-0-brightgreen.svg)](pyproject.toml)

<img src="docs/csv.svg" alt="rf-creditor csv reporting a bad check digit and a value that is not an RF reference" width="800">

<sub>Real output on the fictional file in <a href="examples">examples/</a>. Made with <a href="https://github.com/purkat0301-sys/readme-shots">readme-shots</a>.</sub>

</div>

---

## Why

A typo in a structured creditor reference (`RF18…`) will often still *look* like a payment reference. The two check digits after `RF` are there to catch that typo before the row is sent as a SEPA transfer. A passing check does **not** mean the reference was issued by a particular creditor, only that the digits are consistent with ISO 11649.

## Quick start

```bash
pip install git+https://github.com/purkat0301-sys/rf-creditor

rf-creditor check "RF18 5390 0754 7034"
rf-creditor make INV2026A
rf-creditor csv payments.csv
```

`check` and `csv` accept spaces and hyphens. `make` builds `RF` + check digits + your 1–21 character body. `--format json` is available.

## What it checks

The compact form must be `RF`, two decimal check digits, and a 1–21 character alphanumeric body (total length 5–25). The check is ISO 7064 Mod 97-10: the body followed by `RF` and the check digits, with letters as 10–35, must be 1 modulo 97.

Exit codes: `0` all ok, `1` one or more bad references, `2` usage or read error.

The examples use fictional bodies such as `TEST` and `INV2026A`, plus the widely cited worked example `RF18 5390 0754 7034`.

## Use it in CI

```yaml
- run: pip install git+https://github.com/purkat0301-sys/rf-creditor
- run: rf-creditor csv payments.csv
```

## Limitations

- A valid check digit is not a lookup in any creditor or bank register.
- National schemes (Finnish viitenumero, Norwegian KID, and so on) are not parsed in 0.1.0 unless they have already been wrapped as an RF reference.
- Tested against [python-stdnum](https://arthurdejong.org/python-stdnum/) as an **eval oracle only** (see [docs/EVAL.md](docs/EVAL.md)). That library is not a runtime dependency and none of its code is bundled.

## Compared with other options

[python-stdnum](https://arthurdejong.org/python-stdnum/) and several Node/.NET libraries implement ISO 11649. rf-creditor is a zero-dependency CLI and CSV checker. A GitHub search on 2026-12-01 did not find a Python CLI with this scope.

Related: [secid-check](https://github.com/purkat0301-sys/secid-check), [recon-kit](https://github.com/purkat0301-sys/recon-kit).

## Develop

```bash
python -m pip install -r requirements-dev.txt -e .
python -m pytest
# optional oracle, not used in CI:
python -m pip install python-stdnum
python eval/stdnum_eval.py
```

Dependencies are pinned in `requirements-dev.txt`, and the workflow actions are pinned to commit SHAs. Plan: [ROADMAP.md](ROADMAP.md). Changes: [CHANGELOG.md](CHANGELOG.md). How it was checked: [docs/EVAL.md](docs/EVAL.md).

## License

MIT, see [LICENSE](LICENSE).
