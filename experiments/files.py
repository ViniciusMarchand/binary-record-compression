"""Files used in the experiments and their true formats, in struct module notation.

The true format is used only for comparison. It is never passed to the automatic methods.
"""

from recordsplit import DATA
from recordsplit.measure import read_records
from recordsplit.record_size import detect_record_size
from recordsplit.transform import field_widths

DEVELOPMENT = {
    "simulated": "<IHfB",           # timestamp, device, temperature, battery
    "jena_float": "<Iffffffffffffff",       # date and 14 measurements
    "jena_integers": "<IIhHhHHHHHHIiiH",    # the same measurements, multiplied by 100
}
V1_TEST = {
    # 2 coordinates, spectral type (2 letters, here as an integer), brightness, 2 motions
    "stars": "<ddhhff",
    # 12 leads
    "ecg": "<hhhhhhhhhhhh",
    # x, y, z, intensity, return, class, angle, user, source, time, 3 colors
    "autzen": "<iiiHBBbBHdHHH",
}
V2_VALIDATION = {
    # time, 2 positions, 2 energies, detector, dead time, flags, counter, temperature,
    # count, 3 calibrated values. Big-endian.
    "nicer": ">dBBhhBBBqhihhf",
    # acceleration on 3 axes and rotation on 3 axes
    "gait": "<hhhhhh",
    # x, y, z and reflectance
    "kitti": "<ffff",
}
FORMATS = {**DEVELOPMENT, **V1_TEST, **V2_VALIDATION}

# Date range given to BinaryInferno, when it is not the default of inferno.py.
JENA_DATES = ("2005-01-01 00:00:00", "2020-01-01 00:00:00")


def load(name):
    """Records of the file, cut at the detected size, and the true format."""
    fmt = FORMATS[name]
    records = read_records(DATA / f"{name}.bin", 1)
    detected, _ = detect_record_size(records.ravel())
    assert detected == sum(field_widths(fmt)), f"{name}: wrong record size"
    return records.reshape(-1, detected), fmt


def print_title(name, records):
    print(f"\n=== {name}: {records.size:,} bytes, {len(records):,} records, "
          f"detected size {records.shape[1]}", flush=True)
