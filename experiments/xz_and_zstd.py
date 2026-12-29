"""
Compares every scenario with xz and Zstandard, on one or more files.

Report: tables 4, 5, 6, 7 and 9, and the xz columns of Table 12.

BinaryInferno may answer differently on each run. Here it runs once with the first
1,000 records and once with 1,000 records spread over the file.

Usage, from the root of the repository:
  python -m experiments.xz_and_zstd                   all files
  python -m experiments.xz_and_zstd simulated ecg     only the given ones
"""

import sys

from experiments.files import FORMATS, JENA_DATES, load, print_title
from recordsplit import detector_v1 as v1
from recordsplit import detector_v2 as v2
from recordsplit import inferno
from recordsplit.measure import (delta_filter_size, per_byte_plan, raw_plan, xz_size,
                                 zstd_size)
from recordsplit.transform import (boundaries, describe_plan, field_widths,
                                   plan_within_fields, true_format_plan)


def scenarios(name, records, fmt):
    dates = JENA_DATES if name.startswith("jena") else inferno.DATES
    yield "Raw", raw_plan(records)
    yield "Per-byte transposition", per_byte_plan(records)
    yield "BinaryInferno, first", inferno.inferred_plan(inferno.first(records), dates)
    yield "BinaryInferno, spread", inferno.inferred_plan(inferno.spread(records), dates)
    yield "True format", true_format_plan(records, fmt)
    if name == "simulated":
        # The high byte of the device is always zero: splitting it off helps more than
        # respecting the field. This was the first hint that the true format does not
        # always compress best.
        yield "True format, device split", [(4, "LE"), (1, None), (1, None), (4, None), (1, None)]
    yield "True format, tuned (v1)", plan_within_fields(records, fmt, v1.best_plan)
    yield "True format, tuned (v2)", plan_within_fields(records, fmt, v2.best_plan)
    yield "Detector v1, entropy", v1.best_plan(records, v1.entropy_cost)
    yield "Detector v1, xz", v1.best_plan(records)
    yield "Detector v2, xz", v2.best_plan(records)


def main():
    for name in sys.argv[1:] or FORMATS:
        records, fmt = load(name)
        print_title(name, records)
        true_ones = boundaries([(width, None) for width in field_widths(fmt)])
        n = delta_filter_size(records)
        print(f"{'xz delta filter':<27} xz {n / records.size:6.2%}", flush=True)
        for scenario, plan in scenarios(name, records, fmt):
            x, z = xz_size(records, plan), zstd_size(records, plan)
            cuts = boundaries(plan)
            print(f"{scenario:<27} xz {x / records.size:6.2%}   zstd {z / records.size:6.2%}   "
                  f"boundaries {len(cuts & true_ones)}/{len(true_ones)} "
                  f"+{len(cuts - true_ones)}   {describe_plan(plan)}", flush=True)


if __name__ == "__main__":
    main()
