"""
Converts a CSV into a binary file of fixed-size records.

Writes two files: the .bin and a .json with the true format, to compare later with
what the detector finds.

Example, for a table with the columns date, device, temperature and battery:

  python prepare/csv_to_bin.py readings.csv readings.bin "<IHhB" --scales 1,1,10,1

Format: < (little-endian) or > (big-endian) and one letter per column:
  b B  1-byte integer        h H  2 bytes     i I  4 bytes     q Q  8 bytes
  (lowercase accepts negative values, uppercase does not)
  e  2-byte float            f  4 bytes       d  8 bytes

Scale: multiplies the column before writing. With scale 10, 21.5 becomes 215 and fits
in an integer.

Dates such as 2026-12-21 10:00:00 become seconds since 1970, read as UTC if they do
not state a time zone. true and false become 1 and 0.
"""

import argparse
import csv
import json
import re
import struct
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path


def to_number(text):
    if text.lower() in ("true", "false"):
        return Decimal(text.lower() == "true")
    try:
        return Decimal(text)
    except InvalidOperation:
        date = datetime.fromisoformat(text.strip())
        if date.tzinfo is None:
            date = date.replace(tzinfo=timezone.utc)
        return Decimal(str(date.timestamp()))


def convert(csv_path, fmt, columns=None, scales=None):
    """Returns the bytes, the true format and how many values were rounded."""
    if not re.fullmatch(r"[<>][bBhHiIqQefd]+", fmt):
        raise ValueError(f"invalid format: {fmt!r} (example: \"<IHfB\")")
    codes = fmt[1:]
    records, rounded = [], 0

    # utf-8-sig: Excel writes an invisible mark at the beginning of the file
    with open(csv_path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        available = reader.fieldnames or []
        columns = columns or available
        scales = scales or [Decimal(1)] * len(columns)
        if missing := set(columns) - set(available):
            raise ValueError(f"columns {sorted(missing)} do not exist; the CSV has {available}")
        if not len(codes) == len(columns) == len(scales):
            raise ValueError(f"{len(codes)} types, {len(columns)} columns and "
                             f"{len(scales)} scales: the numbers must match")

        for row in reader:
            values = []
            for column, code, scale in zip(columns, codes, scales):
                try:
                    v = to_number(row[column] or "") * scale
                    if code in "efd":
                        v = float(v)
                    else:
                        rounded += v != round(v)
                        v = round(v)
                    struct.pack(fmt[0] + code, v)
                except (ValueError, ArithmeticError, struct.error) as error:
                    raise ValueError(f"line {reader.line_num}, column {column!r}: "
                                     f"{row[column]!r} does not fit type {code!r} ({error})")
                values.append(v)
            records.append(struct.pack(fmt, *values))

    fields, offset = [], 0
    for column, code, scale in zip(columns, codes, scales):
        size = struct.calcsize(fmt[0] + code)
        fields.append({"name": column, "type": code, "offset": offset,
                       "bytes": size, "scale": str(scale)})
        offset += size
    true_format = {"format": fmt, "bytes_per_record": offset,
                   "records": len(records), "fields": fields}
    return b"".join(records), true_format, rounded


def main():
    p = argparse.ArgumentParser(description="Converts a CSV into fixed-size binary records.")
    p.add_argument("csv")
    p.add_argument("output", type=Path, help=".bin file to create")
    p.add_argument("format", help='example: "<IHfB" (use quotes)')
    p.add_argument("--columns", type=lambda s: s.split(","),
                   help="which ones to use and in which order (default: all)")
    p.add_argument("--scales", type=lambda s: [Decimal(x) for x in s.split(",")],
                   help="one per column (default: 1)")
    a = p.parse_args()

    json_path = a.output.with_suffix(".json")
    for path in (a.output, json_path):
        if path.exists():
            p.error(f"{path} already exists; delete it or choose another name")
    try:
        data, true_format, rounded = convert(a.csv, a.format, a.columns, a.scales)
    except (ValueError, OSError) as error:
        p.error(str(error))

    a.output.write_bytes(data)
    json_path.write_text(json.dumps(true_format, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"{a.output}: {true_format['records']:,} records of "
          f"{true_format['bytes_per_record']} bytes ({len(data):,} bytes)")
    print(f"{json_path}: true format")
    if rounded:
        print(f"Warning: {rounded:,} values were rounded to fit an integer. "
              "A larger scale avoids this.")


if __name__ == "__main__":
    main()
