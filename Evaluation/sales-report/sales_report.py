#!/usr/bin/env python3
"""
sales_report.py — Clean a messy point-of-sale CSV export and produce a summary report.

Usage:
    python sales_report.py input.csv
    python sales_report.py input.csv --outdir reports
    python sales_report.py input.csv --top 10

Outputs (written to the output folder, default: current directory):
    cleaned_sales.csv   Tidy, de-duplicated, validated rows with a computed line_total.
    report.md           Human-readable summary (Markdown / plain text).
    summary.json         Machine-readable summary with the same numbers.

Standard library only — no third-party packages required.
"""

import argparse
import csv
import json
import os
import re
import sys
from collections import defaultdict
from datetime import datetime

# ----------------------------------------------------------------------------
# Configuration
# ----------------------------------------------------------------------------

# The columns we expect, by their canonical (normalized) names.
EXPECTED_COLUMNS = ["order_id", "date", "customer", "product", "quantity", "unit_price"]

# Acronyms to preserve in product names. Title-casing alone would render "USB-C"
# as "Usb-C"; after title-casing we restore each of these to its canonical form.
# Add your own here (case doesn't matter on the left — the value is what gets shown).
PRESERVE_ACRONYMS = [
    "USB-C", "USB-A", "USB", "HDMI", "4K", "8K", "HD", "LED", "LCD",
    "TV", "PC", "SSD", "HDD", "RAM", "CPU", "GPU", "AC", "DC", "IP",
]

# Date formats we try, in order. The first one that parses wins.
# NOTE: slash dates are read US-style, month first (01/05/2026 -> Jan 5).
DATE_FORMATS = [
    "%Y-%m-%d",     # 2026-01-05
    "%m/%d/%Y",     # 01/05/2026
    "%m/%d/%y",     # 01/05/26
    "%b %d, %Y",    # Jan 5, 2026
    "%B %d, %Y",    # January 5, 2026
    "%b %d %Y",     # Jan 5 2026  (no comma)
    "%d %b %Y",     # 5 Jan 2026
]


# ----------------------------------------------------------------------------
# Small parsing helpers — each returns a clean value or raises ValueError
# ----------------------------------------------------------------------------

def normalize_header(name):
    """Lowercase, trim, and collapse internal whitespace so 'Unit Price ' == 'unit_price'-ish.

    We map a few common spellings to our canonical column names so the script is
    tolerant of extra spaces, case, and space-vs-underscore in the header row.
    """
    key = re.sub(r"\s+", " ", (name or "").strip().lower())
    aliases = {
        "order id": "order_id",
        "orderid": "order_id",
        "order_id": "order_id",
        "date": "date",
        "customer": "customer",
        "customer name": "customer",
        "product": "product",
        "product name": "product",
        "item": "product",
        "quantity": "quantity",
        "qty": "quantity",
        "unit price": "unit_price",
        "unit_price": "unit_price",
        "price": "unit_price",
    }
    return aliases.get(key, key.replace(" ", "_"))


def parse_date(raw):
    """Parse a date in any of the known formats and return an ISO 'YYYY-MM-DD' string."""
    text = (raw or "").strip()
    if not text:
        raise ValueError("empty date")
    for fmt in DATE_FORMATS:
        try:
            return datetime.strptime(text, fmt).strftime("%Y-%m-%d")
        except ValueError:
            continue
    raise ValueError("unrecognized date format: %r" % raw)


def parse_price(raw):
    """Parse a price like '$1,299.00', '1299', or '  19.99 ' into a float."""
    text = (raw or "").strip()
    # Drop currency symbols, thousands separators, and surrounding whitespace.
    cleaned = re.sub(r"[,$\s]", "", text)
    if cleaned == "":
        raise ValueError("empty price")
    value = float(cleaned)  # raises ValueError if non-numeric
    if value <= 0:
        raise ValueError("price must be positive (got %s)" % value)
    return value


def parse_quantity(raw):
    """Parse a quantity like ' 3 ' or '2' into a positive integer."""
    text = (raw or "").strip()
    if text == "":
        raise ValueError("empty quantity")
    # Accept "3" and "3.0" but reject "3.5" — quantities are whole units.
    value = float(text)  # raises ValueError if non-numeric
    if value != int(value):
        raise ValueError("quantity must be a whole number (got %s)" % text)
    value = int(value)
    if value <= 0:
        raise ValueError("quantity must be positive (got %s)" % value)
    return value


def clean_text(raw):
    """Trim leading/trailing whitespace and collapse internal runs of whitespace."""
    return re.sub(r"\s+", " ", (raw or "").strip())


# Pre-compile one case-insensitive pattern per acronym, longest first so that
# e.g. "USB-C" is restored before the shorter "USB" is considered.
_ACRONYM_PATTERNS = [
    (re.compile(r"(?<![A-Za-z0-9])" + re.escape(a) + r"(?![A-Za-z0-9])", re.IGNORECASE), a)
    for a in sorted(PRESERVE_ACRONYMS, key=len, reverse=True)
]


