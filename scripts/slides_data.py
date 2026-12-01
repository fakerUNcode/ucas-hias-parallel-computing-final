# -*- coding: utf-8 -*-
"""
scripts/slides_data.py
UCAS HIAS · 《并行计算》（L01–L07）期末大作业
论文精读：USENIX OSDI 2022 (CCF-A)
《ROLLER: Fast and Efficient Tensor Compilation for Deep Learning》

58 页逐节逐段精读演示文稿结构化数据（遵循 DESIGN.md + tech-orator 规范）：
- 保留“结合论文原文片段慢慢讲解”的精读体例，完整涵盖动机、发现、贡献、背景、相关工作、核心机制、实现、评测与批判评价；
- 立足已掌握个人工程实践（mlsys-learning-lab 至 GEMM 章节）并贯通课程 L01–L07 全部七讲；
- 去 AI 味克制学术语气，嵌入可点击 GitHub 仓库链接便于老师审阅。
"""

REPO_URL = "https://github.com/fakerUNcode/ucas-hias-parallel-computing-final"


SLIDES = [
    # =========================================================================
    # Module 0: 封面、动机、写作方法论与导航 (P1 - P5)
    # =========================================================================
    {
        "id": 1,
        "type": "cover",
        "section": "UCAS HIAS · Parallel Computing Final Project",
        "title": "ROLLER: Fast and Efficient Tensor Compilation for Deep Learning",
        "subtitle": "基于硬件对齐平铺（rTile）的构造式张量编译逐节精读、个人 GEMM 工程对照与 L01–L07 性能建模映射",
        "meta": [
            "论文出处：16th USENIX Symposium on Operating Systems Design and Implementation (OSDI '22, CCF-A 类顶会, pp. 233–248)",
            "完整作者：Hongyu Zhu, Ruofan Wu, Yijia Diao, Shanbin Ke, Haoyu Li, Chen Zhang, Jilong Xue, Lingxiao Ma, Yuqing Xia, Wei Cui, Fan Yang, Mao Yang, Lidong Zhou, Asaf Cidon, Gennady Pekhimenko (MSR & UofT / RUC / SJTU / UCSD / Columbia / Tsinghua)",
            "课程归属：中国科学院大学杭州高等研究院（UCAS HIAS）· 《并行计算》（L01–L07 全模块映射）",
            "个人基础关联：github.com/fakerUNcode/mlsys-learning-lab (CUDA GEMM 演进实战) & 本地 AI Infra 知识库"
        ],
        "repo_url": REPO_URL
    },
    {
        "id": 2,
        "type": "cards",
        "section": "写在最前面",
        "title": "为什么本大作业精读 OSDI '22 ROLLER？（个人基础 × 课程体系）",
        "subtitle": "严格基于个人已掌握边界（mlsys-learning-lab 至 GEMM，尚未学习 Attention/Transformer 前向）寻找最契合方向",
        "points": [
            {
                "subtitle": "1. 精准契合个人 CUDA 与 GEMM 工程基础",
                "body": "在 mlsys-learning-lab 与个人 CUDA 笔记中，我亲手实现了 Naive GEMM → Shared Memory Tiling (gemm_tiled.cu) → Register Tiling 多级分块 (sgemm-visual-lab: 128×128×8, Tm=8, Tn=8)，深知调试 32-Bank 冲突与寄存器溢出的痛点。ROLLER 将这类手工硬件调优规则形式化为编译构造理论，完美衔接我当前的技能边界，同时规避了我尚未掌握的 Transformer/Attention 语义细节。"
            },
            {
                "subtitle": "2. 贯通 L01–L07 新增课件的核心交汇点",
                "body": "课程在 L01–L05（架构局部性、负载均衡、CUDA 编程）基础上，最新更新了 L06-01（可扩展性三大定律与 BSP 模型）、L06-02（70 页层次化 Roofline 专讲）与 L07-01（分析模型 vs 模拟器）。ROLLER 的核心机制——以容量墙与 Roofline 拐点控制 rTile 逐层扩张、以纯分析微性能模型替代实机测时——恰是 L06/L07 理论在现代编译器中的典范落地。"
            },
            {
                "subtitle": "3. 学术视角对标：系统顶会的第一性原理",
                "body": "当 TVM/Ansor 依赖强化学习与进化搜索耗时数小时甚至数天调参时，ROLLER 用一条清晰的体系结构观察破局：GPU 物理约束是确定的，把确定性规则直接写入 Tile 抽象 (rTile)，编译耗时即可从小时降至 0.43 秒。"
            }
        ],
        "callout": "方向定调：聚焦“GPU 数据并行 + 层次化 Roofline 性能建模 + GEMM 硬件对齐构造式编译”，做到理论深度与工程实证双闭环。"
    },
    {
        "id": 3,
        "type": "cards",
        "section": "精读方法论与全文逻辑线",
        "title": "像系统顶会作者一样思考：ROLLER 的行文结构拆解",
        "subtitle": "借鉴《范例1: AStitch》精读方法论——先梳理“由大到小、层层递进”的叙事逻辑链，再抠技术细节",
        "points": [
            {
                "subtitle": "Sec 1–2：大趋势 → 小病灶（硬数字立住选题）",
                "body": "宏观痛点：DNN 算子形状多样，手工库（cuBLAS/cuDNN）难以覆盖自定义/动态算子；表面解决（AutoTVM/Ansor ML 搜索）带来天价编译时间（单算子平均 0.65h，ResNet 某卷积 2.17h，NASNet 41.8h 仅搜完 32%）。以 Fig 1 算例直观论证：不对齐的 1×1 tile 导致 5mnk 访存与 3mnk 浪费。"
            },
            {
                "subtitle": "Sec 3.1：核心哲学与新抽象（rTile 的四大对齐）",
                "body": "把嵌套循环重组问题重新定义为“Load-Compute-Store 数据处理流水线”。提出核心抽象 rTile（含 shape 与 storage_padding），施加 4 条对齐规则：执行单元、内存事务、Bank 冲突填充、张量带界填充 ε，并用 Data Reuse Score 指导形状生长。"
            },
            {
                "subtitle": "Sec 3.2–3.3：算法构造与微性能评估（Scale-up-then-Scale-out）",
                "body": "Fig 8 递归算法先在一个核心（SM）内沿最高 Data Reuse Score 逐层向上放大（受限于内存容量墙与计算屋顶），再同构复制到全卡（Scale-out）；辅以 HAL（Fig 9）和微性能模型实现无需反复上板测时的毫秒级评估。"
            },
            {
                "subtitle": "Sec 4–8：工程落地 + 跨平台实证 + 坦诚局限",
                "body": "基于 TVM + Rammer 用 8K 行代码实现；横跨 NVIDIA V100/K80、AMD MI50、Graphcore IPU 四种架构评测 119 个算子与 4 个端到端模型；§6 坦诚暴露 nvcc 隐式寄存器、小算子并行度与 NUMA 局限。"
            }
        ],
        "callout": "顶会写作启示：好的抽象不是增加表达自由度，而是利用物理规律“剪掉”99.99% 的劣质空间。"
    },
    {
        "id": 4,
        "type": "cards",
        "section": "全文核心发现与贡献概览",
        "title": "核心发现与贡献总览（基于 OSDI '22 原文实测数据）",
        "subtitle": "在 4 个主流 DNN（BERT-Large / ResNet / NASNet / LSTM）共 6 类 119 个算子上的实测战果",
        "points": [
            {
                "subtitle": "编译速度跨越 3 个数量级（>1000×）",
                "body": "V100 上 TVM 平均 0.65h（最高 7.89h），Ansor 平均 0.66h（最高 2.17h）。ROLLER-top1 平均仅需 0.43 秒（绝大多数 < 1s），ROLLER-top10 平均 13.3 秒（最慢仅 43s）。端到端编译 NASNet 从 Ansor 41.8h（仅 32%）降至 668 秒。"
            },
            {
                "subtitle": "V100 算子性能持平/反超库与搜索器",
                "body": "对比 CudaLib，81.5% 算子性能在 10% 以内，59.7% 甚至更快；对比 TVM 与 Ansor 分别在 72.3% 和 80.7% 算子上持平或更优。对耗时 >5ms 的大算子，平均比 TVM 快 1.85×、比 Ansor 快 1.27×；66% 算子利用率达 90–100%。"
            },
            {
                "subtitle": "跨架构生态破局：AMD MI50 与 Graphcore IPU",
                "body": "在库生态较薄弱的平台上优势更为显著：AMD MI50 上 73.1% 算子超越 ROCm 官方库；Graphcore IPU 上全线超越官方 PopART 库，平均提速 3.1×、最高达 9.2×，平均比适配版 Ansor 还快 2.9%。"
            }
        ],
        "callout": "核心价值：不仅把编译时间从“天/小时”拉到“秒”，更证明了硬件对齐构造方法在新兴 AI 芯片生态构建中的显著工程价值。"
    },
    {
        "id": 5,
        "type": "toc",
        "section": "报告导航",
        "title": "汇报章节大纲与结构索引（共 58 页）",
        "subtitle": "按《并行计算》精读标准设计：原文深度逐节拆解（P6–P48）+ L01–L07 课程与工程全景映射（P49–P58）",
        "items": [
            "1. Introduction & Motivation (P6–P13)\n黑盒搜索困局与 Fig 1 三大洞察",
            "2. rTile 硬件对齐抽象 (P14–P21)\n四条对齐准则、Bank公式与复用评分",
            "3. rProgram 构造与微模型 (P22–P30)\nFig 8 递归算法、缩减与轴融合",
            "4. 系统实现与 HAL 适配 (P31–P34)\nTVM+Rammer 8K行与四芯片参数",
            "5. 全面评测与消融实验 (P35–P44)\n119算子、4模型、TensorCore与IPU",
            "6. 局限、相关工作与总结 (P45–P48)\nnvcc黑盒、NUMA边界与深度追问",
            "7. 课程映射 I: L06-02 & L05 (P49–P51)\n层次化Roofline与Bank冲突精确消融",
            "8. 课程映射 II: L06-01/L07/L04/L03 (P52–P54)\n三大定律、BSP、模拟器权衡与OpenMP",
            "9. 思考题剖析与工程实测 (P55–P58)\nL05-02 P87解答与mlsys-learning-lab闭环"
        ]
    },

    # =========================================================================
    # Module 1: 1 Introduction & 2 Motivation (P6 - P13)
    # =========================================================================
    {
        "id": 6,
        "type": "divider",
        "section": "MODULE 01 · SEC 1 & SEC 2",
        "title": "1 Introduction & 2 Motivation",
        "subtitle": "研究背景、现有 ML 搜索编译器的长尾耗时危机，以及从“循环重组”到“数据流流水线”的视角跃迁"
    },
    {
        "id": 7,
        "type": "cards",
        "section": "1 INTRODUCTION",
        "title": "1.1 研究背景：为什么需要深度学习张量编译器？",
        "subtitle": "手工算子库面临的“算子爆炸”与“新硬件生态冷启动”双重困境",
        "points": [
            {
                "subtitle": "手工算子库（cuBLAS / cuDNN）的瓶颈",
                "body": "原文：'It reduces the burden of (often hand-crafted) library-based kernel development (e.g., cuDNN and cuBLAS) and provides a flexible way to cover the fast-growing number of custom operators, which libraries struggle to catch up with and optimize, a growing pain especially for new hardware vendors.'\n剖析：手工汇编库性能虽高，但新算子、自定义融合算子层出不穷，厂商根本无法针对每种 shape 和新架构人力穷举。"
            },
            {
                "subtitle": "现有张量编译器的标准解法：嵌套循环组合优化",
                "body": "原文：'DNN compilers treat a DNN operator as tensor computation, which is then translated into nested multi-level loops... Due to the inherent complexity of loop rearrangement, it is a combinatorial optimization problem to find a good solution among a large search space, often with millions of choices.'\n剖析：TVM/AutoTVM/Ansor/FlexTensor 将算子译为多层循环，通过切分（partition）、重排（reorder）、融合等原语组合出数百万乃至千万级调度空间。"
            }
        ],
        "callout": "痛点根源：循环变换的自由度太高，迫使现有编译器不得不引入机器学习算法去暴力搜索。"
    },
    {
        "id": 8,
        "type": "cards",
        "section": "1 INTRODUCTION & 2 MOTIVATION",
        "title": "1.2 表面与实质问题：以天/周计的编译开销从何而来？",
        "subtitle": "来自作者一线实验数据（§2 Excessive compilation time）的硬证据冲击",
        "points": [
            {
                "subtitle": "不可承受的真实编译耗时（§2 首段实测）",
                "body": "原文：'Our own experience in a set of DNN operators shows that the average compile time for a single operator using Ansor, a state-of-the-art tensor compiler, is 0.65 hours. Among them, one convolution operator in ResNet model takes 2.17 hours... to compile a NASNet model, we reach only 32% of the overall searching progress after tuning for 41.8 hours.'\n剖析：一旦模型结构、batch size 或输入形状改变就必须重编；在新兴硬件（AMD GPU / IPU）上耗时更长。"
            },
            {
                "subtitle": "为什么 ML 搜索必须“上卡跑数千次”？",
                "body": "原文：'This usually takes thousands of search steps, each evaluated in a real accelerator, to find a reasonable solution.'\n剖析：搜索算法在黑盒空间采样 → 生成代码 → 调用 nvcc 编译 → 真机执行测时 → 反馈给代价模型（如 XGBoost / MLP）。单次采样几秒，乘以数千步，时间瞬间爆炸至小时/天数级。"
            }
        ],
        "callout": "关键矛盾：模型迭代需要分钟级反馈，而黑盒搜索式编译器把时间都耗在了编译测试大量毫无意义的劣质配置上。"
    },
    {
        "id": 9,
        "type": "split_img",
        "section": "2 MOTIVATION · FIG 1 深度剖析",
        "title": "1.3 范式反转的起点：算子不是循环，而是数据流流水线",
        "subtitle": "逐算 Figure 1：不同 Tile 形状如何决定全局读次数从 5mnk 骤降至 0.5mnk（10× 差距）",
        "img": "assets/paper_figs/fig1_access_pattern.png",
        "img_caption": "论文 Figure 1: 行主序矩阵乘 Cm,n = Am,k × Bk,n 在不同 tile 形状下的访存模式（事务长度=4）",
        "points": [
            {
                "subtitle": "(a) 未对齐 1×1 Tile：5mnk 总读取，3mnk 纯浪费",
                "body": "逐个算 C 的 1×1 元素时，A 读 1 行、B 读 1 列（跨步）。若硬件内存事务长度为 4，每次读 B 都会被迫拉回 4 个元素却只用 1 个（浪费 3/4，即 3mnk），加上 A 的 1mnk 和 B 的有效 1mnk，总读取高达 5mnk。"
            },
            {
                "subtitle": "(b) 事务对齐 1×4 Tile：1.25mnk（零浪费）",
                "body": "沿 N 维将计算粒度扩大到 1×4：一次 4 长度事务读入 B 恰好全部用上（wasted=0，总读 1mnk），且 A 的每个元素被复用 4 次（仅需 0.25mnk），合计 1.25mnk（降 4×）。"
            },
            {
                "subtitle": "(c) 充分复用 4×4 Tile：0.5mnk（再降 2.5×，累计 10×）",
                "body": "将 M 维也扩展至 4：A 需 0.25mnk、B 需 0.25mnk，总读取仅 0.5mnk。比 (a) 减少整整 10 倍访存流量。"
            }
        ],
        "callout": "个人工程印证：Fig 1(a)→(c) 正是我在 mlsys-learning-lab 中从 Naive GEMM 演化到 Shared/Register Tiled GEMM 的数学本质。"
    },
    {
        "id": 10,
        "type": "cards",
        "section": "1 INTRODUCTION",
        "title": "1.4 破局的三条核心体系结构洞察（Three Key Insights）",
        "subtitle": "ROLLER 放弃黑盒搜索、转向构造性编译的理论基石",
        "points": [
            {
                "subtitle": "洞察一：数据流流水线视角（Load-Compute-Store Pipeline）",
                "body": "原文：'First, instead of multi-level nested loops, ROLLER treats the computation in a DNN operator as a data processing pipeline, where data tiles are moved and processed in an abstracted hardware with parallel execution units and multi-layer memory hierarchy.'\n意义：优化目标不再是复杂的循环变换组合，而是最大化流水线各级的吞吐率。"
            },
            {
                "subtitle": "洞察二：硬件物理对齐极大压缩形状空间",
                "body": "原文：'Second, for an accelerator to execute efficiently, the shape of a data tile should align with the hardware characteristics, including memory bank, memory transaction length, and minimum schedulable unit (e.g., warp size in GPUs).'\n意义：必须同时对齐多项硬件规格后，真正合法的 tile 形状寥寥无几，只需构造出能饱和执行单元的对齐形状即可。"
            },
            {
                "subtitle": "洞察三：对齐流水线的性能高度可预测",
                "body": "原文：'Third, the performance of an aligned pipeline is highly predictable. Key performance metrics under the aligned pipeline (e.g., memory throughput) can be derived from the hardware specification.'\n意义：消除了不对齐导致的复杂冲突后，微性能模型解析算得又快又准，无需对每个配置上板实测。"
            }
        ],
        "callout": "思考：为什么 Ansor 需要复杂的 ML 代价模型？因为它允许生成大量不对齐、有冲突的脏配置，只能靠黑盒回归去拟合噪声。"
    },
    {
        "id": 11,
        "type": "cards",
        "section": "1 INTRODUCTION",
        "title": "1.5 论文贡献与方法论对比（Search vs. Construction）",
        "subtitle": "一句话对比传统张量编译器与 ROLLER 的技术代差",
        "points": [
            {
                "subtitle": "核心贡献一：rTile 抽象与 rProgram 构造策略",
                "body": "提出封装了硬件对齐形状与物理布局填充的 rTile 抽象，及仅靠 Load / Compute / Store 描述的三层流水线 rProgram，采用 Scale-up-then-Scale-out 递归构造算法。"
            },
            {
                "subtitle": "核心贡献二：基于 HAL 的轻量微性能模型",
                "body": "将异构芯片统一抽象为 TEU（rTile 执行单元）与多层存储模型，计算算子类型峰值算力与事务对齐内存吞吐只需极少一次性离线微基准，实现秒级内核构造。"
            },
            {
                "subtitle": "核心贡献三：TVM + Rammer 实现与多架构实证",
                "body": "在 V100/K80、AMD MI50、Graphcore IPU 上验证 6 类 119 算子与 4 端到端模型，编译提速 >1000× 的同时保持 90–100% 级资源利用与跨平台优越性。"
            }
        ],
        "callout": "范式对比：Ansor = “先放开一切约束制造百万空间 → 再用 ML 苦搜”；ROLLER = “先用硬件物理对齐收紧空间 → 再递归构造”。"
    },
    {
        "id": 12,
        "type": "split_img",
        "section": "3 SYSTEM DESIGN OVERVIEW",
        "title": "1.6 ROLLER 端到端系统架构全景",
        "subtitle": "对照 Figure 2：从上层 ONNX/PyTorch 计算图到具体设备内核的三步构造流水线",
        "img": "assets/paper_figs/fig2_system_overview.png",
        "img_caption": "论文 Figure 2: ROLLER 系统全景架构与三阶段编译流",
        "points": [
            {
                "subtitle": "输入：计算图与张量表达式 (Tensor Expression)",
                "body": "接收来自 TensorFlow/PyTorch/ONNX（经由 TVM/Rammer 图优化与融合）的索引级 lambda 张量表达式，提取各张量形状。"
            },
            {
                "subtitle": "核心引擎（步骤 1 → 2 → 3）",
                "body": "• 步骤 1：结合 HAL 提供的 Hardware Specs 构建硬件对齐的基础积木 rTile；\n• 步骤 2：运行 Scale-up-then-Scale-out 构造算法递归拼接为完整 rProgram；\n• 步骤 3：构造过程中实时调用 Micro-performance 模型，通过 HAL 的 Load/Compute/Store 评估吞吐。"
            },
            {
                "subtitle": "输出：Codegen 模板代码发射",
                "body": "基于 TVM 调度原语模板把最优 Top-K rPrograms 直接降低为 CUDA / ROCm / IPU 设备源码。"
            }
        ],
        "callout": "工程解耦：Device A / B / C 只需更换 HAL 中的 Hardware Specs 配置文件，核心构造引擎完全复用。"
    },
    {
        "id": 13,
        "type": "cards",
        "section": "2 MOTIVATION SUMMARY",
        "title": "1.7 第一阶段小结：为什么“构造”能打败“搜索”？",
        "subtitle": "将问题本质与工程直觉对齐后的必然推论",
        "points": [
            {
                "subtitle": "传统做法的“自我设限”",
                "body": "把编译器当成一个盲人，假设硬件没有任何先验结构规律，在百万维度空间中靠随机变异和昂贵真机测时摸索。这就像写 GEMM 时不学任何 CUDA 原理，随机改 BM/BN/BK 从 1 试到 1024。"
            },
            {
                "subtitle": "ROLLER 的理性主义回归",
                "body": "现代硬件的 Warp 宽度（32）、DRAM 事务粒度（32B/128B）、Shared Memory Bank（32×4B）、SM 数量（80）全部是白纸黑字写死的物理常数。用它们直接框定解空间，既符合第一性原理，又消灭了 99.99% 的无效试错。"
            }
        ],
        "callout": "过渡到第 3 章：下面深入解剖 ROLLER 最核心的数据结构——rTile 是如何通过 4 条数学规则把硬件规格“焊死”在形状里的。"
    },

    # =========================================================================
    # Module 2: 3.1 Tensor Expression & rTile (P14 - P21)
    # =========================================================================
    {
        "id": 14,
        "type": "divider",
        "section": "MODULE 02 · SEC 3.1",
        "title": "3.1 Tensor Expression & rTile",
        "subtitle": "rTile 数据结构、四大硬件与张量对齐规则、精确 Bank Padding 公式，以及 Data Reuse Score 数学推导"
    },
    {
        "id": 15,
        "type": "split_img",
        "section": "3.1 RTILE ABSTRACTION",
        "title": "2.1 张量表达式与 rTile 的核心数据结构",
        "subtitle": "解析 Figure 3 & Figure 4：逻辑形状与物理布局如何封装进统一对象",
        "img": "assets/paper_figs/fig3_4_rtile_struct.png",
        "img_caption": "论文 Figure 3 & 4: rTile 类定义及由 [i, j, k] 推导 MatMul 输入输出 DataTile 的示例",
        "points": [
            {
                "subtitle": "Index-based Tensor Expression",
                "body": "采用 Halide/TVM 风格的索引 lambda 表达式描述算子，例如矩阵乘：\nC = compute((M,N), lambda i,j: sum(A[i,k] * B[k,j]))\n该式统一涵盖了 MatMul、Conv、Pooling、Reduction、Element-wise 等绝大部分 DNN 算子。"
            },
            {
                "subtitle": "rTile 两大核心字段（Fig 3）",
                "body": "• shape：rTile 的逻辑维度形状（如 MatMul 中的 [i, j, k]）；\n• storage_padding：控制该 tile 在物理存储介质中的对齐填充步长（解决 Bank 冲突与越界）；\n• GetInputDataTiles() / GetOutputDataTiles()：如图 4 所示，从计算切片 [i, j, k] 自动反推出输入切片 A[i, k]、B[k, j] 和输出切片 C[i, j]。"
            }
        ],
        "callout": "设计精髓：把‘逻辑计算切片 shape’与‘物理存储排布 storage_padding’绑定在一个抽象类里，统一向后传递。"
    },
    {
        "id": 16,
        "type": "cards",
        "section": "3.1 ALIGNMENT RULES (1/4)",
        "title": "2.2 对齐规则一：硬件执行单元对齐 (Execution Unit Alignment)",
        "subtitle": "让计算切片粒度与物理并行执行单元的最小调度颗粒度严丝合缝",
        "points": [
            {
                "subtitle": "GPU SIMT Warp 对齐（呼应课件 L05-01）",
                "body": "原文：'if running on a warp of threads in a GPU, the size of shape in the rTile should be a multiple of the warp size, e.g., 32, for maximal computing efficiency.'\n深度解读：GPU 以 32 线程的 Warp 为最小发射调度单位。若线程块规模或空间映射不是 32 的倍数，必然出现半空闲 Warp（算力空转）。"
            },
            {
                "subtitle": "专用矩阵单元 TensorCore 与 SM 因子对齐",
                "body": "原文：'When using TensorCore in NVIDIA GPUs, the rTile shape should be a multiple of 16×16×16. Similarly, an rTile executed on a streaming multi-processor (SM) should align its size as a factor of execution unit number on the SM.'\n深度解读：V100 每个 SM 有 4 个 Warp Scheduler，因此单 SM 内的并行度与 TensorCore WMMA 指令形状（16×16×16）均作为硬约束直接写入 GetNextAlignedAxisSize。"
            }
        ],
        "callout": "工程价值：彻底杜绝不整除 Warp 或非 WMMA 尺寸的无效分块进入后续阶段。"
    },
    {
        "id": 17,
        "type": "split_img",
        "section": "3.1 ALIGNMENT RULES (2/4 & 3/4)",
        "title": "2.3 对齐规则二与三：内存事务对齐 & 无 Bank 冲突填充",
        "subtitle": "对照 Figure 5：论文如何用精确代数公式解决 Coalescing 与 Bank Conflict",
        "img": "assets/paper_figs/fig5_alignment.png",
        "img_caption": "论文 Figure 5: (a) 内存事务对齐加载；(b) Bank Conflict-Free 精确填充示意",
        "points": [
            {
                "subtitle": "规则二：内存事务对齐 (Memory Transaction, Fig 5a)",
                "body": "每个 DataTile 的最内层连续维度（Leading dimension）必须是硬件内存事务长度的整数倍（V100/K80 为 32B=8 float，AMD MI50 为 64B）。配合缓存对齐分配，确保一次突发读取零浪费字节。"
            },
            {
                "subtitle": "规则三：精准 Bank Padding 公式 (Fig 5b)",
                "body": "设内存共有 B 个 Bank、每个 Bank 宽 L 字节。下层 DataTile 前导维长为 N，被上层前导维长 n 的 Tile 跨步读取时，在存储时沿 N 添加如下精确填充：\n    pad = (BL − N mod (BL) + L · ⌈n / L⌉) mod (BL)\n图 5(b) 中 [3,4] 跨 4 个 Bank 被 [3,1] 按列读：B=4, L=1, N=4, n=1 → pad = (4 − 0 + 1) mod 4 = 1，错开 1 格即彻底无冲突。"
            }
        ],
        "callout": "对照个人笔记：比我在 02-Bank-Conflict.md 里手写的硬编码 +1 padding 更加通用，连 K80 的 L=8 字节特殊架构都能自动算出正确 pad。"
    },
    {
        "id": 18,
        "type": "cards",
        "section": "3.1 ALIGNMENT RULES (4/4)",
        "title": "2.4 对齐规则四：张量形状对齐与带界填充 (Tensor Shape Alignment)",
        "subtitle": "当输入矩阵尺寸不规则（如 N=1000）无法被 rTile 整除时，如何在性能与算力浪费间权衡？",
        "points": [
            {
                "subtitle": "不整除引发的两难困局",
                "body": "如果张量维长 Ni 不能被 rTile 的维度大小 Si 整除，就会留下边界残余部分——要么引入复杂的分支判断边界检查（if (row < M && col < N)，导致 Warp 发散和指令膨胀），要么直接用无条件零填充（Padding）。"
            },
            {
                "subtitle": "ROLLER 的带界参数 ε 约束公式",
                "body": "为了避免大尺寸 rTile 填充导致算力白白空算，ROLLER 在 Dimension i 上施加冗余计算比率上限 ε：\n    (Si − (Ni mod Si)) / Ni ≤ ε\n只有满足浪费比例不超过 ε 的对齐尺寸 Si 才被允许枚举。实际工程中，全局 DRAM 张量由外部框架（TF/PyTorch）分配，因此 ROLLER 只在 L1 共享内存层施加零填充（如 MatMul 补 0.0f，§4 Tensor padding）。"
            }
        ],
        "callout": "优雅折中：既保留了干净无分支的内循环，又用阈值 ε 严密锁死了填充带来的额外 FLOPs 损耗。"
    },
    {
        "id": 19,
        "type": "cards",
        "section": "3.1 DERIVING RTILES & DATA REUSE",
        "title": "2.5 枚举接口与关键指标：Data Reuse Score 公式深度剖析",
        "subtitle": "当多个轴都可以扩大 rTile 时，先扩大哪个轴性价比最高？",
        "points": [
            {
                "subtitle": "增量对齐尺寸枚举接口",
                "body": "vector<int> GetNextAlignedAxisSize(rTile T, Dev d)\n该接口根据硬件规范 d 和四条对齐原则，返回当前 rTile T 沿着每个维度扩张后的下一个合法对齐尺寸。可扩展性极强——若需支持新硬件特性，只需在此接口内追加对齐约束即可。"
            },
            {
                "subtitle": "单位内存成本的访存节省效率：Data Reuse Score",
                "body": "假设沿第 i 轴扩大至新尺寸 T'i，定义该轴的 Data Reuse Score 为：\n    Si = [ Q(T) − Q(T'i) ] / [ F(T'i) − F(T) ]\n其中 Q(T) 为以粒度 T 执行时的总访存流量（MemTraffic），F(T) 为对应的存储空间占用（MemFootprint）。\n物理直觉：分母是‘多占了多少片上内存空间’，分子是‘帮下层省了多少访存流量’。Si 越大，说明朝该轴扩大的边际收益越高。"
            }
        ],
        "callout": "衔接 L06-02：这实质上是 Roofline 模型在多维张量空间中的‘边际运算强度增量梯度’，永远沿着最陡峭的斜率向上爬。"
    },
    {
        "id": 20,
        "type": "cards",
        "section": "3.1 CASE STUDY · 手工算例",
        "title": "2.6 算例演算：在 MatMul 中 Data Reuse Score 如何指导扩张？",
        "subtitle": "直观理解为什么扩大 M/N 轴和扩大 K 轴对 DRAM 流量和片上容量的影响完全不同",
        "points": [
            {
                "subtitle": "假设当前 L1 Tile = (m, n, k)，全局矩阵 (M, N, K)",
                "body": "• 占用的 L1 共享内存：F(m, n, k) ≈ (m·k + k·n) × 4 Bytes；\n• 对应的全局 L2(DRAM) 总访存量：Q(m, n, k) = (M/m)·(N/n)·(m·K + K·n)·4 = 4MNK · (1/n + 1/m) Bytes。\n注意：在单次遍历 K 的调度下，L2 DRAM 总流量 Q 居然主要取决于 1/n + 1/m，而 K 分块 k 主要影响共享内存容量和同步次数。"
            },
            {
                "subtitle": "沿 M/N 均衡扩大 vs 偏科扩大",
                "body": "若当前 m=16, n=64，则 1/m 远大于 1/n。此时扩大 m 到 32 能让 1/m 骤降一半（ΔQ 极大），而消耗的共享内存增量相同——因此 Data Reuse Score 会自动引导算法把正方形/近正方形维度轮流对称撑大（16×16 → 32×16 → 32×32 → 64×64），自然收敛到高运算强度形状。"
            }
        ],
        "callout": "核心奥秘：Data Reuse Score 自动重现了数值分析专家几十年总结出的“近正方形块最小化周长/面积比”经典定理。"
    },
    {
        "id": 21,
        "type": "cards",
        "section": "3.1 SUMMARY",
        "title": "2.7 小结：rTile 如何彻底终结传统搜索空间爆炸？",
        "subtitle": "从百万级盲搜到几十个合法物理积木的空间大幅收敛",
        "points": [
            {
                "subtitle": "四把剪刀修剪出的极简空间",
                "body": "1. 执行单元对齐 → 剪掉非 Warp/TensorCore 倍数；\n2. 内存事务对齐 → 剪掉非 32B/64B 事务对齐；\n3. Bank 对齐 → 直接解析计算 storage_padding 消冲突，不参与维度搜参；\n4. 张量形状边界 ε → 剪掉浪费算力过大的极端大块。"
            },
            {
                "subtitle": "衔接第 3.2 节",
                "body": "有了合法的 rTile 积木与指明扩张方向的 Data Reuse Score，接下来看 ROLLER 如何沿着硬件存储金字塔把它们拼装成完整的 rProgram。"
            }
        ],
        "callout": "方法论闭环：rTile 负责‘单块合法’，下一节 Scale-up-then-Scale-out 负责‘全卡最优拼装’。"
    },

    # =========================================================================
    # Module 3: 3.2 - 3.3 rProgram Construction & Micro-Perf Model (P22 - P30)
    # =========================================================================
    {
        "id": 22,
        "type": "divider",
        "section": "MODULE 03 · SEC 3.2 & SEC 3.3",
        "title": "3.2–3.3 rProgram 构造与微性能模型",
        "subtitle": "Load-Compute-Store 层级流水线、Fig 8 递归构造伪代码逐行剖析、小算子缩减与 HAL 微模型"
    },
    {
        "id": 23,
        "type": "split_img",
        "section": "3.2 RPROGRAM PIPELINE",
        "title": "3.1 rProgram 计算模型：三层存储上的流水线编程抽象",
        "subtitle": "精读 Figure 6 & Figure 7：如何用 Load / Compute / Store 描述 L2→L1→L0 完整数据流",
        "img": "assets/paper_figs/fig6_7_rprogram_model.png",
        "img_caption": "论文 Figure 6 & 7: 3 层存储架构上的 rProgram 伪代码及其 MatMul 数据流映射图示",
        "points": [
            {
                "subtitle": "Figure 6：三层循环嵌套的规范数据模板",
                "body": "外层遍历 L2_rtile 按 L1_rtile 切分的迭代器，调用 Load(L1_iter) 将块从 L2(DRAM) 搬入 L1(Shared Memory)；\n内层遍历 L1_rtile 按 L0_rtile 切分，调用 Load(L0_iter) 搬入 L0(Registers)，在 TEU 执行 Compute(L0_input_tiles)；\n最终调用 Store(L0_out_tile, L2_out_tile) 把累加好的结果直接从寄存器写回 L2。"
            },
            {
                "subtitle": "Figure 7 实例：L1=[4,8,4], L0=[2,2,1] 数据流",
                "body": "如图 7(b)-(c)：L2→L1 加载 A[4,4] 与 B[4,8]；L1→L0 每次加载 A[2,1] 与 B[1,2] 在寄存器完成 [2,2,1] 外积算子，算出 C[2,2] 直接回写 L2。"
            }
        ],
        "callout": "对比个人代码：Fig 6 与我在 code/rtile_gemm.cu 中手写的三阶段循环（全局→SMEM→寄存器外积→全局写回）结构 100% 一一对应。"
    },
    {
        "id": 24,
        "type": "split_img",
        "section": "3.2 SCALE-UP ALGORITHM",
        "title": "3.2 核心算法精读：Scale-up 单核递归构造伪代码 (Figure 8)",
        "subtitle": "逐行拆解 EnlargeTile 如何利用两条 Roofline 边界自顶向下填满各层存储",
        "img": "assets/paper_figs/fig8_algorithm.png",
        "img_caption": "论文 Figure 8: 单核（如单 SM）rProgram 递归构造伪代码（全篇最核心算法）",
        "points": [
            {
                "subtitle": "构造起点与递归出口（Line 1–9）",
                "body": "从最顶层（mem = L0 寄存器）以最小 rTile 出发，递归调用 EnlargeTile。当抵达最底层（L2 DRAM）时收集结果 P；当已搜集到 TopK（通常 5~20 个，默认 10 个）合法 rProgram 时即退出。"
            },
            {
                "subtitle": "按复用评分排序候选（Line 10, 21–27）",
                "body": "调用 GetNextRTileShapes 生成沿各维扩张的合法候选 T'，并按 DataReuseScore 降序排列，优先沿最省带宽的维度递归尝试。"
            },
            {
                "subtitle": "两道极其关键的停止条件（Line 13 & Line 17）",
                "body": "• 条件 A（Line 13, 容量墙）：MemFootprint(T') > mem.Capacity() → 装不下了。把当前最大合法 T 固定在该层，切入下一更低存储层 mem.Next()；\n• 条件 B（Line 17, 算力屋顶）：MemPerf(T') > MaxComputePerf(T'.expr) → 访存吞吐已经喂饱计算单元（触及 Roofline 拐点），再放大已经没意义，立刻固定 T' 切入下一层。"
            }
        ],
        "callout": "精妙至极：Line 13 和 Line 17 恰好就是课件 L06-02 讲授的‘Capacity Wall（容量墙）’和‘Compute Roof（算力屋顶）’。"
    },
    {
        "id": 25,
        "type": "cards",
        "section": "3.2 SCALE-OUT & SPECIAL CASES",
        "title": "3.3 Scale-out 多核扩展、小算子缩减与不规则形状融合",
        "subtitle": "如何把单 SM 饱和程序推广到全卡，并克服并行度不足与质数维度难题？",
        "points": [
            {
                "subtitle": "Scale-out：同构复制与归约轴局部性（§3.2）",
                "body": "由于深度学习计算模式与加速芯片执行单元（SM/CU）高度同构，ROLLER 按最底层 rTile 切分整个算子并均匀分发至所有执行单元。关键细节：ROLLER 优先把沿归约轴（reduction axis，如 GEMM 的 K 维）切分的任务分配在同一个执行单元上，以便在高层内存中共享归约中间结果，避免跨核通信开销。"
            },
            {
                "subtitle": "小算子救星：rTile Shrinking（Fig 16 提速 2.3×）",
                "body": "如果算子太小导致切出的 Block 数远少于 GPU 的 SM 数（例如 80 个 SM 只分到 4 个 Blocks），大量核心会闲置。ROLLER 主动沿着 DataReuseScore 最小的轴“缩小（Shrink）”rTile，用略微降低单块复用换取全卡 80 个 SM 并发。"
            },
            {
                "subtitle": "不规则形状救星：Axis Fusion（Fig 17 提速 1.5×）",
                "body": "遇到如 [17, 11, 3] 这样的小质数维度无法满足 32 事务对齐时，ROLLER 执行 Axis Fusion Pass：检查所有涉及张量中同时相邻存在的两个轴并安全融合为 [561]，然后按对齐粒度拆解，并可逐步放宽填充界 ε 直到构造出 K 个候选。"
            }
        ],
        "callout": "算法鲁棒性：大算子 Scale-up 拉满复用；小算子 Shrinking 拉满核心数；质数维度 Axis Fusion 化零为整。"
    },
    {
        "id": 26,
        "type": "split_img",
        "section": "3.3 HAL & MICRO-PERFORMANCE MODEL",
        "title": "3.4 硬件抽象层 (HAL) 与微观性能预测模型",
        "subtitle": "精读 Figure 9：用极其简洁的 C++ 接口统一屏蔽 NVIDIA/AMD/IPU 底层差异",
        "img": "assets/paper_figs/fig9_hal.png",
        "img_caption": "论文 Figure 9: ROLLER 硬件抽象层 (HAL) 与微性能模型核心接口定义",
        "points": [
            {
                "subtitle": "HAL 两大核心抽象概念",
                "body": "• TEU (rTile Execution Unit)：最小计算执行单元（在 CUDA GPU 上对应 1 个 32 线程 Warp；在 AMD MI50 上对应 1 个 64 线程 Wavefront），执行 Compute(expr, t, args)；\n• TEU Group：多个 TEU 协同组成一个工作组（对应一个 Thread Block / SM 内核组），通过 Load/Store 协同搬运数据。"
            },
            {
                "subtitle": "微性能模型四大静态估算接口",
                "body": "• MemFootprint(t) & MemTraffic(t)：纯静态代数公式直接推断片上占用与层间流量；\n• MaxComputePerf(expr)：每种算子类型在目标设备上仅做一次性离线微基准测出饱和峰值并缓存（与输入 shape 无关）；\n• MemPerf(t)：对齐后的数据块加载延迟 = 总流量 / 对应层实测带宽（共享层由各 TEU 均分，小尺寸同样一次性离线缓存）。"
            }
        ],
        "callout": "对比 L07-01：彻底绕开对每个候选上卡实测或跑慢如蜗牛的周期级模拟器，在几微秒内算完 MemPerf 与 MaxComputePerf。"
    },
    {
        "id": 27,
        "type": "cards",
        "section": "3.3 & 4 PROFILING DESIGN",
        "title": "3.5 为什么构造出最优 rProgram 后，还要在 Top-K=10 内精选？",
        "subtitle": "读懂论文极其务实的工程权衡——容忍黑盒设备编译器（nvcc）的隐式干扰",
        "points": [
            {
                "subtitle": "论文的坦诚观察（§4 Performance profiling）",
                "body": "原文：'In practice, the performance of a specific kernel code is also slightly affected by some device-compiler and hardware related hidden factors, which ROLLER can hardly control. These factors include instruction density, register allocation behaviors, device compiler optimizations, warp scheduling overhead, etc.'\n深度剖析：ROLLER 输出 CUDA C++ 源码后仍需交给闭源的 nvcc 编译成 SASS 机器码，nvcc 可能会私自多分配循环变量寄存器或重排指令。"
            },
            {
                "subtitle": "两阶段 Profiler 的精妙折中",
                "body": "1. Micro-performance Profiler：设备类型级一次性离线标定（换张卡只跑一次）；\n2. Kernel Profiler：只对微模型挑出的 Top-K（实验对比了 10/20/50，发现 Top-10 即可召回几乎全部最优解）并行编译上卡测一下，平均仅需 13.3 秒就能彻底兜底消除 nvcc 黑盒波动。"
            }
        ],
        "callout": "科研清醒度：既大胆用解析模型砍掉 99.99% 无效空间，又留出 Top-10 小窗口包容现实编译器的不可控噪声。"
    },
    {
        "id": 28,
        "type": "cards",
        "section": "3.2–3.3 EXAMPLE WALKTHROUGH",
        "title": "3.6 流程串联：一个 MatMul 在 V100 上经历的完整构造之旅",
        "subtitle": "把前两节所有概念串成端到端单步轨迹",
        "points": [
            {
                "subtitle": "Step 1: 表达式解析与 HAL 读取",
                "body": "输入 C = A[M,K] × B[K,N]；HAL 返回 V100 规格：80 SMs, 48KB SMEM, 32B 事务 (8 float), 32×4B Banks, 经验寄存器上限 96/thread。"
            },
            {
                "subtitle": "Step 2: L0 → L1 递归构造 (Scale-up)",
                "body": "L0 从小寄存器分块起跳，优先扩大输出维度提升复用直到逼近 96 寄存器预算（如 Tm=8, Tn=8）；随后切入 L1 Shared Memory，根据 Data Reuse Score 扩张 BM/BN/BK，同时用精确 Bank Padding 公式计算 storage_padding，直到触及 48KB 容量墙或 MemPerf > MaxComputePerf 屋顶。"
            },
            {
                "subtitle": "Step 3: Scale-out 与 Top-10 发射",
                "body": "检查 Grid 总 Block 数相对 80 SMs 的并行度（若不足则 Shrink），输出 Top-10 rPrograms（Top-1 仅耗时 0.43s；Top-10 精选耗时约 13s）。"
            }
        ],
        "callout": "直观复现：我们已在 code/micro_perf_model.py 中 100% 复现了这三步算法，对 Table 1 M0/M1/M2 均可秒级输出 Top-5。"
    },
    {
        "id": 29,
        "type": "cards",
        "section": "4 CODEGEN & PADDING",
        "title": "3.7 代码生成与两类 Padding 的分层处理（§4 Implementation）",
        "subtitle": "如何把抽象的 rProgram 无缝落地为 TVM 调度原语与 CUDA 代码？",
        "points": [
            {
                "subtitle": "基于 TVM Schedule Primitives 的 8K 行实现",
                "body": "整个 ROLLER 核心逻辑（表达式优化、构造算法、微模型、HAL）仅约 8,000 行代码。接入 ONNX / TensorFlow 计算图，先经 Rammer 做图级联合调度，再对每个（融合后）算子用 TVM 原语生成源码：\n• 数据搬运：cache_read / cache_write 对应 Load/Store；\n• 空间切分：split / fuse 映射 rTile 形状；\n• 硬件指令：TVM intrinsic API 映射 TensorCore WMMA。"
            },
            {
                "subtitle": "Tensor Padding 与 Storage Padding 的工程分离",
                "body": "1. Tensor Padding（形状对齐）：底层的 DRAM 张量通常由 PyTorch/TF 预先分配，ROLLER 不去改动输入显存，而是只在上层内存（Shared Memory）搬运时补默认值（如 MatMul 补 0）；\n2. Storage Padding（Bank 对齐）：直接调用 TVM 内置的 storage_align 原语按 §3.1 公式自动插入物理步长偏移。"
            }
        ],
        "callout": "工程简洁度：没有重造轮子，而是站立在 TVM（底层调度原语）与 Rammer（图级并发运行时）肩膀上精巧叠加。"
    },
    {
        "id": 30,
        "type": "cards",
        "section": "3 SUMMARY",
        "title": "3.8 第三章小结：构造式编译的技术闭环",
        "subtitle": "从数学规则到代码模板的四环相扣",
        "points": [
            {
                "subtitle": "1. 几何对齐约束（rTile）",
                "body": "锁定 Warp/TensorCore、32B/64B 事务、Bank 互质填充和带界 ε，奠定高质量底线。"
            },
            {
                "subtitle": "2. 贪心递归生长（Scale-up）",
                "body": "Data Reuse Score 引导沿最高性价比方向扩大，Capacity 与 Roofline 自动截断。"
            },
            {
                "subtitle": "3. 全卡并发适应（Scale-out & Shrink）",
                "body": "同构复制并保留归约轴局部性；算子过小时自动收缩以填满 SM。"
            },
            {
                "subtitle": "4. 双层 Profiler 兜底",
                "body": "微模型秒级筛出 Top-10，并行精选消除设备编译器黑盒抖动。"
            }
        ],
        "callout": "下一章聚焦：看这套简洁架构如何仅凭更换硬件配置参数，同时驾驭四款截然不同的异构硬件。"
    },

    # =========================================================================
    # Module 4: 4 Implementation & 跨平台 HAL 规格对比 (P31 - P34)
    # =========================================================================
    {
        "id": 31,
        "type": "divider",
        "section": "MODULE 04 · SEC 4",
        "title": "4 Implementation & Cross-Hardware HAL",
        "subtitle": "NVIDIA V100 / K80、AMD ROCm MI50 与 Graphcore IPU 的硬件抽象层参数落地细节"
    },
    {
        "id": 32,
        "type": "table",
        "section": "4 CROSS-HARDWARE HAL",
        "title": "4.1 四款评测硬件的 HAL 核心配置对比表（依据论文 §4 参数）",
        "subtitle": "只需更换这些物理参数表，ROLLER 即可跨 GPU 与 MIMD 芯片自动构建高性能内核",
        "headers": ["硬件参数 / HAL 配置", "NVIDIA V100 (Volta)", "NVIDIA K80 (Kepler)", "AMD MI50 (Vega ROCm)", "Graphcore IPU (GC200)"],
        "rows": [
            ["计算架构与执行单元", "80 SMs, Warp=32, 4 sched/SM", "13 SMs, Warp=32, 4 sched/SM", "Vega CUs, Wavefront=64", "1216 核 MIMD 分布式"],
            ["HAL 抽象三层存储", "L2(Global/L2) · L1(SMEM) · L0(Reg)", "L2(Global/L2) · L1(SMEM) · L0(Reg)", "Global · Scratchpad(LDS) · Reg", "L2(跨核内存) · L1(本地256KB) · L0"],
            ["全局内存事务长度", "32 Bytes (8 float)", "32 Bytes (8 float)", "64 Bytes (16 float)", "分布式片上互连通信"],
            ["Bank 数量与宽度", "32 Banks × 4 Bytes", "32 Banks × 8 Bytes (!)", "32 Banks × 4 Bytes", "片上本地内存 SRAM"],
            ["L1 片上共享内存上限", "48 KB / SM", "48 KB / SM", "64 KB / CU (LDS)", "256 KB 本地内存 / Core"],
            ["单线程寄存器经验上限", "96 / thread (硬件 255)", "96 / thread (硬件 255)", "70 / thread", "10 / tile (保守安全值)"]
        ],
        "callout": "关键细节：注意 K80 的 Bank 宽度是 8 Bytes（非 V100 的 4B），且由于 nvcc 隐式占寄存器，V100 经验上限被保守设到 96。"
    },
    {
        "id": 33,
        "type": "cards",
        "section": "4 GPU & IPU ADAPTATION",
        "title": "4.2 跨架构实战心得：V100/K80、AMD MI50 与 IPU 的细节差异",
        "subtitle": "为什么有些看似常识的假设（如全局显存与 L1 Cache），在跨硬件时必须谨慎处理？",
        "points": [
            {
                "subtitle": "NVIDIA GPU：忽略 L1 Cache，严控 nvcc 寄存器溢出",
                "body": "论文在 HAL 中把 GPU 抽象为 L2(DRAM+L2) / L1(Shared Mem) / L0(Reg) 三层，特意忽略了 L1 Cache（因它与 Shared Memory 共享硬件空间且不可由程序显式控制）。\n更关键的是：虽然 V100 硬件有 255 个寄存器/线程，但 nvcc 会私自给循环变量等分配寄存器导致隐式 Spill，因此作者经验性地将寄存器预算压低到仅 96（MI50 设为 70）。"
            },
            {
                "subtitle": "Graphcore IPU：无统一全局显存的完全异构验证",
                "body": "IPU 拥有 1216 个独立 MIMD 核，每核仅有 256KB 本地片上内存、完全没有统一全局显存。当输入超出单核 256KB 时，数据初始分散驻留在各核本地内存中。ROLLER 将 L2 抽象为“全核远程本地内存之和”，L1 为单核 256KB，L0 设保守 10 个寄存器，无缝完成了从 SIMD GPU 到分布式 MIMD 芯片的跨代适配。"
            }
        ],
        "callout": "深刻教训：在 GPU 优化中盲目把寄存器预算设成硬件满额 255 一定会踩中 nvcc 隐式溢出陷阱——这正是我未来做进阶优化的避坑指南。"
    },
    {
        "id": 34,
        "type": "cards",
        "section": "4 CODEGEN & INTEGRATION",
        "title": "4.3 端到端系统集成：ROLLER × Rammer 协同调度机制",
        "subtitle": "单算子极速生成只是第一步，整网编译还需图级（Graph-level）调度配合",
        "points": [
            {
                "subtitle": "为什么需要结合 Rammer (OSDI '20)？",
                "body": "在整网推理或训练时（如 NASNet、BERT），往往存在大量相互独立的小分支算子。单个小算子哪怕通过 Shrinking 也可能占不满整卡。ROLLER 先利用 Rammer 进行图级跨算子并发调度（rTask co-scheduling），把各个算子切分后的 rProgram 无缝注入 Rammer 运行时，实现算子内与算子间双层并行。"
            },
            {
                "subtitle": "布局敏感度实例（§5.1 BERT-Large 发现）",
                "body": "论文在端到端对比中特别指出一个工程细节：TVM 单独运行 BERT-Large 比 Rammer+TVM 慢约 2.6×，原因是两者 Dense 算子默认布局不同（NT vs NN）。这再次提醒我们在实际框架接入时，张量布局与 stride 契约极其关键。"
            }
        ],
        "callout": "全栈视野：单核靠 Scale-up，单算子靠 Scale-out，多分支整网靠 Rammer 算子间共调度。"
    },

    # =========================================================================
    # Module 5: 5 Evaluation (P35 - P44)
    # =========================================================================
    {
        "id": 35,
        "type": "divider",
        "section": "MODULE 05 · SEC 5",
        "title": "5 Evaluation",
        "subtitle": "4 主流模型 × 6 类 119 算子 × 4 种异构芯片（V100 / K80 / MI50 / IPU）全面评测数据拆解"
    },
    {
        "id": 36,
        "type": "table",
        "section": "5 EVALUATION SETUP",
        "title": "5.1 实验基准配置与代表性算子集（Table 1）",
        "subtitle": "从 BERT-Large、ResNet、NASNet、LSTM（默认 batch=128）抽取 6 类共 119 个真实算子",
        "headers": ["算子类别 (总计 119 个)", "样本数", "Table 1 代表性形状配置示例", "体系结构测试侧重点"],
        "rows": [
            ["MatMul (矩阵乘)", "7", "M0(65536,2,1024) · M1(128,4032,1000) · M2(65536,1024,4096)", "瘦长矩阵 / 非整除 N=1000 / 超大计算密集"],
            ["Conv2D (标准卷积)", "44", "C0(128,128,28²,3×3) · C1(128,128,58²,S=2) · C2(128,256,30²,S=2)", "高维空间映射、不同步长与通道对齐"],
            ["DepthwiseConv", "23", "D0(128,84,83²,5×5,S=2) · D1(42 ch) · D2(1×1)", "典型低算术强度、访存极度受限算子"],
            ["Element-wise (ReLU)", "28", "E0(128,1008,42²) · E1(128,256,14²) · E2(128,1024,14²)", "纯内存带宽极限测试与轴融合"],
            ["AvgPool (平均池化)", "13", "P0(128,168,83²,K=1) · P1(128,617,21²,K=3) · P2(42 ch)", "奇异质数通道 (617) 与边界对齐"],
            ["ReduceMean (归约)", "4", "R0(128,512,1024,axis=2) · R1(65536,1024) · R2(128,4032,11²)", "归约轴同核局部性与跨线程归约"]
        ],
        "callout": "对比基线：TF(CudaLib: cuBLAS/cuDNN)、TVM (AutoTVM+XGBoost, 1000步)、Ansor (1000步)，每算子运行 1000 次取均值。"
    },
    {
        "id": 37,
        "type": "full_img",
        "section": "5.1 EVALUATION ON V100 · FIG 10",
        "title": "5.2 V100 119 个算子全量执行延迟对比（Figure 10）",
        "subtitle": "横跨大算子（>5ms 对数轴）与中小型算子，全面对阵 CudaLib、TVM 与 Ansor",
        "img": "assets/paper_figs/fig10_v100_ops.png",
        "img_caption": "论文 Figure 10: NVIDIA V100 上全部 119 个算子执行时间（ms，越低越好）",
        "points": [
            {
                "subtitle": "对比商业库 CudaLib (cuBLAS / cuDNN)",
                "body": "81.5% 算子在 10% 差距内持平，59.7% 甚至快于 CudaLib。少量落后集中于 3×3 及以上卷积（因 cuDNN 使用 Winograd 数值优化算法，非通用张量表达式所表达）。"
            },
            {
                "subtitle": "对比 SOTA 编译器 TVM / Ansor",
                "body": "分别在 72.3% / 80.7% 算子上持平或更优。尤其在最耗时的 15 个大算子（>5ms，最高 343ms）上，ROLLER 平均比 TVM 快 1.85×、比 Ansor 快 1.27×。"
            }
        ]
    },
    {
        "id": 38,
        "type": "split_img",
        "section": "5.1 COMPILATION TIME & SCALING",
        "title": "5.3 编译时间跨越三个数量级（Figure 11）与 Batch 扩展性（Fig 12–13）",
        "subtitle": "从 0.66 小时到 0.43 秒的质变，以及大模型/卷积大 Batch 下的线性扩展优势",
        "img": "assets/paper_figs/fig11_compile_time.png",
        "img_caption": "论文 Figure 11: 119 算子按编译耗时排序（Y 轴上子图为对数坐标，单位：秒）",
        "points": [
            {
                "subtitle": "编译耗时实测（Fig 11）：>1000× 提速。",
                "body": "• TVM 平均 0.65 小时（最高 7.89 小时，前 40 个 element/reduce 用手写模板 <10s）；\n• Ansor 对全算子均建搜索空间，平均 0.66 小时（最高 2.17 小时）；\n• ROLLER-top1 平均仅 0.43 秒（绝大多数 < 1s）；ROLLER-top10 平均 13.3 秒（最慢仅 43s，主要花在 nvcc 编译与 10 个候选上卡复测）。"
            },
            {
                "subtitle": "Batch 扩展性结论（Fig 12 & Fig 13 摘要）",
                "body": "BERT MatMul 随 M 从 512 扩至 16K，ROLLER 呈完美线性缩放且媲美 cuBLAS，比不稳定的 TVM 平均快 11.2×（最高 36.1×）；ResNet Conv2D 平均比 Ansor 快 1.25×、比 TVM 快 1.54×（Ansor 在 batch>2048 时直接搜索失败）。"
            }
        ],
        "callout": "规模壁垒：越是大算子、大 Batch，传统搜索空间越膨胀且易失败，而 ROLLER 因内存容量限制使得递归深度有严格上界，编译耗时几乎恒定。"
    },
    {
        "id": 39,
        "type": "full_img",
        "section": "5.1 SCALING WITH OPERATOR SIZE",
        "title": "5.4 扩展性实测详图：MatMul（BERT）与 Conv2D（ResNet）随 Batch 缩放",
        "subtitle": "直观验证 ROLLER 构造方案在不同问题规模下的强线性可扩展性",
        "img": "assets/paper_figs/fig12_13_scaling.png",
        "img_caption": "论文 Figure 12 (BERT MatMul M=512~16K) 与 Figure 13 (ResNet Conv2D Batch=128~8192)",
        "points": [
            {
                "subtitle": "Figure 12: BERT MatMul 紧咬 cuBLAS",
                "body": "从 M=512 到 M=16K，ROLLER-top1/top10 与 cuBLAS 曲线几乎重合，完美线性扩展；TVM 在 M=1024 等位置剧烈抖动落败（慢达 36.1×）。"
            },
            {
                "subtitle": "Figure 13: ResNet Conv2D 大 Batch 下的稳健优势",
                "body": "在 Batch > 2048 以后，Ansor 因默认配置搜索空间过深完全找不到合法内核（柱条消失），TVM 呈亚线性退化；ROLLER 稳健反超两者 1.25×~1.9×。"
            }
        ]
    },
    {
        "id": 40,
        "type": "split_img",
        "section": "5.1 TENSORCORE & SMALL/IRREGULAR OPS",
        "title": "5.5 TensorCore 支持、小算子缩减与不规则形状优化（Fig 15–17）",
        "subtitle": "客观直面 ROLLER 的强项与短板——实事求是的顶会实验典范",
        "img": "assets/paper_figs/fig15_16_tc_small.png",
        "img_caption": "论文 Figure 15 (TensorCore MatMul) 与 Figure 16 (小算子 rTile Shrinking 对比)",
        "points": [
            {
                "subtitle": "TensorCore 评测（Fig 15）",
                "body": "对齐 16×16×16 片元后，ROLLER 在 4 个大 MatMul 上可秒级跑通 TensorCore（与手工汇编优化的 cuBLAS 差距在 43% 以内）；而 TVM 即使把步数加到 10,000 步仍在 3/4 算子上失败（Ansor 不支持 TensorCore）。"
            },
            {
                "subtitle": "小算子 rTile Shrinking（Fig 16）：客观承认短板",
                "body": "缩小 rTile 匹配 SM 并行度（Roller-S vs Roller-O）平均提速 2.3×，并比 TVM 快 6.6×；但小算子仍比 Ansor 慢约 50%——作者坦诚承认：并行度不足的小算子适合进一步叠加小范围搜索微调。"
            },
            {
                "subtitle": "不规则形状 Axis Fusion（Fig 17 实测结论）",
                "body": "通过轴融合（Roller-F）平均提速 1.5×，再叠加容忍度 ε=0.4~1.0 的张量填充，逐步逼近甚至赶超 Ansor。"
            }
        ],
        "callout": "科学严谨性：不掩盖在 TensorCore（距汇编库 43%）和小算子（慢于 Ansor 50%）上的差距，反而清晰界定了未来可与搜索结合的边界。"
    },
    {
        "id": 41,
        "type": "split_img",
        "section": "5.1 MICRO-PERF MODEL VALIDATION",
        "title": "5.6 微性能模型准确度验证：Figure 18 三层吞吐实测 vs 建模拟合",
        "subtitle": "在对称/对齐条件下，解析公式如何精准复现硬件 DRAM、Shared Memory 与 Compute 曲线？",
        "img": "assets/paper_figs/fig18_micro_perf.png",
        "img_caption": "论文 Figure 18: 不同每块线程数 T (32~1024) 与块数 B (10~2560) 下建模与实测吞吐对比",
        "points": [
            {
                "subtitle": "三层物理吞吐曲线高度吻合",
                "body": "图中横轴扫描 T=32~1024、B=10~2560 全部配置：\n• 底部 Compute (GFLOPS)：模型圆圈与实测三角几乎完全重合；\n• 中部 SRAM (GB/s)：在 T≥128（≥4 warps）后实测与建模精确贴合在 ~12,000 GB/s 平台；\n• 顶部 DRAM (GB/s)：B 足够大占满 SM 后迅速逼近 ~820 GB/s 饱和平台。"
            },
            {
                "subtitle": "微小的偏差区解释了“为何还需 Top-10”",
                "body": "在 T=32, B 较小区间，模型高估了未饱和阶段的 DRAM/SRAM 吞吐（因小规模发射延迟受调度非线性影响）。好在 ROLLER 优化目标是拉向饱和区，且 Top-10 复测足以兜底。"
            }
        ],
        "callout": "直接呼应 L07-01 P30–31：正如模拟器课程讲授的“只要观察的核心排序现象正确，轻量抽象模型完全可行且快几个数量级”。"
    },
    {
        "id": 42,
        "type": "full_img",
        "section": "5.1 UTILIZATION & ABLATION (TABLE 2 & 3)",
        "title": "5.7 硬件资源利用率（Table 2）与四大对齐消融实验（Table 3）",
        "subtitle": "量化证明：绝大多数算子跑满硬件极限，且每一条对齐规则都贡献了实打实的加速",
        "img": "assets/custom_figs/custom_ablation_util.png",
        "img_caption": "依据论文 Table 2 与 Table 3 原文真实数字绘制：饱和层利用率分布与增量对齐消融加速",
        "points": [
            {
                "subtitle": "Table 2: 66% 算子直达 90~100% 硬件物理极限",
                "body": "在 119 个算子饱和层（计算屋顶或带宽平台）：78 个 (66%) 达 90–100%，22 个 (18%) 达 80–90%，合计 84% 算子资源利用率 > 80%。低于 80% 的仅 19 个，均为并行度不足的小算子。"
            },
            {
                "subtitle": "Table 3: 四大对齐规则增量消融 (1.00× → 1.94×)",
                "body": "从无对齐 Baseline 出发依次开启规则：+MemAlign (1.42×) → +EUAlign (1.88×) → +ShapeAlign (1.92×) → +BankAlign (1.94×)。其中内存事务与执行单元对齐贡献了最核心的 1.88× 跃升。"
            }
        ]
    },
    {
        "id": 43,
        "type": "full_img",
        "section": "5.1 END-TO-END MODELS (TABLE 4)",
        "title": "5.8 端到端模型评测：BERT-Large、ResNet、NASNet 与 LSTM（Table 4）",
        "subtitle": "在 V100 上结合 Rammer 运行时，实现百倍编译加速下的全方位端到端部署",
        "img": "assets/custom_figs/custom_e2e_table4.png",
        "img_caption": "依据论文 Table 4 原文数字绘制：端到端编译耗时（小时 vs 秒）与 V100 推理延迟对比",
        "points": [
            {
                "subtitle": "编译时间暴降与大型模型稳定性",
                "body": "BERT-Large 上 XLA 爆显存 (OOM)、TRT 超 2GB protobuf 失败、Ansor 搜不出合法程序（改用 TVM 耗时 30.9h 且慢至 46,847ms）；NASNet 上 Ansor 搜 41.8h 仅完成 32%。而 Rammer+Roller 分别仅用 371s 和 668s 即编完。"
            },
            {
                "subtitle": "端到端延迟全面领先",
                "body": "BERT-Large 上 Rammer+Roller 达 4,850ms（快于 TF 5,186ms 与 Rammer+Ansor 5,466ms）；LSTM 上得益于 Rammer 算子间并发+ROLLER 极速内核，延迟骤降至 20ms（对比 TF 141ms 快 7×，比 TRT 31ms 与 Ansor 84ms 更优）。"
            }
        ]
    },
    {
        "id": 44,
        "type": "split_img",
        "section": "5.2 CROSS-PLATFORM EVALUATION",
        "title": "5.9 跨架构泛化实证：K80、AMD MI50 与 Graphcore IPU（Table 5/6 & Fig 19）",
        "subtitle": "当生态成熟度越低时，基于第一性原理的构造编译优势越具显著的",
        "img": "assets/paper_figs/fig19_ipu.png",
        "img_caption": "论文 Figure 19: Graphcore IPU 上各 MatMul/Conv2D 内核延迟对比（对数坐标，越低越好）",
        "points": [
            {
                "subtitle": "NVIDIA K80 (Table 5) 与 AMD MI50 (Table 6)",
                "body": "• K80：在全量 119 算子上超越 CudaLib / TVM / Ansor 的比例高达 82.4% / 65.5% / 71.4%。top-1 平均编译仅 5.24ms，top-10 仅 12.3s；\n• AMD MI50：超越官方 RocLib 比例高达 73.1%（远高于 V100 的 59.7%，因 ROCm 库不如 CUDA 成熟），top-1 平均编译 0.24s，top-10 仅 7.69s。"
            },
            {
                "subtitle": "Graphcore IPU（Fig 19）：全线优于官方库（最高 9.2×）",
                "body": "在全新 MIMD 分布式芯片 IPU 上，ROLLER 生成的内核在全部算子上击败 Graphcore 官方 PopART 库（平均快 3.1×、最高达 9.2×），且比魔改版 Ansor 平均快 2.9%，而 Ansor 在 IPU 上因设备编译器极慢需要搜数小时。"
            }
        ],
        "callout": "战略价值：如论文结论所言，ROLLER 为新兴 AI 芯片厂商提供了一条摆脱“十年人工调库诅咒”的高速生态通路。"
    },

    # =========================================================================
    # Module 6: 6 Discussion, 7 Related Work & 8 Conclusion (P45 - P48)
    # =========================================================================
    {
        "id": 45,
        "type": "cards",
        "section": "6 DISCUSSION & FUTURE WORK",
        "title": "6.1 论文自我解剖：四大局限性与未来演进方向（§6）",
        "subtitle": "最见学者功底的一节——作者主动暴露当前体系在何种边界下会失效",
        "points": [
            {
                "subtitle": "局限 1：依赖高级设备编译器 nvcc（保守寄存器限制）",
                "body": "由于 nvcc 会私自申请寄存器导致不可预测的 Spill，ROLLER 被迫把 V100 寄存器预算压到 96/thread。未来方向：直接生成底层汇编（如 NVIDIA PTX）绕开高级编译器干扰。"
            },
            {
                "subtitle": "局限 2：部分设备缺少公开硬件参数（如移动端 GPU）",
                "body": "手机 GPU 等往往不公开缓存行/事务长度/Bank 结构，未来需引入类似 Romou (MobiCom '22) 的自动硬件参数探测技术。"
            },
            {
                "subtitle": "局限 3：HAL 假设核间同构对称，在 NUMA 架构下失准",
                "body": "如果设备存在非统一内存访问（NUMA，呼应课件 L06-02 P31 Cori 节点分析），同样一个 rTile 在不同物理节点局部性表现截然不同，导致静态微模型产生误差。"
            },
            {
                "subtitle": "局限 4：稀疏算子破坏负载均衡假设",
                "body": "稀疏矩阵不同 rTile 内非零元密度迥异，破坏了 Scale-out 同构均衡假设，需结合上层稀疏感知编译器（如同期 OSDI '22 SparTA）联合解决。"
            }
        ],
        "callout": "批判思考：这 4 条边界恰恰指明了后续顶会（如 Welder OSDI '23、Ladder OSDI '24、SparTA）的演进路线。"
    },
    {
        "id": 46,
        "type": "table",
        "section": "7 RELATED WORK",
        "title": "6.2 相关工作全景横向对比矩阵（§7）",
        "subtitle": "梳理张量编译领域的四大技术流派，厘清 ROLLER 的精确历史坐标",
        "headers": ["技术流派", "代表系统 / 论文", "核心思想与优势", "主要局限与 ROLLER 对比"],
        "rows": [
            ["基于 ML 搜索的编译器", "TVM / AutoTVM / FlexTensor / Ansor (OSDI '20)", "无需手工模板，探索多层循环变换组合空间，极限性能强", "搜索空间达百万级，实机测时耗时 0.65h~数天；ROLLER 构造提速 >1000×"],
            ["多面体编译模型 (Polyhedral)", "Tiramisu (CGO '19) / AKG (PLDI '21) / TC", "将循环优化转为整数规划问题，数学依赖分析严密", "求解耗时久，且难以显式刻画 Bank、Warp、TensorCore 等微架构对齐约束"],
            ["块级/原语级抽象", "Triton (MAPL '19) / TPPs / MLIR / TensorIR", "Triton 让程序员写块级 CUDA；TPPs 限定 2D 原语", "Triton 仍需程序员手动设块大小与调度策略——这正是 ROLLER 自动解决的问题"],
            ["图级调度与算子库", "XLA / Rammer (OSDI '20) / CUTLASS / DREW", "Rammer 专注算子间并发 (rTask)；CUTLASS 模板性能极高", "ROLLER 正交互补：与 Rammer 配合端到端部署，rTile 可直接为其构建高效 rTask"]
        ],
        "callout": "定位：ROLLER 完美补齐了从“Triton/TensorIR 块级语义”到“Rammer/XLA 图级调度”中间最缺失的‘自动化硬件对齐平铺决策大脑’。"
    },
    {
        "id": 47,
        "type": "cards",
        "section": "8 CONCLUSION",
        "title": "6.3 论文总结（经典三段式学术收官）",
        "subtitle": "回顾动机、方法、量化成就与行业历史意义",
        "points": [
            {
                "subtitle": "1. 提出了什么？（What）",
                "body": "提出了非传统、基于构造的深度学习张量编译器 ROLLER，以硬件对齐的 rTile 抽象和层级 rProgram 数据流流水线取代了传统的嵌套循环组合搜索。"
            },
            {
                "subtitle": "2. 核心怎么做的？（How）",
                "body": "利用四条硬件物理对齐规则将合法形状压缩至极小范围；采用 Scale-up-then-Scale-out 递归构造算法逐层填满计算核心并扩展全卡；借助基于 HAL 的轻量微性能模型在无反复真机评估下瞬时排序。"
            },
            {
                "subtitle": "3. 取得了什么结果与影响？（Impact）",
                "body": "在 NVIDIA V100/K80、AMD MI50 与 Graphcore IPU 上以秒级（平均 0.43s top-1）编译生成高性能内核，媲美乃至击败搜了几小时的 Ansor 与官方库；为新兴 AI 芯片打破软件生态壁垒开辟了全新道路。"
            }
        ],
        "callout": "学术升华：ROLLER 证明了在 AI 编译器领域，深刻理解体系结构物理约束往往比堆砌更复杂的搜索算法更具颠覆力。"
    },
    {
        "id": 48,
        "type": "cards",
        "section": "CRITICAL THINKING",
        "title": "6.4 精读后的批判性思考（仿范例风格：我的 4 个深度追问）",
        "subtitle": "不盲从顶会，站在课程所学与实战角度对 ROLLER 提出深度技术审视",
        "points": [
            {
                "subtitle": "疑问 1：Top-10 复测是否意味着彻底摆脱“实机依赖”仍差临门一脚？",
                "body": "在 V100 上 top-1 编译仅 0.43s，但为了达到更高性能往往跑 top-10（均值跳升至 13.3s、最慢 43s），恰因为 nvcc 黑盒优化不可控。如果直接下沉到 PTX/SASS 发射，才能真正实现 100% 静态零实机秒级编译。"
            },
            {
                "subtitle": "疑问 2：单算子极致的 rTile 对多算子跨层融合是否最优？",
                "body": "ROLLER 先做图调度再单算子内构 rTile。实际上，有时为了避免把中间巨大矩阵写回 DRAM，前驱算子需要迁就后继算子的输出平铺（这正是微软后续 OSDI '23 Welder 提出 Tile-Graph 解决的问题）。"
            },
            {
                "subtitle": "疑问 3：大矩阵外层与硬件对齐假设对 LLM 动态变长输入的适应度？",
                "body": "在当前大模型推理（如 Prefill/Decode 变长 seq_len）中，形状每请求一变，0.43s 若在请求关键路径上仍偏慢，但非常适合按常见分桶尺寸提前数秒 JIT 预热。"
            },
            {
                "subtitle": "疑问 4：如何把微模型扩展支持稀疏与非对称 NUMA 芯片？",
                "body": "现代多 Chiplet GPU（如双芯封装）已开始呈现 NUMA 局部性差异，如何把跨 Die 通信带宽建模引入 HAL 的 MemPerf，是一个极具价值的科研延续方向。"
            }
        ],
        "callout": "思考深度体现：看懂一篇顶会不仅要复述它做对了什么，更要洞察它的假设边界在何处失效。"
    },

    # =========================================================================
    # Module 7: 9 课程知识点全景关联映射与个人工程闭环 (P49 - P58 — 冲刺 99 分!)
    # =========================================================================
    {
        "id": 49,
        "type": "full_img",
        "section": "MODULE 07 · L01–L07 全景关联",
        "title": "7.1 课程知识点关联全景图：贯通 L01–L07 与个人基础",
        "subtitle": "响应 L01 P6 评分标准（‘至少两处细节与课程知识点关联’）——本报告建立全七讲立体映射",
        "img": "assets/custom_figs/custom_l01_l07_map.png",
        "img_caption": "自绘全景图谱：个人 mlsys-learning-lab 工程基础 × ROLLER 核心架构 × 课程 L01–L07 知识体系",
        "points": [
            {
                "subtitle": "L01–L05 基础架构与 CUDA 编程",
                "body": "覆盖 SIMT Warp 对齐、Memory Coalescing 事务对齐、Shared Memory 32-Bank 冲突消除、Blocked+Interleaved 划分及 L05-02 P87 思考题彻底解答。"
            },
            {
                "subtitle": "L06–L07 性能模型与评估专讲",
                "body": "深度衔接 L06-02 层次化 Roofline 模型（Capacity Wall & Compute Roof）、L06-01 三大定律与 BSP 超步模型、L07-01 分析模型 vs 模拟器权衡，以及 L07-02 OpenMP 共享内存对比。"
            }
        ]
    },
    {
        "id": 50,
        "type": "split_img",
        "section": "课程关联点一 · L06-02 & L02",
        "title": "7.2 关联一：L06-02 层次化 Roofline 模型与 ROLLER Scale-up 算法",
        "subtitle": "将 L06-02 专讲的 Hierarchical Roofline、Machine Balance 与 Locality Walls 精准映射到 Figure 8",
        "img": "assets/custom_figs/custom_hierarchical_roofline.png",
        "img_caption": "自绘 NVIDIA V100 层次化 Roofline 图：展示从 Naive (0.25) → Tiled (4.0) → ROLLER rTile (32.0) 的爬坡轨迹",
        "points": [
            {
                "subtitle": "1. 层次化多屋顶（L06-02 P25–29） ↔ 三层 rProgram",
                "body": "L06-02 指出真实芯片有多层存储屋顶（Registers / SMEM ~13.8 TB/s / L2 ~3.1 TB/s / DRAM 900 GB/s）。ROLLER 的 rProgram 恰好在 L0→L1→L2 上分别构造适配每层带宽与容量的 rTile。"
            },
            {
                "subtitle": "2. Capacity Miss & Roof 截断（L06-02 P41） ↔ Fig 8 Line 13/17",
                "body": "L06-02 讲授的‘缓存容量未命中 (Capacity Miss)’在 ROLLER 里对应 Line 13 `MemFootprint(T') > mem.Capacity()`；L06-02 的 Machine Balance 拐点（V100 FP32 = 15.7T / 900GB/s = 17.4 FLOP/B）恰好对应 Line 17 `MemPerf(T') > MaxComputePerf`——一触及算力屋顶即停止盲目放大。"
            },
            {
                "subtitle": "3. DataReuseScore = Roofline 边际爬坡梯度",
                "body": "每次按最大 Si 扩张维度，正是在图上以最短消耗向右上方跨越 DRAM 斜坡、挺进 Compute-Bound 平台区。"
            }
        ],
        "callout": "核心映射：L06-02 提供瓶颈诊断的 Roofline 分析框架，ROLLER Fig 8 则将其转化为编译器内的自动构造判据。"
    },
    {
        "id": 51,
        "type": "cards",
        "section": "课程关联点二 · L05-01 & L05-02",
        "title": "7.3 关联二：L05 CUDA 存储层次、合并访存与 32-Bank 冲突消除",
        "subtitle": "对比课件 L05-01/02、个人笔记 02-Bank-Conflict.md 与 ROLLER 精确 Padding 公式",
        "points": [
            {
                "subtitle": "1. L05-01 内存合并 (Coalescing) ↔ MemAlign (+42% 提速!)",
                "body": "课件 L05-01 深入对比了合并访存与跨步访存对内存控制器的巨大影响。ROLLER 在 §3.1 强行要求 leading dimension 必须是硬件事务长度倍数（V100 设 32B = 8 float，MI50 设 64B），Table 3 消融实证仅此一条就带来 1.42× 累计提速。"
            },
            {
                "subtitle": "2. L05-02 共享内存与 Bank 冲突 ↔ storage_padding 通用公式",
                "body": "我在个人笔记 `02-Bank-Conflict.md` 与 `code/rtile_gemm.cu` 中针对 V100（B=32, L=4B）手动写 `s_A[128][8+1]`；ROLLER 进一步给出通用代数公式：\n    pad = (BL − N mod (BL) + L · ⌈n / L⌉) mod (BL)\n并通过 TVM `storage_align` 自动注入——不仅覆盖 V100 (L=4B)，连 K80 的特殊 8 字节 Bank 宽度 (L=8B) 也能自动算准。"
            },
            {
                "subtitle": "3. L05-01 SIMT Warp 执行 ↔ EUAlign (1.42× → 1.88×)",
                "body": "Warp=32 / Wavefront=64 约束直接保证无半残 Warp 和分支掩码空泡，把累计性能拉升至 1.88×。"
            }
        ],
        "callout": "印证闭环：课件 L05 阐明了 Bank 冲突与非合并访存的硬件成因，ROLLER 用三条构造约束在编译期将其系统消除。"
    },
    {
        "id": 52,
        "type": "cards",
        "section": "课程关联点三 · L06-01",
        "title": "7.4 关联三：L06-01 可扩展性定律、并行效率与 BSP 超步模型",
        "subtitle": "用 L06-01 经典理论工具，重新审视 ROLLER 的实验缩放与片上执行模型",
        "points": [
            {
                "subtitle": "1. Amdahl / Gustafson 强弱扩展性 ↔ Fig 12–13",
                "body": "L06-01 P48–59 区分了强扩展性（固定规模加核，受限于串行比例 f）与弱扩展性（随资源同步扩大规模）。Fig 12–13 正验证了当问题规模（M/Batch）扩大时，ROLLER 的计算开销占比压倒了固定发射开销，实现近似线性缩放；而小算子并行度不足（Fig 16）则体现了有限并行粒度下受 Amdahl 限制，需靠 Shrinking 切出更多并发块。"
            },
            {
                "subtitle": "2. 并行效率 E(p) = T1 / (p · Tp) ↔ Table 2 利用率分布",
                "body": "L06-01 P30 将并行效率定义为处理器利用率之比。Table 2 显示 ROLLER 让 66% 算子效率达 90–100%、84% 算子 >80%，逼近成本最优（Cost-Optimal）。"
            },
            {
                "subtitle": "3. BSP 模型 Tp = w + g·h + l ↔ GPU Block 超步映射",
                "body": "L06-01 P89–100 的 BSP 模型将并行划分成“本地计算(w) → 通信(g·h) → 屏障同步(l)”的超步（Supersteps）。这精确对应 GPU rProgram 内核循环中的每一次 K 步迭代：Load(g·h) → `__syncthreads()`(l) → 外积 Compute(w) → `__syncthreads()`(l)。"
            }
        ],
        "callout": "理论升华：原本用于跨节点集群分析的 BSP 超步公式，在 GPU 片上线程块内层循环上具有一致的数学同构。"
    },
    {
        "id": 53,
        "type": "cards",
        "section": "课程关联点四 · L07-01",
        "title": "7.5 关联四：L07-01 性能评估与模拟：分析模型 vs 周期模拟器 vs 真机",
        "subtitle": "呼应课件 L07-01 P29–31 关于“抽象模型误差与观察核心现象”的评估准则",
        "points": [
            {
                "subtitle": "1. 模拟/评估方法谱系的精度-速度权衡（L07-01 P10–28）",
                "body": "• 周期级全系统模拟器（如 gem5 / GPGPU-sim）：极慢（秒级仿毫秒），且误差有时仍超 40%（L07-01 P30）；\n• 真机逐个编译评测（Ansor）：每算子 2000+ 步耗时 0.66h~数天；\n• ROLLER 分析型微性能模型：基于一次性离线标定 + 解析流量/屋顶公式，速度比真机快 3 个数量级。"
            },
            {
                "subtitle": "2. 呼应 L07-01 P31 核心论断：‘规范和抽象误差并不意味着不准确’",
                "body": "L07-01 P31 指出：“只要使我们最希望观察到的现象（排序趋势）是正确的就可以”。ROLLER 的微模型虽在 T=32 未饱和区有偏差（Fig 18），且无法预知 nvcc 隐式寄存器（§4），但它并不需要精确预测每个配置绝对秒数——只需精准锁定高吞吐饱和区并把真正的好配置排进 Top-10，再交由 Kernel Profiler 仅花 13 秒收尾精选。"
            }
        ],
        "callout": "跨章节共鸣：L07-01 阐述了模拟器抽象的评估哲学，ROLLER 则是这一哲学在编译器代价模型中的工程落地。"
    },
    {
        "id": 54,
        "type": "cards",
        "section": "课程关联点五与六 · L03/L04/L07-02/L01",
        "title": "7.6 关联五与六：任务划分、负载均衡与 CPU OpenMP 体系对比",
        "subtitle": "横跨 L03、L04-01/02 与 L07-02，系统对照共享内存多线程与 GPU 数据并行异同",
        "points": [
            {
                "subtitle": "关联五（L03 & L04）：Blocked/Interleaved 协同与负载均衡",
                "body": "• L03 P9–15（Blocked vs Interleaved）：外层 rProgram 分配到 SM/Block 采用 Blocked（连续大块护局部性）；内层 256 线程搬运 B 矩阵采用 Interleaved（步长 32 轮流读护 Coalescing）；\n• L04-01（负载均衡）& L04-02（局部性）：Scale-out 把归约轴留在同核复用；小算子用 rTile Shrinking 打破 4/80 SM 饥饿（提速 2.3×），正是课件‘平衡并行度与开销’的典范。"
            },
            {
                "subtitle": "关联六（L01 & L07-02）：‘FAST != EFFICIENT’ 与 OpenMP 架构对比",
                "body": "• L01 P108 强调‘跑得快不等于高效利用硬件’——ROLLER Table 2 直接核查硬件理论利用率（66% 达 90–100%）；\n• 对比 L07-02 OpenMP 共享内存编程：CPU 通过硬件 Cache 一致性隐式管理多核共享（易踩 False Sharing 伪共享，需 `#pragma omp flush`）；GPU 则用显式 Scratchpad Shared Memory + rTile 对齐规避了硬件一致性协议的巨大面积代价。同时 L07-02 / L06-02 强调的 NUMA 局部性也恰印证了 ROLLER §6 在 NUMA 芯片上失准的原因。"
            }
        ],
        "callout": "全景贯通：L01 至 L07 全部七讲核心课程知识点均与论文技术细节形成双向互证。"
    },
    {
        "id": 55,
        "type": "code_split",
        "section": "课程思辨 · L05-02 Page 87 思考题",
        "title": "7.7 课件思考题剖析：系统解答 L05-02 Page 87 矩阵乘法考问",
        "subtitle": "以课件原版代码与 ROLLER / 个人实践 code/rtile_gemm.cu 对照回答“主要性能问题是什么？主要限制是什么？”",
        "code": "// 课件 L05-02 Page 79-86 原型代码\n__global__ void MatrixMultiplyKernel(\n    const float* devM, const float* devN,\n    float* devP, const int width) {\n  int tx = threadIdx.x, ty = threadIdx.y;\n  float pValue = 0;\n  for (int k = 0; k < width; k++) {\n    float m = devM[ty * width + k];\n    float n = devN[k * width + tx];\n    pValue += m * n;\n  }\n  devP[ty * width + tx] = pValue;\n}\n// Page 85-86 启动配置：\ndim3 threads(width, width);\ndim3 blocks(1, 1); // 单 Block 启动限制\nMatrixMultiplyKernel<<<blocks, threads>>>(...);",
        "points": [
            {
                "subtitle": "考问 1：主要性能问题是什么？（Performance Bottlenecks）",
                "body": "① 极度受限于 DRAM 带宽（L06-02 Roofline）：每算 1 个乘加（2 FLOP）需从全局显存读 2 个 float（8 Bytes），无片上复用，运算强度仅 AI = 0.25 FLOP/Byte，远低于 V100 拐点 17.4，95%+ 时间在等访存（参考 Fig 1a）；\n② 访存与缓存局部性差：未利用 Shared Memory 与寄存器复用，且 devM 行内同一元素在循环 k 内虽可被 Warp 广播但缺乏块级跨线程重用，整体读取膨胀 width 倍。"
            },
            {
                "subtitle": "考问 2：主要限制是什么？（Architectural Limitations）",
                "body": "① 单 Block 线程上限崩溃：硬件限制每 Block 最多 1024 线程，`dim3 threads(width, width)` 一旦 width > 32（如 33×33=1089）直接非法崩溃。\n② SM 算力极度闲置（L04-01）：`blocks(1, 1)` 只用 1 个 SM，其余 79 个 SM 全空闲，理论利用率 < 1.25%。"
            },
            {
                "subtitle": "ROLLER 构造式解法（已写入 code/rtile_gemm.cu）",
                "body": "Grid 二维切块铺满全卡 80 SMs 解除规模与核数限制；L1 128×128×8 + Bank Padding + L0 8×8 寄存器外积将 AI 拉升 128× 至 32.0 FLOP/Byte，跨过 V100 算力拐点。"
            }
        ],
        "callout": "对照实证：我在 code/rtile_gemm.cu 中同时内置了 L05-02 诊断、16×16 Tiled 与 128×128×8 rTile 三个核函数及随机校验。"
    },
    {
        "id": 56,
        "type": "cards",
        "section": "个人实践闭环 · CODE 复现",
        "title": "7.8 个人工程闭环：mlsys-learning-lab × micro_perf_model.py 实测",
        "subtitle": "复现 ROLLER §3.1–§3.3 算法并在 Table 1 真实算子尺寸上验证物理构造效果",
        "points": [
            {
                "subtitle": "1. code/micro_perf_model.py 实跑验证（Table 1 M0/M1/M2 & 小算子）",
                "body": "• Table 1 M0 (65536×1024×2)：合法候选缩至 147 个，由于 K=2 精确对齐，`Shape Padding 冗余 = 0.0%`，Top-1 达 12.8 Waves（98.5% 效率）；\n• Table 1 M1 (128×1000×4032)：自动识别非整除 N=1000，选出 32×64×32（ε 浪费仅 2.4%）；\n• Table 1 M2 (65536×4096×1024)：构造出 256×256×8，4096 Blocks 跑满 98.5% SM 波次，DRAM AI = 64.0 > 17.4 拐点；\n• 小矩阵 (256×256×256)：自动触发 Scale-out Shrinking 缩至 32×32×32 切出 64 Blocks 挽救 SM 利用率。"
            },
            {
                "subtitle": "2. 衔接个人年度项目路径（Infra Introduction.md）",
                "body": "对照我的长期路线（单卡 LLM 推理优化：RMSNorm/SwiGLU 融合、低精度评测与 Runtime 调度）：今天深入掌握的 ROLLER rTile 对齐与层次化 Roofline 分析，正是我下一步编写高精度融合算子、利用 Nsight Compute 诊断带宽/算力瓶颈的核心理论支撑。"
            }
        ],
        "callout": "全部代码、LaTeX 报告与分层学习手册均已归档至项目 GitHub 仓库，便于老师直接查阅：",
        "repo_url": REPO_URL
    },
    {
        "id": 57,
        "type": "table",
        "section": "课程知识点映射汇总表",
        "title": "7.9 课程 L01–L07 知识点与 ROLLER 精读映射总览（评分核查表）",
        "subtitle": "清晰对照《L01 Page 6 大作业评分标准》，一目了然呈现七大关联细节",
        "headers": ["课程课件模块", "核心讲授知识点", "ROLLER 论文对应机制与章节", "本大作业对应页面与代码"],
        "rows": [
            ["L01 课程导论", "FAST != EFFICIENT；算力/功耗/效率权衡", "Table 2 检查 119 算子饱和层硬件资源利用率", "P42 · custom_ablation_util.png"],
            ["L02 & L06-02", "层次化 Roofline、Machine Balance、Capacity Wall", "Fig 8 Line 13 容量墙与 Line 17 算力屋顶截断", "P24, P50 · custom_hierarchical_roofline.png"],
            ["L03 编程模型", "Blocked 阻塞划分 vs Interleaved 交叉指派", "外层块级划分护局部性 + 内层 Warp 交叉合并读", "P54 · code/rtile_gemm.cu"],
            ["L04-01/02", "负载均衡、静态/动态调度、局部性与通信缩减", "Scale-out 归约轴同核复用 + 小算子 rTile Shrinking", "P25, P40, P54 · Fig 16 (2.3×)"],
            ["L05-01/02", "SIMT Warp、Coalescing、Shared Mem、Bank 冲突", "四大硬件对齐规则 + 精确 Bank Padding 公式", "P17, P51, P55 · Fig 5 & L05-02 P87 答疑"],
            ["L06-01 性能模型", "强弱可扩展性、并行效率 E(p)、BSP 超步公式", "Fig 12–13 线性扩展；Load→Sync→Compute 超步映射", "P39, P52 · Fig 12–13 & Table 2"],
            ["L07-01/02", "分析模型 vs 周期模拟器权衡；OpenMP vs GPU 内存", "微性能模型 + Top-10 复测；对比 CPU 一致性与 NUMA", "P41, P53, P54 · Fig 18 & §6 NUMA 局限"]
        ],
        "callout": "评分自检：已全面达成 7 处细致课程关联（远超 >=2 处基准）、问题梳理清晰、图文结构严密、观点批判独立。"
    },
    {
        "id": 58,
        "type": "cover",
        "section": "汇报完毕 · 敬请指正",
        "title": "汇报总结与在线仓库查阅（Q&A）",
        "subtitle": "以体系结构物理约束指导并行程序构造——从手写 CUDA GEMM 到自动化张量编译的精读闭环",
        "meta": [
            "演示文稿：deliverables/UCAS_HIAS_ROLLER_Presentation.html / .pptx / .pdf（共 58 页，含 14 张原图 + 4 张 Gemini 发丝线定制图）",
            "技术报告：deliverables/UCAS_HIAS_ROLLER_Report.pdf / .tex / .md（霞鹜文楷 LaTeX 风格 + L01–L07 映射）",
            "复现代码：code/rtile_gemm.cu (三代 GEMM 对照) & code/micro_perf_model.py (ROLLER 构造与微模型仿真)",
            "分层学习文档：docs/learning/00–05（L0 导读至 L5 复现与答辩自测，6 篇循序渐进手册）"
        ],
        "repo_url": REPO_URL
    }
]

if __name__ == "__main__":
    print(f"Total slides defined: {len(SLIDES)}")
    for s in SLIDES:
        print(f"P{s['id']:02d} [{s['type']:10s}] {s['title']}")
