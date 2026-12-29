"""
Per-field transposition and delta coding, with the way back.

A plan says how to split the record: [(width in bytes, None | "LE" | "BE")]. The byte
order appears only in the pieces that get delta. For example, for an 11-byte record
with delta on the first and last pieces:

  [(4, "LE"), (2, None), (4, None), (1, "LE")]
"""

import lzma
import struct

import numpy as np


def field_widths(fmt):
    """Width of each field of a struct module format: "<IHfB" -> [4, 2, 4, 1]."""
    return [struct.calcsize(fmt[0] + code) for code in fmt[1:]]


def delta(column, order, inverse=False):
    """Delta (or the sum that undoes it) of a column of 1- to 8-byte integers."""
    if order == "BE":
        return delta(column[:, ::-1], "LE", inverse)[:, ::-1]
    n, width = column.shape
    integers = np.zeros((n, 8), np.uint8)
    integers[:, :width] = column
    v = integers.view("<u8").ravel()
    # uint64 wraps around; keeping only the low bytes is the same as modulo 2^(8*width)
    v = np.cumsum(v, dtype="<u8") if inverse else np.diff(v, prepend=np.uint64(0))
    return v.astype("<u8").view(np.uint8).reshape(n, 8)[:, :width]


def transform(records, plan):
    """Writes one column per piece of the plan, one after the other."""
    parts, start = [], 0
    for width, order in plan:
        column = records[:, start:start + width]
        parts.append((delta(column, order) if order else column).tobytes())
        start += width
    assert start == records.shape[1], "The plan does not cover the whole record"
    return b"".join(parts)


def undo(b, plan):
    """Inverse of transform(): returns the bytes of the original file."""
    size = sum(width for width, _ in plan)
    n, columns, start = len(b) // size, [], 0
    for width, order in plan:
        column = np.frombuffer(b, np.uint8, n * width, start).reshape(n, width)
        columns.append(delta(column, order, inverse=True) if order else column)
        start += n * width
    return np.hstack(columns).tobytes()


def true_format_plan(records, fmt):
    """True format, with delta on each integer field where it helps xz."""
    order = "LE" if fmt[0] == "<" else "BE"
    plan, start = [], 0
    for code, width in zip(fmt[1:], field_widths(fmt)):
        column = records[:, start:start + width]
        helps = code not in "efd" and (
            len(lzma.compress(delta(column, order).tobytes()))
            < len(lzma.compress(column.tobytes())))
        plan.append((width, order if helps else None))
        start += width
    return plan


def plan_within_fields(records, fmt, best_plan):
    """A detector running inside each true field, without crossing boundaries.

    This is a fairer comparison than the plain true format: it knows the boundaries
    and can also split bytes or use delta on floats. It cannot merge fields.
    """
    plan, start = [], 0
    for width in field_widths(fmt):
        plan += best_plan(records[:, start:start + width])
        start += width
    return plan


def boundaries(plan):
    """Inner positions where the plan cuts the record."""
    return set(np.cumsum([width for width, _ in plan])[:-1].tolist())


def describe_plan(plan):
    """Short text: "4 LE | 2 | 4 | 1 LE"."""
    return " | ".join(f"{width} {order}" if order else str(width) for width, order in plan)
