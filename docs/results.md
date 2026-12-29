# Full results

Final size as % of the original: lower is better. In every case the file was decompressed and was identical to the original. The output of the programs is in [../results/](../results/).

## Scenarios

- **Raw:** the file compressed with no treatment.
- **xz delta filter:** raw file, with xz's own filter set to the record size.
- **Per-byte transposition:** uses only the record size and treats each byte as a column.
- **BinaryInferno:** uses the fields inferred by the tool. Delta goes only on the fields that it classifies as an increasing sequence or a date. This rule belongs to this project, not to the tool, and it influences the comparison.
- **True format:** the correct fields, with delta on the integer fields where it helps.
- **True format, tuned:** keeps the correct boundaries, but lets the detector split bytes and apply delta, including on floats, inside each field. It does not merge fields.
- **Detector:** the split chosen automatically.

The true format is used only for comparison. It is never passed to the automatic methods.

Levels: xz 9, Zstandard 19 and OpenZL 9. The record size was detected correctly on all nine files.

## Simulated data

| Scenario | xz | Zstandard |
|---|---|---|
| Raw | 22.5 | 30.0 |
| xz delta filter | 11.6 | |
| Per-byte transposition | 11.2 | 11.8 |
| BinaryInferno and delta | 8.6 | 9.5 |
| True format and delta | 8.6 | 9.4 |
| True format, with the identifier split into two bytes | 8.1 | 8.6 |

The last row was the first hint that the true format does not always compress best.

## Jena weather series, with xz

| Dataset | Raw | xz delta filter | Per-byte transposition | BinaryInferno | True format |
|---|---|---|---|---|---|
| Jena, floats | 39.5 | 34.5 | 42.1 | 29.5 | 27.3 |
| Jena, integers | 46.0 | 31.9 | 33.5 | 35.3 | 29.4 |

BinaryInferno with the better result of two samples. On the integers it was behind transposition and the delta filter: it has no detector for integers that go up and down, and those fields got no delta. This is what motivated the detector.

## Detector, version 1

Development files, with xz:

| Dataset | BinaryInferno | True format | Detector, entropy cost | Detector, xz cost | True format, tuned |
|---|---|---|---|---|---|
| Simulated | 8.6 | 8.6 | 7.5 | 7.5 | 7.4 |
| Jena, floats | 29.5 | 27.3 | 37.7 | 23.9 | 23.9 |
| Jena, integers | 35.3 | 29.4 | 29.3 | 28.8 | 29.2 |

The cost measure was chosen on these same files. A private series, not presented here, was also used in the initial tuning. That is why other files were needed for testing.

Three public files chosen before the run, with the detector unchanged:

| Scenario, xz | Stars | ECG | Autzen LiDAR |
|---|---|---|---|
| Raw | 60.9 | 46.5 | 34.0 |
| xz delta filter | 65.2 | **29.4** | 23.8 |
| Per-byte transposition | 63.7 | 40.4 | 20.4 |
| BinaryInferno | 53.3 | 40.4 | 19.8 |
| True format | 56.3 | 36.6 | 25.1 |
| Detector, entropy cost | 64.1 | 36.6 | 18.0 |
| Detector, xz cost | **48.6** | 35.9 | **17.0** |
| True format, tuned | **48.6** | 35.9 | 17.4 |

On the electrocardiogram, the best result came from xz's own delta filter. Version 2 narrowed the gap, with 31.3%, but was also behind.

### MAVLink and NTP messages

These are files of 6 to 48 KB, with messages out of order, and a poor test of compression.

| Scenario, xz | MAVLink, as they came | MAVLink, sorted by time | NTP, as they came |
|---|---|---|---|
| Raw | 65.9 | 56.2 | **18.1** |
| Per-byte transposition | **62.3** | 51.0 | 48.8 |
| BinaryInferno | 64.4 | 53.0 | 46.0 |
| True format | 64.6 | 52.3 | 27.5 |
| Detector, version 1 | **62.3** | **50.8** | 30.0 |

On MAVLink the advantage of the detector almost disappears. On NTP it loses to the raw file: of the 1,000 messages, only 491 are distinct, and the likely explanation, not tested, is that transposition separates the bytes of repeated messages that xz would reuse whole.

## Version 1 with OpenZL

| Description given, no training | Stars | ECG | Autzen LiDAR |
|---|---|---|---|
| Record size only | 64.1 | 37.1 | 21.3 |
| Detector, version 1 | 52.6 | 37.1 | 19.3 |
| BinaryInferno, in eight runs | 38.6 to 41.9 | 36.7 | 18.3 to 19.2 |
| True format | **32.7** | **35.0** | **18.1** |

Here the situation was reversed: the detector's split was worse than those of BinaryInferno and of the true format. On the stars, with training, OpenZL reached 31.5% with the documented format and 44.8% with the detector's split.

The main cause on the stars was that the detector did not try 8-byte fields: the two coordinates have 8 bytes and were cut in half. Fixing only this by hand turned 52.6% into 32.8%. The other limitation was measuring the cost with xz, because the best split changes with the compressor.

