# Dual-engine operator learning for AC/DC grids — simulation data

This repository provides the simulation datasets, dataset splits, metadata, saved prediction outputs, evaluation summaries, and integrity manifests associated with the manuscript:

**《面向交-直流混合电力系统在线态势感知的双引擎算子学习方法》**

The released material covers the two independently trained test systems used in the paper:

- an improved **IEEE 39-bus LCC-HVDC AC/DC system**; and
- a **dynamically extended IEEE 300-bus LCC-HVDC AC/DC system** used for the large-scale study.

All released data are simulation data. No real-world utility operating records or measurements are included.

---

## 1. Repository scope

This release contains the finalized datasets and saved evaluation outputs used for the reported experiments. Temporary files, intermediate experimental versions, training caches, and model checkpoints are intentionally excluded.

The repository is intended as a **data-and-results supplement**. It provides the data, saved splits, prediction outputs, metadata, checksums, and download/assembly utilities needed to inspect the released experiments. It does **not** claim to provide a complete standalone reproduction package for model training.

Large dynamic archives are distributed through the GitHub Release:

**`paper-data-v1`**

The repository itself stores the smaller static datasets, metadata, manifests, evaluation summaries, and supporting files.

---

## 2. Experiments included in this release

| Experiment | Samples | Input → output | Saved split |
| --- | ---: | --- | --- |
| IEEE 39-bus dynamic trajectory prediction | 10,000 | `40 × 79 → 490 × 79` | train 6,999 / validation 1,000 / test 2,001 |
| IEEE 300-bus dynamic trajectory prediction | 15,000 | `40 × 521 → 490 × 521` | train 10,500 / validation 1,500 / test 3,000 |
| IEEE 39-bus steady-state voltage reconstruction | 5,000 | `39 × 2 → 39 × 2` | complete dataset and saved test predictions |
| IEEE 300-bus steady-state voltage reconstruction | 5,000 | `300 × 2 → 300 × 2` | complete dataset and saved test predictions |

The IEEE 39-bus and IEEE 300-bus experiments were trained and evaluated independently, with separate datasets, normalization statistics, and model parameters.

---

## 3. Correspondence to the manuscript

### 3.1 IEEE 39-bus dynamic experiment

The IEEE 39-bus dynamic dataset contains:

- 10,000 fault records;
- 40 historical samples per record;
- 490 post-fault response samples per record;
- sampling interval: **0.01 s**;
- historical simulation-time window: **2.70–3.09 s**;
- prediction simulation-time window: **3.10–7.99 s**;
- 79 variables per time step.

The released test archive contains 2,001 independent test cases together with the original dataset-row indices.

For the saved IEEE 39-bus evaluation archive, the main trajectory used for the reported evaluation is stored as:

```text
y_pred
```

The corresponding raw output is also retained as:

```text
y_pred_raw
```

Detailed channel definitions are provided in:

```text
data/ieee39/dynamic/feature_layout.json
```

and in:

```text
DATA_DICTIONARY.md
```

### 3.2 IEEE 300-bus dynamic experiment

The IEEE 300-bus dynamic dataset contains:

- 15,000 fault scenarios;
- 40 historical samples per scenario;
- 490 post-fault response samples per scenario;
- sampling interval: **0.01 s**;
- history window aligned to the actual fault-clearing time \(t_c\):
  \([t_c-0.40,\;t_c-0.01]\) s;
- target window:
  \([t_c,\;t_c+4.89]\) s;
- 521 variables per time step.

The saved split is:

```text
10,500 train / 1,500 validation / 3,000 test
```

The 521-dimensional state vector contains:

| Slice | Contents |
| --- | --- |
| `0:300` | bus-voltage magnitudes |
| `300:507` | 69 generators, interleaved `[delta_rel_deg, frequency_Hz, Pe_pu]` |
| `507:516` | LCC-HVDC variables |
| `516:521` | system-level auxiliary variables |

For the IEEE 300-bus dynamic experiment, the paper-primary trajectory metrics use:

```text
y_pred_raw
```

Projected outputs are retained as supplementary results where available.

### 3.3 IEEE 300-bus system provenance

The paper-facing system name is the **dynamically extended IEEE 300-bus LCC-HVDC AC/DC system**.

The dynamic generator, network, fault, converter-control, and LCC-HVDC components used for the trajectory-generation study were constructed for this work. The released case/provenance file is:

```text
data/ieee300/case/ieee300_detailed_acdc_case.json
```

The repository retains the historical directory name:

```text
ieee300
```

for continuity with the original project structure.

The released dynamic benchmark should not be interpreted as an off-the-shelf official IEEE 300-bus dynamic model.

---

## 4. Download and assembly

Clone the repository and use Python 3.10 or newer.

List available large release assets:

```bash
python tools/download_data.py --list
```

Download and assemble only IEEE 39-bus dynamic data:

```bash
python tools/download_data.py --only ieee39
```

Download and assemble only IEEE 300-bus dynamic data:

```bash
python tools/download_data.py --only ieee300
```

