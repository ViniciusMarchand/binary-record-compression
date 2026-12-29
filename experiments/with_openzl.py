"""
Compares the splits with OpenZL, without training, on one or more files.

Report: tables 8, 10 and 11, and the OpenZL columns of Table 12.

OpenZL receives only the description of the fields and picks the transformations by
itself. BinaryInferno may answer differently on each run, so it runs several times and
the result is shown as a range.

Needs the zli program and the openzl package (Linux or macOS). Usage, from the root:
  python -m experiments.with_openzl path/to/zli                all files
  python -m experiments.with_openzl path/to/zli nicer kitti    only the given ones
"""

import sys

from experiments.files import FORMATS, JENA_DATES, load, print_title
from recordsplit import detector_v1 as v1
from recordsplit import detector_v2 as v2
from recordsplit import inferno
from recordsplit.measure import per_byte_plan
from recordsplit.openzl_cli import openzl_size, types_from_format, types_from_plan
from recordsplit.transform import describe_plan, plan_within_fields

RUNS = 4


def best_openzl_plan(records):
    return v2.best_plan(records, v2.openzl_cost)


def main():
    if len(sys.argv) < 2:
        sys.exit("Usage: python -m experiments.with_openzl path/to/zli [files]")
    zli = sys.argv[1]
    for name in sys.argv[2:] or FORMATS:
        records, fmt = load(name)
        print_title(name, records)
        data = records.tobytes()

        def ratio(types):
            return openzl_size(zli, data, types) / len(data)

        def show(scenario, plan):
            print(f"{scenario:<32} {ratio(types_from_plan(plan)):6.2%}   {describe_plan(plan)}",
                  flush=True)

        show("Record size only", per_byte_plan(records))
        dates = JENA_DATES if name.startswith("jena") else inferno.DATES
        sample = inferno.first(records)
        ratios = [ratio(types_from_plan(inferno.inferred_plan(sample, dates)))
                  for _ in range(RUNS)]
        print(f"{'BinaryInferno':<32} {min(ratios):6.2%} to {max(ratios):.2%}, "
              f"in {RUNS} runs", flush=True)
        print(f"{'True format':<32} {ratio(types_from_format(fmt)):6.2%}", flush=True)
        show("True format, tuned", plan_within_fields(records, fmt, best_openzl_plan))
        show("Detector v1", v1.best_plan(records))
        show("Detector v2, 8 bytes only", v2.best_plan(records, v2.xz_cost))
        show("Detector v2, OpenZL cost only",
             v2.best_plan(records, v2.openzl_cost, widths=v1.WIDTHS))
        show("Detector v2", best_openzl_plan(records))
        if name == "stars":
            # Cause check: the version 1 split, with the two coordinates kept whole.
            # Its first 9 pieces are the 16 bytes of the coordinates.
            plan = v1.best_plan(records)
            assert sum(width for width, _ in plan[:9]) == 16
            show("Detector v1 + 2 fields of 8", [(8, "LE")] * 2 + plan[9:])


if __name__ == "__main__":
    main()
