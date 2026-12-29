"""
Detector, version 2: 8-byte pieces and a choice of cost measure.

What changes from version 1:

  1. It also tries 8-byte pieces (float64, int64). Version 1 stopped at 4 and cut
     those fields in half.
  2. The cost can be measured with the compressor that will be used in the end. The
     best split depends on the compressor: splitting bytes helps xz and may hurt OpenZL.

The search is the same: each piece of the record gets a cost, in bits, and dynamic
programming finds the split with the lowest total. See Buchsbaum et al. (2000) in
CREDITS.md.

Cost measures:
  xz      tries each piece without delta, with LE delta and with BE delta
  openzl  tries each piece as an LE and a BE integer; OpenZL decides about delta
          (needs the openzl package, available for Linux and macOS)

Usage:
  python -m recordsplit.detector_v2 file.bin [xz | openzl] [header bytes]
"""

import sys
from functools import cache
from pathlib import Path

import numpy as np

from recordsplit.detector_v1 import xz_cost as xz_bits
from recordsplit.record_size import detect_record_size
from recordsplit.transform import delta

WIDTHS = (1, 2, 4, 8)
OPENZL_LEVEL = 9


# ---- Cost measures: take a piece (n records x width) and return its possible
#      readings: [(bits per record, None | "LE" | "BE")] ----

def xz_cost(piece):
    readings = [(xz_bits(piece, None), None)]
    # a single byte has no byte order: LE and BE would give the same result
    for order in ("LE",) if piece.shape[1] == 1 else ("LE", "BE"):
        readings.append((xz_bits(delta(piece, order), order), order))
    return readings


@cache
def openzl_compressor(width, order):
    """OpenZL reading the bytes as integers and choosing by itself what to do with them."""
    import openzl.ext as zl     # only here, so that the xz measure works without OpenZL
    name = "ConvertSerialToNum8" if width == 1 else f"ConvertSerialToNum{order}{8 * width}"
    compressor = zl.Compressor()
    compressor.set_parameter(zl.CParam.CompressionLevel, OPENZL_LEVEL)
    compressor.set_parameter(zl.CParam.FormatVersion, zl.MAX_FORMAT_VERSION)
    choose = zl.graphs.Compress()(compressor)
    compressor.select_starting_graph(getattr(zl.nodes, name)()(compressor, choose))
    return compressor


def openzl_cost(piece):
    import openzl.ext as zl
    # Input does not keep a copy: without this variable, the bytes would be freed
    # before compression and the cost would be wrong.
    data = piece.tobytes()
    readings = []
    for order in ("LE",) if piece.shape[1] == 1 else ("LE", "BE"):
        context = zl.CCtx()
        context.ref_compressor(openzl_compressor(piece.shape[1], order))
        compressed = context.compress([zl.Input(zl.Type.Serial, data)])
        readings.append((8 * len(compressed) / len(piece), order))
    return readings


COSTS = {"xz": xz_cost, "openzl": openzl_cost}

# Sample for each measure: (blocks, records per block). OpenZL is fast, and larger
# blocks gave better splits on the development files. The xz sample is the one from
# version 1.
SAMPLES = {xz_cost: (6, 5_000), openzl_cost: (3, 40_000)}


# ---- Sample and dynamic programming ----

def take_sample(records, blocks, per_block):
    """Blocks of consecutive records, spread over the file."""
    n = len(records)
    if n <= blocks * per_block:
        return records
    starts = np.linspace(0, n - per_block, blocks).astype(int)
    return np.concatenate([records[i:i + per_block] for i in starts])


def best_plan(records, cost=xz_cost, widths=WIDTHS):
    """Cheapest split of the record: [(width, None | "LE" | "BE")].

    With the xz measure, LE and BE mean delta in that byte order, and the plan works
    with transform(). With the openzl measure, they are only the byte order.
    """
    sample = take_sample(records, *SAMPLES[cost])
    size = sample.shape[1]
    best = [(0, None)]          # best[end] = (cost, last piece) of the first `end` bytes
    for end in range(1, size + 1):
        options = []
        for width in widths:
            if width <= end:
                start = end - width
                for bits, order in cost(sample[:, start:end]):
                    options.append((best[start][0] + bits, (width, order)))
        best.append(min(options, key=lambda option: option[0]))

    # Walk back from the end, collecting the last piece of each step.
    plan, end = [], size
    while end > 0:
        piece = best[end][1]
        plan.append(piece)
        end -= piece[0]
    return plan[::-1]


def main():
    if not 2 <= len(sys.argv) <= 4 or (len(sys.argv) > 2 and sys.argv[2] not in COSTS):
        sys.exit("Usage: python -m recordsplit.detector_v2 file.bin [xz | openzl] [header bytes]")
    cost = COSTS[sys.argv[2] if len(sys.argv) > 2 else "xz"]
    header = int(sys.argv[3]) if len(sys.argv) > 3 else 0
    b = np.frombuffer(Path(sys.argv[1]).read_bytes(), np.uint8, offset=header)
    size, _ = detect_record_size(b)
    records = b[:len(b) // size * size].reshape(-1, size)
    print(f"Detected record size: {size} bytes ({len(records):,} records)")
    start = 0
    for width, order in best_plan(records, cost):
        print(f"  byte {start:>2}: {width} byte(s) {order or ''}".rstrip())
        start += width


if __name__ == "__main__":
    main()
