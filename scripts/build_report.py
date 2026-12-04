# -*- coding: utf-8 -*-
"""
scripts/build_report.py
生成中国科学院计算技术研究所《并行计算》期末大作业 LaTeX 学术风格技术报告：
1. deliverables/大作业_论文精读报告_中科院计算所_并行计算.md  (通用兼容 Markdown，符合 tech-orator 规范)
2. deliverables/大作业_论文精读报告_中科院计算所_并行计算.tex (可直接用 XeLaTeX / Overleaf 编译的 ctexart 源码)
3. build/大作业_论文精读报告_中科院计算所_并行计算.html       (中间产物：正版霞鹜文楷 + Node 预渲染 KaTeX Computer Modern 公式)
4. deliverables/大作业_论文精读报告_中科院计算所_并行计算.pdf (LaTeX ctexart 风格学术 PDF：三线表、公式编号、眉脚页码、定理框)
"""

import os
import re
import sys
import json
import html
import shutil
import subprocess

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = r"D:\workspace\pc"
DELIV_DIR = os.path.join(BASE_DIR, "deliverables")
BUILD_DIR = os.path.join(BASE_DIR, "build")
VENDOR_WENKAI_CSS = os.path.join(BASE_DIR, ".cache", "vendor", "lxgw-wenkai", "package", "lxgwwenkaigbscreen.css")
VENDOR_KATEX_DIR = os.path.join(BASE_DIR, ".cache", "vendor", "katex", "package", "dist")
VENDOR_KATEX_JS = os.path.join(VENDOR_KATEX_DIR, "katex.min.js")
VENDOR_KATEX_CSS = os.path.join(VENDOR_KATEX_DIR, "katex.min.css")

os.makedirs(DELIV_DIR, exist_ok=True)
os.makedirs(BUILD_DIR, exist_ok=True)

REPO_URL = "https://github.com/fakerUNcode/ucas-hias-parallel-computing-final"
REPORT_TITLE = "ROLLER：面向深度学习的硬件对齐构造式张量编译精读与性能建模"
REPORT_SUBTITLE = "中国科学院大学杭州高等研究院（UCAS HIAS）· 《并行计算》（L01–L07）期末大作业报告"

