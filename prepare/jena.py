"""
Downloads the "Jena Climate" dataset and creates data/jena_float.bin and
data/jena_integers.bin.

Weather station of the Max Planck Institute for Biogeochemistry (Jena, Germany), one
reading every 10 minutes, from 2009 to 2016: date and 14 measurements. This is the copy
used in an example of the Keras library.

The dataset is a text table. The binary format was defined in this project, not by a
device. In the integer version, each measurement is multiplied by 100, with no rounding.

Usage:
  python prepare/jena.py
"""

import csv
import io
import tempfile
import urllib.request
import zipfile
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from csv_to_bin import convert

DATA = Path(__file__).resolve().parent.parent / "data"
URL = "https://storage.googleapis.com/tensorflow/tf-keras-datasets/jena_climate_2009_2016.csv.zip"
COLUMNS = ["date", "pressure", "temperature", "potential_temperature", "dew_point",
           "humidity", "vapor_pressure_max", "vapor_pressure", "vapor_pressure_deficit",
           "specific_humidity", "water_vapor_concentration", "air_density",
           "wind", "max_wind", "wind_direction"]


def main():
    DATA.mkdir(exist_ok=True)
    with urllib.request.urlopen(URL) as response:
        zipped = io.BytesIO(response.read())

    with tempfile.TemporaryDirectory() as folder:
        # Changes only the date (31.12.2016 23:50:00 becomes ISO) and the column names.
        table = Path(folder) / "jena.csv"
        with zipfile.ZipFile(zipped) as z, z.open("jena_climate_2009_2016.csv") as f, \
                open(table, "w", newline="", encoding="utf-8") as output:
            reader = csv.reader(io.TextIOWrapper(f, encoding="utf-8", newline=""))
            assert len(next(reader)) == len(COLUMNS), "The file does not have the expected columns"
            writer = csv.writer(output)
            writer.writerow(COLUMNS)
            for date, *values in reader:
                writer.writerow([datetime.strptime(date, "%d.%m.%Y %H:%M:%S"), *values])

        for name, fmt, scales in (
                ("jena_float.bin", "<Iffffffffffffff", None),
                ("jena_integers.bin", "<IIhHhHHHHHHIiiH", [Decimal(1)] + [Decimal(100)] * 14)):
            data, true_format, rounded = convert(table, fmt, scales=scales)
            assert not rounded
            (DATA / name).write_bytes(data)
            print(f"{name}: {true_format['records']:,} records of "
                  f"{true_format['bytes_per_record']} bytes")


if __name__ == "__main__":
    main()
