"""
Calls BinaryInferno, by Chandler, Wick and Fisher (NDSS 2023), and reads its answer.

BinaryInferno is not part of this repository. It is a separate program, under the
GPL-3.0 license, that must be downloaded from its original repository (see README). It
runs in another process, with its own code unmodified.
"""

import os
import re
import subprocess
import sys

import numpy as np

from recordsplit import BINARYINFERNO, ROOT

# Approximate date range of the file, required by its timestamp detector.
DATES = ("2020-01-01 00:00:00", "2030-01-01 00:00:00")

# On Python 3.14, statistics.stdev fails with inf or nan, and BinaryInferno stops. It
# only uses the value in the text of the description, so here the error becomes nan.
LAUNCHER = """
import runpy, statistics
original = statistics.stdev
def stdev(xs):
    try:
        return original(xs)
    except ValueError:
        return float("nan")
statistics.stdev = stdev
runpy.run_path("blackboard.py", run_name="__main__")
"""


def run(records, detectors="all", dates=DATES):
    """Returns the inferred fields, (width in bytes, description), and the byte order
    the tool predicts before its final step: "LE", "BE" or "NA"."""
    folder = BINARYINFERNO / "binaryinferno"
    if not (folder / "blackboard.py").exists():
        sys.exit(f"BinaryInferno not found in {BINARYINFERNO.relative_to(ROOT)}. "
                 "See the installation section of the README.")
    command = [sys.executable, "-c", LAUNCHER, "--tslow", dates[0], "--tshigh", dates[1]]
    if detectors != "all":
        command += ["--detectors", detectors]
    output = subprocess.run(
        command,
        input="\n".join(r.tobytes().hex() for r in records),
        cwd=folder,             # it looks for ./floatfinder in the current folder
        env={**os.environ, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"},
        capture_output=True, encoding="utf-8", check=True,
    ).stdout
    spec = output.split("SPECSTART")[1].split("SPECEND")[0]
    fields = [(int(n), text) for n, text in re.findall(r"^\w+ (\d+)V\S* \((.*)\)$", spec, re.M)]
    assert sum(n for n, _ in fields) == records.shape[1], spec
    order = re.search(r"PREDICTPRE (\w+)", output)[1]
    return fields, order


def inferred_plan(sample, dates=DATES):
    """Plan with the inferred fields, in two passes.

    The first pass gives the byte order, and the second infers the fields with it. Delta
    goes only on the fields that the tool calls a sequence or a date. Both rules belong
    to this project, not to BinaryInferno, and they influence the comparison.
    """
    _, order = run(sample, dates=dates)
    fields, _ = run(sample, order if order in ("LE", "BE") else "all", dates)
    return [(width, text[:2] if "Sequence" in text or "SPAN" in text else None)
            for width, text in fields]


def first(records, n=1000):
    return records[:n]


def spread(records, n=1000):
    return records[np.linspace(0, len(records) - 1, n).astype(int)]
