# Automatic splitting of binary records for compression

Many binary files are a sequence of identical records: date, identifier, temperature, then date, identifier, temperature again. Someone who knows where each field starts can compress them much better. This project asks: **can we get close to that compression without anyone describing the format?**

The program receives only the bytes, finds the record size and picks the split that compresses best. Compression is lossless, and every result is decompressed and compared with the original, byte by byte.

**This work combines existing techniques. It does not propose a new compression method.** The search used by the detector follows an idea published by Buchsbaum et al. in 2000. The contribution is the combination of the techniques and the comparison with the true format. See the [credits](#credits).

This is a research prototype.

## Results

Three public files were chosen for validation before running any test on them, with the detector already frozen. Final size as % of the original (lower is better):

| OpenZL, no training | NICER (X-rays) | Gait (motion) | KITTI (LiDAR) |
|---|---|---|---|
| Record size only | 42.0 | 38.0 | 49.9 |
| BinaryInferno | 36.4 | 38.5 | 24.0 to 41.0 |
| True format | 36.9 | **34.1** | **20.3** |
| **Detector, version 2** | **28.9** | 34.6 | **20.3** |

| xz | NICER (X-rays) | Gait (motion) | KITTI (LiDAR) |
|---|---|---|---|
| Raw file | 41.6 | 45.0 | 36.9 |
| xz's own delta filter | 51.9 | 38.6 | 32.3 |
| BinaryInferno | 39.8 | 35.4 | 30.5 to 32.8 |
| True format | 37.9 | 32.3 | 30.1 |
| True format, tuned inside each field | 35.6 | **31.4** | **24.2** |
| **Detector, version 2** | **31.1** | **31.4** | 24.3 |

All the tables, including the six development and test files, are in [docs/results.md](docs/results.md).

### What these numbers do not say

- **They do not show that finding the split beats knowing the format.** "True format" is the direct description, field by field. Someone who knows the format can also split bytes, merge fields and apply delta to floats. When tuned inside each field, the true format practically tied with the detector on almost every file. The exception was NICER, where the detector merged related fields.
- **The detector does not always win.** On the electrocardiogram, the delta filter that already comes with xz won: 29.4% against 31.3%. On the file of NTP messages, the best option was to transform nothing: 18.1% against 30.0%. Try the simple options first.
- **The split does not document the file.** It is meant for compression. On NICER, with OpenZL as the cost measure, only 5 of the 13 true boundaries were found.
- **It is too early to generalize.** The validation has a single file of each kind.

## How it works

1. **Record size.** The file is compared with itself shifted by 1 to 64 bytes. The shift with the most matching bytes is the record size.
2. **Cost of each piece.** Every run of 1, 2, 4 or 8 bytes of the record is compressed on a sample. With xz as the cost measure, each piece is tried with and without delta, in both byte orders. With OpenZL, only the byte order is tried, and OpenZL decides about delta.
3. **Choice of split.** Dynamic programming finds the split with the lowest total cost.
4. **Transformation.** Each piece becomes a column (transposition), with delta where it helps. With OpenZL, this step is left to OpenZL, which receives the description of the pieces.
5. **Compression** with xz, Zstandard or OpenZL.

## Installation

Requires Python 3.13 or newer.

```
git clone https://github.com/ViniciusMarchand/binary-record-compression.git
cd binary-record-compression
python -m venv .venv
```

Activate the environment with `.venv\Scripts\activate` on Windows or `source .venv/bin/activate` on Linux and macOS. Then:

```
pip install -r requirements.txt
```

This is enough to use the detector. The tools below are only needed to repeat the comparisons.

**BinaryInferno** (downloaded from its original repository into the `external` folder):

```
git clone https://github.com/binaryinferno/binaryinferno external/binaryinferno
git -C external/binaryinferno checkout cb42a63
```

**The `zli` program from OpenZL** (Linux or macOS):

```
git clone https://github.com/facebook/openzl external/openzl
git -C external/openzl checkout 21b6b66e
make -C external/openzl zli
```

The version matters: with the official 0.3.0 release, for example, the true format of NICER goes from 36.9% to 38.2%.

## Usage

Generate the simulated file and see the chosen split:

```
python prepare/simulated.py
python -m recordsplit.detector_v2 data/simulated.bin
```

```
Detected record size: 11 bytes (100,000 records)
  byte  0: 4 byte(s) LE
  byte  4: 1 byte(s)
  byte  5: 4 byte(s) LE
  byte  9: 2 byte(s) BE
```

`LE` and `BE` mean delta with the least or most significant byte first. The true format of this file has fields of 4, 2, 4 and 1 bytes: note that the split that compresses best is a different one.

To measure the cost with OpenZL, or to skip a 28-byte header:

```
python -m recordsplit.detector_v2 file.bin openzl
python -m recordsplit.detector_v2 file.bin xz 28
```

To actually compress a file, in Python:

```python
import lzma

from recordsplit.detector_v2 import best_plan
from recordsplit.measure import read_records
from recordsplit.transform import transform, undo

records = read_records("data/simulated.bin", 11)
plan = best_plan(records)
compressed = lzma.compress(transform(records, plan), preset=9)

assert undo(lzma.decompress(compressed), plan) == records.tobytes()
```

The plan must be stored along with the data: without it, the transformation cannot be undone.

## Repeating the experiments

Download the datasets (about 110 MB; the files are not in the repository, see [CREDITS.md](CREDITS.md)):

```
python prepare/jena.py
python prepare/public_files.py
```

| Command | What it measures |
|---|---|
| `python -m experiments.xz_and_zstd` | Every scenario with xz and Zstandard |
| `python -m experiments.with_openzl PATH/zli` | The splits with OpenZL and the effect of each change in version 2 |
| `python -m experiments.openzl_training PATH/zli stars nicer gait` | OpenZL with training |
| `python -m experiments.protocols` | MAVLink and NTP messages |
| `python -m experiments.columns` | Why the true format does not always compress best |
| `python -m unittest` | Quick tests, with no downloads |

The first two accept file names, such as `simulated` or `ecg`, to run only a part. A full run takes more than an hour, and the OpenZL training takes up to 42 minutes. The output of the last run is in [results/](results/).

BinaryInferno may answer differently on each run, and the OpenZL training stops after a time limit. Expect small differences in those cases. Everything else repeats exactly.

The comments in the experiments refer to the tables and sections of the project report, which is written in Portuguese and is not included here.

## Layout

| Folder | Contents |
|---|---|
| `recordsplit/` | The tools: record size, transformation, detectors, and the links to BinaryInferno and OpenZL |
| `prepare/` | Creates or downloads the test files; includes a CSV to binary converter |
| `experiments/` | Repeats the tables of the report |
| `results/` | Output of the experiments |
| `docs/` | Full tables and discussion |
| `tests/` | Automated tests |
| `data/` | Empty in the repository; receives the test files |

## Limitations

- It only handles fixed-size records of up to 64 bytes.
- The position of the first record is given by hand when the file has a header.
- The cost of each piece is measured on its own, ignoring the relation between columns.
- The cost measures and sample sizes were chosen on the development files. A private series, not presented here, was also used in the initial tuning.
- The description of the split, a few bytes long, is not added to the compressed size.
- Running time and memory use were not evaluated.
- The OpenZL cost measure does not work on Windows, because there is no package for it.

## Credits

This project only exists because of other people's work:

- **BinaryInferno**, by Jared Chandler, Adam Wick and Kathleen Fisher: the inspiration for the project and a baseline for comparison.
- **Buchsbaum et al. (2000)**: the dynamic programming search with the cost measured by a compressor on a sample, which the detectors follow.
- **Abel (2004), Bloom (2010), and Cai and Li (2012)**: record size detection and transposition.
- **OpenZL**, by Meta: format-aware compression, used as a compressor and as a cost measure.
- **xz** and **Zstandard**: the general-purpose compressors.
- **The authors of the datasets**: Max Planck Institute for Biogeochemistry, Silesia Corpus, PhysioNet (INCART and LTMM), Autzen/PDAL, NICER/NASA and KITTI.

The full list, with the role of each work, the licenses and the references, is in [CREDITS.md](CREDITS.md).

## Use of AI

AI tools (Claude, by Anthropic) were used to improve productivity, to develop and test the code, and to write the documentation. The author is responsible for the content.

## License

The code in this repository is under the [MIT license](LICENSE). It does not cover the datasets or the third-party programs, which have their own terms, listed in [CREDITS.md](CREDITS.md).
