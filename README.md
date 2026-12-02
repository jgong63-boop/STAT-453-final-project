# STAT 453 期末项目

## 研究问题

当某一目标细胞类型在训练数据中的占比下降时，生成模型能否保持该群体的表达特征？本项目计划比较变分自编码器的先验采样与潜空间扩散采样。每个训练条件内，两种方法共享同一个训练好的解码器。

本仓库目前提供公开数据的下载与校验脚本、固定版本的上游模型代码，以及项目实施说明。**尚未完成本项目的训练、生成与评估，仓库中的上游结果不能作为本组实验结果。**

## 数据与代码来源

| 资源 | 来源与位置 | 用途 |
|---|---|---|
| scIB 人类胰腺数据 | [Figshare 数据页](https://doi.org/10.6084/m9.figshare.12420968)，下载至 `data/` | 实验数据 |
| 胰腺数据单文件 | [直接下载](https://ndownloader.figshare.com/files/24539828) | 约 316 MB，文件名 `human_pancreas_norm_complexBatch.h5ad` |
| scDeepSim 模型代码 | [上游仓库](https://github.com/LangtianM/scDeepSim)，本仓库 `external/scDeepSim/` | 变分自编码器、潜空间扩散及参考实验 |
| 上游版本 | `b0dfd9d9d8e0ec5ba74c1deaef5e0634c1550c0a` | 固定版本，便于全组保持一致 |

上游代码通过 Git 子模块保存。它保留自己的版本记录、MIT 许可证和第三方归属说明。使用该实现时，应在报告中注明来源，并区分上游实现与本组新增的实验设计和代码。

数据文件不提交到普通 Git；下载脚本和校验信息提交到仓库，组员可以自行获取完全相同的文件。数据许可与引用要求以原始数据发布页为准，上游代码的 MIT 许可证不代表数据许可。

## 获取项目

```bash
git clone --recurse-submodules https://github.com/jgong63-boop/STAT-453-final-project.git
cd STAT-453-final-project
```

如果已经普通克隆过本仓库：

```bash
git submodule update --init
```

仅需初始化本项目直接使用的 scDeepSim 子模块，无需为了本项目安装其外部对照方法 scDiffusion。前面的递归克隆可能顺带获取该外部源码，但不等于需要安装或训练它。

## 下载数据

下载脚本只需要 Python 标准库，无需先安装深度学习环境。

```bash
python scripts/download_data.py
```

文件保存到 `data/human_pancreas_norm_complexBatch.h5ad`。脚本校验文件大小和 MD5，详细信息见 [数据说明](data/README.md) 和 [数据清单](data/manifest.json)。

## 准备运行环境

建议使用独立的 Python 3.12 环境。以下是本项目起步依赖，**并非已验证的完整训练环境锁定文件**；硬件与训练兼容性仍需首次运行时确认。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

Windows 下将激活命令替换为 `.venv\Scripts\activate`。如需在 NVIDIA 显卡上训练，应按所用机器配置安装合适的 PyTorch 版本。

上游完整环境文件为 `external/scDeepSim/experiments/environments/lightning.yml`，其中包含多个额外对照方法及 R 依赖。本项目的两方法对照不要求先安装整个上游实验生态。

## 代码导航

以下路径均相对于本仓库根目录。

| 路径 | 内容 |
|---|---|
| `scripts/download_data.py` | 本项目数据下载和完整性校验 |
| `data/manifest.json` | 固定下载地址、文件大小、MD5 与字段说明 |
| `external/scDeepSim/scdeepsim/src/scdeepsim/truncated_normal_vae.py` | 变分自编码器及生成接口 |
| `external/scDeepSim/scdeepsim/src/scdeepsim/lightning_diffusion.py` | 扩散模型训练和采样接口 |
| `external/scDeepSim/scdeepsim/src/scdeepsim/diffusion_core.py` | 扩散过程、损失与采样算法 |
| `external/scDeepSim/scdeepsim/src/scdeepsim/diffusion_model.py` | 扩散模型神经网络 |
| `external/scDeepSim/experiments/src/simulation_fidelity/` | 上游生成质量比较的实现参考 |
| `external/scDeepSim/experiments/configs/simulation_fidelity_chtc_pancreas.yaml` | 上游胰腺数据与实验配置参考 |
| `external/scDeepSim/experiments/README.md` | 上游完整实验说明 |

变分自编码器提供两个关键接口：

- `sample_from_prior(...)`：从标准正态先验采样潜变量，再生成表达值；可作为本项目基础生成方法的实现入口。
- `sample_from_latent(...)`：使用指定潜变量生成表达值；可接收扩散模型生成的潜变量。

同一实验条件内，必须复用同一个模型解码器和观察值采样规则。潜变量预处理及逆变换也需保持一致。

## 本项目仍需实现的实验

1. **数据检查与固定划分。** 检查细胞类型、技术批次、计数层、缺失值和过滤后数量；选择一个批次与目标类型；实现固定、分层的 70/15/15 训练、验证、测试划分。
2. **控制目标类型占比。** 在总训练细胞数固定的情况下构造不同目标占比，保持其他类型的相对比例；20%、10%、5% 是初步计划，必须根据实际数量确认可行性。
3. **训练与两方法生成。** 每个占比与随机种子训练一套变分自编码器；冻结解码器；比较先验采样与潜空间扩散采样。中期优先完成一个完整条件，再争取两个占比、一个种子的对照。
4. **无细胞类型条件的扩散流程。** 上游生成质量脚本使用条件标签；本项目原计划是不按细胞类型条件生成，因此需修改并验证训练和采样设置，不能直接把默认条件生成当作无条件生成。
5. **统一评估。** 使用固定的细胞类型分类器；计算目标群体基因均值与方差的平均绝对误差、固定权重整体误差；报告生成类型比例和低置信度分配。
6. **低覆盖与结果解释。** 某类生成细胞少于 30 个时，按计划标记其质量指标及依赖它的整体指标为不可估计，并报告覆盖失败；补充标记基因和主成分分析诊断。

### 不可直接照搬的上游设置

- 上游生成质量配置采用外层 50/50 划分，与本项目 70/15/15 设计不同。
- 上游 `vae_reconstruction` 是重建诊断，不是本项目的先验生成基线。
- 上游默认条件生成不能直接用来证明本项目的无条件生成表现。
- 上游生成质量图表、笔记和论文结果仅作参考，不是本组完成实验的证据。

## 四人分工

| 负责人 | 主要任务 |
|---|---|
| A | 数据检查、预处理、固定划分和不同占比训练子集 |
| B | 变分自编码器训练、先验生成、潜变量及冻结解码器交付 |
| C | 潜空间扩散训练与生成、无条件设置验证、失败排查 |
| D（Jiarui） | 统一评估、结果表和图、报告整合与提交 |

课程中期报告截止时间为 2026 年 11 月 6 日 23:59（麦迪逊当地时间）。每位成员应保留实际配置、日志、模型版本和运行结果，并提交自己负责部分的文字说明。

## 当前验证范围

- 已确认数据公开下载地址、大小及官方 MD5 校验值。
- 已检查上游代码版本及上述两个生成接口。
- 已在准备本仓库时下载并校验胰腺数据；该大文件仅存在于准备者的本地目录，不包含在 Git 历史中。
- 尚未安装并验证完整训练环境，也尚未运行本项目模型实验。

## 期末实验结果

[18 次运行的完整指标](results/final/results.csv) · [跨种子汇总](results/final/summary.csv) · [九类细胞的覆盖率和误差](results/final/per_type.csv) · [验证集训练轮数对照](results/final/validation_comparison.csv)

训练目标占比为 20%、10%、5%，固定训练细胞名单，在种子 42、43、44 下配对比较高斯先验和潜空间扩散。每个方法设置生成 10,000 个细胞。每类生成少于 30 个时对应误差及固定权重整体误差留空。
