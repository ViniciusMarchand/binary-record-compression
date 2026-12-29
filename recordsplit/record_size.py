"""
Finds the record size of a binary file.

The idea (autocorrelation) is to compare the file with itself shifted by k bytes. If
records are 11 bytes long, a shift of 11 lines up each field with the same field of
the next record, and many bytes match. Other shifts line up unrelated fields, and
almost nothing matches.

The function receives only the bytes, with no information about the format. The idea
is well known: see Bloom (2010), Abel (2004), and Cai and Li (2012) in CREDITS.md.

Usage:
  python -m recordsplit.record_size data/simulated.bin
"""

import sys

import numpy as np

MAX_SHIFT = 64      # tries records of 1 to 64 bytes


def match_rate(b, k):
    """Fraction of positions i where byte i equals byte i + k."""
    return np.mean(b[:-k] == b[k:])


def detect_record_size(b):
    """Returns the detected size and the match rate of each shift."""
    rates = {k: match_rate(b, k) for k in range(1, MAX_SHIFT + 1)}

    # Multiples of the right size also score high, because they line up the same
    # fields. That is why the SMALLEST shift close to the maximum wins.
    highest = max(rates.values())
    return min(k for k, rate in rates.items() if rate >= 0.95 * highest), rates


def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python -m recordsplit.record_size file.bin")
    b = np.fromfile(sys.argv[1], dtype=np.uint8)
    size, rates = detect_record_size(b)

    print("Shifts with the most matching bytes:")
    for k, rate in sorted(rates.items(), key=lambda item: -item[1])[:6]:
        print(f"  k = {k:>2}: {rate:6.1%}  {'#' * int(rate * 50)}")
    print(f"\nDetected record size: {size} bytes")
    if remainder := len(b) % size:
        print(f"Warning: the file is not a multiple of {size} ({remainder} bytes left over)")
    else:
        print(f"{len(b):,} / {size} = {len(b) // size:,} whole records")


if __name__ == "__main__":
    main()
