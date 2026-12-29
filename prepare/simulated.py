"""
Generates data/simulated.bin: 100,000 readings from a fictitious sensor.

Each record has 11 bytes, in the format "<IHfB":
  <  little-endian, no padding
  I  timestamp     unsigned integer, 4 bytes, +60 at each reading
  H  device        unsigned integer, 2 bytes, drawn from 1 to 20
  f  temperature   float, 4 bytes, changes slowly
  B  battery       unsigned integer, 1 byte, drops by 1 every 1,000 readings

Usage:
  python prepare/simulated.py
"""

import random
import struct
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
FORMAT = "<IHfB"
RECORDS = 100_000


def main():
    random.seed(42)             # fixed seed: always generates the same file
    timestamp, temperature = 1_700_000_000, 22.0
    records = []
    for i in range(RECORDS):
        timestamp += 60
        device = random.randint(1, 20)
        temperature += random.choice([-0.1, 0, 0, 0.1])
        battery = 100 - i // 1000
        records.append(struct.pack(FORMAT, timestamp, device, temperature, battery))

    DATA.mkdir(exist_ok=True)
    (DATA / "simulated.bin").write_bytes(b"".join(records))
    print(f"simulated.bin: {RECORDS:,} records of {struct.calcsize(FORMAT)} bytes")


if __name__ == "__main__":
    main()
