"""
Downloads and prepares the six public files that were binary from the start.

Test of version 1:
  stars.bin   SAO star catalog, from the Silesia Corpus
  ecg.bin     12-lead electrocardiogram, INCART database (PhysioNet), record I01
  autzen.bin  Autzen LiDAR point cloud, the first 500 thousand points

Validation of version 2, chosen before running any test on them:
  nicer.bin   X-ray photons from the NICER telescope (NASA), observation 0010080109
  gait.bin    motion sensor worn at the waist, 6 channels, LTMM database (PhysioNet),
              record CO001, the first 12 MB
  kitti.bin   LiDAR of a car (KITTI), drive 2011_09_26 no. 1, the first 10 sweeps of
              the sensor

The position of the first record is given by hand: the detector does not find headers
yet. The data belong to the authors of each dataset. Read CREDITS.md before using them:
KITTI, for example, does not allow commercial use.

Usage:
  python prepare/public_files.py                 all of them
  python prepare/public_files.py nicer kitti     only the given ones
"""

import gzip
import io
import sys
import urllib.request
import zipfile
from pathlib import Path

import laspy
from remotezip import RemoteZip

DATA = Path(__file__).resolve().parent.parent / "data"

STARS = "https://raw.githubusercontent.com/MiloszKrajewski/SilesiaCorpus/master/sao.zip"
ECG = "https://physionet-open.s3.amazonaws.com/incartdb/1.0.0/I01.dat"
AUTZEN = "https://s3.amazonaws.com/hobu-lidar/autzen.laz"
NICER = ("https://nasa-heasarc.s3.amazonaws.com/nicer/data/obs/2017_07/0010080109/"
         "xti/event_cl/ni0010080109_0mpu7_cl.evt.gz")
GAIT = "https://physionet-open.s3.amazonaws.com/ltmm/1.0.0/CO001.dat"
KITTI = ("https://s3.eu-central-1.amazonaws.com/avg-kitti/raw_data/"
         "2011_09_26_drive_0001/2011_09_26_drive_0001_sync.zip")

STARS_HEADER = 28           # 7 integers of 4 bytes; the last one says 28 bytes per record
AUTZEN_POINTS = 500_000     # out of 10.6 million
# From the EVENTS table of the FITS file: where it starts, bytes per row and rows.
NICER_START, NICER_RECORD, NICER_ROWS = 34_560, 39, 333_442


def download(url, until=None):
    request = urllib.request.Request(url, headers={"Range": f"bytes=0-{until - 1}"} if until else {})
    with urllib.request.urlopen(request) as response:
        return response.read()


def stars():
    with zipfile.ZipFile(io.BytesIO(download(STARS))) as z:
        return z.read("sao")[STARS_HEADER:]


def ecg():
    return download(ECG)


def autzen():
    # A .laz is a compressed .las. laspy returns the .las records, byte for byte.
    with laspy.open(io.BytesIO(download(AUTZEN))) as f:
        return f.read_points(AUTZEN_POINTS).array.tobytes()


def nicer():
    fits = gzip.decompress(download(NICER))
    return fits[NICER_START:NICER_START + NICER_RECORD * NICER_ROWS]


def gait():
    return download(GAIT, until=12_000_000)


def kitti():
    with RemoteZip(KITTI) as z:     # downloads only the needed files, not all 458 MB
        sweeps = sorted(n for n in z.namelist()
                        if "velodyne_points/data/" in n and n.endswith(".bin"))[:10]
        return b"".join(z.read(n) for n in sweeps)


FILES = {f.__name__: f for f in (stars, ecg, autzen, nicer, gait, kitti)}


def main():
    names = sys.argv[1:] or list(FILES)
    if unknown := set(names) - set(FILES):
        sys.exit(f"Unknown: {', '.join(sorted(unknown))}. Options: {', '.join(FILES)}")
    DATA.mkdir(exist_ok=True)
    for name in names:
        data = FILES[name]()
        (DATA / f"{name}.bin").write_bytes(data)
        print(f"{name}.bin: {len(data):,} bytes", flush=True)


if __name__ == "__main__":
    main()
