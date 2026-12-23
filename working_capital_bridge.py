"""Reconcile operating working-capital balances with signed adjustments and reported cash effects."""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from decimal import Decimal, InvalidOperation


def number(value, label):
    if isinstance(value, bool) or value is None:
        raise ValueError(f"{label}: expected a finite number")
    try:
        result = Decimal(str(value))
    except (InvalidOperation, ValueError, TypeError):
        raise ValueError(f"{label}: expected a finite number") from None
    if not result.is_finite():
        raise ValueError(f"{label}: expected a finite number")
    return result


def nonnegative(value, label):
    result = number(value, label)
    if result < 0:
        raise ValueError(f"{label}: cannot be negative")
    return result


def iso(value):
    if not isinstance(value, str):
        raise ValueError("date must be YYYY-MM-DD")
    parsed = date.fromisoformat(value)
    if str(parsed) != value:
        raise ValueError("date must be YYYY-MM-DD")
    return parsed


def identifier(value, label):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{label}: nonempty text required")
    return value.strip()


def analyze(data):
    start, end = iso(data["start"]), iso(data["end"])
    if end <= start:
        raise ValueError("end must follow start")
    tolerance = nonnegative(data.get("tolerance", "0.01"), "tolerance")
    records = data["accounts"]
    if not isinstance(records,list) or not records:
        raise ValueError("accounts list must not be empty")
    names, lines = set(), []
    total = Decimal(0)
    initial_nwc = closing_nwc = Decimal(0)
    for row in records:
        name = identifier(row["name"], "name")
        if name in names:
            raise ValueError("duplicate account")
        names.add(name)
        kind = row["kind"]
        if kind not in {"asset", "liability"}:
            raise ValueError("kind must be asset or liability")
        opening = nonnegative(row["opening"], name)
        closing = nonnegative(row["closing"], name)
        noncash = number(row.get("noncash_change",0), "noncash_change")
        sign = Decimal(1) if kind == "asset" else Decimal(-1)
        organic_delta = closing - opening - noncash
        cash_effect = -sign * organic_delta
        initial_nwc += sign*opening
        closing_nwc += sign*closing
        total += cash_effect
        lines.append({"name": name, "gross_balance_change":closing-opening,
                      "noncash_change":noncash, "cash_effect":cash_effect})
    reported = number(data["reported_cash_effect"], "reported_cash_effect")
    residual = reported - total
    return {"opening_nwc":initial_nwc,"closing_nwc":closing_nwc,"cash_effect":total,
            "reported_cash_effect":reported,"residual": residual,
            "reconciled":abs(residual)<=tolerance,"accounts":lines}

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="JSON input file, or - for stdin")
    args = parser.parse_args(argv)
    try:
        if args.input == "-":
            data = json.load(sys.stdin, parse_float=Decimal)
        else:
            with open(args.input, encoding="utf-8") as stream:
                data = json.load(stream, parse_float=Decimal)
        if not isinstance(data, dict):
            raise ValueError("expected a JSON object")
        report = analyze(data)
        print(json.dumps(report, default=str, indent=2, sort_keys=True))
    except (OSError, KeyError, TypeError, ValueError, ArithmeticError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
