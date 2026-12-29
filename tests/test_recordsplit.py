"""Quick tests, with no downloads. Usage, from the root: python -m unittest"""

import random
import struct
import sys
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

import numpy as np

from recordsplit import detector_v1, detector_v2
from recordsplit.measure import delta_filter_size, raw_plan, xz_size, zstd_size
from recordsplit.record_size import detect_record_size
from recordsplit.transform import delta, field_widths, transform, true_format_plan, undo

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "prepare"))
from csv_to_bin import convert, to_number  # noqa: E402


def sample_records(n=3000):
    """Readings similar to those of prepare/simulated.py, in a smaller amount."""
    rng, temperature, rows = random.Random(1), 220, []
    for i in range(n):
        temperature += rng.choice((-1, 0, 0, 1))
        rows.append(struct.pack("<IHhB", 1_700_000_000 + 60 * i, rng.randint(1, 20),
                                temperature, 100 - i // 100))
    return np.frombuffer(b"".join(rows), np.uint8).reshape(n, -1)


class Transform(unittest.TestCase):
    def test_round_trip_for_every_width(self):
        records = np.random.default_rng(0).integers(0, 256, (500, 9), dtype=np.uint8)
        for width in range(1, 9):
            for order in (None, "LE", "BE"):
                plan = [(width, order), (9 - width, None)]
                self.assertEqual(undo(transform(records, plan), plan), records.tobytes())

    def test_delta_respects_byte_order(self):
        for sign, order in (("<", "LE"), (">", "BE")):
            column = np.array([1000, 1060, 1059], f"{sign}u2").view(np.uint8).reshape(-1, 2)
            differences = np.frombuffer(delta(column, order).tobytes(), f"{sign}i2")
            self.assertEqual(differences.tolist(), [1000, 60, -1])

    def test_field_widths(self):
        self.assertEqual(field_widths("<IHfB"), [4, 2, 4, 1])


class Detectors(unittest.TestCase):
    def setUp(self):
        self.records = sample_records()

    def test_record_size(self):
        self.assertEqual(detect_record_size(self.records.ravel())[0], 9)

    def test_plans_cover_the_record_and_beat_the_raw_file(self):
        raw = xz_size(self.records, raw_plan(self.records))
        for detector in (detector_v1, detector_v2):
            plan = detector.best_plan(self.records)
            self.assertEqual(sum(width for width, _ in plan), 9)
            self.assertLess(xz_size(self.records, plan), raw)

    def test_dynamic_programming_finds_the_minimum(self):
        """Same cost as trying every possible split of 6 bytes."""
        part = self.records[:, :6]

        def cost(width, start):
            column = part[:, start:start + width]
            return min(detector_v1.xz_cost(delta(column, o) if o else column, o)
                       for o in (None, "LE", "BE"))

        def splits(remaining):
            if remaining == 0:
                yield []
            for width in (1, 2, 4):
                if width <= remaining:
                    for rest in splits(remaining - width):
                        yield [width, *rest]

        def total(split):
            return sum(cost(width, sum(split[:i])) for i, width in enumerate(split))

        plan = detector_v1.best_plan(part)
        self.assertAlmostEqual(total([width for width, _ in plan]), min(map(total, splits(6))))

    def test_measurements_check_the_reconstruction(self):
        plan = true_format_plan(self.records, "<IHhB")
        for measure in (xz_size, zstd_size):
            self.assertLess(measure(self.records, plan), self.records.size)
        self.assertLess(delta_filter_size(self.records), self.records.size)


class CsvToBin(unittest.TestCase):
    TABLE = ("date,device,temperature,battery\n"
             "2026-01-01 10:00:00,3,21.5,100\n"
             "2026-01-01 10:01:00,7,21.6,100\n"
             "2026-01-01 10:02:00,1,-0.4,99\n")
    TS = 1_767_261_600      # 2026-01-01 10:00:00 UTC

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.csv = Path(folder.name) / "example.csv"
        self.csv.write_text(self.TABLE, encoding="utf-8")

    def test_values_and_true_format(self):
        scales = [Decimal(x) for x in (1, 1, 10, 1)]
        for order in "<>":
            data, true_format, rounded = convert(self.csv, order + "IHhB", scales=scales)
            self.assertEqual(list(struct.iter_unpack(order + "IHhB", data)), [
                (self.TS, 3, 215, 100), (self.TS + 60, 7, 216, 100), (self.TS + 120, 1, -4, 99)])
            self.assertEqual([f["offset"] for f in true_format["fields"]], [0, 4, 6, 8])
            self.assertEqual((true_format["bytes_per_record"], rounded), (9, 0))

    def test_reports_rounding(self):
        self.assertEqual(convert(self.csv, "<h", columns=["temperature"])[2], 3)

    def test_rejects_a_value_that_does_not_fit(self):
        with self.assertRaisesRegex(ValueError, "line 4"):
            convert(self.csv, "<H", columns=["temperature"], scales=[Decimal(10)])

    def test_true_and_false_become_numbers(self):
        self.assertEqual((to_number("true"), to_number("False")), (1, 0))


if __name__ == "__main__":
    unittest.main()