## Detector, version 2

Version 2 tries 8-byte pieces and can measure the cost with OpenZL. The detector was frozen, and only then were three new files chosen.

| Scenario, xz | NICER | Gait | KITTI |
|---|---|---|---|
| Raw | 41.6 | 45.0 | 36.9 |
| xz delta filter | 51.9 | 38.6 | 32.3 |
| Per-byte transposition | 40.8 | 34.6 | 48.5 |
| BinaryInferno, in four runs | 39.8 | 35.4 | 30.5 to 32.8 |
| True format | 37.9 | 32.3 | 30.1 |
| True format, tuned | 35.6 | **31.4** | **24.2** |
| Detector, version 1 | 35.2 | **31.4** | 24.3 |
| Detector, version 2 | **31.1** | **31.4** | 24.3 |

| Description given, OpenZL without training | NICER | Gait | KITTI |
|---|---|---|---|
| Record size only | 42.0 | 38.0 | 49.9 |
| BinaryInferno, in four runs | 36.4 | 38.5 | 24.0 to 41.0 |
| True format | 36.9 | **34.1** | **20.3** |
| True format, tuned | 36.6 | 34.6 | **20.3** |
| Detector, version 1 | 34.8 | 37.4 | 24.3 |
| Detector, version 2 | **28.9** | 34.6 | **20.3** |

In these tables BinaryInferno received the first 1,000 records. With 1,000 records spread over the file, the result with xz changes: on KITTI it found all three boundaries and matched the true format (30.1%), and on gait it got worse (39.2%).

With training, on the very file being measured and with a limit of 7 minutes: NICER, 28.3% with the detector and 35.7% with the true format; gait, 32.3% and 32.1%. Because of the time limit, these values change between runs: a later run on gait gave 31.7% and 31.5%, with the same gap between the two. This is a favorable case, which does not predict other files. KITTI was not trained, because the two splits are the same.

On NICER, the detector joined three related fields into one piece: two energies and the ratio between them. The explanation is consistent with the data, but it was not tested on its own. Someone who knows the format could also merge these fields.

### Effect of each change, with OpenZL

| Dataset | Version 1 | 8 bytes only | OpenZL cost only | Version 2, with both |
|---|---|---|---|---|
| NICER | 34.8 | 31.6 | 36.1 | **28.9** |
| Gait | 37.4 | 37.4 | **34.6** | **34.6** |
| KITTI | 24.3 | 24.3 | **20.3** | **20.3** |
| ECG | 37.1 | **30.7** | 33.3 | 33.3 |

On the ECG, the xz cost found a better split for OpenZL than the OpenZL cost itself. Measuring on a sample, piece by piece, is an approximation.

### Files already known

These were examined during development and do not count as independent validation.

| Dataset | xz, version 1 | xz, version 2 | OpenZL, version 1 | OpenZL, version 2 | OpenZL, true format |
|---|---|---|---|---|---|
| Simulated | 7.5 | 7.5 | 6.7 | 6.7 | 6.7 |
| Jena, floats | 23.9 | 23.1 | 21.3 | 20.5 | 21.3 |
| Jena, integers | 28.8 | 27.7 | 31.0 | 28.6 | 30.0 |
| Stars | 48.6 | 46.1 | 52.6 | 32.7 | 32.7 |
| ECG | 35.9 | 31.3 | 37.1 | 33.3 | 35.0 |
| Autzen LiDAR | 17.0 | 16.3 | 19.3 | 17.1 | 18.1 |

## Why the true format does not always compress best

The split does not change the information in the file, but it changes how much of it the compressor can see. The true format describes the meaning of the values. The best split for compression groups bytes that behave alike.

| Isolated columns, in bytes, with xz | As in the true format | Alternative split |
|---|---|---|
| Simulated identifier, from 1 to 20 (split bytes) | 61,112 | **56,100** |
| Control: identifier drawn from 0 to 65,535 | 200,072 | 200,072 |
| Two Jena temperatures (merge fields) | 534,392 | **498,092** |
| Control: one of the temperatures shifted in time | **533,824** | 739,360 |

1. **Different bytes in the same field.** The identifier goes from 1 to 20 and takes 2 bytes: the high byte is always zero.
2. **Delta changes the high byte.** A difference of −1 in 2 bytes is written as `FF FF`. In the Jena temperature, the original high byte changes in 6.4% of the readings, but the one of the delta is different from zero in 52.1%. Applying delta only to the low byte reduced the column from 365,644 to 352,456 bytes.
3. **Related neighboring fields.** The two temperatures change together, and merging them took about 7% less space. With one of them shifted, merging made it worse.
4. **Delta on floats.** Read as integers, floats also accept delta: it made 11 of the 14 Jena measurements smaller. Splitting every byte made 13 of the 14 larger.
5. **The effects do not add up.** In Jena as integers, merging only the related fields did not help the whole file (29.39%, against 29.37% for the true format), but removing the merges from the detector's split made it worse, from 28.76% to 30.29%.

Each effect was observed in one or two files.
