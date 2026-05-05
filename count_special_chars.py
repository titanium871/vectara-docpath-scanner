#!/usr/bin/env python3
"""
Count transactions, documents, and DocPaths containing problem special
characters in a Vectara export JSON.  Optionally list each matching
DocPath.

The dollar sign ($) is intentionally excluded -- it is structurally part
of every Windows admin share name in these exports (e.g. BusinessY$) and
would match 100% of paths without indicating a real problem.

Usage:
    python3 count_special_chars.py <path_to_json> [--list]

Without --list, only the summary table is printed.  With --list, every
matching DocPath is printed under its character heading; output can be
long, so redirect to a file (e.g. > scan_results.txt).

Expected JSON shape (one record per transaction):
    {
        "Transactions": [
            {
                "Transaction":  { ...metadata... },
                "Tranasction":  { "Documents": [ { "DocPath": "...", ... }, ... ] }
            },
            ...
        ]
    }

Note: the source JSON uses the misspelled key "Tranasction" for the
Documents container. The script reads from that key as-is.
"""

import argparse
import json
import sys
from pathlib import Path

# Characters we are looking for, in the same order as the customer-supplied
# "Files with special chars.xlsx" reference sheet (plus double-space, which
# was confirmed broken during testing).
#
# Notes:
#   - "double dot" (..)   matches any two consecutive periods in a DocPath.
#   - "double space"      matches two consecutive spaces; a run of 3+ spaces
#                         also matches because it contains "  ".
SPECIAL_CHARS = [
    ("`",   "backtick      (`)"),
    ("~",   "tilde         (~)"),
    ("!",   "exclamation   (!)"),
    ("@",   "at-sign       (@)"),
    ("#",   "hash          (#)"),
    ("%",   "percent       (%)"),
    ("^",   "caret         (^)"),
    ("&",   "ampersand     (&)"),
    ("*",   "asterisk      (*)"),
    ("(",   "left paren    (()"),
    (")",   "right paren   ())"),
    ("+",   "plus          (+)"),
    ("=",   "equal         (=)"),
    ("{",   "left brace    ({)"),
    ("}",   "right brace   (})"),
    ("[",   "left bracket  ([)"),
    ("]",   "right bracket (])"),
    ("|",   "pipe          (|)"),
    (":",   "colon         (:)"),
    (";",   "semicolon     (;)"),
    ('"',   'double quote  (")'),
    ("'",   "single quote  (')"),
    (",",   "comma         (,)"),
    ("<",   "less-than     (<)"),
    (">",   "greater-than  (>)"),
    ("..",  "double dot    (..)"),
    ("?",   "question mark (?)"),
    ("/",   "forward slash (/)"),
    ("  ",  "double space"),
]


def count_special_chars(json_path: Path) -> dict:
    with json_path.open("r", encoding="utf-8") as f:
        data = json.load(f)

    transactions = data.get("Transactions", []) or []

    total_transactions = len(transactions)
    total_documents = 0
    char_paths = {ch: [] for ch, _label in SPECIAL_CHARS}

    for txn in transactions:
        # Documents live under the misspelled "Tranasction" key in this export.
        container = txn.get("Tranasction") or {}
        documents = container.get("Documents", []) or []

        for doc in documents:
            total_documents += 1
            path = doc.get("DocPath")
            if not path:
                continue
            for ch, _label in SPECIAL_CHARS:
                if ch in path:
                    char_paths[ch].append(path)

    return {
        "transactions": total_transactions,
        "documents": total_documents,
        "char_paths": char_paths,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description=(
            "Count Vectara export DocPaths containing problem special "
            "characters."
        ),
    )
    parser.add_argument(
        "json_path",
        help="Path (absolute or relative) to the Vectara export JSON file.",
    )
    parser.add_argument(
        "-l", "--list",
        dest="list_paths",
        action="store_true",
        help=(
            "Also list every matching DocPath under each character heading. "
            "Output can be long; redirect to a file (e.g. > scan_results.txt)."
        ),
    )
    args = parser.parse_args()

    json_path = Path(args.json_path)
    if not json_path.is_file():
        print(f"ERROR: file not found: {json_path}", file=sys.stderr)
        return 1

    print(f"Scanning: {json_path}")
    print()

    result = count_special_chars(json_path)

    print(f"Transactions:                  {result['transactions']:>10,}")
    print(f"Documents (total):             {result['documents']:>10,}")
    print()
    print("DocPaths containing each special character:")
    print("-" * 56)
    for ch, label in SPECIAL_CHARS:
        count = len(result["char_paths"][ch])
        pct = (count / result["documents"] * 100) if result["documents"] else 0.0
        print(f"  {label:<22} {count:>10,}   ({pct:6.2f}%)")
    print()

    if args.list_paths:
        print("=" * 72)
        print("DocPaths matching each special character")
        print("=" * 72)
        for ch, label in SPECIAL_CHARS:
            paths = result["char_paths"][ch]
            print()
            print(f"{label}  -- {len(paths):,} match(es)")
            print("-" * 72)
            if not paths:
                print("  (none)")
                continue
            for p in paths:
                print(f"  {p}")
        print()

    return 0


if __name__ == "__main__":
    sys.exit(main())
