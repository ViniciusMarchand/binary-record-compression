"""
Compresses with OpenZL, from a description of the fields.

Only the width and byte order of each field are passed on. The delta picked by the
detector is not: OpenZL decides which transformations to use.

Needs the zli program, built from the OpenZL repository (see README).
"""

import subprocess
import tempfile
from pathlib import Path

LEVEL = "9"

TYPES = {"d": "Float64LE", "f": "Float32LE", "q": "Int64LE", "i": "Int32LE", "I": "UInt32LE",
         "h": "Int16LE", "H": "UInt16LE", "b": "Int8", "B": "UInt8"}


def types_from_format(fmt):
    """OpenZL types for a struct module format."""
    types = [TYPES[code] for code in fmt[1:]]
    return types if fmt[0] == "<" else [t.replace("LE", "BE") for t in types]


def types_from_plan(plan):
    """Pieces of 1, 2, 4 or 8 bytes become integers; other sizes, plain bytes."""
    return ["UInt8" if width == 1 else
            f"UInt{8 * width}{order or 'LE'}" if width in (2, 4, 8) else
            f"Bytes({width})" for width, order in plan]


def describe(types, header=0):
    """Description in SDDL, OpenZL's format language."""
    fields = ",\n".join(f"  C{i}: {t}" for i, t in enumerate(types))
    start = f"header: Byte[{header}]\n" if header else ""
    return f"record R() {{\n{fields}\n}}\n{start}records: R[]\n"


def openzl_size(zli, data, types, header=0, training=None):
    """Compresses, decompresses, checks and returns the size in bytes.

    training: limit in seconds. Training uses the very file being measured, which is a
    favorable case and does not predict the result on other files.
    """
    with tempfile.TemporaryDirectory() as folder:
        source, schema, trained, compressed, restored = (
            Path(folder) / n for n in ("source", "format.sddl", "trained", "compressed", "restored"))
        source.write_bytes(data)
        schema.write_text(describe(types, header))
        profile = ["--profile", "sddl2", "--profile-arg", schema]

        def run(*command):
            subprocess.run([zli, *map(str, command)], check=True, capture_output=True)

        if training:
            run("train", *profile, "--max-time-secs", training, source, "-o", trained)
            profile = ["--compressor", trained]
        # --strict: fail if the description does not fit, instead of ignoring it
        run("compress", *profile, "--level", LEVEL, "--strict", source, "-o", compressed)
        run("decompress", compressed, "-o", restored)
        assert restored.read_bytes() == data, "reconstruction failed!"
        return compressed.stat().st_size