def normalize_product(raw):
    """Title-case a product name, then restore known acronyms to their canonical form."""
    name = clean_text(raw).title()
    for pattern, canonical in _ACRONYM_PATTERNS:
        name = pattern.sub(canonical, name)
    return name


# ----------------------------------------------------------------------------
# Core processing
# ----------------------------------------------------------------------------

def load_rows(input_path):
    """Read the CSV, returning (list_of_dicts, header_map). Fails cleanly on bad input."""
    if not os.path.isfile(input_path):
        raise SystemExit("Error: input file not found: %s" % input_path)

    with open(input_path, newline="", encoding="utf-8-sig") as fh:
        reader = csv.reader(fh)
        try:
            raw_header = next(reader)
        except StopIteration:
            raise SystemExit("Error: the input file is empty.")

        # Map each incoming column position to a canonical name.
        header = [normalize_header(h) for h in raw_header]
        missing = [c for c in EXPECTED_COLUMNS if c not in header]
        if missing:
            raise SystemExit(
                "Error: the CSV is missing expected column(s): %s\n"
                "Found columns: %s\n"
                "Expected (in any order, spaces/case tolerated): %s"
                % (", ".join(missing), ", ".join(raw_header), ", ".join(EXPECTED_COLUMNS))
            )

        rows = []
        for line_no, values in enumerate(reader, start=2):  # start=2: header is line 1
            if not any((v or "").strip() for v in values):
                # Entirely blank line — count it as skipped later via empty dict marker.
                rows.append(("__BLANK__", line_no, {}))
                continue
            record = {}
            for idx, name in enumerate(header):
                record[name] = values[idx] if idx < len(values) else ""
            rows.append(("__ROW__", line_no, record))
    return rows


def process(rows):
    """Clean, validate, and de-duplicate. Returns (cleaned, stats)."""
    cleaned = []
    seen = set()               # signatures of rows already kept, for de-duplication
    skipped_reasons = defaultdict(int)
    total_read = 0
    duplicates = 0

    for kind, line_no, record in rows:
        if kind == "__BLANK__":
            skipped_reasons["blank row"] += 1
            continue

        total_read += 1

        order_id = clean_text(record.get("order_id"))
        product = clean_text(record.get("product"))

        # --- required identity fields ---
        if not order_id:
            skipped_reasons["missing order_id"] += 1
            continue
        if not product:
            skipped_reasons["missing product"] += 1
            continue

        # --- numeric fields ---
        try:
            unit_price = parse_price(record.get("unit_price"))
        except ValueError as exc:
            skipped_reasons["invalid price (%s)" % _reason(exc)] += 1
            continue
        try:
            quantity = parse_quantity(record.get("quantity"))
        except ValueError as exc:
            skipped_reasons["invalid quantity (%s)" % _reason(exc)] += 1
            continue

        # --- date ---
        try:
            date_iso = parse_date(record.get("date"))
        except ValueError:
            skipped_reasons["unparseable date"] += 1
            continue

        customer = clean_text(record.get("customer"))
        product = normalize_product(product)   # normalize capitalization, keep acronyms
        line_total = round(unit_price * quantity, 2)

        # --- de-duplicate fully identical rows ---
        signature = (order_id, date_iso, customer, product, quantity, unit_price)
        if signature in seen:
            duplicates += 1
            continue
        seen.add(signature)

        cleaned.append({
            "order_id": order_id,
            "date": date_iso,
            "customer": customer,
            "product": product,
            "quantity": quantity,
            "unit_price": round(unit_price, 2),
            "line_total": line_total,
        })

    stats = {
        "rows_read": total_read,
        "rows_kept": len(cleaned),
        "duplicates_removed": duplicates,
        "rows_skipped": sum(skipped_reasons.values()),
        "skipped_reasons": dict(skipped_reasons),
    }
    return cleaned, stats


def _reason(exc):
    """Shorten an exception message into a stable bucket label for the reasons tally."""
    msg = str(exc)
    if "positive" in msg or "zero" in msg:
        return "zero or negative"
    if "non-numeric" in msg or "could not convert" in msg or "float" in msg:
        return "non-numeric"
    if "whole number" in msg:
        return "not a whole number"
    if "empty" in msg:
        return "blank"
    return "other"


def build_summary(cleaned, stats, top_n):
    """Compute all the aggregate numbers for the report."""
    total_revenue = round(sum(r["line_total"] for r in cleaned), 2)
    total_units = sum(r["quantity"] for r in cleaned)
    order_count = len(cleaned)
    avg_order_value = round(total_revenue / order_count, 2) if order_count else 0.0

    by_product = defaultdict(lambda: {"revenue": 0.0, "units": 0})
    by_month = defaultdict(float)
    by_customer = defaultdict(float)

    for r in cleaned:
        by_product[r["product"]]["revenue"] += r["line_total"]
        by_product[r["product"]]["units"] += r["quantity"]
        by_month[r["date"][:7]] += r["line_total"]          # YYYY-MM
        by_customer[r["customer"] or "(unknown)"] += r["line_total"]

    product_rows = sorted(
        ({"product": p, "revenue": round(v["revenue"], 2), "units": v["units"]}
         for p, v in by_product.items()),
        key=lambda x: (-x["revenue"], x["product"]),
    )
    month_rows = sorted(
        ({"month": m, "revenue": round(v, 2)} for m, v in by_month.items()),
        key=lambda x: x["month"],
    )
    customer_rows = sorted(
        ({"customer": c, "revenue": round(v, 2)} for c, v in by_customer.items()),
        key=lambda x: (-x["revenue"], x["customer"]),
    )[:top_n]

    return {
        "totals": {
            "total_revenue": total_revenue,
            "total_orders": order_count,
            "total_units": total_units,
            "average_order_value": avg_order_value,
        },
        "by_product": product_rows,
        "by_month": month_rows,
        "top_customers": customer_rows,
        "data_quality": stats,
    }


