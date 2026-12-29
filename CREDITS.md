# Credits, licenses and references

This project combines other people's ideas and tools. This page says what came from each of them and under which terms it can be used.

No third-party program or data file is included in this repository. The scripts download the datasets from the sources below, and the tools are installed separately. The licenses were checked on December 22, 2026. Check them at the source before redistributing anything.

## Where each idea came from

| Work | What it proposes | Where it appears here |
|---|---|---|
| Chandler, Wick and Fisher (2023), **BinaryInferno** | Field inference for binary messages | Inspiration for the project and baseline for comparison (`recordsplit/inferno.py`) |
| **Buchsbaum et al. (2000)** | Splitting the columns of a table with dynamic programming, with the cost measured by gzip on a sample | **Direct predecessor of the search** in both detectors (`recordsplit/detector_v1.py` and `detector_v2.py`) |
| Buchsbaum, Fowler and Giancarlo (2003) | Follow-up to the previous one, with column reordering | Predecessor of the grouping of columns |
| Abel (2004) | Record preprocessing for compression | Record size and transposition |
| Bloom (2010) | Autocorrelation to find the record size | Same general idea as `recordsplit/record_size.py` |
| Cai and Li (2012), patent US 8149147 B2 | Detecting and reordering fixed-length records | Predecessor of the same step |
| Collet et al. (2025), **OpenZL** | Format-aware compression | Compressor for comparison and cost measure of version 2 |
| Rissanen (1978) | Modeling by the shortest description of the data | Idea similar to choosing the cheapest split |
| Jia (2026) | Automatic choice of stride, delta and transposition on 16-bit words | Related work |
| Lampin et al. (2026), RECAP | Header compression rules by clustering and dynamic programming | Related work |
| Huang (2022) and Zhang (2025) | Field identification in binary protocols | Related work |

## Programs

