# Sales Report Cleaner

A single command-line Python script that takes your messy point-of-sale CSV export,
cleans it into a tidy CSV, and writes a short summary report of how the month went.

**No installation required beyond Python itself.** It uses only the Python standard
library — nothing to `pip install`.

---

## 1. What you need

- **Python 3.8 or newer.** To check, open a terminal and run:
  ```
  python3 --version
  ```
  If you see a version number (e.g. `Python 3.11.4`), you're set. On Windows you may
  need to type `python` instead of `python3`.

That's the whole setup. No accounts, no packages, no configuration.

---

## 2. How to run it

Put `sales_report.py` and your CSV export in the same folder, open a terminal in that
folder, and run:

```
python3 sales_report.py your_export.csv
```

This reads `your_export.csv` and writes three files into the current folder.

To keep outputs tidy, send them to their own folder (created automatically):

```
python3 sales_report.py your_export.csv --outdir reports
```

To show more (or fewer) top customers and products — default is 5:

```
python3 sales_report.py your_export.csv --top 10
```

### Options

| Option | What it does | Default |
|---|---|---|
| `input` (required) | Path to the raw CSV export | — |
| `--outdir FOLDER` | Where to write the output files | current folder |
| `--top N` | How many top customers/products to list | 5 |

---

## 3. What it produces

| File | What it is |
|---|---|
| `cleaned_sales.csv` | The tidy data: normalized dates, numeric prices/quantities, a computed `line_total`, trimmed text, title-cased product names, duplicates and invalid rows removed. |
| `report.md` | A human-readable summary you can open in any text editor (or preview as Markdown). |
| `summary.json` | The same numbers in machine-readable form, in case you ever want to feed them into another tool. |

The script also prints a one-paragraph recap to the terminal so you see the result
immediately.

---

## 4. Try it first on the sample

This folder ships with `sample_input.csv` — a deliberately messy file covering every
case the script handles. Run:

```
python3 sales_report.py sample_input.csv --outdir example_output
```

The `example_output/` folder already contains the expected result, so you can compare.
You should see this recap:

```
Done.
  Read 16 rows, kept 10, removed 1 duplicate(s), skipped 6 invalid.
  Total revenue: $3,962.97 across 10 orders (20 units).
```

Open `example_output/report.md` to see the full summary. Once that looks right, run it
on your real export.

---

## 5. How the messy data is handled

**Dates.** Each date is tried against a list of known formats, and the first that fits
wins. Handled: `2026-01-05`, `01/05/2026`, `Jan 5, 2026`, `January 5, 2026`,
`5 Jan 2026`, and two-digit years like `01/05/26`.
> **One assumption to confirm:** slash-style dates are read **US-style, month first** —
> so `01/05/2026` means **January 5**, not May 1. If your POS exports day-first
> (`DD/MM/YYYY`), tell me and I'll flip it — it's a one-line change.

**Prices.** Dollar signs, commas, and surrounding spaces are stripped, then the number
is parsed. So `$1,299.00`, `1299`, and `  19.99 ` all work. A price that is zero,
negative, or non-numeric makes the row invalid.

**Quantities.** Surrounding spaces are trimmed. Blank, zero, negative, non-numeric, or
fractional quantities (e.g. `3.5`) make the row invalid.

**Text fields.** Leading/trailing and doubled-up spaces are removed. Product names are
title-cased so `wireless mouse`, `Wireless MOUSE`, and `wireless Mouse` all collapse to
one product, `Wireless Mouse`. Known acronyms are then restored to their proper form —
so `usb-c cable` becomes `USB-C Cable`, not `Usb-C Cable`. The preserved list
(`USB-C`, `HDMI`, `4K`, `SSD`, …) lives at the top of `sales_report.py` in the
`PRESERVE_ACRONYMS` variable; add any of your own there.

**Duplicates.** A row that is identical to one already kept (same order id, date,
customer, product, quantity, and price) is dropped and counted.

**Invalid rows.** Rows missing an order id or product, or with a bad price/quantity/date,
are skipped — never silently. The report's **Data quality** section tells you exactly how
many were skipped and why.

### Adding more acronyms

The script preserves a built-in list of acronyms (`USB-C`, `HDMI`, `4K`, `SSD`, and
others). If a product code of yours is being mangled by title-casing, open
`sales_report.py`, find the `PRESERVE_ACRONYMS` list near the top, and add it — the
value you type is exactly how it will be displayed.
