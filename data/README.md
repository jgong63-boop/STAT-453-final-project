# 数据文件

本项目使用 scIB 人类胰腺数据，不使用 scVelo 的小鼠胰腺发育数据。

- 文件：`human_pancreas_norm_complexBatch.h5ad`
- 大小：315,955,785 字节，约 316 MB。
- [数据来源](https://doi.org/10.6084/m9.figshare.12420968)
- [单文件下载](https://ndownloader.figshare.com/files/24539828)
- 校验信息见 [manifest.json](manifest.json)。

在仓库根目录运行：

```bash
python scripts/download_data.py
```

脚本下载到本目录，检查大小和 MD5 后才将临时文件改为正式文件。已经存在的文件会先校验，不会重复下载或静默覆盖。

```bash
python scripts/download_data.py --verify-only
```

数据通过 `.gitignore` 排除，不随 Git 提交。每位组员运行同一脚本即可获取同一份数据。

读取后需检查 `obs['celltype']`、`obs['tech']` 和 `layers['counts']`，再决定过滤、归一化与划分步骤。不要仅依据文件名推断表达矩阵的数值尺度，也不要在已有归一化矩阵上盲目重复归一化。
