# 国科大杭州高等研究院（UCAS HIAS）· 《并行计算》期末大作业

[English](./README.md) | **简体中文**

*中国科学院大学杭州高等研究院（UCAS HIAS）研究生课程《并行计算》（L01–L07）期末大作业：精读 USENIX OSDI '22 顶会论文 **ROLLER**，系统映射层次化 Roofline 性能建模与硬件对齐 CUDA GEMM 复现实践。*

---

## 1. 项目概览

深度神经网络超过 90% 的浮点计算与访存流量集中在矩阵乘法（GEMM）与二维卷积等张量算子上。传统搜索式张量编译器（如 AutoTVM、Ansor）将算子生成建模为百万级嵌套循环的组合优化问题，单算子平均耗时 0.65–0.66 小时，整网编译动辄数天。

本项目对 **USENIX OSDI '22** 论文 **ROLLER**（*Fast and Efficient Tensor Compilation for Deep Learning*, pp. 233–248）进行机制级精读与算法复现。ROLLER 将算子重新抽象为 `Load-Compute-Store` 数据处理流水线，以 `rTile` 固化硬件执行单元、内存事务、无冲突 Bank 填充及带界张量形状对齐约束，借助 `Scale-up-then-Scale-out` 递归构造与轻量级微性能模型，在 NVIDIA V100 上将 top-1 编译均耗压缩至 **0.43 秒**（较 Ansor/TVM 提速超 3 个数量级），并在 V100/K80、AMD MI50 与 Graphcore IPU 上取得与厂商库或搜索器持平乃至更优的性能。

全部推导与复现实验严格立足个人 CUDA 实践边界（`mlsys-learning-lab` 至多级分块 GEMM 章节），并完整关联课程 **L01–L07** 全部七讲核心理论。

---

## 2. 主要提交成果

| 成果文件 | 路径 | 内容说明 |
| :--- | :--- | :--- |
| **交互式演示文稿（HTML）** | [`deliverables/UCAS_HIAS_ROLLER_Presentation.html`](./deliverables/UCAS_HIAS_ROLLER_Presentation.html) | 遵循 [`DESIGN.md`](./DESIGN.md) 的 60 页逐节原文精读离线演示（40 页英文原文摘录 + 18 张 56:44 均衡配图、Gemini 暖米白 × Linear 发丝线、高斯模糊悬浮药丸栏） |
| **精读汇报演示文稿（PPTX）** | [`deliverables/UCAS_HIAS_ROLLER_Presentation.pptx`](./deliverables/UCAS_HIAS_ROLLER_Presentation.pptx) | 60 页逐节逐段论文精读幻灯片（轻盈非对称封面、原文摘录块与 18 张均衡配图交替排布、可点击仓库链接） |
| **精读汇报演示文稿（PDF）** | [`deliverables/UCAS_HIAS_ROLLER_Presentation.pdf`](./deliverables/UCAS_HIAS_ROLLER_Presentation.pdf) | 60 页高清 PDF 演示稿（霞鹜文楷正文排版） |
| **视觉设计规范** | [`DESIGN.md`](./DESIGN.md) | 融合 VoltAgent `awesome-design-md`（Gemini + Linear 发丝线）的项目设计令牌与排版规范 |
| **学术技术报告（PDF）** | [`deliverables/UCAS_HIAS_ROLLER_Report.pdf`](./deliverables/UCAS_HIAS_ROLLER_Report.pdf) | LaTeX `ctexart` 风格报告（霞鹜文楷 + KaTeX 矢量公式、`booktabs` 三线表、页眉页码） |
| **LaTeX 报告源码** | [`deliverables/UCAS_HIAS_ROLLER_Report.tex`](./deliverables/UCAS_HIAS_ROLLER_Report.tex) | 可直接用 XeLaTeX / Overleaf 编译的 `ctexart` 源码（指定 `LXGW WenKai`） |
| **Markdown 报告原稿** | [`deliverables/UCAS_HIAS_ROLLER_Report.md`](./deliverables/UCAS_HIAS_ROLLER_Report.md) | 通用兼容 Markdown 文本（已通过 `tech-orator` 门禁审计） |
| **六阶循序渐进学习文档** | [`docs/learning/00-学习导航与总路线图.md`](./docs/learning/00-学习导航与总路线图.md) | L0–L5 分层教程，从 GPU 硬件直觉逐步过渡到 ROLLER 精读与答辩自测 |

---

## 3. 课程知识点关联映射（L01–L07）