REPORT_MD = r"""# ROLLER：面向深度学习的硬件对齐构造式张量编译精读与性能建模

**中国科学院大学杭州高等研究院（UCAS HIAS）· 《并行计算》（L01–L07）期末大作业报告**

- **精读论文**：*ROLLER: Fast and Efficient Tensor Compilation for Deep Learning*（USENIX OSDI '22, pp. 233–248, CCF-A 类顶会）
- **论文作者**：Hongyu Zhu, Ruofan Wu, Yijia Diao, Shanbin Ke, Haoyu Li, Chen Zhang, Jilong Xue, Lingxiao Ma, Yuqing Xia, Wei Cui, Fan Yang, Mao Yang, Lidong Zhou, Asaf Cidon, Gennady Pekhimenko
- **开源仓库与复现代码**：https://github.com/fakerUNcode/ucas-hias-parallel-computing-final
- **个人基础关联**：`https://github.com/fakerUNcode/mlsys-learning-lab`（CUDA 算子实战至 GEMM（General Matrix Multiplication，通用矩阵乘法）章节）与本地 `AI Infra` 知识库

---

## 摘要

现代 DNN（Deep Neural Network，深度神经网络）超过 90% 的计算与访存开销集中于 GEMM（General Matrix Multiplication，通用矩阵乘法）与二维卷积等张量算子。以 TVM、AutoTVM 与 Ansor 为代表的主流张量编译器虽然摆脱了对人工汇编库的依赖，却普遍将代码生成建模为多层嵌套循环的组合搜索问题，在百万级空间中依赖机器学习探索并反复上卡实测，导致单算子平均编译长达 0.65 至 0.66 小时，整网编译动辄数日。发表于 USENIX OSDI 2022 的 **ROLLER** 提出了一种基于构造的编译范式：将张量算子重构为多级存储上的 `Load-Compute-Store` 数据处理流水线，以硬件对齐的 `rTile` 抽象把执行单元、内存事务、无冲突存储体（Bank）填充与带界形状对齐固化为刚性几何约束，并借助 Scale-up-then-Scale-out 递归算法与基于 HAL（Hardware Abstraction Layer，硬件抽象层）的微性能模型，在无需遍历真机测时的情况下实现秒级高质量代码生成。

实验表明，在 NVIDIA V100（4 个主流模型、6 类共 119 个算子）上，ROLLER-top1 平均编译仅需 0.43 秒（较 Ansor/TVM 提速超 3 个数量级），81.5% 的算子性能与厂商库差距在 10% 以内，59.7% 表现更优；在生态尚未成熟的 AMD MI50 与 Graphcore IPU 上更分别实现 73.1% 超越官方库与平均 3.1 倍（最高 9.2 倍）的加速。本报告结合个人在 `mlsys-learning-lab` 中手写三代 CUDA 矩阵乘的工程基础，系统映射《并行计算》课程 L01–L07 全部七讲核心理论（重点深化层次化 Roofline 模型、可扩展性三大定律、批量同步并行超步模型与分析模型误差权衡），并给出课件 L05-02 第 87 页思考题的定量剖析与本地算法复现验证。

**关键词**：并行计算；张量编译器；硬件对齐平铺；层次化 Roofline 模型；GPU 体系结构；ROLLER

---

## 集中专业术语与缩写对照表

| 缩写 | 英文全称 | 中文译名与核心物理含义 |
|---|---|---|
| DNN | Deep Neural Network | 深度神经网络，算力主要集中在矩阵乘与卷积等张量算子 |
| GEMM | General Matrix Multiplication | 通用矩阵乘法，即 $C_{M\times N}=A_{M\times K}\times B_{K\times N}$ |
| SM | Streaming Multiprocessor | 流式多处理器，NVIDIA GPU 的核心计算集群（V100 含 80 个） |
| SIMT | Single Instruction, Multiple Threads | 单指令多线程，GPU 以 32 线程 Warp 为原子发射指令 |
| SMEM | Shared Memory | 片上共享内存，同一 Block 内线程共享的低延迟高速缓存（V100 每 SM 为 48 KB） |
| DRAM | Dynamic Random Access Memory | 全局动态随机存取显存（如 HBM2），容量大但带宽受限、延迟高达数百周期 |
| AI | Arithmetic Intensity | 运算强度，单位访存字节对应的浮点运算数（FLOP/Byte） |
| HAL | Hardware Abstraction Layer | 硬件抽象层，将不同加速器统一建模为执行单元与多层存储的接口层 |
| TEU | rTile Execution Unit | rTile 执行单元，ROLLER 抽象的最小硬件并行算力单元（CUDA 上对应 1 个 Warp） |
| BSP | Bulk Synchronous Parallel | 批量同步并行模型，由“本地计算—通信—全局屏障同步”超步构成 |
| NUMA | Non-Uniform Memory Access | 非统一内存访问架构，不同核心访问不同物理内存节点延迟与带宽不对称 |

---

## 1 引言与选题定位

### 1.1 全局主线定位：我们在解决什么问题？用什么方法解决？

- **课题总目标（终极问题）**：如何在不耗费数小时至数天进行盲目真机试错的前提下，让编译器针对任意输入形状的深度学习张量算子（尤其是通用矩阵乘法 GEMM（General Matrix Multiplication，通用矩阵乘法）），在数秒内自动生成逼近硬件物理极限的高性能并行内核？
- **承接个人基础的卡点（为什么必须研读 ROLLER）**：本人在个人仓库 `mlsys-learning-lab` 与 CUDA 算子实战中，已完整走通了GEMM（General Matrix Multiplication，通用矩阵乘法）从朴素单线程点积、SMEM（Shared Memory，片上共享内存）分块（16×16）到多级寄存器外积（128×128×8）的手工演进，熟悉 32 线程SIMT（Single Instruction, Multiple Threads，单指令多线程）执行、32-Bank 冲突与基础带宽分析，但尚未系统学习 Transformer 或 Attention 前向机制。在手写算子时，选择分块参数与消除 Bank 冲突全凭试错；而更新后的《并行计算》L01–L07 课件恰在 L05（CUDA 矩阵乘）、L06-01（性能定律与批量同步并行）、L06-02（层次化 Roofline 模型）与 L07-01（分析模型与模拟器权衡）上给出了严谨的理论武器。
- **本报告的核心方法思想**：严格忠于 OSDI 2022《ROLLER》原文，首先剖析传统循环搜索为何陷入组合爆炸，接着通过“四问讲透”拆解 `rTile` 的四大物理对齐规则、`DataReuseScore` 边际复用指标与 Scale-up-then-Scale-out 递归构造机制，随后以实验因果归因表评估 V100/K80/MI50/IPU 四平台实测数据，最后建立与 L01–L07 全部七讲课程的立体理论映射及本地复现验证。

### 1.2 为什么传统搜索式编译器陷入编译耗时泥潭？

手工调优库（如 cuBLAS、cuDNN）虽在常见 2 的幂次标准形状上接近硬件天花板，但面对DNN（Deep Neural Network，深度神经网络）层出不穷的新算子与异构芯片（AMD GPU、Graphcore IPU），人力穷举维护难以为继。以 TVM、AutoTVM 与 Ansor 为代表的张量编译器将算子视作多层嵌套循环，在切分、重排与展开构成的百万级组合空间中用机器学习算法探索，每次采样都需编译并在真实加速卡上跑测。

论文第 2 节给出了确凿的一线实测瓶颈：在 NVIDIA V100 上，使用 Ansor 编译单个算子平均耗时 **0.65 小时**；ResNet 中一个卷积算子耗时达 **2.17 小时**；对整个 NASNet 模型连续调优 **41.8 小时**后，搜索进度竟然仅推进到 **32%**。一旦输入维度（如 Batch Size）或模型结构微调，整个耗资不菲的离线搜索过程就必须重头再来。

---

## 2 核心范式反转：从嵌套循环到数据处理流水线

### 2.1 Figure 1 访存定量拆解：10 倍流量差距从何而来？

ROLLER 打破黑盒搜索迷思的第一步，是将矩阵乘法 $C_{M\times N}=A_{M\times K}\times B_{K\times N}$ 从“三层嵌套循环”重新审视为在多级存储体系间搬运并计算数据切片（Tile）的 **`Load-Compute-Store` 数据处理流水线**。假设矩阵按行主序存放在DRAM（Dynamic Random Access Memory，全局动态随机存取显存）中，硬件内存事务长度（单次突发读取最小有效粒度）为 4 个元素：

![图 1：论文 Figure 1 —— 不同 Tile 形状下矩阵乘法的访存模式与读写量对比（总读取由 5mnk 骤降至 0.5mnk）](../assets/paper_figs/fig1_access_pattern.png)

如图 1 所示，不同切片形状对DRAM（Dynamic Random Access Memory，全局动态随机存取显存）总读取量的影响呈现数量级差异：

1. **图 1(a) 未对齐 $1\times 1$ 切片**：每次计算 $C$ 中单个元素，读 $A$ 一行（共 $mnk$）、跨步读 $B$ 一列。因 $B$ 的列元素在行主序中不连续，每次读取 1 个元素都会被迫触发长度为 4 的内存事务，其中 3/4 纯属无效空读（浪费 $3mnk$），加上 $A$ 与 $B$ 的有效读取，总读取高达 $5mnk$。
2. **图 1(b) 事务对齐 $1\times 4$ 切片**：沿 $N$ 维扩宽至 4，每次读取 $B$ 恰好铺满整条长度 4 的内存事务（`wasted reads = 0`，耗费 $1mnk$），同时 $A$ 中每个元素可被 4 个输出共享复用（降至 $0.25mnk$），总读取骤降至 $1.25mnk$（缩减 4 倍）。
3. **图 1(c) 双向复用 $4\times 4$ 切片**：再沿 $M$ 维扩高至 4，使 $B$ 中元素同样复用 4 次，$A$ 与 $B$ 各读 $0.25mnk$，总读取仅 $0.5mnk$——较图 1(a) 足足缩减 **10 倍全局访存流量**！

### 2.2 ROLLER 的三条底层体系结构洞察

> **方法全景定位**：ROLLER 并非在 Ansor 的搜索空间上换一个更快的启发式算法，而是通过“流水线视角 + 硬件对齐约束 + 解析微模型”三者闭环，将百万级黑盒搜索转化为确定性几何构造。

| 核心设计维度 | 传统搜索式编译器（AutoTVM / Ansor） | ROLLER 构造式编译器（OSDI '22） | 带来的物理与系统改变 |
| :--- | :--- | :--- | :--- |
| 算子抽象视角 | 多层嵌套循环（Loop Nest） | `Load-Compute-Store` 数据处理流水线 | 优化目标简化为最大化流水线瓶颈级吞吐 |
| 解空间构建方式 | 无约束放开切分/重排形成百万级空间 | 强施加四条硬件物理对齐规则直接构造 `rTile` | 从源头剪除 99.99% 不对齐、有冲突的劣质候选 |
| 性能评估方式 | 每步编译并在真机跑数千次拟合 ML 模型 | 一次性离线微基准标定 + 解析公式筛选 Top-10 | 单算子编译从 0.66 小时暴降至 0.43 秒（top-1） |

---

## 3 核心抽象 `rTile` 与四大硬件对齐原则

### 3.1 系统架构全景与 `rTile` 封装结构

![图 2：论文 Figure 2 —— ROLLER 端到端系统架构与三阶段编译流水线](../assets/paper_figs/fig2_system_overview.png)

![图 3：论文 Figure 3 & 4 —— rTile 类结构定义及由计算切片推导输入输出数据切片示例](../assets/paper_figs/fig3_4_rtile_struct.png)

如图 2 与图 3 所示，ROLLER 接收索引级张量表达式（如 `C = compute((M,N), lambda i,j: sum(A[i,k]*B[k,j]))`），通过 `rTile` 类把逻辑分块维度 `shape` 与物理内存对齐步长 `storage_padding` 绑定为一体，并借由 `GetInputDataTiles()` 与 `GetOutputDataTiles()` 由计算切片 $[i, j, k]$ 自动推出输入块 $A[i,k]$、$B[k,j]$ 及输出块 $C[i,j]$。

### 3.2 四大刚性物理对齐准则与公式四问拆解

![图 4：论文 Figure 5 —— (a) 内存事务对齐加载与 (b) Bank 无冲突精确填充机制](../assets/paper_figs/fig5_alignment.png)

ROLLER 要求所有进入构造流程的 `rTile` 必须同时满足四条物理对齐规则：

1. **硬件执行单元对齐（Execution Unit Alignment）**：在 NVIDIA GPU 上必须对齐 32 线程SIMT（Single Instruction, Multiple Threads，单指令多线程）Warp 宽度，启用 TensorCore 时必须对齐 $16\times 16\times 16$ 片元，且匹配SM（Streaming Multiprocessor，流式多处理器）内部的执行单元因子（V100 每核心含 4 个 Warp 调度器）。
2. **内存事务对齐（Memory Transaction Alignment，图 4a）**：每个数据块的最内层连续维（Leading Dimension）必须是硬件内存事务长度的整数倍（V100/K80 为 32 Bytes = 8 个 `float`，AMD MI50 为 64 Bytes），确保DRAM（Dynamic Random Access Memory，全局动态随机存取显存）突发传输零字节浪费。
3. **内存体无冲突对齐（Memory Bank Alignment，图 4b）**：SMEM（Shared Memory，片上共享内存）按 $B$ 个独立存储体（Bank）、每体宽 $L$ 字节交错排布。当一个前导维长为 $N$ 的下层块被上层前导维长为 $n$ 的块跨步读取时，ROLLER 在存储时沿 $N$ 维自动注入精确填充量（式 1）：

$$
\text{pad} = \left( B L - (N \bmod B L) + L \left\lceil \frac{n}{L} \right\rceil \right) \bmod (B L)
$$

> **定义 3.1（Bank 无冲突精确填充公式的四问拆解）**：式（1）将不同架构的存储体参数统一进单一模运算，确保跨步列读取时相邻线程必然错开落入不同 Bank，彻底消灭SMEM（Shared Memory，片上共享内存）串行化惩罚。

- **Q1（零幽灵符号清单）**：$B$（无量纲）为硬件 Bank 总数（V100/K80/MI50 均为 32）；$L$（字节）为单个 Bank 位宽（V100 与 MI50 为 4 字节，K80 为 8 字节）；$N$（字节）为下层数据块行宽；$n$（字节）为上层读取块行宽；$\lceil \cdot \rceil$ 为向上取整。
- **Q2（为什么这么设计及反面推演）**：`BL - (N mod BL)` 先把行步长补齐到完整的 $B\times L$ 循环周期整数倍，再加上 $L\lceil n/L \rceil$ 使下一行恰好右移至少 1 个 Bank 宽度。**反面推演**：若去掉填充（$\text{pad}=0$）且 $N=128\text{ B}=32\times 4\text{ B}$，则同一列的所有行均满足 $\text{addr}\bmod 128$ 相同，32 个线程同时读列将触发灾难性的 32 路冲突，共享内存吞吐暴跌至理论值的 1/32。
- **Q3（解决的具体问题）**：不仅自动覆盖 V100（$L=4\text{ B}$）手写 `+1` 的特例，还能无缝适配 K80（$L=8\text{ B}$）等非常规宽度，并经由 TVM 的 `storage_align` 原语自动落盘。
- **Q4（双场景对比手算验证与类比）**：好比 4 个收银台排成一排，若每队恰好站 4 人，每队第 1 个人永远撞在 1 号收银台；每队末尾塞进 1 个空位（`pad=1`），各队第 1 人就依次错开到 1、2、3、4 号台同时结账！

**表 1：式（1）Bank 无冲突填充公式在论文原例与 V100 实际参数下的对比手算**

| 对比场景 | 硬件与切片输入参数 | 逐项代入式（1）计算过程 | 最终填充量 | 物理效果与工程验证 |
| :--- | :--- | :--- | :--- | :--- |
| 场景 A（论文图 5b 简化模型） | $B=4, L=1, N=4, n=1$ | $(4 - 4\bmod 4 + 1\cdot\lceil 1/1\rceil)\bmod 4 = (4 - 0 + 1)\bmod 4$ | $\text{pad} = 1$ 格 | 行步长由 4 变 5，列读取落入 Bank 0/1/2/3 零冲突 |
| 场景 B（V100 典型共享内存块） | $B=32, L=4\text{ B}, N=128\text{ B}, n=4\text{ B}$ | $(128 - 128\bmod 128 + 4\cdot\lceil 4/4\rceil)\bmod 128 = 4\text{ B}$ | $\text{pad} = 4\text{ B}$ (1 `float`) | 对应 `s_A[BM][32+1]`，彻底避免 32 路序列化 |

4. **张量形状带界对齐（Tensor Shape Alignment）**：遇到如 $N_i=1000$ 这类无法被切片大小 $S_i$ 整除的不规则维度时，ROLLER 允许在SMEM（Shared Memory，片上共享内存）层补零，但强制限制额外冗余计算比率不超过阈值 $\varepsilon$（式 2）：

$$
\frac{S_i - (N_i \bmod S_i)}{N_i} \le \varepsilon
$$

### 3.3 边际复用性价比：`DataReuseScore` 公式四问拆解

当 `GetNextAlignedAxisSize(T, d)` 给出沿各个维度扩张的合法候选 $T'_i$ 后，ROLLER 依据 **Data Reuse Score**（式 3）决定优先沿哪一轴放大：

$$
S_i = \frac{Q(T) - Q(T'_i)}{F(T'_i) - F(T)}
$$

> **定义 3.2（Data Reuse Score 边际复用效率）**：式（3）刻画了“多占用 1 字节片上高速缓存，能为下层慢速显存省下多少字节总流量”的边际斜率。

- **Q1（零幽灵符号清单）**：$T$ 为当前 `rTile`；$T'_i$ 为仅把第 $i$ 维替换为下一个对齐尺寸的新 `rTile`；$Q(T)$（字节）为按 $T$ 执行整个算子产生的下层访存总流量（`MemTraffic`）；$F(T)$（字节）为当前层所需的片上存储占用（`MemFootprint`）。
- **Q2（为什么这么设计及反面推演）**：分母惩罚存储占用增量，分子奖励流量节省量。**反面推演**：若去掉分母只看 $Q(T)-Q(T'_i)$，算法会盲目选择把单条维度瞬间拉爆的畸形长条块（如 $256\times 8$），过早撞破 48 KB 共享内存容量墙却只换来极低的数据复用；反之若把切片永远卡死在极小方块，流量 $Q(T)$ 居高不下，硬件深陷访存瓶颈。
- **Q3（解决的具体问题）**：在多维张量空间中自动导向近正方形的高复用分块形状（最小化周长与面积比），无需人工调参试错。
- **Q4（双场景手算对比）**：以 $1024^3$ 矩阵乘当前 L1 切片 $(m,n,k)=(16,64,8)$ 为例，总流量 $Q(m,n)=4MNK(1/m+1/n)$，占用 $F=(mk+kn)\cdot 4$。若将较短边 $m$ 扩至 32：$\Delta F=16\cdot 8\cdot 4=512\text{ B}$，$\Delta Q=4MNK(1/16-1/32)=0.125MNK$；若将较长边 $n$ 扩至 128：$\Delta F=64\cdot 8\cdot 4=2048\text{ B}$（多占 4 倍空间），而 $\Delta Q=4MNK(1/64-1/128)=0.03125MNK$（省流反少 4 倍）！二者 $S_i$ 悬殊 **16 倍**，算法必然毫不犹豫先补齐短边 $m$！

---

## 4 构造算法、硬件抽象层与跨平台实现

### 4.1 三层流水线 `rProgram` 与 Scale-up-then-Scale-out 递归构造

![图 5：论文 Figure 6 & 7 —— 三层存储体系上的 rProgram 模板及矩阵乘法数据流映射](../assets/paper_figs/fig6_7_rprogram_model.png)

![图 6：论文 Figure 8 —— ROLLER 单核 Scale-up 递归构造算法 EnlargeTile 伪代码](../assets/paper_figs/fig8_algorithm.png)

如图 5 与图 6 所示，ROLLER 将单算子执行建模为横跨 $L_2\text{ (DRAM)}\to L_1\text{ (SMEM)}\to L_0\text{ (Register)}$ 的 `rProgram`，并分两阶段完成全卡构造：

> **定理 4.1（Scale-up 递归构造的双物理截断准则，图 6 Line 13 & Line 17）**：在单执行单元（如单个流式多处理器 SM（Streaming Multiprocessor，流式多处理器））的 `EnlargeTile` 递归扩张过程中，当且仅当新候选 $T'$ 触发以下任一物理边界时，算法锁定当前层配置并下沉至下一存储层 `mem.Next()`：
>
> 1. **容量墙截断（Line 13）**：$\text{MemFootprint}(T') > \text{mem.Capacity()}$（片上寄存器或共享内存已无法容纳）；
> 2. **算力屋顶截断（Line 17）**：$\text{MemPerf}(T') > \text{MaxComputePerf}(T'.\text{expr})$（当前层访存吞吐已完全喂饱计算单元峰值算力，继续放大无计算增益）。

完成单核 Scale-up 收集前 $\text{Top-}K$（默认 $K=10$）个合法 `rProgram` 后，进入 **Scale-out 多核扩展**：将最底层切片均匀分发至全卡所有SM（Streaming Multiprocessor，流式多处理器），并优先把沿归约轴（如矩阵乘 $K$ 维）切分的任务分配在同一核心以复用局部累加和。针对两类极端边缘场景，ROLLER 引入了两项精巧补丁：
- **小算子并行度不足 $\to$ `rTile Shrinking`**：当切分出的 Block 总数远小于物理核心数时，主动沿着 `DataReuseScore` 最小的轴缩小切片以切出更多并发块（图 16 实测平均提速 **2.3×**）；
- **不规则质数小维度 $\to$ `Axis Fusion`**：将所有张量中相邻共现的维度安全融合（如 `[17, 11, 3]` 合并为 `[561]`），并允许贪心放宽 $\varepsilon$ 直到构造出足够候选（图 17 实测平均提速 **1.5×**）。

### 4.2 硬件抽象层（HAL）与两级 Profiler 工程权衡

![图 7：论文 Figure 9 —— ROLLER 硬件抽象层（硬件抽象层）与微性能模型接口](../assets/paper_figs/fig9_hal.png)

如图 7 所示，HAL（Hardware Abstraction Layer，硬件抽象层）以 TEU（rTile Execution Unit，rTile 执行单元，在 CUDA GPU 上对应 1 个 32 线程 Warp，在 AMD MI50 上对应 1 个 64 线程 Wavefront）与 TEU Group（对应线程块）屏蔽芯片差异。评估环节采用两级架构：
1. **Micro-performance Profiler（一次性离线标定）**：每种设备与算子类型仅离线测一次饱和算力 `MaxComputePerf` 与各层带宽并缓存，构造期纯解析计算 `MemPerf = MemTraffic / Bandwidth`。
2. **Kernel Profiler（Top-10 并行上卡兜底）**：由于生成的 CUDA 源码最终依赖闭源 `nvcc` 编译为机器码，`nvcc` 的隐式循环变量寄存器分配无法静态完全预知（作者为此将 V100/K80 寄存器预算从硬件 255 保守压低至 **96/thread**，MI50 压至 **70**，IPU 压至 **10**）。对构造出的 Top-10 候选并行实测仅需均耗 13.3 秒，即可稳妥过滤编译器黑盒抖动。

**表 2：四款异构评测芯片在 ROLLER 硬件抽象层（HAL（Hardware Abstraction Layer，硬件抽象层））中的核心规格参数（忠于原文 §4）**

| 硬件规格与 HAL（Hardware Abstraction Layer，硬件抽象层） 配置项 | NVIDIA V100 (Volta) | NVIDIA K80 (Kepler) | AMD MI50 (ROCm) | Graphcore IPU |
| :--- | :--- | :--- | :--- | :--- |
| 并行计算核心与 TEU（rTile Execution Unit，rTile 执行单元） | 80 SMs, Warp=32 (4 sched/SM（Streaming Multiprocessor，流式多处理器）) | 13 SMs, Warp=32 (4 sched/SM) | Vega CUs, Wavefront=64 | 1216 核 MIMD 分布式 |
| HAL（Hardware Abstraction Layer，硬件抽象层） 三层存储映射 | L2(DRAM（Dynamic Random Access Memory，全局动态随机存取显存）/L2)·L1(SMEM（Shared Memory，片上共享内存）)·L0(Reg) | L2(DRAM/L2)·L1(SMEM)·L0(Reg) | Global·LDS·Reg | L2(跨核远程)·L1(256KB)·L0 |
| 全局内存事务长度 | 32 Bytes (8 `float`) | 32 Bytes (8 `float`) | 64 Bytes (16 `float`) | 分布式片上互连 |
| Bank 数与单 Bank 宽 | 32 Banks × 4 Bytes | 32 Banks × **8 Bytes** | 32 Banks × 4 Bytes | 本地片上 SRAM |
| L1 片上存储上限 | 48 KB / SM（Streaming Multiprocessor，流式多处理器） | 48 KB / SM | 64 KB / CU | 256 KB / Core |
| 单线程经验寄存器上限 | **96**（硬件上限 255） | **96**（硬件上限 255） | **70** | **10**（保守安全值） |

---

## 5 实验评测结果与因果归因分析

论文选取 **BERT-Large、ResNet、NASNet、LSTM**（默认 Batch=128）共 6 类 **119 个真实算子**（7 MatMul、44 Conv2D、23 DepthwiseConv、28 Element-wise、13 AvgPool、4 ReduceMean），在 V100、K80、MI50 与 IPU 上与 `CudaLib`（cuBLAS/cuDNN）、TVM（AutoTVM, 1000 步）及 Ansor（1000 步）进行了全面实证。

### 5.1 V100 全量 119 算子延迟、编译速度与规模扩展

![图 8：论文 Figure 10 —— NVIDIA V100 上全部 119 个算子执行时间对比（ms，越低越好）](../assets/paper_figs/fig10_v100_ops.png)

![图 9：论文 Figure 11 & 12-13 —— V100 编译耗时对比（对数秒）与 Batch 线性扩展曲线](../assets/paper_figs/fig11_compile_time.png)

![图 10：论文 Figure 12 & 13 —— BERT MatMul 与 ResNet Conv2D 随 Batch 规模线性扩展评测](../assets/paper_figs/fig12_13_scaling.png)

### 5.2 微性能模型拟合、硬件利用率、消融与端到端表现

![图 11：论文 Figure 18 —— 全局动态随机存取显存、Shared Memory 与 Compute 三层吞吐的模型预测与实测对比](../assets/paper_figs/fig18_micro_perf.png)

![图 12：依据论文 Table 2 与 Table 3 原文数据绘制 —— 119 算子饱和层利用率分布与四大对齐规则增量消融](../assets/custom_figs/custom_ablation_util.png)

![图 13：依据论文 Table 4 原文数据绘制 —— 端到端四模型 V100 编译耗时（小时 vs 秒）与推理延迟对比](../assets/custom_figs/custom_e2e_table4.png)

![图 14：论文 Figure 19 —— Graphcore IPU 上各算子延迟对比（对数坐标，平均超越 PopART 3.1×、最高 9.2×）](../assets/paper_figs/fig19_ipu.png)

**表 3：ROLLER 核心实验现象的机制因果归因与诚实边界表（100% 忠于原文 §5–§6）**

| 观测到的实测现象（原文数据） | 背后的核心算法机制 | 底层体系结构与物理因果解释 | 诚实代价或适用边界 |
| :--- | :--- | :--- | :--- |
| V100 编译由 Ansor 均 0.66h 降至 ROLLER-top1 均 **0.43s**（提速 >3 个数量级） | 四大硬件对齐约束 + 解析微模型 | 物理约束将空间从百万级坍缩至几十个，且无需对每个候选执行耗时的真机编译测时 | 为容忍 `nvcc` 黑盒波动，启用 top-10 精选时均耗增至 13.3s（最慢 43s） |
| 119 算子中 **81.5%** 与 CudaLib 差 ≤10%、**59.7%** 更快；大算子超 Ansor **1.27×**、超 TVM **1.85×** | Scale-up 递归沿 `DataReuseScore` 爬坡 | Table 2 证实 **66%** 算子达 90–100% 理论硬件极限，**84%** 超 80% | 3×3 及以上卷积落后于 cuDNN（因后者用 Winograd 数值变换，超出张量表达式范畴） |
| Table 3 消融：`Baseline 1.0× → +MemAlign 1.42× → +EUAlign 1.88× → +ShapeAlign 1.92× → +BankAlign 1.94×` | 四大对齐规则协同消除总线浪费与 Warp 空泡 | 内存事务对齐与 Warp/EU 对齐直接修复了最致命的 3/4 空读与半空闲发射 | BankAlign 增幅较小是因为多数核函数在前序对齐后已天然少冲突 |
| BERT-Large `Rammer+Roller` **4,850 ms / 371s**；LSTM 骤降至 **20 ms**（TF 为 141 ms） | `rProgram` 内核 + Rammer 跨算子共调度 | 规避了 XLA OOM、TRT 超 2GB 限制及 Ansor 编译失败；LSTM 小算子借 Rammer 并发提速 7× | 单算子并行度不足的小矩阵（Fig 16）虽经 Shrinking 提速 2.3×，仍慢于 Ansor 约 50% |
| AMD MI50 **73.1%** 超 RocLib；Graphcore IPU 全线击败 PopART（均 **3.1×**、最高 **9.2×**） | 极简 HAL（Hardware Abstraction Layer，硬件抽象层） 抽象与确定性构造 | 生态越不成熟、人工汇编库越薄弱，基于第一性原理的硬件对齐构造红利越具颠覆性 | 依赖 `nvcc` 导致寄存器保守压低（96/70/10）；暂不支持 NUMA（Non-Uniform Memory Access，非统一内存访问）与稀疏不均衡负载 |

---

## 6 与《并行计算》L01–L07 课程知识的七大深度关联

![图 15：自绘全景图谱 —— 《并行计算》L01–L07 课程体系、个人 CUDA 基础与 ROLLER 模块映射](../assets/custom_figs/custom_l01_l07_map.png)

对照《L01 第 6 页大作业评分要求》（至少两处细节与课程知识点关联），本报告系统构建了贯通 **L01 至 L07 全部七讲**的深度关联映射：

### 6.1 关联一：L06-02 层次化 Roofline 模型与 Scale-up 截断准则

![图 16：自绘 NVIDIA V100 层次化 Roofline 模型与 通用矩阵乘法 / ROLLER rTile 演进轨迹图（呼应 L06-02）](../assets/custom_figs/custom_hierarchical_roofline.png)

1. **多级存储屋顶（L06-02 P25–29）**：课件指出真实芯片存在 Registers、SMEM（Shared Memory，片上共享内存，约 13.8 TB/s）、L2（约 3.1 TB/s）与DRAM（Dynamic Random Access Memory，全局动态随机存取显存，900 GB/s）多层带宽屋顶。ROLLER 的三层 `rProgram` 恰好在 $L_0/L_1/L_2$ 逐级构造适配对应带宽与容量的 `rTile`。
2. **Capacity Wall 与 Machine Balance（L06-02 P07, P41）精确映射 Fig 8 Line 13 & Line 17**：
   - 硬件平衡拐点（式 4）界定了访存受限与算力受限的分水岭（V100 FP32 下为 $AI^* = 15700 / 900 \approx 17.4\text{ FLOP/B}$）：

$$
\text{Attainable Perf} = \min\left(P_{\text{peak}},\; \text{AI} \times B_{\text{peak}}\right), \qquad \text{AI}^* = \frac{P_{\text{peak}}}{B_{\text{peak}}}
$$

   - 课件 L06-02 P41 的缓存容量未命中（Capacity Miss）对应 Fig 8 Line 13 容量墙截断；拐点 $\text{AI}^*$ 则精确对应 Line 17 算力屋顶截断。对于矩阵乘分块 $(BM, BN)$，其理论AI（Arithmetic Intensity，运算强度）为（式 5）：

$$
\text{AI}_{\text{tile}}(BM, BN) = \frac{2 \cdot BM \cdot BN \cdot BK}{4 \cdot (BM \cdot BK + BK \cdot BN)} = \frac{BM \cdot BN}{2(BM + BN)}
$$

   代入 $BM=BN=16$ 得 $\text{AI}=4.0 < 17.4$（仍深陷访存斜坡）；代入个人工程与 ROLLER 典型的 $BM=BN=128$ 得 $\text{AI}=32.0 > 17.4$，一举跨越拐点登上算力平台！

### 6.2 关联二至关联六：L05 CUDA、L06-01 三大定律与 BSP、L07-01 模拟权衡及 L01/L03/L04/L07-02

- **关联二（L05-01/02 GPU 数据并行、Coalescing 与 Bank 冲突）**：ROLLER 的 `MemAlign`（32B/64B 事务对齐）与 `EUAlign`（32 线程单指令多线程 SIMT（Single Instruction, Multiple Threads，单指令多线程）对齐）合计贡献 Table 3 中 1.88 倍核心提速；精确 Bank 填充式（1）把个人笔记中 V100 的手写 `+1` 泛化到全架构。
- **关联三（L06-01 可扩展性三大定律与 BSP（Bulk Synchronous Parallel，批量同步并行） 超步模型）**：Fig 12–13 随规模线性扩展呼应 Gustafson 弱扩展性；Table 2 并行效率 $E(p)$ 印证成本最优；更重要的是，L06-01 P89–100 讲授的BSP（Bulk Synchronous Parallel，批量同步并行）超步耗时公式（式 6）与 GPU Block 内沿 $K$ 轴滑动的 `Load → __syncthreads() → Compute → __syncthreads()` 循环完全同构：

$$
T_{\text{superstep}} = w + g \cdot h + l
$$

  其中 $w$ 为单块外积局部计算耗时，$g\cdot h$ 为全局至共享内存的数据搬运时间，$l$ 为块内 `__syncthreads()` 屏障同步开销。
- **关联四（L07-01 性能评估与模拟：精度-速度权衡）**：L07-01 P29–31 强调周期级全系统模拟器（如 gem5）既慢且微架构误差可达 40% 以上，并点出关键原则——“只要使我们最希望观察到的现象（排序趋势）正确即可”。ROLLER 的微性能模型（图 11）正是这一哲学的典范：虽在 $T=32$ 未饱和区略有偏差，但足以毫秒级锁定饱和区并将最优解排入 Top-10。
- **关联五（L03 划分与 L04 负载均衡）**：外层 Block 切分采用 Blocked 划分保护空间局部性，内层 256 线程加载矩阵采用 Interleaved 跨步合并访问；Scale-out 将归约轴保留在同一SM（Streaming Multiprocessor，流式多处理器）减少跨核通信，而小算子并行度不足时以尾波效率（式 7）衡量空闲并触发 `rTile Shrinking`：

$$
\text{Waves} = \frac{N_{\text{blocks}}}{N_{\text{SM}}}, \qquad \eta_{\text{tail}} = \frac{\text{Waves}}{\lceil \text{Waves} \rceil}
$$

- **关联六（L01 `FAST != EFFICIENT` 与 L07-02 OpenMP 对比）**：L01 P108 强调跑得快不等于高效利用硬件，ROLLER 通过 Table 2 直接核验理论硬件利用率；对比 L07-02 CPU OpenMP 依赖硬件缓存一致性（易遇伪共享 False Sharing 与非统一内存访问 NUMA（Non-Uniform Memory Access，非统一内存访问）衰减），GPU 采用显式可控的SMEM（Shared Memory，片上共享内存）省去了一致性协议面积，但也正因 HAL（Hardware Abstraction Layer，硬件抽象层） 未建模NUMA（Non-Uniform Memory Access，非统一内存访问）而构成了 §6 的局限边界。

### 6.3 命题 7.1：课件 L05-02 第 87 页矩阵乘法思考题定量剖析

> **命题 7.1（L05-02 Page 87 思考题剖析）**：针对课件 L05-02 第 79–86 页给出的朴素矩阵乘法核函数与启动配置 `dim3 threads(width, width); dim3 blocks(1, 1);`，回答“主要性能问题是什么？主要限制是什么？如何根治？”

1. **主要性能问题（Performance Bottlenecks）**：每计算 1 个乘加（2 FLOP）需从DRAM（Dynamic Random Access Memory，全局动态随机存取显存）读取 2 个 `float`（8 字节），无任何片上复用，AI（Arithmetic Intensity，运算强度）恒为 $0.25\text{ FLOP/B}$（与矩阵规模无关），远低于 V100 拐点 $17.4\text{ FLOP/B}$，95% 以上时间停顿在访存等待上；且内层标量累加存在指令依赖链，缺乏指令级并行。
2. **主要体系结构限制（Architectural Limitations）**：① 单线程块硬件线程上限为 1024，`dim3 threads(width, width)` 在 `width = 32` 时触顶，**只要 `width >= 33` 即触发 `cudaErrorInvalidConfiguration` 崩溃**；② `dim3 blocks(1, 1)` 强行把整个矩阵绑在 1 个SM（Streaming Multiprocessor，流式多处理器）上运行，V100 其余 79 个核心全部闲置，硬件利用率不足 **1.25%**！
3. **ROLLER 范式根治路径**：外层 Grid 二维切块铺满全卡 80 个核心破除规模与核数限制；片上采用 $128\times 128\times 8$ 共享内存分块（注入式 1 无冲突填充）叠加每线程 $8\times 8$ 寄存器外积，将AI（Arithmetic Intensity，运算强度）放大 128 倍至 $32.0\text{ FLOP/B}$ 登顶算力屋顶。

---

## 7 本地算法复现验证与源码导航索引

### 7.1 `code/micro_perf_model.py` 在论文 Table 1 真实算子上的构造验证

在本地复现 ROLLER §3.1–§3.3 硬件对齐枚举、式（1）Bank 填充、式（3）复用评分与波次微模型，针对论文 Table 1 的典型矩阵乘法配置实跑结果汇总如下：

**表 4：本地 ROLLER 构造器仿真器在 NVIDIA V100（80 SM（Streaming Multiprocessor，流式多处理器）, 48 KB SMEM（Shared Memory，片上共享内存）, 96 经验寄存器）上的实测输出**

| 测试算子与矩阵形状 $(M, N, K)$ | 合法构造数 | Top-1 配置 (L1 / L0 / Th) | Bank Padding 与 SMEM（Shared Memory，片上共享内存） | DRAM（Dynamic Random Access Memory，全局动态随机存取显存） AI（Arithmetic Intensity，运算强度） 与瓶颈判定 | Scale-out 波次与特征 |
| :--- | :---: | :--- | :--- | :--- | :--- |
| Table 1 `M0` $(65536, 1024, 2)$ | 147 | $(256\times 256\times 2)$ / $(8\times 8)$ / 1024 | padA=31, padB=8 (35.1 KB) | 64.0 (Compute-Bound) | 12.80 Waves (98.5% 效), 0% 浪费 |
| Table 1 `M1` $(128, 1000, 4032)$ | 360 | $(32\times 64\times 32)$ / $(8\times 8)$ / 32 | padA=1, padB=8 (13.1 KB) | 10.42 (Compute-Bound) | 0.80 Waves, N=1000 仅 2.4% 冗余 |
| Table 1 `M2` $(65536, 4096, 1024)$ | 433 | $(256\times 256\times 8)$ / $(8\times 8)$ / 1024 | padA=25, padB=8 (41.3 KB) | 64.0 (Compute-Bound) | 51.20 Waves (98.5% 效), 0% 冗余 |
| 基准测试 $(1024, 1024, 1024)$ | 433 | $(32\times 256\times 32)$ / $(8\times 8)$ / 128 | padA=1, padB=8 (37.1 KB) | 14.22~21.3 (Compute) | 1.60 Waves (Top-2 即达 AI（Arithmetic Intensity，运算强度）=21.3) |
| 小矩阵测试 $(256, 256, 256)$ | 433 | $(32\times 32\times 32)$ / $(4\times 4)$ / 64 | padA=1, padB=4 (8.6 KB) | 8.00 (DRAM-Bound) | **自动触发 Shrinking** 切出 64 块 |

### 7.2 源码与在线仓库导航索引

为保持本报告专注于科学原理、抽象算法思想与实验归因，全部可复现代码、LaTeX 源码、60 页逐节精读幻灯片（含 40 页英文原文摘录与 18 张 56:44 均衡配图）、`DESIGN.md` 视觉设计规范及 6 篇分层学习文档均已整理并发布于项目 GitHub 仓库（https://github.com/fakerUNcode/ucas-hias-parallel-computing-final），按职责索引如下：

| 核心算法与实验环节 | 对应源码文件 | 模块重点导读 |
| :--- | :--- | :--- |
| 三代矩阵乘对照与 P87 诊断 | `code/rtile_gemm.cu` | `naiveGemmKernel`、16×16 `tiledGemmKernel`、128×128×8 `rtileGemmKernel` 与随机抽样误差校验 |
| ROLLER 构造器与微性能模型 | `code/micro_perf_model.py` | V100/K80/MI50 规格表、`compute_bank_padding`、`RollerConstructiveCompiler` 与 Table 1 实跑入口 |
| 6 阶循序渐进学习文档 | `docs/learning/00–05` | 依 `tech-orator` 规范拆分的 L0 导读至 L5 答辩自测完整教程体系 |

---

## 参考文献

1. Hongyu Zhu, Ruofan Wu, Yijia Diao, et al. *ROLLER: Fast and Efficient Tensor Compilation for Deep Learning*. In Proceedings of the 16th USENIX Symposium on Operating Systems Design and Implementation (OSDI '22), pp. 233–248, 2022.
2. Lianmin Zheng, Chengfan Jia, Minmin Sun, et al. *Ansor: Generating High-Performance Tensor Programs for Deep Learning*. In Proceedings of USENIX OSDI '20, pp. 863–879, 2020.
3. Lingxiao Ma, Zhiqiang Xie, Zhi Yang, et al. *Rammer: Enabling Holistic Deep Learning Compiler Optimizations with rTasks*. In Proceedings of USENIX OSDI '20, pp. 881–897, 2020.
4. Samuel Williams, Andrew Waterman, David Patterson. *Roofline: An Insightful Visual Performance Model for Multicore Architectures*. Communications of the ACM, 52(4):65–76, 2009.
5. 中国科学院计算技术研究所：《并行计算》研究生核心课程课件 L01–L07，2026 年秋季学期。
"""


