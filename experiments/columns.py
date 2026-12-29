"""
Why the true format does not always compress best: isolated columns.

Report: Table 13 and sections 5.1.1 to 5.1.5. Sizes in bytes, with xz.

Usage, from the root:
  python -m experiments.columns
"""

import numpy as np

from experiments.files import load
from recordsplit import detector_v1 as v1
from recordsplit.measure import xz_size
from recordsplit.transform import delta, true_format_plan

WHOLE, SPLIT = [(2, None)], [(1, None), (1, None)]


def main():
    # ---- 5.1.1: different bytes inside the same field ----
    simulated, _ = load("simulated")
    device = simulated[:, 4:6]
    control = np.random.default_rng(0).integers(0, 65536, len(simulated), dtype="<u2")
    control = control.view(np.uint8).reshape(-1, 2)
    print("Simulated identifier (whole field, split bytes)")
    print(f"  from 1 to 20           {xz_size(device, WHOLE):>9,} {xz_size(device, SPLIT):>9,}")
    print(f"  control, 0 to 65,535   {xz_size(control, WHOLE):>9,} {xz_size(control, SPLIT):>9,}")

    # ---- 5.1.2: delta spreads a small change to the high byte ----
    integers, fmt = load("jena_integers")
    temperature = integers[:, 8:10]
    delta_high = delta(temperature, "LE")[1:, 1]
    print("\nJena temperature, as 2-byte integers")
    print(f"  the original high byte changes in  {np.mean(np.diff(temperature[:, 1]) != 0):.1%} of the readings")
    print(f"  the delta high byte is not zero in {np.mean(delta_high != 0):.1%}")
    print(f"  delta on the whole field           {xz_size(temperature, [(2, 'LE')]):>9,}")
    print(f"  delta on the low byte only         {xz_size(temperature, [(1, 'LE'), (1, None)]):>9,}")

    # ---- 5.1.3: neighboring fields that change together ----
    both = integers[:, 8:12]                    # temperature and potential temperature
    shifted = both.copy()
    shifted[:, 2:] = np.roll(both[:, 2:], 50_000, axis=0)
    print("\nTwo Jena temperatures, in a single file (separate fields, merged)")
    for name, columns in (("as in the file", both), ("control, one shifted", shifted)):
        print(f"  {name:<22} {xz_size(columns, [(2, 'LE')] * 2):>9,} {xz_size(columns, [(4, 'LE')]):>9,}")

    # ---- 5.1.4: delta on floats, read as integers ----
    floats, _ = load("jena_float")
    measurements = [floats[:, i:i + 4] for i in range(4, 60, 4)]
    no_delta = [xz_size(m, [(4, None)]) for m in measurements]
    with_delta = [xz_size(m, [(4, "LE")]) for m in measurements]
    as_bytes = [xz_size(m, [(1, None)] * 4) for m in measurements]
    print("\nThe 14 Jena measurements as floats")
    print(f"  delta made {sum(d < n for d, n in zip(with_delta, no_delta))} smaller")
    print(f"  splitting every byte made {sum(b > n for b, n in zip(as_bytes, no_delta))} larger")

    # ---- 5.1.5: the effects do not add up over the whole file ----
    true_format = true_format_plan(integers, fmt)
    detector = v1.best_plan(integers)
    # The detector merged two pairs of fields: those starting at bytes 8 and 22.
    only_merges = true_format[:2] + [(4, "LE")] + true_format[4:9] + [(4, "LE")] + true_format[11:]
    without_merges, start = [], 0
    for width, order in detector:
        merged = width == 4 and start in (8, 22)
        without_merges += [(2, "LE")] * 2 if merged else [(width, order)]
        start += width
    print("\nJena as integers, whole file")
    for name, plan in (("true format", true_format),
                       ("true format with the merges", only_merges),
                       ("detector v1", detector),
                       ("detector v1 without the merges", without_merges)):
        print(f"  {name:<31} {xz_size(integers, plan) / integers.size:.2%}")


if __name__ == "__main__":
    main()
