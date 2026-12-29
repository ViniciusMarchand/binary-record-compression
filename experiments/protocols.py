"""
Additional test with the messages that come with BinaryInferno.

Report: section 4.3 (MAVLink and NTP).

It uses only the files with fixed-size messages, one message type per file and at least
300 messages: 11 MAVLink types (drones) and NTP (clock synchronization). The messages of
each file are joined as if they were records. The files have 6 to 48 KB, which makes
them a poor test of compression.

The messages come shuffled, out of time order. That is why each file is measured as it
came and sorted by its time field. Sorting uses the true format, so it is only an
analysis: it simulates what would happen in a recording made in order.

The formats come from the public specifications: MAVLink common.xml, with the fields in
the order in which they are transmitted, and RFC 5905 for NTP.

Usage, from the root:
  python -m experiments.protocols
"""

import struct
from concurrent.futures import ThreadPoolExecutor

import numpy as np

from recordsplit import BINARYINFERNO, inferno
from recordsplit import detector_v1 as v1
from recordsplit.measure import per_byte_plan, raw_plan, xz_size
from recordsplit.record_size import detect_record_size
from recordsplit.transform import true_format_plan

MAVLINK = {
    24: ("GPS_RAW_INT", "<QiiiHHHHBB"),
    26: ("SCALED_IMU", "<Ihhhhhhhhh"),
    30: ("ATTITUDE", "<Iffffff"),
    31: ("ATTITUDE_QUATERNION", "<Ifffffff"),
    32: ("LOCAL_POSITION_NED", "<Iffffff"),
    33: ("GLOBAL_POSITION_INT", "<Iiiiihhhh"),
    83: ("ATTITUDE_TARGET", "<IffffffffB"),
    85: ("POSITION_TARGET_LOCAL_NED", "<IfffffffffffHB"),
    111: ("TIMESYNC", "<qq"),
    140: ("ACTUATOR_CONTROL_TARGET", "<QffffffffB"),
    141: ("ALTITUDE", "<Qffffff"),
}
# position of the time field in the record (0 when not listed here)
TIME_FIELD = {"TIMESYNC": 1, "NTP": 10}
# The range used in the example of BinaryInferno's README
DATES = ("2001-02-08 11:41:41", "2028-02-08 11:41:41")

MESSAGES = BINARYINFERNO / "dataset"
FILES = [(name, fmt, MESSAGES / "payload" / f"mavlink{n}.txt.input")
         for n, (name, fmt) in MAVLINK.items()]
FILES.append(("NTP", ">BBbbIIIQQQQ", MESSAGES / "top-level" / "1000" / "ntp48.txt.input"))

SCENARIOS = ("raw", "transposition", "BinaryInferno", "true format", "detector v1")


def test_file(case):
    name, fmt, path, sort = case
    messages = [bytes.fromhex(line) for line in path.read_text().split()]
    if sort:
        field = TIME_FIELD.get(name, 0)
        messages.sort(key=lambda m: struct.unpack(fmt, m)[field])
    size = struct.calcsize(fmt)
    assert {len(m) for m in messages} == {size}, name
    records = np.frombuffer(b"".join(messages), np.uint8).reshape(-1, size)
    detected, _ = detect_record_size(records.ravel())
    assert detected == size, f"{name}: wrong record size"
    plans = (raw_plan(records), per_byte_plan(records), inferno.inferred_plan(records, DATES),
             true_format_plan(records, fmt), v1.best_plan(records))
    return name, records.size, [xz_size(records, plan) for plan in plans]


def main():
    for sort in (False, True):
        with ThreadPoolExecutor(4) as executor:
            results = list(executor.map(test_file, [(*f, sort) for f in FILES]))
        mavlink = results[:-1]
        results.insert(-1, ("MAVLink, total", sum(r[1] for r in mavlink),
                            [sum(r[2][i] for r in mavlink) for i in range(len(SCENARIOS))]))
        print("\nxz, " + ("messages sorted by time" if sort else "messages as they came"))
        print(f"{'':<26}{'bytes':>8}" + "".join(f"{s:>15}" for s in SCENARIOS))
        for name, total, sizes in results:
            print(f"{name:<26}{total:>8,}" + "".join(f"{n / total:>15.1%}" for n in sizes))


if __name__ == "__main__":
    main()
