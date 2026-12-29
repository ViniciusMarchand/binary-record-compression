# Test data

This folder is empty in the repository. The files are created by the scripts, from the root:

```
python prepare/simulated.py
python prepare/jena.py
python prepare/public_files.py
```

| File | Contents | Records | Bytes per record | MD5 |
|---|---|---|---|---|
| `simulated.bin` | Fictitious sensor with 4 fields | 100,000 | 11 | `5041083ea3fb321291413894a19b6dae` |
| `jena_float.bin` | Weather station, as floats | 420,551 | 60 | `d9c68fd30f8b475a7f5fff5fa2a5bded` |
| `jena_integers.bin` | The same data, as integers | 420,551 | 40 | `2482c06f56ba5569e614cc17a18a6c58` |
| `stars.bin` | SAO star catalog | 258,997 | 28 | `3e96ac9c6b145824a7b47b0aa596b048` |
| `ecg.bin` | 12-lead electrocardiogram | 462,600 | 24 | `87a805426673c6ede95849f9d1277c46` |
| `autzen.bin` | Laser point cloud | 500,000 | 34 | `e6b963e9e30ee2ef46d281d93f9f1c11` |
| `nicer.bin` | X-ray events | 333,442 | 39 | `22879adff94433f78637e15ed60752c5` |
| `gait.bin` | Body motion in 6 channels | 1,000,000 | 12 | `0be99ae9aa560ab7be3c60e2209481e6` |
| `kitti.bin` | LiDAR mounted on a car | 1,217,454 | 16 | `58664f35f83a5f0caf931c8bc17cea72` |

If the MD5 is different, the source has changed and the results may not be the same.

The true formats are in `experiments/files.py`. The source and terms of use of each dataset are in [CREDITS.md](../CREDITS.md).