# ----------------------------------------------------------------------------
# Output writers
# ----------------------------------------------------------------------------

def write_cleaned_csv(path, cleaned):
    fieldnames = ["order_id", "date", "customer", "product",
                  "quantity", "unit_price", "line_total"]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(cleaned)


def write_summary_json(path, summary):
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=2)
        fh.write("\n")


def _money(x):
    return "${:,.2f}".format(x)


def write_report_md(path, summary, top_n):
    t = summary["totals"]
    dq = summary["data_quality"]
    lines = []
    lines.append("# Sales Summary Report")
    lines.append("")
    lines.append("## Overview")
    lines.append("")
    lines.append("- **Total revenue:** %s" % _money(t["total_revenue"]))
    lines.append("- **Valid orders:** %d" % t["total_orders"])
    lines.append("- **Units sold:** %d" % t["total_units"])
    lines.append("- **Average order value:** %s" % _money(t["average_order_value"]))
    lines.append("")

    lines.append("## Revenue by product (high → low)")
    lines.append("")
    lines.append("| Product | Revenue | Units |")
    lines.append("|---|---:|---:|")
    for r in summary["by_product"]:
        lines.append("| %s | %s | %d |" % (r["product"], _money(r["revenue"]), r["units"]))
    lines.append("")

    lines.append("## Revenue by month")
    lines.append("")
    lines.append("| Month | Revenue |")
    lines.append("|---|---:|")
    for r in summary["by_month"]:
        lines.append("| %s | %s |" % (r["month"], _money(r["revenue"])))
    lines.append("")

    lines.append("## Top %d customers by revenue" % top_n)
    lines.append("")
    lines.append("| Customer | Revenue |")
    lines.append("|---|---:|")
    for r in summary["top_customers"]:
        lines.append("| %s | %s |" % (r["customer"], _money(r["revenue"])))
    lines.append("")

    lines.append("## Data quality")
    lines.append("")
    lines.append("- Rows read (excluding header): **%d**" % dq["rows_read"])
    lines.append("- Rows kept: **%d**" % dq["rows_kept"])
    lines.append("- Duplicates removed: **%d**" % dq["duplicates_removed"])
    lines.append("- Rows skipped as invalid: **%d**" % dq["rows_skipped"])
    if dq["skipped_reasons"]:
        lines.append("")
        lines.append("Skipped breakdown:")
        lines.append("")
        for reason, count in sorted(dq["skipped_reasons"].items(),
                                    key=lambda x: (-x[1], x[0])):
            lines.append("- %s: %d" % (reason, count))
    lines.append("")

    with open(path, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines))


# ----------------------------------------------------------------------------
# Entry point
# ----------------------------------------------------------------------------

def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Clean a messy sales CSV export and produce a summary report."
    )
    parser.add_argument("input", help="Path to the raw CSV export.")
    parser.add_argument("--outdir", default=".",
                        help="Output folder (default: current directory).")
    parser.add_argument("--top", type=int, default=5,
                        help="How many top customers/products to show (default: 5).")
    args = parser.parse_args(argv)

    if args.top < 1:
        raise SystemExit("Error: --top must be 1 or greater.")

    os.makedirs(args.outdir, exist_ok=True)

    rows = load_rows(args.input)
    cleaned, stats = process(rows)
    summary = build_summary(cleaned, stats, args.top)

    cleaned_path = os.path.join(args.outdir, "cleaned_sales.csv")
    report_path = os.path.join(args.outdir, "report.md")
    json_path = os.path.join(args.outdir, "summary.json")

    write_cleaned_csv(cleaned_path, cleaned)
    write_report_md(report_path, summary, args.top)
    write_summary_json(json_path, summary)

    # Console recap so the user sees the result without opening a file.
    t = summary["totals"]
    print("Done.")
    print("  Read %d rows, kept %d, removed %d duplicate(s), skipped %d invalid."
          % (stats["rows_read"], stats["rows_kept"],
             stats["duplicates_removed"], stats["rows_skipped"]))
    print("  Total revenue: %s across %d orders (%d units)."
          % (_money(t["total_revenue"]), t["total_orders"], t["total_units"]))
    print("  Wrote:")
    for p in (cleaned_path, report_path, json_path):
        print("    %s" % p)


if __name__ == "__main__":
    main()
