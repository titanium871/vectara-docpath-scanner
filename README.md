# Special Character Scanner for Vectara JSON Exports

`count_special_chars.py` scans a Vectara export JSON and reports DocPath
values that contain special characters known (or suspected) to break
Vectara ingest. Built in response to the Compass / Burnet investigation
in May 2026, where `#`, `:`, `;`, and double-space were confirmed to be
silently dropped or truncated during ingest.

## Special characters checked

The 29 characters from the customer's "Files with special chars.xlsx"
reference sheet, plus double-space:

```
` ~ ! @ # % ^ & * ( ) + = { } [ ] | : ; " ' , < > .. ? /  
```

The `$` (dollar) character is intentionally excluded. Every Windows admin
share name in these exports contains `$` (e.g. `BusinessY$`, `BusinessZ$`),
so it would match 100% of paths without indicating a real problem.

## Running the scanner

A path to the JSON file is required. The path can be absolute or
relative to the current working directory — it does not need to be next
to the script.

```
python3 /path/to/count_special_chars.py <path_to_json> [--list]
```

Examples:

```
# absolute path to the JSON
python3 count_special_chars.py /data/exports/some_metro_export.json

# relative path to the JSON
python3 count_special_chars.py ../exports/some_metro_export.json

# JSON in the current directory
python3 count_special_chars.py some_metro_export.json
```

Running with no argument (or `--help`) prints a usage message. Running
with a path that doesn't exist prints an error and exits with code 1.

### Listing matching DocPaths

By default the scanner prints only the summary table — counts per
character, no paths. To also see every matching DocPath grouped by
character, add `-l` / `--list`:

```
python3 count_special_chars.py some_metro_export.json --list
```

The listing can be very long against a real metro export (potentially
thousands of paths). Redirect it to a file:

```
python3 count_special_chars.py some_metro_export.json --list > scan_results.txt
```

## What the output looks like

Default output (no `--list`):

1. A header showing the total number of transactions and documents.
2. A summary table — one row per character — with the count of DocPaths
   containing that character and the percentage of the document total.

With `--list`, a third section is appended that lists every matching
DocPath under each character heading.

Summary section:

```
Transactions:                      10,000
Documents (total):                229,193

DocPaths containing each special character:
--------------------------------------------------------
  backtick      (`)               5   (  0.00%)
  tilde         (~)               5   (  0.00%)
  ...
  double quote  (")               7   (  0.00%)
  ...
  double space                   13   (  0.01%)
```

When `--list` is supplied, the per-character DocPath section follows:

```
backtick      (`)  -- 5 match(es)
------------------------------------------------------------------------
  \\DPVTRGFSTRGSS06\BusinessY$\National\Images\TRGSS-LLP\2013-07\LP13`000278 Legal.pdf
  ...
```

## Notes on the JSON structure

The export uses a misspelled key — `Tranasction` (not `Transaction`) —
for the container that holds the `Documents` array. The script reads
from that misspelled key as-is. If Compass cleans up the typo upstream,
the script will need a one-line update.

Each transaction record looks like:

```json
{
    "Transaction":  { "...metadata..." },
    "Tranasction":  {
        "Documents": [
            {
                "DocType": "...",
                "DocPath": "\\\\server\\share$\\path\\to\\file.PDF",
                "ExportVectaraFlag": 0
            }
        ]
    }
}
```

The scanner inspects only the `DocPath` field within each `Documents`
entry.

## Requirements

Python 3 standard library only — no third-party packages needed.
