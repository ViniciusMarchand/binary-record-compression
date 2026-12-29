"""
Measures the compressed size with xz and Zstandard.

Every measurement decompresses the result, undoes the transformation and checks that
the bytes are identical to the original ones. If they are not, the program stops with
an error.
"""

import lzma

import numpy as np
import zstandard

from recordsplit.transform import transform, undo

XZ_LEVEL = 9
ZSTD_LEVEL = 19


def read_records(path, size):
    """Reads the file and cuts it into records of `size` bytes."""
    return np.fromfile(path, np.uint8).reshape(-1, size)


def xz_size(records, plan):
    compressed = lzma.compress(transform(records, plan), preset=XZ_LEVEL)
    assert undo(lzma.decompress(compressed), plan) == records.tobytes(), "reconstruction failed!"
    return len(compressed)


def zstd_size(records, plan):
    compressed = zstandard.ZstdCompressor(level=ZSTD_LEVEL).compress(transform(records, plan))
    restored = zstandard.ZstdDecompressor().decompress(compressed)
    assert undo(restored, plan) == records.tobytes(), "reconstruction failed!"
    return len(compressed)


def delta_filter_size(records):
    """Raw file with xz's own delta filter, at a distance of one record."""
    data = records.tobytes()
    compressed = lzma.compress(data, format=lzma.FORMAT_XZ, filters=[
        {"id": lzma.FILTER_DELTA, "dist": records.shape[1]},
        {"id": lzma.FILTER_LZMA2, "preset": XZ_LEVEL}])
    assert lzma.decompress(compressed) == data, "reconstruction failed!"
    return len(compressed)


def raw_plan(records):
    return [(records.shape[1], None)]


def per_byte_plan(records):
    return [(1, None)] * records.shape[1]