def prerender_katex_batch(math_items):
    """使用本地 Node + 离线 KaTeX 将所有公式一次性预渲染为静态矢量 HTML (零 JS 竞态)"""
    if not math_items:
        return []
    node = shutil.which("node")
    if not node:
        raise RuntimeError("Node.js not found for KaTeX pre-rendering")
    js_code = r"""
const fs = require('fs');
const katex = require(process.argv[1]);
const items = JSON.parse(fs.readFileSync(0, 'utf8'));
const out = items.map(it => katex.renderToString(it.tex, {
  displayMode: !!it.display,
  throwOnError: true,
  strict: 'ignore'
}));
process.stdout.write(JSON.stringify(out));
"""
    res = subprocess.run(
        [node, "-e", js_code, VENDOR_KATEX_JS],
        input=json.dumps(math_items, ensure_ascii=False),
        capture_output=True, text=True, encoding="utf-8"
    )
    if res.returncode != 0:
        raise RuntimeError(f"KaTeX render failed:\n{res.stderr}")
    return json.loads(res.stdout)


def render_markdown_to_latex_html(md_text: str) -> str:
    """将 Markdown 解析为正宗 LaTeX ctexart 学术风格 HTML，含预渲染 KaTeX 公式与三线表"""
    # Step 1: 收集所有块级 $$...$$ 和行内 $...$ 公式并用占位符保护
    math_items = []

    def _replace_display(m):
        tex = m.group(1).strip()
        idx = len(math_items)
        math_items.append({"tex": tex, "display": True})
        return f"\n@@DISPLAY_MATH_{idx}@@\n"

    text_no_disp = re.sub(r"(?m)^\$\$\s*\n(.*?)\n\$\$\s*$", _replace_display, md_text, flags=re.DOTALL)

    lines = text_no_disp.split("\n")
    out = []
    in_code = False
    code_buf = []
    in_table = False
    list_type = None
    in_quote = False
    quote_buf = []
    eq_counter = 0
    in_abstract = False

    def close_list():
        nonlocal list_type
        if list_type:
            out.append(f"</{list_type}>")
            list_type = None

    def close_table():
        nonlocal in_table
        if in_table:
            out.append("</tbody></table>")
            in_table = False

    def close_quote():
        nonlocal in_quote, quote_buf
        if in_quote:
            inner = "<br>".join(quote_buf)
            out.append(f"<div class='latex-box'>{inner}</div>")
            quote_buf = []
            in_quote = False

    def inline_fmt(s: str) -> str:
        # 保护行内代码
        codes = []
        def _save_code(m):
            codes.append(html.escape(m.group(1)))
            return f"@@ICODE_{len(codes)-1}@@"
        s = re.sub(r"`([^`]+)`", _save_code, s)

        # 保护行内数学 $...$
        imaths = []
        def _save_imath(m):
            idx = len(math_items)
            math_items.append({"tex": m.group(1).strip(), "display": False})
            imaths.append(idx)
            return f"@@IMATH_{idx}@@"
        s = re.sub(r"\$([^$\n]+?)\$", _save_imath, s)

        s = html.escape(s)
        s = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", s)
        s = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", s)
        # 自动把裸 https:// URL 转为可点击学术超链接
        s = re.sub(r"(https://[^\s<>）)]+)", r"<a class='url-link' href='\1'>\1</a>", s)
        for i, c in enumerate(codes):
            s = s.replace(f"@@ICODE_{i}@@", f"<code>{c}</code>")
        return s

    # 跳过前几行标题元数据，改用正宗 LaTeX \maketitle 渲染
    body_started = False
    meta_lines = []
    idx_line = 0
    while idx_line < len(lines):
        ln = lines[idx_line].strip()
        if ln == "---":
            idx_line += 1
            break
        if ln.startswith("- "):
            meta_lines.append(ln[2:])
        idx_line += 1

    # 输出 LaTeX 居中标题头
    meta_html = "".join([f"<div class='meta-line'>{inline_fmt(m)}</div>" for m in meta_lines])
    out.append(f"""
<header class="latex-titleblock">
  <h1 class="doc-title">{html.escape(REPORT_TITLE)}</h1>
  <div class="doc-subtitle">{html.escape(REPORT_SUBTITLE)}</div>
  <div class="doc-meta">{meta_html}</div>
  <div class="title-rule"></div>
</header>
""")

    for raw in lines[idx_line:]:
        line = raw.rstrip()

        if line.startswith("```"):
            close_list(); close_table()
            if in_code:
                out.append(f"<pre class='latex-code'><code>{html.escape(chr(10).join(code_buf))}</code></pre>")
                code_buf = []; in_code = False
            else:
                in_code = True; code_buf = []
            continue
        if in_code:
            code_buf.append(raw)
            continue

        # 块级公式占位
        m_dm = re.match(r"^@@DISPLAY_MATH_(\d+)@@$", line.strip())
        if m_dm:
            close_list(); close_table()
            eq_counter += 1
            out.append(f"<div class='eq-row'><div class='eq-body'>@@DMATH_{m_dm.group(1)}@@</div><div class='eq-num'>({eq_counter})</div></div>")
            continue

        # 插图
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", line.strip())
        if m_img:
            close_list(); close_table()
            cap, src = m_img.group(1), m_img.group(2)
            out.append(f"<figure class='latex-fig'><img src='{html.escape(src)}' alt='{html.escape(cap)}'/><figcaption>{inline_fmt(cap)}</figcaption></figure>")
            continue

        # 表题加粗行 (**表 X：...**)
        m_tcap = re.match(r"^\*\*(表\s*\d+[：:].*?)\*\*$", line.strip())
        if m_tcap:
            close_list(); close_table()
            out.append(f"<div class='table-caption'>{inline_fmt(m_tcap.group(1))}</div>")
            continue

        # 三线表
        if line.startswith("| "):
            close_list()
            cells = [c.strip() for c in line.split("|")[1:-1]]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if not in_table:
                in_table = True
                ths = "".join([f"<th>{inline_fmt(c)}</th>" for c in cells])
                out.append(f"<table class='booktabs'><thead><tr>{ths}</tr></thead><tbody>")
            else:
                tds = "".join([f"<td>{inline_fmt(c)}</td>" for c in cells])
                out.append(f"<tr>{tds}</tr>")
            continue
        else:
            close_table()

        # 二级/三级标题
        if line.startswith("## "):
            close_list()
            if in_abstract:
                out.append("</section>")
                in_abstract = False
            h_txt = line[3:].strip()
            if h_txt == "摘要":
                in_abstract = True
                out.append("<section class='latex-abstract'><div class='abs-title'>摘&emsp;要</div>")
            else:
                out.append(f"<h2>{inline_fmt(h_txt)}</h2>")
            continue
        if line.startswith("### "):
            close_list()
            out.append(f"<h3>{inline_fmt(line[4:].strip())}</h3>")
            continue

        if line.strip() == "---":
            close_list()
            if in_abstract:
                out.append("</section>")
                in_abstract = False
            continue

        # 定理/定义/方法框 (连续引用块合并为单一 LaTeX tcolorbox)
        if line.startswith("> "):
            close_list(); close_table()
            in_quote = True
            quote_buf.append(inline_fmt(line[2:]))
            continue
        elif line.strip() == ">":
            if in_quote:
                quote_buf.append("")
            continue
        else:
            close_quote()

        m_ul = re.match(r"^[-*]\s+(.*)$", line.strip())
        m_ol = re.match(r"^(\d+)\.\s+(.*)$", line.strip())
        if m_ul:
            if list_type != "ul":
                close_list(); list_type = "ul"; out.append("<ul>")
            out.append(f"<li>{inline_fmt(m_ul.group(1))}</li>")
            continue
        if m_ol:
            if list_type != "ol":
                close_list(); list_type = "ol"
                start_num = int(m_ol.group(1))
                out.append(f"<ol start='{start_num}'>" if start_num != 1 else "<ol>")
            out.append(f"<li>{inline_fmt(m_ol.group(2))}</li>")
            continue

        if not line.strip():
            close_list()
            continue

        close_list()
        p_cls = " class='kw-line'" if line.startswith("**关键词**") else ""
        out.append(f"<p{p_cls}>{inline_fmt(line)}</p>")

    close_list(); close_table(); close_quote()
    if in_abstract:
        out.append("</section>")

    # 批量调用 Node + 离线 KaTeX 渲染所有数学公式
    rendered_math = prerender_katex_batch(math_items)
    joined = "\n".join(out)
    for idx, k_html in enumerate(rendered_math):
        joined = joined.replace(f"@@DMATH_{idx}@@", k_html)
        joined = joined.replace(f"@@IMATH_{idx}@@", k_html)
    return joined