Running without `--only` downloads all released dynamic archives and saved prediction results:

```bash
python tools/download_data.py
```

The full dynamic download is approximately **21.6 GiB**.

Each Release attachment is smaller than 2 GiB. The download utility checks SHA-256 values and reassembles the original NPZ files in byte order.

Release asset sizes, part ordering, and checksums are recorded in:

```text
manifests/release_assets.json
```

Release page:

https://github.com/ztt-cloud/dual-engine-operator-learning-acdc/releases/tag/paper-data-v1

---

## 5. Manual assembly of downloaded Release assets

If the Release parts are downloaded manually, place them in one directory and run:

```bash
python tools/download_data.py --assemble-only --assets-dir /path/to/downloaded/assets
```

The utility preserves the downloaded parts after assembly. A full download plus assembled files therefore requires approximately **44 GiB** of free disk space.

---

## 6. Loading the released data

Example for IEEE 39-bus dynamic data:

```python
import numpy as np

with np.load(
    "data/ieee39/dynamic/train_data_paper.npz",
    allow_pickle=False
) as data:
    print(data["X"].shape)  # (10000, 40, 79)
    print(data["Y"].shape)  # (10000, 490, 79)
```

The IEEE 300-bus `Y` array is large when decompressed. If memory is limited, extract the internal `X.npy` or `Y.npy` member first and then load it using:

```python
arr = np.load("Y.npy", mmap_mode="r", allow_pickle=False)
```

A compressed NPZ archive itself cannot provide true memory mapping of the arrays stored inside it.

---

## 7. Repository structure

```text
.
├── README.md
├── DATA_DICTIONARY.md
├── SHA256SUMS.txt
├── data/
│   ├── ieee39/
│   └── ieee300/
├── results/
│   ├── ieee39/
│   └── ieee300/
├── manifests/
└── tools/
```

Main directories:

- `data/`  
  Released static datasets, dynamic metadata, split/index files, channel definitions, provenance records, and case information.

- `results/`  
  Saved test metrics, static predictions, training histories retained for reporting, and dynamic prediction outputs.

- `manifests/`  
  Release-asset metadata, source-file mappings, byte sizes, SHA-256 values, and packaging/integrity records.

- `tools/`  
  Download, checksum, and assembly utilities.

- `DATA_DICTIONARY.md`  
  Detailed channel definitions, timing conventions, labels, prediction-output conventions, and provenance notes.

---

## 8. Important interpretation notes

### IEEE 39-bus

- The released dynamic dataset contains **3,500 sustained rotor-angle instability samples**.
- `S`, `ANGLE`, `SUSTAINED_ANGLE`, `CF`, and other auxiliary labels should be interpreted according to `DATA_DICTIONARY.md`.
- The saved bus/line numbering conventions must be preserved; do not automatically renumber metadata fields.
- The released test archive contains the original test indices used to map predictions back to the 10,000-sample dataset.

### IEEE 300-bus

- Fault duration is **not fixed to 0.10 s**; the released data retain multiple duration levels.
- System instability should not be equated with the narrower sustained rotor-angle-instability label.
- Event labels may overlap and must not be summed as mutually exclusive classes.
- The paper-primary dynamic metrics use `y_pred_raw`.
- The released experiment uses the saved 10,500 / 1,500 / 3,000 split.

---

## 9. Data integrity and provenance

The numerical archives are preserved without modification.

Public JSON/CSV artifacts have been sanitized to remove machine-specific absolute paths where applicable. Source relationships are recorded using repository-relative paths.

Integrity information is provided in:

```text
manifests/release_assets.json
manifests/source_files.json
SHA256SUMS.txt
```

The release checks cover:

- file sizes;
- SHA-256 hashes;
- archive-part ordering;
- array headers and shapes;
- split/index consistency;
- selected structural data checks.

The repository packaging checks are intended to verify the released artifacts and their provenance. They do not replace a full independent physical re-audit of every simulated trajectory.

---

## 10. Reproducibility scope

This repository is a **data and saved-results release**.

Included:

- released simulation datasets;
- train/validation/test split information where available;
- original test indices;
- saved prediction arrays;
- reported evaluation summaries;
- metadata and provenance files;
- checksum and download/assembly utilities.

Not included in this release:

- model checkpoints;
- temporary caches;
- intermediate simulation outputs;
- unrelated experimental versions;
- a complete standalone training environment.

---

## 11. Data availability

The data used in this study were generated from research-specific improved IEEE 39-bus and dynamically extended IEEE 300-bus LCC-HVDC AC/DC systems through power-flow calculations and physics-based time-domain simulations.

Public repository:

https://github.com/ztt-cloud/dual-engine-operator-learning-acdc

Large numerical archives are available through the `paper-data-v1` GitHub Release.

---

## 12. Citation

If you use this dataset or the saved evaluation outputs, please cite the associated paper.

The formal citation will be updated here after publication.

---

## 13. Contact

For questions about the released data and manuscript correspondence, please use the GitHub Issues page of this repository.