| Program | Authors | License | How it is used |
|---|---|---|---|
| [BinaryInferno](https://github.com/binaryinferno/binaryinferno) | Jared Chandler, Adam Wick and Kathleen Fisher | GPL-3.0 | Run as a separate program, with its code unmodified. Commit `cb42a63` |
| [OpenZL](https://github.com/facebook/openzl) | Meta Platforms and contributors | BSD 3-Clause | Python package 0.3.0 (cost measure) and `zli` program, commit `21b6b66e` (measurements) |
| [XZ Utils / liblzma](https://tukaani.org/xz/) | Lasse Collin and the Tukaani Project | liblzma: public domain or 0BSD, depending on the version | Through Python's `lzma` module |
| [Zstandard](https://github.com/facebook/zstd) and [python-zstandard](https://github.com/indygreg/python-zstandard) | Meta Platforms; Gregory Szorc | BSD 3-Clause (Zstandard is also available under GPL-2.0) | Compressor for comparison |
| [NumPy](https://numpy.org), [SciPy](https://scipy.org) and [scikit-learn](https://scikit-learn.org) | The community of each project | BSD 3-Clause | Computation; the last two are required by BinaryInferno |
| [laspy](https://github.com/laspy/laspy), [lazrs](https://github.com/laz-rs/laz-rs-python) and [remotezip](https://github.com/gtsystem/python-remotezip) | The authors of each project | BSD 2-Clause (laspy) and MIT (lazrs and remotezip) | Downloading and reading the datasets |

## Data

| File | Source | Terms of use found |
|---|---|---|
| `jena_float.bin`, `jena_integers.bin` | [Weather station](https://www.bgc-jena.mpg.de/wetter/) of the Max Planck Institute for Biogeochemistry (Kolle, 2025), in the copy used in a [Keras example](https://keras.io/examples/timeseries/timeseries_weather_forecasting/) (Attri et al., 2020) | The documentation says the data are freely available, but gives no redistribution license |
| `stars.bin` | The `sao` file of the [Silesia Corpus](https://data-compression.info/Corpora/SilesiaCorpus/index.html) (Deorowicz, 2003), with the SAO star catalog. Fields checked in the OpenZL documentation (Meta Platforms, 2026) | No license found |
| `ecg.bin` | [INCART 12-lead Arrhythmia Database](https://www.physionet.org/content/incartdb/1.0.0/) (Yakushenko, 2008), PhysioNet (Pollard et al., 2026) | Open Data Commons Attribution 1.0 |
| `gait.bin` | [Long Term Movement Monitoring Database](https://physionet.org/content/ltmm/) (Hausdorff, 2016; Weiss et al., 2013), PhysioNet | Open Data Commons Attribution 1.0 |
| `autzen.bin` | [Autzen](https://s3.amazonaws.com/hobu-lidar/autzen.laz) point cloud, distributed by Hobu | A newer version, from the PDAL project, is [CC BY 4.0](https://lists.osgeo.org/pipermail/pdal/2021-August/002439.html) (Butler, 2021). No license was found for the copy used here |
| `nicer.bin` | NICER telescope, observation 0010080109 (Gendreau et al., 2016), NASA's HEASARC archive | [Free to use](https://heasarc.gsfc.nasa.gov/docs/heasarc/data_policy.html), with a request for acknowledgment |
| `kitti.bin` | [KITTI](https://cvlibs.net/datasets/kitti/), drive 2011_09_26 no. 1 (Geiger et al., 2013) | CC BY-NC-SA 3.0: **no commercial use** |
| MAVLink and NTP messages | Included with BinaryInferno | Those of the BinaryInferno repository |
| `simulated.bin` | Created by `prepare/simulated.py` | Fictitious data |

This research has made use of data and/or software provided by the High Energy Astrophysics Science Archive Research Center (HEASARC), which is a service of the Astrophysics Science Division at NASA/GSFC.

## References

- ABEL, J. Record preprocessing for data compression. *Data Compression Conference*, 2004, p. 521.
- ATTRI, P. et al. *Timeseries forecasting for weather prediction*. Keras, 2020. https://keras.io/examples/timeseries/timeseries_weather_forecasting/
- BLOOM, C. A small note on structured data. *cbloom rants*, 14 Sep. 2010. https://cbloomrants.blogspot.com/2010/09/09-14-10-small-note-on-structured-data.html
- BUCHSBAUM, A. L. et al. Engineering the compression of massive tables: an experimental approach. *ACM-SIAM Symposium on Discrete Algorithms*, 2000, p. 175-184. https://doi.org/10.1145/338219.338249
- BUCHSBAUM, A. L.; FOWLER, G. S.; GIANCARLO, R. Improving table compression with combinatorial optimization. *Journal of the ACM*, v. 50, n. 6, p. 825-851, 2003. https://doi.org/10.1145/950620.950622
- BUTLER, H. *Autzen update*. PDAL, 2021. https://lists.osgeo.org/pipermail/pdal/2021-August/002439.html
- CAI, H.; LI, J. *Detecting and reordering fixed-length records to facilitate compression*. US 8149147 B2, 2012. https://patents.google.com/patent/US8149147
- CHANDLER, J.; WICK, A.; FISHER, K. BinaryInferno: a semantic-driven approach to field inference for binary message formats. *Network and Distributed System Security Symposium*, 2023. https://doi.org/10.14722/ndss.2023.23131
- COLLET, Y. et al. *OpenZL: a graph-based model for compression*. arXiv, 2025. https://arxiv.org/abs/2510.03203
- COLLET, Y.; KUCHERAWY, M. *Zstandard compression and the 'application/zstd' media type*. RFC 8878, 2021. https://doi.org/10.17487/RFC8878
- DEOROWICZ, S. *Silesia corpus*. Silesian University of Technology, 2003. https://data-compression.info/Corpora/SilesiaCorpus/index.html
- GEIGER, A. et al. Vision meets robotics: the KITTI dataset. *International Journal of Robotics Research*, v. 32, n. 11, p. 1231-1237, 2013. https://doi.org/10.1177/0278364913491297
- GENDREAU, K. C. et al. The Neutron star Interior Composition Explorer (NICER): design and development. *Proc. SPIE*, v. 9905, 99051H, 2016. https://doi.org/10.1117/12.2231304
- HAUSDORFF, J. *Long term movement monitoring database*, version 1.0.0. PhysioNet, 2016. https://doi.org/10.13026/C2S59C
- HUANG, Z. *Automatic field extraction of extended TLV for binary protocol reverse*. Master's thesis, University of Victoria, 2022. http://hdl.handle.net/1828/14593
- JIA, Z. *Cartesian byte-bank models and warp lag screening for GPU lossless compression*. arXiv, 2026. https://arxiv.org/abs/2610.02236
- KOLLE, O. *Documentation of the weather station on top of the roof of the institute building of the Max-Planck-Institute for Biogeochemistry*. Jena, 2025. https://www.bgc-jena.mpg.de/wetter/Weatherstation.pdf
- LAMPIN, Q. et al. *Learning compression rules for network traffic*. arXiv, 2026. https://arxiv.org/abs/2608.04545
- META PLATFORMS. *Legacy (SDDL1)*. OpenZL, 2026. https://openzl.org/sddl/legacy/
- POLLARD, T. et al. PhysioNet as a global platform for biomedical research. *Nature Health*, 2026. https://doi.org/10.1038/s44360-026-00096-z
- RISSANEN, J. Modeling by shortest data description. *Automatica*, v. 14, n. 5, p. 465-471, 1978. https://doi.org/10.1016/0005-1098(78)90005-5
- TUKAANI PROJECT. *XZ Utils*. https://tukaani.org/xz/
- WEISS, A. et al. Does the evaluation of gait quality during daily life provide insight into fall risk? A novel approach using 3-day accelerometer recordings. *Neurorehabilitation and Neural Repair*, v. 27, n. 8, p. 742-752, 2013. https://doi.org/10.1177/1545968313491004
- YAKUSHENKO, E. *St Petersburg INCART 12-lead arrhythmia database*, version 1.0.0. PhysioNet, 2008. https://doi.org/10.13026/C2V88N
- ZHANG, L. *BBAE: bit-to-byte alignment with entropy analysis for binary protocol field identification*. Master's thesis, University of Victoria, 2025. https://dspace.library.uvic.ca/bitstreams/7283c959-346f-469d-9587-3636d797e590/download
