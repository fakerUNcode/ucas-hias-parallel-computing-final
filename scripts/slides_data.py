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
]

if __name__ == "__main__":
    print(f"Total slides defined: {len(SLIDES)}")
    for s in SLIDES:
        print(f"P{s['id']:02d} [{s['type']:10s}] {s['title']}")