| 课件章节 | 课程核心概念 | 在 ROLLER 论文与本实验中的落点 |
| :--- | :--- | :--- |
| **L01 导论** | `FAST != EFFICIENT`、硬件利用率 | Table 2：119 算子中 66% 达 90–100% 理论极限，84% 超 80% |
| **L02 & L06-02** | 层次化 Roofline、Machine Balance、Capacity Miss | Fig 8 `EnlargeTile` 以容量墙（Line 13）与算力屋顶（Line 17）截断；V100 拐点 `AI* = 17.4` |
| **L03 编程模型** | Blocked 块状划分 vs Interleaved 交错指派 | 外层输出 Blocked 保空间局部性 + 内层 Warp Interleaved 保合并访存 |
| **L04-01/02** | 负载均衡、尾波效应、通信局部性 | Scale-out 归约轴同核复用 + 小算子 `rTile Shrinking`（Fig 16 提速 2.3×） |
| **L05-01/02** | SIMT Warp、合并访存、32-Bank 冲突与 P87 思考题 | 四大对齐规则（消融 1.94×）、通用 Bank 填充公式与 L05-02 P87 完整诊断 |
| **L06-01** | 强弱可扩展性、并行效率 `E(p)`、BSP 超步模型 | Batch 线性扩展（Fig 12–13）与 `Load -> __syncthreads() -> Compute` 的 `w + gh + l` 同构 |
| **L07-01/02** | 分析模型 vs 周期模拟器权衡；OpenMP 共享内存 | 微模型保排序进 Top-10（L07-01 P31）；对比 GPU 显式 SMEM 与 CPU 一致性/NUMA 边界 |

---

## 4. 仓库目录结构

```text
ucas-hias-parallel-computing-final/
├── README.md                                  # 英文主说明文档
├── README.zh-CN.md                            # 中文对照说明文档
├── DESIGN.md                                  # 项目视觉与交互设计规范 (awesome-design-md)
├── deliverables/                              # 最终提交成果唯一归口
│   ├── UCAS_HIAS_ROLLER_Presentation.html
│   ├── UCAS_HIAS_ROLLER_Presentation.pptx
│   ├── UCAS_HIAS_ROLLER_Presentation.pdf
│   ├── UCAS_HIAS_ROLLER_Report.pdf
│   ├── UCAS_HIAS_ROLLER_Report.tex
│   └── UCAS_HIAS_ROLLER_Report.md
├── code/                                      # 可复现 CUDA 与 Python 源码
│   ├── rtile_gemm.cu                          # 三代 GEMM（Naive / 16×16 SMEM / 128×128×8 rTile）
│   ├── micro_perf_model.py                    # ROLLER 构造器与微性能模型仿真
│   └── README.md
├── docs/
│   ├── learning/                              # 6 篇分层递进学习文档 (00–05)
│   ├── L01–L07 *.pdf                          # 课程课件原稿
│   └── osdi22-zhu_ROLLER.pdf                  # OSDI '22 论文原文
├── assets/
│   ├── paper_figs/                            # 裁剪自原文的 14 张原版图表
│   └── custom_figs/                           # 4 张 300-DPI Gemini 暖米白发丝线定制图表
├── scripts/                                   # 生成与构建脚本
└── 范例/                                      # 课程精读作业参考范例
```

---

## 5. 快速复现与重编

```bash
# 1. 运行 ROLLER 构造器与微性能模型仿真（无需 GPU）
python code/micro_perf_model.py

# 2. 编译并运行 CUDA 三代矩阵乘对照基准（需 NVIDIA GPU 与 nvcc）
nvcc -O3 -std=c++17 code/rtile_gemm.cu -o rtile_gemm
./rtile_gemm

# 3. 重新生成定制图表、60 页逐节原文精读 PPT 或 LaTeX 霞鹜文楷报告
python scripts/extract_assets.py
python scripts/build_presentation.py
python scripts/build_report.py
```

---

## 6. 参考文献

```bibtex
@inproceedings{zhu2022roller,
  title     = {{ROLLER}: Fast and Efficient Tensor Compilation for Deep Learning},
  author    = {Zhu, Hongyu and Wu, Ruofan and Diao, Yijia and Ke, Shanbin and Li, Haoyu and Zhang, Chen and Xue, Jilong and Ma, Lingxiao and Xia, Yuqing and Cui, Wei and Yang, Fan and Yang, Mao and Zhou, Lidong and Cidon, Asaf and Pekhimenko, Gennady},
  booktitle = {16th USENIX Symposium on Operating Systems Design and Implementation (OSDI 22)},
  pages     = {233--248},
  year      = {2022}
}
```
