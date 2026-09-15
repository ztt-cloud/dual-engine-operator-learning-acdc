# Data dictionary and provenance

## IEEE39 dynamic data

`train_data_paper.npz` has float32 `X=(10000,40,79)` and `Y=(10000,490,79)` arrays. The saved output interval is 0.01 s. Samples use a 0.4 s history and 4.9 s prediction window aligned to fault clearing. Exact per-sample timing values are included as `FAULT_START_T`, `FAULT_END_T`, `INPUT_START_T`, `SPLIT_T`, `DATA_END_T`, `MODEL_WINDOW_FAULT_START_T`, and `MODEL_WINDOW_FAULT_END_T`. The recorded split equals the fault end, and the model-window fault end is 0.4 s.

Channel slices use zero-based Python indexing, with an exclusive stop. The complete channel specification is [feature_layout.json](data/ieee39/dynamic/feature_layout.json). Major groups are bus voltage (0:39), generator frequency (39:49), generator power-related simulator states (49:59), LCC channels (59:68), COI-relative unwrapped generator angles (68:78), and angle spread (78).

`S=1` means no sustained rotor-angle instability; `ANGLE=1` and `SUSTAINED_ANGLE=1` mean sustained rotor-angle instability. `POLE_SLIP_RESYNC` is recorded separately and does not count toward the 35% sustained instability quota. `CF` is the commutation-failure event label. `FREQ_SEVERE` and `VOLT_NONREC` are auxiliary labels. Do not interpret `S` as absence of every possible adverse event.

Fault conditions include `F`, `DUR`, `DUR_REQUESTED`, `DUR_WAS_QUANTIZED`, `IMP`, `LINEU`, and `LINEV`. Consult the matching metadata CSV for named fields. Preserve the saved bus/line numbering conventions; do not subtract one automatically.

The test archive contains `test_indices=(2001,)`, `y_true`, `y_pred`, `y_pred_raw`, classification probabilities, and true event labels. Test indices refer to original dataset rows and are also provided separately. The saved metrics report 6,999 training, 1,000 validation, and 2,001 test samples. Original separate train/validation indices were not found for this run; they are not invented in this release. Headline trajectory metrics correspond to `y_pred`, while raw outputs and boundary-violation statistics remain available.

## Self-built 300-bus dynamic data

`train_data_ieee300_detailed.npz` contains float32 `X=(15000,40,521)` and `Y=(15000,490,521)` in original sample order. The corrected training manifest supplies conditions, labels, sample weights, and row provenance; it is the metadata source for the released interpolation experiment.

| Slice | Contents |
| --- | --- |
| 0:300 | Bus voltage magnitudes, p.u. |
| 300:507 | 69 generators, interleaved triples `[delta_rel_deg, frequency_Hz, Pe_pu]` |
| 507:516 | LCC `[Id, Alpha, Gamma, GammaRaw, CFMargin, CFLevel, IsCF, Pdc, Qdc]` |
| 516:521 | Global `[Vmin, fmin, fmax, spread_unwrapped, spread_circular]` |

The verified sampling contract gives X times `[clearing−0.40, clearing−0.01]` and Y times `[clearing, clearing+4.89]`, at 0.01 s spacing. The original archive contains X/Y only; timing provenance is derived from the verified generator sampling contract. Original full trajectories were not reconstructed. This distinction is recorded in `provenance/provenance_report.json`.

All 24 original duration levels from 0.04 to 0.34 s remain present. Validation and test samples are evaluated inside training support for the discrete `(fault_bus,effective_postfault_line)` cells and continuous `(log10(fault_impedance),effective_fault_duration_s)` coordinates. The saved full split contains 10,500/1,500/3,000 samples and is a disjoint partition of rows 0…14,999. Support reports document the original audit; packaging checks independently compare partition coverage and prediction indices.

Use `y_pred_raw` for paper-primary metrics. `y_pred_projected` is supplementary. `test_predictions_model_primary.npz` also contains `y_true`, `test_indices`, `route_weights`, `query_t_s`, and feature normalization parameters. `scaler.npz` stores the saved training normalization statistics. Do not equate system instability with the narrower sustained rotor-angle label, or sum overlapping event categories as if mutually exclusive.

The source generator summary is retained for provenance. The corrected training manifest and interpolation support reports define the released experiment, including metadata repairs. The underlying trajectory NPZ is preserved unchanged and its hash must agree with the provenance report.

## Static data

Both static datasets contain 5,000 samples with `X=(N,buses,2)` and `Y=(N,buses,2)`. Inputs are active/reactive injections; targets are voltage magnitude/angle. Preserve units and normalizations documented by the saved generation summaries and evaluation outputs. Static predictions and histories are stored in separate `results/<system>/static` directories.

## Integrity and use

`manifests/release_assets.json` specifies original NPZ paths, exact sizes, array headers, full SHA-256 values, and ordered byte parts. Parts are not individual ZIP/NPZ files; concatenate in listed order using the supplied utility. `manifests/source_files.json` maps supporting artifacts to original relative paths and records text sanitization. `SHA256SUMS.txt` covers repository artifacts except itself.

No object/pickle arrays are required by the released NPZ archives. Use `allow_pickle=False`. Model checkpoints, pickled scalers, training logs, caches, partial simulation outputs, and unrelated files are outside this release.
