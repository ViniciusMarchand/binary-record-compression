# Output of the experiments

Run of December 23, 2026, on Linux, with Python 3.13, the versions in `requirements.txt`, BinaryInferno at commit `cb42a63` and OpenZL's `zli` at commit `21b6b66e`.

| File | Command |
|---|---|
| `xz_and_zstd.txt` | `python -m experiments.xz_and_zstd` |
| `with_openzl.txt` | `python -m experiments.with_openzl PATH/zli` |
| `protocols.txt` | `python -m experiments.protocols` |
| `columns.txt` | `python -m experiments.columns` |
| `openzl_training.txt` | `python -m experiments.openzl_training PATH/zli gait` |

Training was repeated only for gait. The trained values for stars and NICER, in [../docs/results.md](../docs/results.md), come from an earlier run.

On each line, `boundaries 5/13 +4` means: 5 of the 13 true boundaries found, and 4 extra cuts. The split used comes next, in bytes, with `LE` or `BE` on the pieces with delta. In `with_openzl.txt`, `LE` and `BE` are only the byte order passed to OpenZL.

BinaryInferno may answer differently on each run. Its ranges in [../docs/results.md](../docs/results.md) come from earlier runs, some of them with more repetitions, and may differ from the ones here. The other results repeat exactly, except for the training, which stops after a time limit.
