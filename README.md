# Dual-engine operator learning for AC/DC grids — simulation data

本仓库整理用于交直流电网双引擎算子学习实验的公开仿真数据、样本划分与测试结果。
动态大文件以 `paper-data-v1` Release 附件提供；静态数据、元数据、指标和校验清单直接保存在仓库中。

**发布状态：完整数据已上传；15 个 Release 附件均已核对大小和 GitHub 返回的 SHA-256。**

## 数据范围

| 实验 | 样本数 | 输入 → 输出 | 已保存的划分 |
| --- | ---: | --- | --- |
| IEEE39 动态，故障清除时刻对齐 | 10,000 | 40 × 79 → 490 × 79 | 训练 6,999 / 验证 1,000 / 测试 2,001；提供原始测试索引 |
| 自建 300 节点 AC/DC 动态，输入域内插 | 15,000 | 40 × 521 → 490 × 521 | 训练 10,500 / 验证 1,500 / 测试 3,000；提供完整索引 |
| IEEE39 静态引擎 | 5,000 | 39 × 2 → 39 × 2 | 提供完整数据和保存的测试预测 |
| 自建 300 节点静态引擎 | 5,000 | 300 × 2 → 300 × 2 | 提供完整数据和保存的测试预测 |

目录中的 `ieee300` 沿用原项目命名，实际为由 IEEE39 仿真逻辑扩展的自建 300 节点交直流动态基准，**不是官方 IEEE 300-bus 动态算例**。相关说明见 [算例来源](data/ieee300/case/ieee300_detailed_acdc_case.json)。数据为仿真结果，不包含真实电网运行记录。

本次选取本地较新的 IEEE39 clearing-aligned 实验及 2026-08-28 的 300 节点现有数据内插实验。未将其他旧版本、临时文件或模型检查点混入该版本。该仓库是数据与结果补充材料，不声称包含完整训练软件或已独立复现论文。

## 下载与校验

克隆仓库后，使用 Python 3.10 或更新版本执行：

```bash
python tools/download_data.py --list
python tools/download_data.py --only ieee39
python tools/download_data.py --only ieee300
```

不指定 `--only` 会下载全部动态数据和预测结果，共约 21.6 GiB。每个大附件小于 2 GiB；脚本逐片核对 SHA-256，并按原始字节顺序恢复 NPZ 文件。完整文件与每片的大小、校验值在 [release_assets.json](manifests/release_assets.json) 中。

也可从 [Release 页面](https://github.com/ztt-cloud/dual-engine-operator-learning-acdc/releases/tag/paper-data-v1) 手动下载附件到一个文件夹，再执行：

```bash
python tools/download_data.py --assemble-only --assets-dir /path/to/downloaded/assets
```

脚本保留下载分片，因此完整下载与重组需约 44 GiB 可用磁盘空间。NPZ 文件使用 NumPy 格式；分析数据需要 NumPy。

```python
import numpy as np

with np.load('data/ieee39/dynamic/train_data_paper.npz', allow_pickle=False) as data:
    print(data['X'].shape)  # (10000, 40, 79)
    print(data['SUSTAINED_ANGLE'].sum())  # 3500
```

300 节点的 Y 数组展开后约 14.3 GiB。内存不足时可只解压 NPZ 内的 `X.npy` / `Y.npy`，再使用 `np.load(path, mmap_mode='r', allow_pickle=False)` 读取。NPZ 不能直接通过 `mmap_mode` 实现内部数组的内存映射。

## 文件与实验口径

- `data/`：完整静态数据、动态元数据、样本索引、来源记录和 300 节点算例。
- `results/`：保存的测试指标、训练历史、静态预测及动态预测的配套文件。
- `manifests/`：来源文件、数据格式、SHA-256 和打包验证记录。
- [DATA_DICTIONARY.md](DATA_DICTIONARY.md)：通道、标签、时间轴与结果解释。

IEEE39 的持续功角失稳样本为 3,500 条；该比例不能直接套用到 300 节点系统失稳标签。300 节点的故障持续时间保留原始多档取值，不能表述成全部固定 0.10 s 的实验。300 节点论文主指标使用 `y_pred_raw`，投影结果仅作补充；IEEE39 保存指标的主轨迹为 `y_pred`（投影后），其原始轨迹同时保留为 `y_pred_raw`。

原始数值二进制数据保持不变。公开 JSON/CSV 中的本机绝对路径已清理，来源关系以相对路径记录。打包校验涵盖数组结构、部分数据约束、索引一致性和文件完整性；完整物理审计与论文结论的复核属于另一个范围。

## English overview

This repository contains simulation datasets and saved evaluation outputs for dual-engine operator learning in AC/DC grids. It includes a 10,000-sample IEEE39 clearing-aligned dynamic experiment, a 15,000-sample input-domain interpolation experiment on a self-built 300-bus AC/DC benchmark, and two 5,000-sample steady-state datasets. The 300-bus benchmark is not an official IEEE 300-bus dynamic case. Large numerical archives are distributed as byte-preserving Release parts with SHA-256 checksums and a download/assembly utility. See the data dictionary for label and prediction conventions.
