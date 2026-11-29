# -*- coding: utf-8 -*-
"""
build_report.py
生成中国科学院计算技术研究所《并行计算》期末大作业配套长篇技术精读报告：
1. 大作业_论文精读报告_中科院计算所_并行计算.md
2. 大作业_论文精读报告_中科院计算所_并行计算.html
3. 大作业_论文精读报告_中科院计算所_并行计算.pdf (通过 Edge Headless 渲染)
并同步至 docs/ 目录。

核心升级：
- 100% 忠于 OSDI 2022《ROLLER》原文全部公式、15 位作者与 Table 1-6 / Fig 1-19 实测数据；
- 内嵌论文原版图表与 4 张自绘高清学术图表；
- 完善 Markdown -> HTML 渲染引擎，正确解析粗体、行内代码、有序/无序列表、表头、公式卡片及插图，彻底根除裸 ** 与裸 LaTeX 泄漏；
- 完整覆盖课程 L01–L07 全七讲知识点深度关联与 L05-02 P87 思考题解答。
"""

import os
import re
import sys
import html
import shutil
import subprocess

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = r"D:\workspace\pc"

REPORT_MD = """# 中国科学院计算技术研究所 · 《并行计算》期末大作业
## 论文精读、层次化性能建模与算子工程实践技术报告

---

- **精读论文**：*ROLLER: Fast and Efficient Tensor Compilation for Deep Learning*
- **发表出处**：Proceedings of the 16th USENIX Symposium on Operating Systems Design and Implementation (**OSDI '22**, pp. 233–248, CCF-A 类顶会)
- **论文作者**：Hongyu Zhu (UofT & MSR), Ruofan Wu (RUC & MSR), Yijia Diao (SJTU & MSR), Shanbin Ke (UCSD & MSR), Haoyu Li (Columbia & MSR), Chen Zhang (Tsinghua & MSR), Jilong Xue, Lingxiao Ma, Yuqing Xia, Wei Cui, Fan Yang, Mao Yang, Lidong Zhou (MSR), Asaf Cidon (Columbia), Gennady Pekhimenko (UofT)
- **课程名称**：《并行计算》（Parallel Computing · L01–L07 全模块贯通）
- **培养单位**：中国科学院计算技术研究所 / 中国科学院大学
- **个人基础关联**：`https://github.com/fakerUNcode/mlsys-learning-lab` (CUDA 算子优化至 GEMM 章节) 与本地 AI Infra 知识库 (`Infra Introduction.md`)

---

## 摘要 (Executive Summary)

深度神经网络（DNN）计算图中的绝大多数浮点运算与访存压力集中在张量算子（如矩阵乘法 MatMul、二维卷积 Conv2D 等）上。以 TVM、AutoTVM、FlexTensor 和 **Ansor** (OSDI '20) 为代表的现代张量编译器虽然摆脱了人工手写汇编库的局限，却普遍将算子代码生成建模为多层嵌套循环的**组合优化搜索问题**。在百万乃至千万级调度空间中运行机器学习探索，并在真实加速卡上反复编译测时，导致单个算子的平均编译耗时高达 **0.65~0.66 小时**（ResNet 单个卷积达 **2.17 小时**，NASNet 调优 **41.8 小时** 仍仅完成 32%）。

发表于 **USENIX OSDI 2022** 的 **ROLLER** 彻底颠覆了“基于搜索（Search-based）”的传统范式，提出了一种**基于构造（Construction-based）**的张量编译系统。ROLLER 不再把算子看作待重排的嵌套循环，而是将其视为在多级存储体系上运行的 **`Load-Compute-Store` 数据处理流水线**，并提出核心抽象 **`rTile`**：将张量分块尺寸与硬件执行单元（Warp/TensorCore）、内存事务长度（32B/64B）、内存体无冲突填充（Bank Alignment）及带界形状对齐严格绑定，从而把合法解空间压缩到极致。随后，ROLLER 通过 **Scale-up-then-Scale-out** 递归构造算法，按最高 **Data Reuse Score** 自顶向下填满各层存储直到触及容量墙或算力屋顶，并依托硬件抽象层（HAL）与**微性能模型（Micro-Performance Model）**在无需反复上卡测时的情况下秒级选出最优 `rProgram`。

实验表明，在 NVIDIA V100（119 个算子、4 个主流 DNN 模型）上，ROLLER-top1 平均编译仅需 **0.43 秒**（较 Ansor/TVM 提速超 **3 个数量级**），在 81.5% 的算子上性能与 CudaLib 差距在 10% 以内、在 59.7% 上甚至更快；在生态尚不成熟的新兴加速器上优势更为显著——在 AMD MI50 上超越 RocLib 比例达 **73.1%**，在 Graphcore IPU 上全线击败官方 PopART 库（平均快 **3.1×**、最高 **9.2×**）。

本报告紧密结合本人在 `mlsys-learning-lab` 中的 CUDA GEMM 三代演进代码实践与 `AIInfraGuide` 学习边界（严格不预设未掌握的 Transformer/Attention 实现细节），并全面映射中科院计算所《并行计算》**L01–L07 全部七讲课程知识点**（包含新增的 **L06-01 三大定律与 BSP 超步模型**、**L06-02 70 页层次化 Roofline 模型**、**L07-01 分析模型 vs 模拟器权衡**及 **L07-02 OpenMP 共享内存对比**），同时给出了对课件 **L05-02 Page 87** 思考题的完整解答与代码仿真验证。

---

## 第一章 选题背景与个人知识基础定位

### 1.1 个人知识边界与工程实践基石

依据本人的学习档案（`D:\office-tools\jianguoyun\CS\Artificial Intellegence\Infra Introduction.md`）与 `mlsys-learning-lab` 仓库进度，当前已扎实掌握的知识与未掌握边界十分明确：

1. **已掌握的 CUDA 与计算机系统基础**：
   - **CUDA 基础与内存层次 (`Operator\CUDA` 01–04)**：熟练掌握 Host/Device 执行模型、Grid-Block-Thread 索引映射、Global Memory 事务合并访存（Coalescing）、Shared Memory 分块协作搬运与 `__syncthreads()` 同步；
   - **经典算子手写至 GEMM**：已完成归约（Reduction）、前缀和（Scan）、朴素矩阵乘 (`gemm_naive.cu`)、共享内存分块矩阵乘 (`gemm_tiled.cu`, 16×16 含越界补零) 以及多级寄存器外积矩阵乘 (`sgemm-visual-lab`: 128×128×8, Tm=8, Tn=8)，深入剖析过 32-Bank 冲突与 Nsight Compute 分析指标；
   - **AI 推理带宽与算力分析 (`LLM推理服务技术详解` 01–07)**：清晰区分 Memory-bound 与 Compute-bound 瓶颈，熟悉 TTFT/TPOT 延迟指标与 Roofline 算术强度分析。
2. **尚未系统学习的内容（本作业严格不预设掌握）**：
   - 尚未系统编写 PyTorch 训练循环、自动微分细节，也尚未手写或解释 Attention / Transformer 前向逻辑。

### 1.2 为什么“GPU 数据并行 + Roofline 建模 + ROLLER (GEMM 编译)”是最契合方向？

综合课程 **L01–L07** 全部课件，本学期内容主要围绕三条主线展开：① 并行编程模型与局部性/负载平衡（L01–L04）；② GPU 数据并行体系结构与 CUDA 矩阵乘实战（L05）；③ 性能定律、层次化 Roofline、模拟器评估与 OpenMP（L06–L07）。

在本人手写 CUDA GEMM 时，曾面临一系列工程追问：*为何分块选 128×128×8 而不选 32×32×4？为何列宽必须避开 32 的倍数？传统编译器（TVM/Ansor）为何必须搜索数小时才能凑出类似参数？* OSDI 2022 的 **ROLLER** 论文不依赖于任何复杂的 Transformer 模型语义，直接围绕 **MatMul / Conv / Reduce 等张量算子在硬件存储金字塔上的物理对齐与 Roofline 饱和**展开论述，既精准击中个人痛点，又与课程 L01–L07 形成 100% 天然共振！

---

## 第二章 论文研究动机与核心问题剖析（Introduction & Motivation）

### 2.1 手工库困局与 ML 搜索编译器的天价耗时

在现代 AI 基础设施中，手写调优库（如 NVIDIA cuBLAS、cuDNN）虽然性能优异，但无法跟上定制算子与新型加速器（AMD GPU、Graphcore IPU）的爆发速度。为此，现有张量编译器（TVM、AutoTVM、FlexTensor、Ansor）将算子编译为多层嵌套循环（Multi-level nested loops），利用循环切分、重排、展开与向量化原语形成高达数百万甚至千万种组合的搜索空间，再依赖机器学习代价模型反复迭代数千步并在真实芯片上逐一编译测时。

论文第 2 节给出了令人触目惊心的实测数据：
- 使用 SOTA 编译器 **Ansor** 编译单个算子平均耗时 **0.65 小时**；
- ResNet 中的一个普通卷积算子耗费了 **2.17 小时**；
- 编译整个 **NASNet** 模型时，连续调优 **41.8 小时**后搜索进度仍仅达到 **32%**！

一旦网络形状（如 Batch Size）或硬件平台发生变化，这套昂贵的搜索流程就必须推倒重来，严重拖垮算法迭代与新硬件软件栈的孵化周期。

### 2.2 范式反转的起点：Figure 1 访存定量拆解

ROLLER 指出，嵌套循环组合爆炸只是表象，根本症结在于现有编译器**无视底层加速器的确定性物理特征，把硬件当作“黑盒”在盲猜**。如果改用**数据处理流水线（Load-Compute-Store）**的视角来审视矩阵乘 `Cm,n = Am,k × Bk,n`，性能完全取决于数据切片（Tile）的形状和布局是否与硬件对齐。

![论文 Figure 1: 不同 Tile 形状的访存模式定量对比](assets/paper_figs/fig1_access_pattern.png)

如图 1 所示（假设硬件内存事务长度为 4 个元素，矩阵行主序存储）：
1. **Figure 1(a) 未对齐 1×1 Tile**：每次算 1 个输出元素时，从 A 读 1 行、从 B 跨步读 1 列。由于每次读 B 都必须拉回长度 4 的事务（有效仅 1 个，**浪费 3/4**），单次读 B 产生 3mnk 浪费读取，加上 A 的 1mnk 和 B 的有效 1mnk，总访存高达 **5mnk**！
2. **Figure 1(b) 事务对齐 1×4 Tile**：沿 N 维扩张至 4，每次读取 B 恰好用满整个长度 4 的内存事务（`wasted reads = 0`），同时 A 的数据被 4 个输出复用，总读降至 `0.25mnk + 1mnk =` **1.25mnk**（降低 4 倍）。
3. **Figure 1(c) 充分数据复用 4×4 Tile**：把 M 维也扩展至 4，使 B 的数据也复用 4 次，总读骤降至 `0.25mnk + 0.25mnk =` **0.5mnk**——相比 (a) 整整缩减 **10 倍访存流量**！

### 2.3 三大核心体系结构洞察（Three Key Insights）

基于上述观察，ROLLER 提出了三条颠覆性洞察：
1. **数据流流水线抽象**：把算子看作在分层存储和并行执行单元间搬运处理数据块的流水线，目标是最大化流水线瓶颈级吞吐；
2. **硬件物理对齐极度压缩空间**：同时对齐内存事务长度、内存 Bank 与最小执行单元（Warp/TensorCore）的形状寥寥无几，不再需要无约束暴力搜索；
3. **对齐流水线性能高度可预测**：一旦保证对齐并消除各类隐蔽冲突，访存与计算吞吐均可直接由硬件物理规格推导或一次性微基准标定，无需针对每个候选配置上板测时！

---

## 第三章 核心抽象 rTile 与硬件对齐原则（§3.1）

### 3.1 系统全景与 rTile 数据结构

![论文 Figure 2 & Figure 3-4: ROLLER 系统全景与 rTile 结构](assets/paper_figs/fig2_system_overview.png)

![论文 Figure 3 & 4: rTile 数据结构及 MatMul 切片推导](assets/paper_figs/fig3_4_rtile_struct.png)

如图 2–4 所示，ROLLER 接收 index-based 张量表达式（如 `C = compute((M,N), lambda i,j: sum(A[i,k]*B[k,j]))`），并将其核心数据切片封装为 `rTile` 类。`rTile` 仅包含两个核心属性：`shape`（逻辑切分维度，如 `[i, j, k]`）与 `storage_padding`（物理存储填充步长），并能通过 `GetInputDataTiles()` 与 `GetOutputDataTiles()` 自动推导输入与输出张量切片（例如由 `[i, j, k]` 推出输入 `A[i, k]`、`B[k, j]` 及输出 `C[i, j]`）。

### 3.2 四大刚性对齐准则（Four Alignment Rules）

![论文 Figure 5: 内存事务对齐与 Bank Conflict-Free 填充示意](assets/paper_figs/fig5_alignment.png)

ROLLER 对所有候选 `rTile` 强制施加四条数学与物理对齐规则：

1. **硬件执行单元对齐（Alignment with Hardware Execution Unit）**：
   `rTile` 必须对齐底层硬件最小调度颗粒度。例如：NVIDIA GPU 上需是 **Warp 大小（32 线程）** 的整数倍；启用 TensorCore 时必须对齐 **`16×16×16`** 指令片元；在单 SM 内并行度需对齐 SM 上执行单元（Warp Scheduler）因子。
2. **内存事务对齐（Alignment with Memory Transaction, Fig 5a）**：
   每个输入输出 DataTile 的最内层连续维（Leading dimension）必须是硬件内存事务长度的整数倍（如 V100/K80 为 **32 Bytes = 8 个 float**，AMD MI50 为 **64 Bytes**）。配合缓存对齐分配，完全消除 Figure 1(a) 那样的空读浪费。
3. **内存 Bank 对齐与精确填充公式（Alignment with Memory Bank, Fig 5b）**：
   当一块前导维大小为 `N` 的下层 DataTile 存储在拥有 `B` 个 Bank（每个 Bank 宽 `L` 字节）的片上内存中，且被上层前导维大小为 `n` 的 Tile 按跨步读取时，ROLLER 在物理存储时沿 `N` 维自动注入精确填充大小：
   `pad = (BL − N mod (BL) + L · ⌈n / L⌉) mod (BL)`
   以图 5(b) 为例：下层存储 `[3, 4]` 跨 4 个 Bank（`B=4, L=1`），被上层 `[3, 1]`（`n=1`）按列读取。套入公式得 `pad = (4 − 4 mod 4 + 1·⌈1/1⌉) mod 4 = 1`，即在行尾加 1 格填充，使同一列元素精准错开分布到 Bank 0–3 中，从代数上彻底消灭读取冲突。
4. **张量形状带界对齐（Alignment with Tensor Shape）**：
   面对如 `N=1000` 这类无法被对齐块整除的维长 `Ni`，ROLLER 允许在共享内存层施加零填充，但为了控制算力空转比率，要求维度 `Si` 必须满足冗余计算阈值约束：
   `(Si − (Ni mod Si)) / Ni ≤ ε`
   其中 `ε` 为预设浪费率上界（如 0.25），超出则淘汰，确保不规则维度不会因过度填充而得不偿失。

### 3.3 增量枚举与 Data Reuse Score 公式

通过接口 `GetNextAlignedAxisSize(rTile T, Dev d)`，ROLLER 枚举满足上述规则的下一个合法维度扩张候选 `T'i`。为了决定沿着哪个轴扩大性价比最高，ROLLER 定义了 **Data Reuse Score**：
`Si = [ Q(T) − Q(T'i) ] / [ F(T'i) − F(T) ]`
其中 `Q(T)` 表示以粒度 `T` 执行整个算子带来的底层访存流量（`MemTraffic`），`F(T)` 表示所需的片上存储容量占用（`MemFootprint`）。`Si` 的物理含义极为直观：**每多消耗 1 字节宝贵的片上高速缓存，能够换取多少字节全局慢速显存流量的节省**！

---

## 第四章 构造算法、HAL 与实现架构（§3.2–§4）

### 4.1 三层流水线 rProgram 与 Scale-up-then-Scale-out 构造

![论文 Figure 6 & 7: rProgram 三层流水线模板与 MatMul 数据流](assets/paper_figs/fig6_7_rprogram_model.png)

![论文 Figure 8: ROLLER 单核 rProgram 递归构造算法伪代码](assets/paper_figs/fig8_algorithm.png)

如图 6 与图 7 所示，ROLLER 将算子表达为横跨 `L2 (Global) → L1 (Shared Memory) → L0 (Register)` 的 `rProgram`，由统一的 `Load`、`Compute`、`Store` 原语驱动。图 8 给出了整个系统最核心的 **Scale-up-then-Scale-out** 构造算法：

1. **Scale-up（单执行单元饱和，Fig 8 `EnlargeTile`）**：
   - 从最顶层存储 `L0`（寄存器）以初始对齐 `rTile` 出发；
   - 每次调用 `GetNextRTileShapes` 按 `DataReuseScore` 降序枚举扩张候选 `T'`；
   - 遇到两道物理硬边界之一时停止当前层扩张并切入下一更低存储层 `mem.Next()`：
     * **Line 13 容量墙**：`MemFootprint(T') > mem.Capacity()`（片上缓存/寄存器装不下）；
     * **Line 17 算力屋顶**：`MemPerf(T') > MaxComputePerf(T'.expr)`（访存供给速度已超越计算单元饱和屋顶，继续放大已无计算收益！）；
   - 抵达最底层 `L2` 后收集 `rProgram`，共收集前 **Top-K**（通常 5~20 个，默认 10 个）合法候选即退出。
2. **Scale-out（多核扩展）与特殊算子处理**：
   - **同构复制**：按最底层 `rTile` 均匀切分计算网格分发至全部 SM/CU，并**优先将沿归约轴（如 K 维）切分的分区留在同一执行单元上**，以复用高层内存里的部分和结果；
   - **小算子 rTile Shrinking**：当算子并行度不足以填满所有 SM 时，沿着 **Data Reuse Score 最小**的轴主动缩小 `rTile`（即牺牲一点局部复用换取多核并行）；
   - **不规则形状 Axis Fusion**：当输入含小质数维（如 `[17, 11, 3]`）时，安全合并相邻共同出现的轴为 `[561]`，并可贪心放宽 `ε` 直到构造出 K 个候选。

### 4.2 硬件抽象层（HAL）、微性能模型与现实工程权衡

![论文 Figure 9: ROLLER 硬件抽象层与微性能模型接口](assets/paper_figs/fig9_hal.png)

如图 9 所示，ROLLER 的 HAL 将加速器统一抽象为由 **TEU（rTile Execution Unit，GPU 上对应 1 个 Warp）** 和 **TEU Group（对应 Block）** 构成的多层存储计算体。配合两次分级 Profiling：
- **Micro-performance Profiler**：针对每种芯片架构和算子类型**一次性离线跑微基准**并缓存饱和峰值算力 `MaxComputePerf` 与各层带宽；`MemPerf(t)` 直接以总流量除以对应层带宽估算，几乎零开销。
- **Kernel Profiler（在 Top-K=10 内精选）**：由于生成的高级源码最终依赖闭源设备编译器（如 `nvcc`）转译机器码，`nvcc` 的隐式循环寄存器分配与调度优化无法在源码层完全预知（作者为此将 V100/K80 单线程寄存器预算从硬件上限 255 保守压低至 **96**，AMD MI50 压至 **70**，IPU 压至 **10**）。因此 ROLLER 对筛选出的前 **10 个** 优质 `rProgram` 并行上卡实测精选最优者——相比 Ansor 数千次串行搜索，代价微乎其微！

### 4.3 四大异构硬件 HAL 配置对比（§4）

| 硬件规格与 HAL 参数 | NVIDIA V100 (Volta) | NVIDIA K80 (Kepler) | AMD MI50 (ROCm Vega) | Graphcore IPU (GC200) |
| :--- | :--- | :--- | :--- | :--- |
| 计算核心与 TEU | 80 SMs, Warp=32 (4 sched/SM) | 13 SMs, Warp=32 (4 sched/SM) | Vega CUs, Wavefront=64 | 1216 核 MIMD 分布式 |
| HAL 三层存储映射 | L2(DRAM/L2) · L1(SMEM) · L0(Reg) | L2(DRAM/L2) · L1(SMEM) · L0(Reg) | Global · LDS · Reg | L2(全核远程SRAM) · L1(256KB) · L0 |
| 全局事务粒度 | 32 Bytes (8 float) | 32 Bytes (8 float) | 64 Bytes (16 float) | 分布式片上通信 |
| Bank 数与宽度 | 32 Banks × 4 Bytes | 32 Banks × **8 Bytes** | 32 Banks × 4 Bytes | 本地 SRAM Banks |
| L1 片上容量上限 | 48 KB / SM | 48 KB / SM | 64 KB / CU | 256 KB / Core |
| 经验寄存器上限 | **96** / thread (硬件 255) | **96** / thread (硬件 255) | **70** / thread | **10** / tile (保守安全值) |

---

## 第五章 实验评测结果深度拆解（§5）

论文从 **BERT-Large、ResNet、NASNet、LSTM**（默认 `batch=128`）抽取 **6 类共 119 个真实算子**（7 MatMul、44 Conv2D、23 DepthwiseConv、28 Element-wise、13 AvgPool、4 ReduceMean，Table 1 含 `M0–M2` 等代表性配置），与 TensorFlow (`CudaLib`: cuBLAS/cuDNN)、TVM (AutoTVM+XGBoost, 1000步) 和 Ansor (1000步) 全面对决。

### 5.1 V100 119 算子性能与编译耗时对比（Figure 10 & Figure 11）

![论文 Figure 10: NVIDIA V100 上全部 119 个算子执行时间对比](assets/paper_figs/fig10_v100_ops.png)

![论文 Figure 11: V100 单算子编译耗时对比](assets/paper_figs/fig11_compile_time.png)

- **执行性能（Fig 10）**：与高度手工优化的 `CudaLib` 相比，ROLLER 在 **81.5%** 的算子上性能差距在 10% 以内，甚至在 **59.7%** 的算子上反超（落后的主要集中于 cuDNN 采用 Winograd 数值变换的 3×3 卷积）；与 TVM 和 Ansor 相比，分别在 **72.3%** 和 **80.7%** 的算子上持平或更优。对于最耗时的大型算子（>5ms，最高达 343ms），ROLLER 平均比 TVM 快 **1.85×**、比 Ansor 快 **1.27×**！
- **编译速度（Fig 11）**：TVM 平均编译 **0.65 小时**（最高 **7.89 小时**），Ansor 平均 **0.66 小时**（最高 **2.17 小时**）；而 **ROLLER-top1 平均仅需 0.43 秒**（绝大部分在 1 秒内，提速超 **3 个数量级**），即使加上 top-10 并行编译精选，平均也仅 **13.3 秒**（最慢 43 秒）。

### 5.2 Batch 扩展性、TensorCore、小算子与微性能模型验证（Fig 12–18）

![论文 Figure 12 & 13: BERT MatMul 与 ResNet Conv2D Batch 扩展性](assets/paper_figs/fig12_13_scaling.png)

![论文 Figure 15 & 16: TensorCore 与小算子 rTile Shrinking 性能](assets/paper_figs/fig15_16_tc_small.png)

![论文 Figure 17 & 18: 不规则形状优化与微性能模型实测拟合](assets/paper_figs/fig18_micro_perf.png)

- **规模扩展性（Fig 12–13）**：在 BERT MatMul 上随 M 从 512 扩至 16K，ROLLER 线性缩放并紧咬 cuBLAS，比不稳定的 TVM 平均快 **11.2×**（最高 **36.1×**）；在 ResNet Conv2D 上平均比 Ansor 快 **1.25×**、比 TVM 快 **1.54×**（Ansor 在 `batch > 2048` 后无法搜出合法内核）。
- **TensorCore 与小算子/不规则形状（Fig 15–17）**：TensorCore MatMul 距手工汇编 cuBLAS 差距在 **43% 以内**（TVM 在 3/4 算子上即使调 10,000 步也失败）。对于并行度不足的小算子，开启 **rTile Shrinking**（`Roller-S` vs `Roller-O`）平均提速 **2.3×**、比 TVM 快 **6.6×**（但仍慢于 Ansor 约 50%）；对于不规则形状，**Axis Fusion**（`Roller-F`）带来 **1.5×** 平均提速。
- **微性能模型验证（Fig 18）**：在跨越每块线程数 `T=32~1024` 与块数 `B=10~2560` 的大范围扫描中，模型预测的 DRAM、SRAM 与 Compute 吞吐曲线在饱和区与实测曲线**高度重合**，直接印证了“对齐流水线性能高度可预测”的核心论点。

### 5.3 硬件利用率（Table 2）、对齐消融（Table 3）与端到端模型（Table 4）

![依据 Table 2 & 3 原文绘制：饱和层硬件利用率分布与增量消融](assets/custom_figs/custom_ablation_util.png)

![依据 Table 4 原文绘制：端到端四模型 V100 编译耗时与推理延迟](assets/custom_figs/custom_e2e_table4.png)

- **Table 2（硬件利用率）**：119 个算子在饱和层中，**78 个（66%）达到 90–100%** 理论硬件极限，**84%（100/119）超过 80%**；低于 80% 的少数案例全是并行度不足的小算子。
- **Table 3（对齐消融）**：从无优化 Baseline 出发逐步开启规则：Baseline (**1.00×**) → `+MemAlign` (**1.42×**) → `+EUAlign` (**1.88×**) → `+ShapeAlign` (**1.92×**) → `+BankAlign` (**1.94×**)。
- **Table 4（端到端四模型 V100）**：
  - **BERT-Large**：TF 5,186ms / TF-XLA OOM / TF-TRT N/A / TVM 46,847ms (30.9h) / Rammer+Ansor 5,466ms / **Rammer+Roller 4,850ms (仅 371s)**；
  - **ResNet**：TF 131ms / TF-XLA 112ms / Ansor 122ms (33.4h) / **Rammer+Roller 142ms (352s)**；
  - **NASNet**：TF 1,041ms / TF-TRT 883ms / Ansor 927ms (**41.8h 仅完成 32%**) / **Rammer+Roller 1,005ms (668s)**；
  - **LSTM**：TF 141ms / TF-TRT 31ms / Ansor 84ms (11.3h) / Rammer+Ansor 48ms / **Rammer+Roller 20ms (298s)**。

### 5.4 跨平台泛化：K80、AMD MI50 与 Graphcore IPU（Table 5–6 & Fig 19）

![论文 Figure 19: Graphcore IPU 性能对比](assets/paper_figs/fig19_ipu.png)

- **NVIDIA K80 (Table 5)**：全量超越 CudaLib / TVM / Ansor 的算子占比分别达 **82.4% / 65.5% / 71.4%**，top-1 编译均值仅 **5.24 ms**，top-10 仅 **12.3 秒**。
- **AMD ROCm MI50 (Table 6)**：超越官方 RocLib 比例高达 **73.1%**（top-1 仅 **0.24s**，top-10 仅 **7.69s**）。
- **Graphcore IPU (Fig 19)**：在全部测试 MatMul/Conv2D 算子上全胜官方 PopART 库，**平均提速 3.1×、最高达 9.2×**，且平均比魔改版 Ansor 快 2.9%！

---

## 第六章 局限性、相关工作与批判性思考（§6–§8）

### 6.1 论文自我剖析的四大边界（§6）

1. **受制于 `nvcc` 等高级设备编译器**：无法掌控隐式寄存器分配，迫使寄存器上限从 255 压到 96；未来计划直接生成底层汇编（如 NVIDIA PTX）。
2. **部分非透明设备硬件参数**：移动 GPU 等往往隐瞒内存事务与 Bank 细节，未来需结合微基准探测工具（如 Romou）自动反推 HAL 参数。
3. **同构对称假设在 NUMA 架构下失效**：在非统一内存访问（NUMA）硬件上，相同 `rTile` 在不同节点的局部性访存差异极大，会破坏微模型精度。
4. **稀疏算子破坏同构均衡假设**：不同稀疏 Tile 的非零元计算密度不同，需由更上层的稀疏编译器（如 SparTA）协同解决。

### 6.2 相关工作四维定位（§7）

- **ML 搜索编译器（TVM / AutoTVM / FlexTensor / Ansor）**：性能强但调优耗时数小时至数天；ROLLER 构造成本降低超 3 个数量级。
- **多面体编译（Tiramisu / AKG / Tensor Comprehensions）**：整数规划求解慢，且极难刻画 Bank、Warp、TensorCore 等非欧几何硬件特征。
- **块级抽象与 IR（Triton / TPPs / MLIR / TensorIR）**：Triton 需程序员手动指定块大小和调度——ROLLER 恰能为其提供自动平铺大脑；`rTile` 可直接嵌入 TensorIR/MLIR。
- **图级调度与模板库（XLA / Rammer / CUTLASS）**：ROLLER 与 Rammer 天然正交互补，将 `rTile` 作为高效率 `rTask` 注入运行时。

---

## 第七章 与《并行计算》L01–L07 课程知识的七大深度关联（核心评分项）

![自绘全景图谱：课程 L01–L07 × 个人基础 × ROLLER 全景映射](assets/custom_figs/custom_l01_l07_map.png)

对照《L01 Page 6 大作业评分标准》（要求“至少有两处细节与课程知识点关联”），本报告构建了覆盖 **L01–L07 全部七讲** 的系统化知识映射：

### 7.1 【关联一 · 核心王牌】L06-02 层次化 Roofline 模型与 Scale-up 终止条件

![自绘 NVIDIA V100 层次化 Roofline 模型与演进路径图](assets/custom_figs/custom_hierarchical_roofline.png)

1. **层次化存储屋顶（L06-02 P25–29）**：L06-02 详细讲解了处理器存在 Registers → SMEM (~13.8 TB/s) → L2 (~3.1 TB/s) → DRAM (900 GB/s) 的多条斜坡屋顶，而 ROLLER 正是通过 `rProgram` 在 L0→L1→L2 三层存储上各自构造匹配对应带宽与容量的 `rTile`。
2. **Capacity Wall & Machine Balance（L06-02 P07, P41）精确对应 Figure 8 Line 13 & Line 17**：
   - L06-02 P41 讲授“数据超出缓存容量时会发生 Capacity Miss 导致性能陡降”，对应 Fig 8 Line 13：`if MemFootprint(T') > mem.Capacity()` 即切换下一层；
   - L06-02 P07 定义了芯片平衡拐点 `AI* = P_peak / B_peak`（V100 FP32 为 `15.7T / 900GB/s = 17.4 FLOP/B`），恰好对应 Fig 8 Line 17：`if MemPerf(T') > MaxComputePerf(T'.expr)`——一旦访存速度追上算力屋顶即止步下沉，而 `DataReuseScore` 则是图上最陡峭的边际爬坡梯度！

### 7.2 【关联二】L05-01 & L05-02 CUDA 存储层级、合并访存与 Bank Conflict

- **L05-01 内存合并 (`MemAlign`)**：保证最内层维度为 32B/64B 事务长度整数倍，Table 3 实证仅此项即贡献 **1.42×** 加速；
- **L05-01 SIMT Warp (`EUAlign`)**：强制块内线程为 32/64 整数倍并对齐 TensorCore `16×16×16`，贡献累计 **1.88×** 跃升；
- **L05-02 Bank 冲突消除**：个人笔记 `02-Bank-Conflict.md` 与 `code/rtile_gemm.cu` 中针对 V100 使用 `+1` 填充；ROLLER 将其升华为通用代数式 `(BL − N mod (BL) + L⌈n/L⌉) mod (BL)`，借由 TVM `storage_align` 自动覆盖 V100 (`L=4B`) 乃至 K80 (`L=8B`)！

### 7.3 【关联三】L06-01 性能可扩展性定律、并行效率与 BSP 超步模型

1. **强弱可扩展性与 Fig 12–13 / Fig 16**：L06-01 P48–59 剖析了 Amdahl 强扩展与 Gustafson 弱扩展。当问题规模扩大（Fig 12–13 M=512~16K）时，ROLLER 呈理想线性缩放；而面对小算子并行度不足受 Amdahl 串行/核心闲置约束时（Fig 16），ROLLER 用 Shrinking 主动切出更多并发 Block 提速 **2.3×**。
2. **并行效率 `E(p)` 与 Table 2**：L06-01 P30 强调处理器利用率度量；ROLLER Table 2 验证了 66% 算子效率达 90–100%，84% 超 80%。
3. **BSP 超步模型（L06-01 P89–100）**：BSP 将并行拆解为“本地计算 `w` → 通信 `g·h` → 屏障同步 `l`”的迭代超步（`Tp = w + g·h + l`）。这与 GPU `rProgram` 内层 K 循环的 `Load(L2→L1)` → `__syncthreads()` → `Compute(L0)` → `__syncthreads()` 在结构上完全同构！

### 7.4 【关联四】L07-01 性能评估与模拟（分析模型 vs 周期模拟器）

L07-01 P29–31 深刻指出：传统周期级全系统模拟器（如 gem5）虽然极其缓慢，误差却仍可能超过 40%；**“规范和抽象误差并不意味着不准确——只要我们最希望观察的现象（如排序趋势）是正确的就可以。”** ROLLER 正是这一工程哲学的极致体现：它用微秒级解析微模型替代昂贵上卡测试，虽然在 T=32 未饱和区有轻微偏差（Fig 18），但足以把真正极致的内核稳定排入 **Top-10**，最后只需极少量开销（13.3s）上卡精选即大功告成。

### 7.5 【关联五 & 六】L03/L04 划分与负载均衡，及 L01/L07-02 OpenMP 对比

- **L03 Blocked + Interleaved 协同**：外层 SM/Block 分区用 Blocked 保证连续输出块局部性，内层 256 线程加载输入 B 时用 Interleaved 保证 32 线程跨步 1 合并访问；
- **L04 负载均衡与局部性**：Scale-out 把归约轴优先留在一个执行单元内避免跨核通信，小算子 Shrinking 解决核心饥饿；
- **L01“FAST != EFFICIENT”与 L07-02 OpenMP 对比**：CPU OpenMP 多核依赖硬件缓存一致性，易产生 False Sharing（伪共享）且受制于 NUMA 局部性（L06-02 P31 / L07-02 P33–37）；GPU 通过程序员/编译器显式管理的 Shared Memory + rTile 对齐省去了庞大的一致性硬件面积，而 ROLLER §6 也恰因未建模 NUMA 而在非对称体系下失效！

### 7.6 正面系统解答课件 L05-02 Page 87 矩阵乘法遗留考问

课件 L05-02 Page 79–86 给出了基础矩阵乘原型与启动配置 `dim3 threads(width, width); dim3 blocks(1, 1);`，并在 **Page 87** 提出经典思考题：**“矩阵乘法：以上实现中，主要性能问题是什么？主要限制是什么？”** 结合课程与 ROLLER 剖析如下：

1. **主要性能问题（Performance Bottlenecks）**：
   - **极低的运算强度（Bandwidth-Bound）**：每做 1 次乘加（2 FLOP）需从全局显存读取 2 个 float（8 Bytes），无任何共享内存或寄存器片上复用，`AI = 0.25 FLOP/Byte` 远低于 V100 拐点 17.4，计算单元绝大部分时间在等 DRAM 数据，访存总读取高达 `2·width³`（Fig 1a 型带宽浪费）。
   - **缺乏块级复用与指令级并行**：内层循环每次依赖累加同一 `pValue` 标量，指令流存在数据依赖链且极度缺乏跨元素隐藏延迟。
2. **主要限制（Architectural Limitations）**：
   - **单 Block 线程硬件上限崩溃**：硬件规定每 Block 最多 1024 线程。`dim3 threads(width, width)` 在 `width = 32` 时即达到 `32×32 = 1024` 极限；**只要 `width ≥ 33`，Kernel 启动直接报 `cudaErrorInvalidConfiguration` 崩溃**！
   - **算力严重闲置（Load Imbalance）**：`blocks(1, 1)` 只启动了 1 个 Block，导致全卡 **80 个 SM 中只有 1 个在工作**，其余 79 个完全挂机，硬件利用率不足 **1.25%**！
3. **ROLLER 范式与工程解决之道（已实现于 `code/rtile_gemm.cu`）**：
   通过 Grid 二维分块铺满全卡 80 SM 解除规模与核心数限制；通过 L1 (`128×128×8`) 共享内存协同搬运与精确 Bank Padding + L0 (`8×8`) 寄存器外积累加，将 `AI` 拉升 **128 倍至 32.0 FLOP/Byte**，彻底越过 V100 拐点进入算力平台区！

---

## 第八章 个人实践代码复现与实验结果总结

### 8.1 `code/micro_perf_model.py` 实测复现（论文 Table 1 真实算子尺寸）

在本地复现 ROLLER §3.1–§3.3 构造算法与微性能模型，针对论文 Table 1 中典型 MatMul 尺寸进行毫秒级构建仿真结果如下：

| 测试算子与配置 | 物理剪枝后合法候选数 | Top-1 构造配置 (L1 / L0 / Th) | Bank Padding & SMEM | L06-02 Roofline (AI & 瓶颈) | Scale-out 波次与说明 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Table 1 - M0** `(65536, 1024, 2)` | 147 | `(256×256×2)` / `(8×8)` / 1024 | padA=31, padB=8 (35.1KB) | AI=64.0 (Compute-Bound) | 1024 Blocks, 12.8 Waves (98.5% 效), 0% 浪费 |
| **Table 1 - M1** `(128, 1000, 4032)` | 360 | `(32×64×32)` / `(8×8)` / 32 | padA=1, padB=8 (13.1KB) | AI=10.42 (Compute-Bound) | 64 Blocks (0.8 Waves), N=1000 仅 2.4% 冗余 |
| **Table 1 - M2** `(65536, 4096, 1024)` | 433 | `(256×256×8)` / `(8×8)` / 1024 | padA=25, padB=8 (41.3KB) | AI=64.0 (Compute-Bound) | 4096 Blocks (51.2 Waves, 98.5% 效), 0% 冗余 |
| **基准测试** `(1024, 1024, 1024)` | 433 | `(32×256×32)` / `(8×8)` / 128 | padA=1, padB=8 (37.1KB) | AI=14.22~21.3 (Compute-Bound) | 128 Blocks (1.6 Waves), Top-2 即达 AI=21.3 |
| **小矩阵测试** `(256, 256, 256)` | 433 | `(32×32×32)` / `(4×4)` / 64 | padA=1, padB=4 (8.6KB) | AI=8.00 (DRAM-Bound) | **自动 Shrinking** 切出 64 Blocks 挽救 SM! |

### 8.2 总结与个人工程感悟

本次大作业让我从“一个能照着教程调参写通单个 GEMM 的初学者”，真正完成了一次系统化跃迁：通过亲手打通 **“L06-02 Roofline 理论瓶颈诊断 → L05-01/02 CUDA 对齐与 Bank 消除 → ROLLER §3.2 递归构造算法复现 → L07-01 轻量分析评估权衡”**，我不仅完全透彻理解了这篇 CCF-A 顶会论文，更为我接下来的年度主项目（《面向单卡 LLM 推理的 CUDA 算子优化与低精度评测系统》）奠定了坚实无比的编译器与体系结构理论根基。

---

## 参考文献 (References)

1. Hongyu Zhu, Ruofan Wu, Yijia Diao, et al. *ROLLER: Fast and Efficient Tensor Compilation for Deep Learning.* USENIX OSDI 2022, pp. 233–248.
2. Lianmin Zheng, Chengfan Jia, Minmin Sun, et al. *Ansor: Generating High-Performance Tensor Programs for Deep Learning.* USENIX OSDI 2020, pp. 863–879.
3. Lingxiao Ma, Zhiqiang Xie, Zhi Yang, et al. *Rammer: Enabling Holistic Deep Learning Compiler Optimizations with rTasks.* USENIX OSDI 2020, pp. 881–897.
4. Samuel Williams, Andrew Waterman, David Patterson. *Roofline: An Insightful Visual Performance Model for Multicore Architectures.* CACM, 2009. (对应课件 L06-02)
5. 中国科学院计算技术研究所：《并行计算》研究生课程课件 L01–L07 (2026 学年秋季学期).
6. 个人项目与笔记：`https://github.com/fakerUNcode/mlsys-learning-lab` 及 `D:\office-tools\jianguoyun\CS\Artificial Intellegence\Infra Introduction.md`.
"""


