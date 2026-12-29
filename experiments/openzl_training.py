"""
OpenZL with training, with the true format and with the detector's split.

Report: the trained values of sections 4.5 and 4.6.

Training uses the very file that is measured afterwards. It is a favorable case and does
not predict the result on other files. The trained model is not added to the size.
Training stops after a time limit, so the result changes a little between runs and
machines.

Usage (Linux or macOS; up to 7 minutes per training), from the root:
  python -m experiments.openzl_training path/to/zli stars nicer gait
"""

import sys

from experiments.files import load, print_title
from recordsplit import detector_v1 as v1
from recordsplit import detector_v2 as v2
from recordsplit.openzl_cli import openzl_size, types_from_format, types_from_plan

TIME_LIMIT = 7 * 60     # seconds


def main():
    if len(sys.argv) < 3:
        sys.exit("Usage: python -m experiments.openzl_training path/to/zli files")
    zli = sys.argv[1]
    for name in sys.argv[2:]:
        records, fmt = load(name)
        print_title(name, records)
        # On the star catalog, the report measures version 1; on the validation files,
        # version 2.
        version, plan = (("v1", v1.best_plan(records)) if name == "stars" else
                         ("v2", v2.best_plan(records, v2.openzl_cost)))
        for scenario, types in (("True format", types_from_format(fmt)),
                                (f"Detector {version}", types_from_plan(plan))):
            n = openzl_size(zli, records.tobytes(), types, training=TIME_LIMIT)
            print(f"{scenario:<16} {n / records.size:6.2%} ({n:,} bytes)", flush=True)


if __name__ == "__main__":
    main()
