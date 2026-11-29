# 中国科学院计算技术研究所 · 《并行计算》期末大作业提交全景目录
## 论文精读、层次化 Roofline 建模与硬件对齐算子构造

---

### 一、 选题方向与个人基础契合论证

- **课程名称**：《并行计算》（Parallel Computing · 覆盖更新后 **L01–L07** 全部课件）
- **开课单位**：中国科学院计算技术研究所 / 中国科学院大学
- **最契合用户的课程方向**：**“GPU 数据并行 + 层次化 Roofline 性能建模 + 张量算子（GEMM）硬件对齐构造式编译”**
- **精读顶会论文**：*ROLLER: Fast and Efficient Tensor Compilation for Deep Learning*，发表于 **USENIX OSDI 2022**（CCF-A 类操作系统顶级学术会议，pp. 233–248，原版论文已归档于 `docs/osdi22-zhu_ROLLER.pdf`）
- **严格基于个人基础边界**：
  - 工程项目：`https://github.com/fakerUNcode/mlsys-learning-lab`（CUDA 算子至 GEMM 章节）与 `D:\office-tools\jianguoyun\CS\Artificial Intellegence\Infra Introduction.md`（熟悉 C++/CUDA、矩阵乘 Tiling、Bank 冲突与推理带宽分析；严格不预设尚未掌握的 Transformer/Attention 前向细节）；
  - 理论衔接：无缝贯通新增的 **L06-01（三大定律与 BSP 超步）**、**L06-02（层次化 Roofline 模型）**、**L07-01（分析模型 vs 模拟器权衡）** 与 **L07-02（OpenMP 共享内存对比）**，全篇共建立 **7 处深入课程关联**（远超 L01 P6“至少两处关联”要求）。

---

### 二、 提交成果文件索引

所有成果均已同步存放于工作区根目录 `D:\workspace\pc\` 与 `D:\workspace\pc\docs\`：

| 文件名称 | 格式与规格 | 核心亮点与更新说明 |
| :--- | :--- | :--- |
| **`大作业_论文精读_ROLLER_OSDI2022.pptx`** | 16:9 多版式 PPTX (**58 页**, 2.5MB) | 7 种版式交替（封面/过渡/目录/图文分栏/大图/原生表格/代码对比），内嵌 14 张论文原图 + 4 张定制高清学术图 |
| **`大作业_论文精读_ROLLER_OSDI2022.pdf`** | 高保真演讲 PDF (**58 页**, 3.9MB) | 对标 `范例/` 规范，无公式代码泄漏、无文字溢出、支持跨平台展示 |
| **`大作业_论文精读_ROLLER_OSDI2022.html`** | 交互式网页幻灯片 | 支持浏览器全屏展示 |
| **`大作业_论文精读报告_中科院计算所_并行计算.md`** | 完整学术技术报告 | 100% 忠于 OSDI '22 原文数据（15 位作者、Table 1–6、Fig 1–19），含 L01–L07 七大关联与 L05-02 P87 解答 |
| **`大作业_论文精读报告_中科院计算所_并行计算.pdf`** | 印刷级学术 PDF (**3.4MB**) | 修复全量图文排版，内嵌高清原图与自定义学术图表 |
| **`code/rtile_gemm.cu`** | CUDA C++ 对照实验源码 | 含随机初始化抽样校验、L05-02 P86 单 Block 诊断与三代 GEMM 内核演进 |
| **`code/micro_perf_model.py`** | Python ROLLER 算法复现 | 精确复现 `rTile`、Bank Padding 公式、`DataReuseScore`、Scale-up/out 与 `rTile Shrinking` |
| **`docs/保姆级学习文档_从零看懂并行计算与ROLLER.md`** | 配套 ELI5 学习手册 | 已同步更新 L01–L07 知识映射、58 页 PPT 对应关系与新版仿真解读 |
| **`assets/paper_figs/` & `assets/custom_figs/`** | 18 张高清学术视觉资产 | 裁剪自 `osdi22-zhu_ROLLER.pdf` 的 14 张原图 + 4 张 300-DPI 自绘图表 |

---

### 三、 课程 L01–L07 × ROLLER 核心知识映射

- **L01 课程导论**：`FAST != EFFICIENT` → Table 2 检查 119 个算子饱和层利用率（**66% 达 90–100%，84% > 80%**）；
- **L02 & L06-02 层次化 Roofline**：Machine Balance 拐点与 Capacity Miss → **Figure 8 Line 13 容量墙 & Line 17 算力屋顶截断**；
- **L03 编程模型**：Blocked + Interleaved 协同划分 → 块级输出与 Warp 内交错合并加载；
- **L04-01/02 负载均衡与局部性**：Scale-out 归约轴同核复用 + 小算子 **rTile Shrinking (Fig 16 提速 2.3×)**；
- **L05-01/02 CUDA 编程**：四大对齐规则 + **Bank Padding 精确公式** + 正面解答 **L05-02 P87 矩阵乘法考问**；
- **L06-01 性能定律与 BSP**：Fig 12–13 强弱扩展性 + GPU 内核 `Load → __syncthreads() → Compute` 的 **BSP 超步** 同构映射；
- **L07-01/02 评估模拟与 OpenMP**：微性能模型保排序进 Top-10（L07-01 P31）+ 对比 CPU 一致性/NUMA 边界（§6）。

---

### 四、 验证与复现指令

```bash
# 1. 运行 ROLLER 算法与微性能模型仿真（无需 GPU）
cd D:\workspace\pc
python code/micro_perf_model.py

# 2. 编译与运行 CUDA 三代 GEMM 对照核函数（需 NVIDIA GPU）
nvcc -O3 -std=c++17 code/rtile_gemm.cu -o rtile_gemm
./rtile_gemm
```