def inline_md(text: str) -> str:
    """稳健处理行内粗体、斜体、行内代码与转义，彻底消灭原始 ** 或 ` 残留"""
    # 先用占位符保护行内 code
    codes = []
    def _save_code(m):
        codes.append(html.escape(m.group(1)))
        return f"@@CODE{len(codes)-1}@@"
    text = re.sub(r"`([^`]+)`", _save_code, text)
    text = html.escape(text)
    # 粗体 **...**
    text = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", text)
    # 斜体 *...*
    text = re.sub(r"\*([^*]+)\*", r"<em>\1</em>", text)
    # 还原 code
    for idx, c in enumerate(codes):
        text = text.replace(f"@@CODE{idx}@@", f"<code>{c}</code>")
    return text


def md_to_html(md_text: str) -> str:
    lines = md_text.split("\n")
    out = []
    in_code = False
    code_buf = []
    in_table = False
    table_header_done = False
    list_type = None  # 'ul' or 'ol'

    def close_list():
        nonlocal list_type
        if list_type:
            out.append(f"</{list_type}>")
            list_type = None

    def close_table():
        nonlocal in_table, table_header_done
        if in_table:
            out.append("</tbody></table>")
            in_table = False
            table_header_done = False

    for raw in lines:
        line = raw.rstrip()

        # 代码块
        if line.startswith("```"):
            close_list()
            close_table()
            if in_code:
                out.append(f"<pre><code>{html.escape(chr(10).join(code_buf))}</code></pre>")
                code_buf = []
                in_code = False
            else:
                in_code = True
                code_buf = []
            continue
        if in_code:
            code_buf.append(raw)
            continue

        # 图片 ![caption](path)
        m_img = re.match(r"^!\[(.*?)\]\((.*?)\)$", line.strip())
        if m_img:
            close_list()
            close_table()
            cap, src = m_img.group(1), m_img.group(2)
            out.append(f"<figure class='fig-box'><img src='{html.escape(src)}' alt='{html.escape(cap)}'/><figcaption>{html.escape(cap)}</figcaption></figure>")
            continue

        # 表格
        if line.startswith("| "):
            close_list()
            cells = [c.strip() for c in line.split("|")[1:-1]]
            if all(set(c) <= set("-: ") for c in cells):
                continue
            if not in_table:
                in_table = True
                table_header_done = True
                ths = "".join([f"<th>{inline_md(c)}</th>" for c in cells])
                out.append(f"<table><thead><tr>{ths}</tr></thead><tbody>")
            else:
                tds = "".join([f"<td>{inline_md(c)}</td>" for c in cells])
                out.append(f"<tr>{tds}</tr>")
            continue
        else:
            close_table()

        # 标题
        if line.startswith("# "):
            close_list(); out.append(f"<h1>{inline_md(line[2:])}</h1>"); continue
        if line.startswith("## "):
            close_list(); out.append(f"<h2>{inline_md(line[3:])}</h2>"); continue
        if line.startswith("### "):
            close_list(); out.append(f"<h3>{inline_md(line[4:])}</h3>"); continue
        if line.startswith("#### "):
            close_list(); out.append(f"<h4>{inline_md(line[5:])}</h4>"); continue

        # 分割线
        if line.strip() == "---":
            close_list(); out.append("<hr/>"); continue

        # 引用块
        if line.startswith("> "):
            close_list(); out.append(f"<blockquote>{inline_md(line[2:])}</blockquote>"); continue

        # 有序/无序列表 (含缩进子列表)
        m_ul = re.match(r"^(\s*)[-*]\s+(.*)$", line)
        m_ol = re.match(r"^(\s*)\d+\.\s+(.*)$", line)
        if m_ul:
            if list_type != "ul":
                close_list()
                list_type = "ul"
                out.append("<ul>")
            out.append(f"<li>{inline_md(m_ul.group(2))}</li>")
            continue
        if m_ol:
            if list_type != "ol":
                close_list()
                list_type = "ol"
                out.append("<ol>")
            out.append(f"<li>{inline_md(m_ol.group(2))}</li>")
            continue

        if not line.strip():
            close_list()
            continue

        close_list()
        out.append(f"<p>{inline_md(line)}</p>")

    close_list()
    close_table()
    return "\n".join(out)


