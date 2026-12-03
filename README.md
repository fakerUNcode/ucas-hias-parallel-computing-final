# 中国科学院计算技术研究所 · 《并行计算》期末大作业
## OSDI '22《ROLLER》论文精读、层次化 Roofline 建模与分层学习体系

---

### 一、 选题方向与课程全景契合

- **课程范围**：《并行计算》（Parallel Computing · 完整覆盖 **L01–L07** 全部课件）
- **最契合方向**：**“GPU 数据并行 + 层次化 Roofline 性能建模 + 张量算子（GEMM）硬件对齐构造式编译”**
- **精读顶会论文**：*ROLLER: Fast and Efficient Tensor Compilation for Deep Learning*（**USENIX OSDI 2022**, pp. 233–248, CCF-A 类顶会，原文已归档于 [`docs/osdi22-zhu_ROLLER.pdf`](./docs/osdi22-zhu_ROLLER.pdf)）
- **个人基础锚定**：严格衔接 `https://github.com/fakerUNcode/mlsys-learning-lab`（CUDA 算子优化至 GEMM 章节），覆盖 7 处细致课程关联（L01 `FAST != EFFICIENT`、L02 & L06-02 层次化 Roofline、L03 Blocked/Interleaved、L04 负载与尾波、L05 Coalescing/Bank 冲突与 P87 思考题、L06-01 三大定律与 BSP 超步、L07-01/02 模拟器权衡与 OpenMP 对比）。

---

### 二、 零冗余目录结构与交付索引

本项目采用单一数据源与职责分离规范（全仓 **0 组内容重复文件**）：

```text
pc/
├── README.md                                  # 项目全景入口
├── .gitignore                                 # 忽略 build/、.cache/ 等中间与缓存产物
├── deliverables/                              # 【唯一提交归口】最终大作业成果
│   ├── 大作业_论文精读报告_中科院计算所_并行计算.pdf    # LaTeX ctexart 学术风 + 正版霞鹜文楷 + KaTeX 矢量公式
│   ├── 大作业_论文精读报告_中科院计算所_并行计算.tex    # 标准 XeLaTeX (ctexart + LXGW WenKai) 可编译源码
│   ├── 大作业_论文精读报告_中科院计算所_并行计算.md     # 通用兼容 Markdown 原稿（已过 tech-orator 门禁）
│   ├── 大作业_论文精读_ROLLER_OSDI2022.pptx          # 58 页多版式汇报 PPTX（含 18 张原图与学术图）
│   └── 大作业_论文精读_ROLLER_OSDI2022.pdf           # 58 页高清演示文稿 PDF
├── docs/
│   ├── learning/                              # 【分层学习体系】依 tech-orator 拆分为 L0–L5 循序渐进 6 篇
│   │   ├── 00-学习导航与总路线图.md
│   │   ├── 01-并行思维与GPU硬件工厂.md
│   │   ├── 02-矩阵乘法三代演进与三大性能杀手.md
│   │   ├── 03-性能建模三件套：Roofline、可扩展性与BSP.md
│   │   ├── 04-ROLLER顶会论文核心机制精读.md
│   │   └── 05-代码复现与答辩自测手册.md
│   ├── L01–L07 课程原版 PDF 课件
│   └── osdi22-zhu_ROLLER.pdf                  # OSDI '22 论文原文
├── code/                                      # 实验源码与算法复现套件
│   ├── rtile_gemm.cu                          # 三代 CUDA GEMM 对照（Naive / Tiled / rTile）与 P87 诊断
│   ├── micro_perf_model.py                    # ROLLER rTile 构造与微性能模型 Python 复现
│   └── README.md
├── assets/                                    # 视觉资产（14 张裁剪论文原图 + 4 张 300-DPI 定制图）
├── scripts/                                   # 生成与构建脚本归口（build_report / build_presentation / extract_assets）
└── 范例/                                      # 课程提供的三份精读范例
```

---

### 三、 快速复现与重编命令

```bash
# 1. 运行 ROLLER 算法与微性能模型仿真（无需 GPU，3 秒完成）
python code/micro_perf_model.py

# 2. 编译与运行 CUDA 三代 GEMM 对照核函数（需 NVIDIA GPU）
nvcc -O3 -std=c++17 code/rtile_gemm.cu -o rtile_gemm
./rtile_gemm

# 3. 重新构建 LaTeX 霞鹜文楷报告或 58 页 PPT（产物均归口至 deliverables/）
python scripts/build_report.py
python scripts/build_presentation.py
```
