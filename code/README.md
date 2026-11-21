# 中国科学院计算技术研究所 · 《并行计算》期末大作业
## 实验源码与 ROLLER 算法复现套件说明

本目录包含本大作业论文精读（USENIX OSDI 2022 *ROLLER: Fast and Efficient Tensor Compilation for Deep Learning*）配套的可验证源码与算法复现套件，直接串联了个人项目 `mlsys-learning-lab`、[`Infra Introduction.md`](file:///D:/office-tools/jianguoyun/CS/Artificial%20Intellegence/Infra%20Introduction.md) 与中科院计算所《并行计算》**L01–L07** 核心理论。

---

### 文件结构

1. **`rtile_gemm.cu`**：
   - **内容**：完整的 CUDA C++ GEMM 三代演进与对照基准程序，采用随机浮点初始化与抽样绝对误差校验 (`MaxErr`)。
   - **对照三部曲**：
     - **Kernel 1 (`naiveGemmKernel`)**：对应课件 L05-02 P79，单线程点积，DRAM `AI = 0.25 FLOP/Byte`，并内置对 L05-02 P86 `<<<dim3(1,1), dim3(width,width)>>>` 单 Block 1024 线程上限与仅占 1 SM 限制的诊断输出；
     - **Kernel 2 (`tiledGemmKernel<16>`)**：对应个人笔记 `gemm_tiled.cu`，16×16 共享内存分块协作搬运与 `__syncthreads()`，DRAM 访存缩减 16×（`AI = 4.0 FLOP/Byte`）；
     - **Kernel 3 (`rtileGemmKernel<128, 128, 8, 8, 8>`)**：对应 OSDI '22 ROLLER 硬件对齐 rTile 内核，L1 级 `128×128×8` 对齐 32B/128B 事务并注入精确 Bank Padding（`AI = 32.0 FLOP/Byte` 跨越 V100 拐点 17.4），L0 级每线程维护 `8×8` 私有寄存器外积矩阵。
   - **编译与运行**（在具备 NVIDIA GPU 与 `nvcc` 环境下）：
     ```bash
     nvcc -O3 -std=c++17 rtile_gemm.cu -o rtile_gemm
     ./rtile_gemm
     ```

2. **`micro_perf_model.py`**：
   - **内容**：纯 Python 忠实复现 OSDI '22 ROLLER §3.1–§3.3 与 Figure 8 核心构造算法与微性能模型。
   - **核心机制**：
     - 内置论文 §4 实测设备规格（NVIDIA V100 / K80、AMD MI50），包含 V100/K80 **96 寄存器/线程**经验上限、K80 **8B Bank 宽**、MI50 **64B 事务**与 **70 寄存器上限**；
     - 实现论文精确 Bank Padding 公式 `(BL - N % (BL) + L * ceil(n / L)) % (BL)` 与带界形状填充 `ε`；
     - 实现 `DataReuseScore` 与 L0→L1 递归构造、SM 波次效率及小算子 `rTile Shrinking`；
     - 对论文 Table 1 的 `M0 (65536×1024×2)`、`M1 (128×1000×4032)`、`M2 (65536×4096×1024)`、`1024×1024×1024` 与小矩阵 `256×256×256` 进行秒级构造与 Top-5 排名。
   - **运行方式**（无需 GPU，任意 Python 3 环境直接运行）：
     ```bash
     python code/micro_perf_model.py
     ```