def build_all():
    md_name = "大作业_论文精读报告_中科院计算所_并行计算.md"
    html_name = "大作业_论文精读报告_中科院计算所_并行计算.html"
    pdf_name = "大作业_论文精读报告_中科院计算所_并行计算.pdf"

    md_path = os.path.join(BASE_DIR, md_name)
    html_path = os.path.join(BASE_DIR, html_name)
    pdf_path = os.path.join(BASE_DIR, pdf_name)

    with open(md_path, "w", encoding="utf-8") as f:
        f.write(REPORT_MD.strip() + "\n")
    print(f"Markdown 写入完成: {md_path} ({os.path.getsize(md_path):,} bytes)")

    body_html = md_to_html(REPORT_MD)
    full_html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>中国科学院计算技术研究所 · 《并行计算》期末大作业技术报告</title>
<style>
  @page {{
    size: A4;
    margin: 18mm 16mm 18mm 16mm;
  }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
  body {{
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    color: #1e293b; line-height: 1.68; font-size: 13.5px; background: #ffffff;
    max-width: 960px; margin: 0 auto; padding: 12px 16px;
  }}
  h1 {{
    font-size: 23px; color: #1b365d; text-align: center;
    border-bottom: 2.5px solid #1b365d; padding-bottom: 10px; margin: 6px 0 6px 0;
  }}
  h2 {{
    font-size: 17px; color: #0d9488; border-bottom: 1px solid #cbd5e1;
    padding-bottom: 5px; margin: 22px 0 12px 0; page-break-after: avoid;
  }}
  body > h2:first-of-type {{ text-align: center; border-bottom: none; margin-top: 0; margin-bottom: 18px; }}
  h3 {{
    font-size: 15px; color: #1b365d; border-left: 4px solid #0d9488;
    padding-left: 10px; margin: 18px 0 8px 0; page-break-after: avoid;
  }}
  h4 {{ font-size: 14px; color: #2563eb; margin: 14px 0 6px 0; page-break-after: avoid; }}
  p {{ margin: 7px 0; text-align: justify; }}
  ul, ol {{ margin: 6px 0 10px 0; padding-left: 22px; }}
  li {{ margin: 4px 0; }}
  hr {{ border: none; border-top: 1px solid #cbd5e1; margin: 16px 0; }}
  blockquote {{
    background: #f0fdfa; border-left: 4px solid #0d9488;
    margin: 10px 0; padding: 9px 14px; color: #0f766e; border-radius: 0 6px 6px 0;
  }}
  table {{
    width: 100%; border-collapse: collapse; margin: 12px 0; font-size: 12.2px;
    page-break-inside: avoid;
  }}
  th {{
    background: #1b365d; color: #ffffff; font-weight: 700;
    padding: 8px 9px; text-align: left; border: 1px solid #cbd5e1;
  }}
  td {{ padding: 7px 9px; border: 1px solid #cbd5e1; vertical-align: top; }}
  tr:nth-child(even) td {{ background: #f8fafc; }}
  pre {{
    background: #0f172a; color: #e2e8f0; padding: 11px 14px; border-radius: 6px;
    font-family: Consolas, "Courier New", monospace; font-size: 12px; line-height: 1.48;
    white-space: pre-wrap; page-break-inside: avoid;
  }}
  code {{
    font-family: Consolas, "Courier New", monospace;
    background: #f1f5f9; color: #0f172a; padding: 1.5px 5px; border-radius: 4px; font-size: 12.5px;
  }}
  pre code {{ background: transparent; color: #e2e8f0; padding: 0; }}
  .fig-box {{
    margin: 14px auto; text-align: center; page-break-inside: avoid;
    border: 1px solid #e2e8f0; border-radius: 8px; padding: 8px; background: #ffffff;
  }}
  .fig-box img {{ max-width: 96%; max-height: 330px; object-fit: contain; }}
  .fig-box figcaption {{ font-size: 11.5px; color: #475569; margin-top: 6px; font-weight: 600; }}
</style>
</head>
<body>
{body_html}
</body>
</html>
"""
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(full_html)
    print(f"HTML 写入完成: {html_path} ({os.path.getsize(html_path):,} bytes)")

    abs_html = os.path.abspath(html_path).replace("\\", "/")
    abs_pdf = os.path.abspath(pdf_path)
    cmd = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "--headless", "--disable-gpu", "--allow-file-access-from-files", "--no-pdf-header-footer",
        f"--print-to-pdf={abs_pdf}", f"file:///{abs_html}"
    ]
    res = subprocess.run(cmd, capture_output=True)
    if not os.path.exists(abs_pdf) or os.path.getsize(abs_pdf) == 0:
        raise RuntimeError(f"Edge PDF export failed: {res.stderr.decode('utf-8', errors='ignore')}")
    print(f"PDF 报告导出成功: {abs_pdf} ({os.path.getsize(abs_pdf):,} bytes)")

    docs_dir = os.path.join(BASE_DIR, "docs")
    for fn in [md_name, html_name, pdf_name]:
        shutil.copy2(os.path.join(BASE_DIR, fn), os.path.join(docs_dir, fn))
    print("已同步最新报告 MD / HTML / PDF 到 docs/ 目录")


if __name__ == "__main__":
    build_all()