def generate_tex_source(tex_path: str):
    """生成可直接用 XeLaTeX / Overleaf 编译的标准 ctexart 源码 (霞鹜文楷 + booktabs)"""
    tex = r"""\documentclass[11pt,a4paper]{ctexart}
\usepackage[top=24mm,bottom=24mm,left=22mm,right=22mm]{geometry}
\usepackage{amsmath,amssymb,amsthm}
\usepackage{booktabs,tabularx,multirow}
\usepackage{graphicx,float}
\usepackage{fancyhdr}
\usepackage{xcolor}
\usepackage[most]{tcolorbox}
\usepackage[colorlinks=true,linkcolor=black,citecolor=black,urlcolor=blue!50!black]{hyperref}

% 正版霞鹜文楷中文字体配置 (XeLaTeX)
\IfFontExistsTF{LXGW WenKai Screen}{
  \setCJKmainfont{LXGW WenKai Screen}[AutoFakeBold=2.2,ItalicFont=LXGW WenKai Screen]
}{
  \IfFontExistsTF{LXGW WenKai}{
    \setCJKmainfont{LXGW WenKai}[AutoFakeBold=2.2]
  }{}
}
\setmainfont{Latin Modern Roman}

\pagestyle{fancy}
\fancyhf{}
\fancyhead[L]{\small\color{black!65} UCAS HIAS $\cdot$ 《并行计算》期末大作业}
\fancyhead[R]{\small\color{black!65} ROLLER (OSDI '22) 论文精读与性能建模}
\fancyfoot[C]{\small ---~\thepage~---}
\renewcommand{\headrulewidth}{0.4pt}

\newtcolorbox{academicbox}[1]{
  colback=gray!4, colframe=blue!35!black, boxrule=0pt, leftrule=2.2pt,
  arc=1pt, left=8pt, right=8pt, top=6pt, bottom=6pt,
  title={\textbf{#1}}, coltitle=blue!35!black, colbacktitle=gray!4,
  attach title to upper={\quad}
}

\title{\Large\textbf{ROLLER：面向深度学习的硬件对齐构造式张量编译精读与性能建模}}
\author{中国科学院大学杭州高等研究院（UCAS HIAS）$\cdot$ 《并行计算》（L01--L07）\\[4pt]
\small 精读论文：\textit{ROLLER: Fast and Efficient Tensor Compilation for Deep Learning} (USENIX OSDI '22)\\[2pt]
\small 项目与代码仓库：\url{https://github.com/fakerUNcode/ucas-hias-parallel-computing-final}}
\date{2026 年秋季学期}

\begin{document}
\maketitle
\thispagestyle{plain}

\begin{abstract}
\noindent 现代深度神经网络（DNN）超过 90\% 的计算与访存开销集中于通用矩阵乘法（GEMM）与卷积等张量算子。传统张量编译器（TVM、AutoTVM、Ansor）将代码生成视作多层嵌套循环的组合优化问题，在百万级空间中反复上卡实测，单算子平均耗时 0.65--0.66 小时，整网编译动辄数日。USENIX OSDI 2022 顶会论文 \textbf{ROLLER} 提出“硬件对齐构造式编译范式”：以 \texttt{Load-Compute-Store} 流水线与 \texttt{rTile} 抽象固化执行单元、内存事务、无 Bank 冲突填充及带界形状对齐约束，结合 Scale-up-then-Scale-out 递归构造与轻量级微性能模型，在 NVIDIA V100 上将 top-1 编译均耗压缩至 \textbf{0.43 秒}（提速超 3 个数量级），在 81.5\% 的算子上与 CudaLib 差距 $\le 10\%$，在 Graphcore IPU 上全线超越官方 PopART 库（平均 $3.1\times$、最高 $9.2\times$）。本报告结合个人 \texttt{mlsys-learning-lab} CUDA 矩阵乘实战基础，系统映射课程 L01--L07 全部七讲核心知识，并给出 L05-02 第 87 页思考题严密解答与本地算法复现。

\medskip\noindent\textbf{关键词}：并行计算；张量编译器；硬件对齐平铺；层次化 Roofline 模型；GPU 体系结构；ROLLER
\end{abstract}

\section{引言与研究动机}
手工算子库（cuBLAS/cuDNN）难以跟上新算子与异构加速器演进；现有搜索式编译器（Ansor）在 V100 上单算子平均编译 0.65 小时、ResNet 单卷积达 2.17 小时、NASNet 调优 41.8 小时仅完成 32\%。ROLLER 指出其症结在于把具有确定物理规格的加速器当成“黑盒”盲搜。

以行主序矩阵乘 $C_{m,n}=A_{m,k}\times B_{k,n}$（事务长度 4）为例：未对齐 $1\times 1$ 切片引发 $3mnk$ 无效空读与 $5mnk$ 总读取；事务对齐 $1\times 4$ 降至 $1.25mnk$；双向复用 $4\times 4$ 骤降至 $0.5mnk$（10 倍缩减）。

\begin{figure}[H]
  \centering
  \includegraphics[width=0.78\textwidth]{../assets/paper_figs/fig1_access_pattern.png}
  \caption{论文 Figure 1：不同 Tile 形状下的矩阵乘法访存流量定量对比（$5mnk \to 1.25mnk \to 0.5mnk$）。}
\end{figure}

\section{核心抽象 \texttt{rTile} 与四大物理对齐原则}
\texttt{rTile} 将逻辑形状 \texttt{shape} 与物理步长填充 \texttt{storage\_padding} 统一封装，并强制满足四条规则：（1）对齐 Warp（32 线程）与 TensorCore（$16\times 16\times 16$）；（2）前导维对齐内存事务长度（V100/K80 为 32B，MI50 为 64B）；（3）Bank 无冲突精确填充公式：
\begin{equation}
  \mathrm{pad} = \left( B L - (N \bmod B L) + L \left\lceil \frac{n}{L} \right\rceil \right) \bmod (B L)
\end{equation}
（4）不规则维度的带界形状填充：
\begin{equation}
  \frac{S_i - (N_i \bmod S_i)}{N_i} \le \varepsilon
\end{equation}
在逐轴扩张时，以边际复用效率（Data Reuse Score）衡量单位片上存储换取的流量节省：
\begin{equation}
  S_i = \frac{Q(T) - Q(T'_i)}{F(T'_i) - F(T)}
\end{equation}

\begin{figure}[H]
  \centering
  \includegraphics[width=0.75\textwidth]{../assets/paper_figs/fig5_alignment.png}
  \caption{论文 Figure 5：内存事务对齐加载与 Bank Conflict-Free 精确填充示意。}
\end{figure}

\section{Scale-up-then-Scale-out 递归构造与 HAL 微模型}
\begin{academicbox}{定理 3.1（Scale-up 双物理截断准则，Figure 8）}
递归构造 \texttt{EnlargeTile} 从 $L_0$（寄存器）向 $L_2$（DRAM）逐层按最大 $S_i$ 放大 \texttt{rTile}；一旦触发容量墙 $\mathrm{MemFootprint}(T') > \mathrm{mem.Capacity()}$ 或算力屋顶 $\mathrm{MemPerf}(T') > \mathrm{MaxComputePerf}(T'.\mathrm{expr})$，即固定当前层并切入下一存储层，收集 Top-$K$（默认 10）个候选由 Kernel Profiler 并行精选，以容忍 \texttt{nvcc} 隐式寄存器分配（V100/K80 经验上限 96、MI50 为 70、IPU 为 10）。
\end{academicbox}

\begin{table}[H]
  \centering
  \caption{四款评测加速器在 ROLLER HAL 中的物理配置参数（原文 \S4）}
  \small
  \begin{tabular}{lllll}
    \toprule
    HAL 参数项 & NVIDIA V100 & NVIDIA K80 & AMD MI50 & Graphcore IPU \\
    \midrule
    核心与 TEU & 80 SMs, Warp=32 & 13 SMs, Warp=32 & Vega CUs, WF=64 & 1216 核 MIMD \\
    事务长度 & 32 B (8 float) & 32 B (8 float) & 64 B (16 float) & 分布式片上互连 \\
    Bank 规格 & 32 $\times$ 4 B & 32 $\times$ \textbf{8 B} & 32 $\times$ 4 B & 本地 256 KB SRAM \\
    经验寄存器上限 & 96 / thread & 96 / thread & 70 / thread & 10 / tile \\
    \bottomrule
  \end{tabular}
\end{table}

\section{实验评测摘要（V100 / K80 / MI50 / IPU）}
在 4 模型（BERT-Large、ResNet、NASNet、LSTM）共 119 算子上：V100 编译耗时由 TVM 0.65h / Ansor 0.66h 降至 ROLLER-top1 均 \textbf{0.43s}（top-10 均 13.3s）；81.5\% 算子与 CudaLib 差距 $\le 10\%$，59.7\% 更快；大算子（$>5\text{ ms}$）超 TVM $1.85\times$、超 Ansor $1.27\times$；Table 2 显示 66\% 算子达 90--100\% 理论硬件极限；Table 3 增量消融由 $1.0\times \to 1.42\times \to 1.88\times \to 1.92\times \to 1.94\times$；Table 4 端到端编译仅 298--668s（LSTM 延迟降至 20ms）；IPU 全线超越 PopART（均 $3.1\times$、最高 $9.2\times$）。

\begin{figure}[H]
  \centering
  \includegraphics[width=0.92\textwidth]{../assets/custom_figs/custom_e2e_table4.png}
  \caption{依据论文 Table 4 原文数据绘制的端到端编译时间（对数轴）与推理延迟对比。}
\end{figure}

\section{与《并行计算》L01--L07 课程知识的七大深度关联}
\begin{enumerate}
  \item \textbf{L06-02 层次化 Roofline 模型}：硬件平衡拐点 $\mathrm{AI}^* = P_{\mathrm{peak}}/B_{\mathrm{peak}}$（V100 为 $17.4\text{ FLOP/B}$）与缓存容量未命中精确映射 Figure 8 的算力屋顶与容量墙截断；分块强度 $\mathrm{AI}_{\mathrm{tile}} = \frac{BM\cdot BN}{2(BM+BN)}$ 使 $128\times 128$ 跃升至 $32.0\text{ FLOP/B}$。
  \item \textbf{L05-01/02 CUDA 存储层级与 Bank 冲突}：事务对齐与式（1）填充根治非合并与 32-Bank 串行化；彻底解答 L05-02 P87 思考题（Naive $\mathrm{AI}=0.25$ 带宽卡死、\texttt{width>32} 超 1024 线程崩溃、单 Block 仅用 $<1.25\%$ SM）。
  \item \textbf{L06-01 三大定律与 BSP 超步模型}：Batch 线性扩展呼应弱扩展性，GPU 内核 \texttt{Load $\to$ \_\_syncthreads() $\to$ Compute} 与 BSP 超步 $T = w + g\cdot h + l$ 同构。
  \item \textbf{L07-01 分析模型 vs 模拟器权衡}：呼应 L07-01 P31“抽象模型只需保排序趋势正确”，微模型毫秒级筛出 Top-10 兼顾精度与速度。
  \item \textbf{L03/L04 划分、局部性与负载均衡}：Blocked + Interleaved 协同、归约轴同核复用及小算子 \texttt{rTile Shrinking}（$2.3\times$ 提速）。
  \item \textbf{L01 与 L07-02 OpenMP 对比}：以 Table 2 践行 \texttt{FAST != EFFICIENT}，并对比 CPU 硬件一致性（False Sharing/NUMA）与 GPU 显式 SMEM 哲学差异。
\end{enumerate}

\begin{figure}[H]
  \centering
  \includegraphics[width=0.88\textwidth]{../assets/custom_figs/custom_hierarchical_roofline.png}
  \caption{NVIDIA V100 层次化 Roofline 模型与 GEMM / ROLLER rTile 演进路径（呼应 L06-02）。}
\end{figure}

\end{document}
"""
    with open(tex_path, "w", encoding="utf-8") as f:
        f.write(tex.strip() + "\n")
    print(f"LaTeX 源码保存成功: {tex_path} ({os.path.getsize(tex_path):,} bytes)")


