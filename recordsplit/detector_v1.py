"""
Detector, version 1: picks the record split that compresses best.

BinaryInferno does not recognize an integer that goes up and down (temperature,
wind...), so such a field gets no delta. This detector does not ask "what type is this
field?". It asks "how many bits does this piece cost?" and keeps the cheapest answer:

  1. Pieces: every run of 1, 2 or 4 bytes of the record.
  2. Readings of each piece: no delta, little-endian delta or big-endian delta.
  3. A cost measure gives the cost of each reading, in bits per record.
  4. Dynamic programming finds the split with the lowest total cost.

The search is not an original idea of this project. Buchsbaum et al. (2000) already
split the columns of a table with dynamic programming, measuring the cost with gzip on
a sample. See CREDITS.md.

Cost measures:
  entropy  estimates the bits with a formula, from the size of the differences
  xz       compresses a sample of the piece with xz itself and counts the bits

This version was kept as it was so that the results can be repeated. For actual use,
prefer version 2 (detector_v2.py).
"""

import lzma

import numpy as np

from recordsplit.transform import delta

WIDTHS = (1, 2, 4)

# Sample for the xz measure: blocks of CONSECUTIVE records (delta needs neighbors),
# spread over the file (the beginning may not represent the rest).
BLOCKS = 6
RECORDS_PER_BLOCK = 5000


# ---- Cost measures: take a column (n records x width) and return bits per record ----

def entropy(values):
    """Shannon entropy: average bits per value, if each value were drawn at random."""
    _, counts = np.unique(values, return_counts=True)
    p = counts / counts.sum()
    return -(p * np.log2(p)).sum()


def entropy_cost(column, order):
    # Estimate 1: each byte coded on its own.
    per_byte = sum(entropy(column[:, j]) for j in range(column.shape[1]))
    if order is None:
        return per_byte

    # Estimate 2, only for delta: say how many bits the difference has, then the bits.
    # Small differences are cheap. If the piece joins two fields, the difference
    # becomes huge and expensive, and that is what reveals the boundary.
    integer = np.dtype(f"{'<' if order == 'LE' else '>'}i{column.shape[1]}")
    differences = np.frombuffer(column.tobytes(), integer).astype(np.int64)
    bits = np.frexp(np.abs(differences).astype(float))[1]   # 0 -> 0, 1 -> 1, 5 -> 3
    by_size = entropy(bits) + bits.mean()
    return min(per_byte, by_size)


def xz_cost(column, order):
    n = len(column)
    if n > BLOCKS * RECORDS_PER_BLOCK:
        starts = np.linspace(0, n - RECORDS_PER_BLOCK, BLOCKS).astype(int)
        column = np.concatenate([column[i:i + RECORDS_PER_BLOCK] for i in starts])
    return 8 * len(lzma.compress(column.tobytes(), preset=1)) / len(column)


# ---- Dynamic programming ----

def best_plan(records, cost=xz_cost):
    """Cheapest split of the record: [(width, None | "LE" | "BE")].

    best[end] holds (cost, last piece) of the cheapest split of the first `end` bytes.
    To find best[7], for example, it is enough to try the last piece: best[6] + a
    1-byte piece, best[5] + a 2-byte piece, best[3] + a 4-byte piece.
    """
    size = records.shape[1]
    best = [(0, None)]
    for end in range(1, size + 1):
        options = []
        for width in WIDTHS:
            if width > end:
                continue
            column = records[:, end - width:end]
            # a single byte has no byte order: LE and BE would give the same result
            for order in (None, "LE") if width == 1 else (None, "LE", "BE"):
                piece = delta(column, order) if order else column
                total = best[end - width][0] + cost(piece, order)
                options.append((total, (width, order)))
        best.append(min(options, key=lambda option: option[0]))

    # Walk back from the end, collecting the last piece of each step.
    plan, end = [], size
    while end > 0:
        piece = best[end][1]
        plan.append(piece)
        end -= piece[0]
    return plan[::-1]