def build_all():
    base_name = "UCAS_HIAS_ROLLER_Report"
    md_path = os.path.join(DELIV_DIR, f"{base_name}.md")
    tex_path = os.path.join(DELIV_DIR, f"{base_name}.tex")
    html_path = os.path.join(BUILD_DIR, f"{base_name}.html")
    pdf_path = os.path.join(DELIV_DIR, f"{base_name}.pdf")

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(REPORT_MD.strip() + "\n")
    print(f"Markdown 报告保存成功: {md_path} ({os.path.getsize(md_path):,} bytes)")

    generate_tex_source(tex_path)

    body_html = render_markdown_to_latex_html(REPORT_MD)

    wenkai_css_uri = "file:///" + os.path.abspath(VENDOR_WENKAI_CSS).replace("\\", "/")
    katex_css_uri = "file:///" + os.path.abspath(VENDOR_KATEX_CSS).replace("\\", "/")

    full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>{html.escape(REPORT_TITLE)}</title>
<link rel="stylesheet" href="{wenkai_css_uri}">
<link rel="stylesheet" href="{katex_css_uri}">
<style>
  @page {{
    size: A4;
    margin: 24mm 22mm 24mm 22mm;
    @top-left {{
      content: "UCAS HIAS · 《并行计算》期末大作业";
      font-family: "LXGW WenKai Screen", "STFangsong", serif;
      font-size: 8.5pt;
      color: #4b5563;
      border-bottom: 0.4pt solid #6b7280;
      padding-bottom: 3pt;
      margin-bottom: 8pt;
    }}
    @top-right {{
      content: "ROLLER (OSDI '22) 论文精读与性能建模";
      font-family: "LXGW WenKai Screen", "STFangsong", serif;
      font-size: 8.5pt;
      color: #4b5563;
      border-bottom: 0.4pt solid #6b7280;
      padding-bottom: 3pt;
      margin-bottom: 8pt;
    }}
    @bottom-center {{
      content: "— " counter(page) " —";
      font-family: "KaTeX_Main", "LXGW WenKai Screen", serif;
      font-size: 9pt;
      color: #374151;
    }}
  }}
  @page :first {{
    @top-left {{ content: none; border-bottom: none; }}
    @top-right {{ content: none; border-bottom: none; }}
  }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
  body {{
    font-family: "LXGW WenKai Screen", "Noto Serif SC", "STFangsong", serif;
    font-size: 10.6pt;
    line-height: 1.72;
    color: #111827;
    background: #ffffff;
    margin: 0 auto;
    max-width: 170mm;
  }}

  /* 正宗 LaTeX maketitle 居中标题块 */
  .latex-titleblock {{
    text-align: center;
    margin-bottom: 16pt;
    padding-top: 2pt;
  }}
  .doc-title {{
    font-size: 18pt;
    font-weight: 700;
    color: #111827;
    line-height: 1.38;
    margin: 0 0 6pt 0;
    letter-spacing: 0.3pt;
  }}
  .doc-subtitle {{
    font-size: 11.2pt;
    color: #374151;
    margin-bottom: 10pt;
  }}
  .doc-meta {{
    font-size: 9.2pt;
    color: #374151;
    line-height: 1.55;
    margin: 0 auto 10pt auto;
    max-width: 94%;
  }}
  .meta-line {{ margin: 1.5pt 0; }}
  .title-rule {{
    border-top: 1.2pt solid #111827;
    border-bottom: 0.4pt solid #111827;
    height: 2.5pt;
    margin-top: 8pt;
  }}

  /* 正宗 LaTeX 居中窄栏摘要 */
  .latex-abstract {{
    width: 90%;
    margin: 14pt auto 16pt auto;
    padding: 10pt 14pt;
    border-top: 0.5pt solid #d1d5db;
    border-bottom: 0.5pt solid #d1d5db;
    font-size: 9.8pt;
    line-height: 1.72;
    color: #1f2937;
    page-break-after: always;
  }}
  .abs-title {{
    text-align: center;
    font-weight: 700;
    font-size: 10.8pt;
    color: #111827;
    margin-bottom: 5pt;
  }}
  .kw-line {{
    margin-top: 6pt !important;
    text-indent: 0 !important;
  }}

  /* LaTeX 章节标题：克制、深墨、无花哨彩条 */
  h2 {{
    font-size: 13.5pt;
    font-weight: 700;
    color: #111827;
    margin: 18pt 0 7pt 0;
    padding-bottom: 2.5pt;
    border-bottom: 0.6pt solid #9ca3af;
    page-break-after: avoid;
  }}
  h3 {{
    font-size: 11.4pt;
    font-weight: 700;
    color: #1f3a5f;
    margin: 13pt 0 5pt 0;
    page-break-after: avoid;
  }}

  p {{
    margin: 5.5pt 0;
    text-align: justify;
    text-justify: inter-ideograph;
  }}
  ul, ol {{
    margin: 5pt 0 8pt 0;
    padding-left: 19pt;
  }}
  li {{
    margin: 3pt 0;
    text-align: justify;
  }}

  /* LaTeX 公式行与右对齐编号 */
  .eq-row {{
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin: 9pt 0;
    page-break-inside: avoid;
  }}
  .eq-body {{
    flex: 1;
    text-align: center;
    overflow-x: visible;
  }}
  .eq-body .katex-display {{
    margin: 0 !important;
  }}
  .eq-num {{
    width: 34pt;
    text-align: right;
    font-family: "KaTeX_Main", serif;
    font-size: 10pt;
    color: #374151;
  }}
  .katex {{ font-size: 1.03em; }}

  /* LaTeX tcolorbox / amsthm 学术定理与定义框 */
  .latex-box {{
    margin: 10pt 0;
    padding: 7pt 11pt;
    background: #f8fafc;
    border-left: 2.4pt solid #1f3a5f;
    border-top: 0.4pt solid #e2e8f0;
    border-right: 0.4pt solid #e2e8f0;
    border-bottom: 0.4pt solid #e2e8f0;
    font-size: 10pt;
    line-height: 1.65;
    color: #1f2937;
    page-break-inside: avoid;
  }}

  /* 正宗 LaTeX booktabs 三线表 */
  .table-caption {{
    text-align: center;
    font-size: 9.6pt;
    font-weight: 700;
    color: #111827;
    margin: 12pt 0 4pt 0;
    page-break-after: avoid;
  }}
  table.booktabs {{
    width: 100%;
    border-collapse: collapse;
    margin: 4pt 0 12pt 0;
    font-size: 9.1pt;
    line-height: 1.48;
    border-top: 1.4pt solid #111827;
    border-bottom: 1.4pt solid #111827;
    page-break-inside: avoid;
  }}
  table.booktabs thead tr {{
    border-bottom: 0.65pt solid #111827;
  }}
  table.booktabs th {{
    padding: 5.5pt 6pt;
    text-align: left;
    font-weight: 700;
    color: #111827;
    background: transparent;
  }}
  table.booktabs td {{
    padding: 4.8pt 6pt;
    vertical-align: top;
    border-bottom: 0.25pt solid #e5e7eb;
    color: #1f2937;
  }}
  table.booktabs tbody tr:last-child td {{
    border-bottom: none;
  }}

  /* 学术插图与居中下方图注 */
  .latex-fig {{
    margin: 11pt auto 12pt auto;
    text-align: center;
    page-break-inside: avoid;
  }}
  .latex-fig img {{
    max-width: 92%;
    max-height: 82mm;
    object-fit: contain;
    display: block;
    margin: 0 auto;
  }}
  .latex-fig figcaption {{
    margin-top: 5pt;
    font-size: 9.2pt;
    color: #374151;
    text-align: center;
  }}

  /* 行内代码与代码块 */
  code {{
    font-family: "Consolas", "KaTeX_Typewriter", monospace;
    font-size: 9.2pt;
    background: #f3f4f6;
    color: #111827;
    padding: 0.5pt 3.5pt;
    border-radius: 2pt;
  }}
  a.url-link {{
    color: #1f3a5f;
    font-family: "Consolas", monospace;
    font-size: 9.0pt;
    text-decoration: underline;
  }}
  pre.latex-code {{
    font-family: "Consolas", monospace;
    font-size: 8.8pt;
    line-height: 1.45;
    background: #fafafa;
    border-top: 0.8pt solid #374151;
    border-bottom: 0.8pt solid #374151;
    padding: 7pt 10pt;
    white-space: pre-wrap;
    page-break-inside: avoid;
  }}
  pre.latex-code code {{ background: transparent; padding: 0; }}
</style>
</head>
<body>
{body_html}
</body>
</html>
"""

    with open(html_path, "w", encoding="utf-8") as f:
        f.write(full_html)
    print(f"LaTeX 风格 HTML 中间件保存成功: {html_path} ({os.path.getsize(html_path):,} bytes)")

    abs_html = os.path.abspath(html_path).replace("\\", "/")
    abs_pdf = os.path.abspath(pdf_path)
    cmd = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "--headless",
        "--disable-gpu",
        "--allow-file-access-from-files",
        "--virtual-time-budget=4000",
        "--no-pdf-header-footer",
        f"--print-to-pdf={abs_pdf}",
        f"file:///{abs_html}"
    ]
    res = subprocess.run(cmd, capture_output=True)
    if not os.path.exists(abs_pdf) or os.path.getsize(abs_pdf) == 0:
        raise RuntimeError(f"Edge PDF export failed: {res.stderr.decode('utf-8', errors='ignore')}")
    print(f"LaTeX 霞鹜文楷 PDF 报告生成成功: {abs_pdf} ({os.path.getsize(abs_pdf):,} bytes)")


if __name__ == "__main__":
    build_all()
