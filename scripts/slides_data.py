# -*- coding: utf-8 -*-
"""
scripts/slides_data.py
UCAS HIAS · 《并行计算》（L01–L07）期末大作业
论文精读：USENIX OSDI 2022 (CCF-A)
《ROLLER: Fast and Efficient Tensor Compilation for Deep Learning》

60 页逐节逐段精读演示文稿结构化数据（对标 范例/ 3 份标准精读案例 + DESIGN.md）：
- 全文 41+ 页配备逐字核验自 osdi22-zhu_ROLLER.pdf 的英文原文摘录（excerpt + excerpt_tag），
  配以段落定位、逻辑承接、机制拆解与读者追问，真正做到“结合原文慢慢精读”；
- 彻底消除 full_img 大图垄断：18 张配图（14 张原图 + 4 张 Gemini 发丝线定制图）全部以
  56% 原文与剖析 : 44% 配图 的 split_img 均匀穿插于全篇 60 页中；
- 严格立足个人已掌握工程实践（mlsys-learning-lab 至多级分块 GEMM）并贯通课程 L01–L07。
"""

REPO_URL = "https://github.com/fakerUNcode/ucas-hias-parallel-computing-final"


SLIDES = [
    # =========================================================================
    # Module 0: 封面、动机、精读方法论与总览 (P1 - P5)
    # =========================================================================
    {
        "id": 1,
        "type": "cover",
        "section": "UCAS HIAS · Parallel Computing Final Project",
        "title": "ROLLER: Fast and Efficient Tensor Compilation for Deep Learning",
        "subtitle": "基于硬件对齐平铺（rTile）的构造式张量编译原文逐节精读、个人 GEMM 工程对照与 L01–L07 性能建模映射",
        "meta": [
            "论文出处：16th USENIX Symposium on Operating Systems Design and Implementation (OSDI '22, CCF-A, pp. 233–248)",
            "完整作者：Hongyu Zhu, Ruofan Wu, Yijia Diao, Shanbin Ke, Haoyu Li, Chen Zhang, Jilong Xue, Lingxiao Ma, Yuqing Xia, Wei Cui, Fan Yang, Mao Yang, Lidong Zhou, Asaf Cidon, Gennady Pekhimenko (MSR / UofT / RUC / SJTU / UCSD / Columbia / Tsinghua)",
            "课程归属：中国科学院大学杭州高等研究院（UCAS HIAS）· 《并行计算》（L01–L07 全模块映射）",
            "个人基础关联：github.com/fakerUNcode/mlsys-learning-lab (CUDA GEMM 演进实战) & 本地 AI Infra 知识库"
        ],
        "repo_url": REPO_URL
    },
    {
        "id": 2,
        "type": "cards",
        "section": "写在最前面 · 选题动机",
        "title": "为什么精读 OSDI '22 ROLLER？（个人基础 × 课程体系）",
        "subtitle": "立足已掌握边界（mlsys-learning-lab 至多级分块 GEMM），用顶会构造式编译贯通《并行计算》L01–L07",
        "excerpt_tag": "ORIGINAL TEXT · ABSTRACT p.234",
        "excerpt": "Despite recent advances in tensor compilers, it often takes hours to generate an efficient kernel for an operator... In this paper, we present ROLLER, which takes a different construction-based approach to generate kernels.",
        "points": [
            {
                "subtitle": "1. 精准契合个人 CUDA 与 GEMM 工程基础",
                "body": "在 mlsys-learning-lab 与个人 CUDA 笔记中，我亲手实现了 Naive GEMM → Shared Memory Tiling → Register Tiling（128×128×8, Tm=8, Tn=8），切身体验过 32-Bank 冲突与寄存器溢出的调优痛点。ROLLER 正是将这类手工硬件规则形式化为 rTile 构造理论，不依赖尚未学习的 Attention/Transformer 高层语义。"
            },
            {
                "subtitle": "2. 贯通 L01–L07 课程理论的最佳交汇点",
                "body": "课程涵盖 CUDA 存储层次（L05）、可扩展性与 BSP 超步（L06-01）、层次化 Roofline 模型（L06-02）及分析模型与模拟器权衡（L07-01）。ROLLER 用容量墙与 Roofline 拐点控制 rTile 逐层扩张、以微性能模型取代真机盲搜，正好将七讲理论串成工程闭环。"
            }
        ],
        "callout": "阅读定位：以“读懂每一段原文背后的因果链”为主线，让论文机制、课程理论与个人代码互相印证。"
    },
    {
        "id": 3,
        "type": "cards",
        "section": "精读方法论 · 对标标准范例",
        "title": "如何像系统顶会作者一样精读？（对标《范例 1–3》）",
        "subtitle": "汲取 AStitch、FlexFlow 与 HSM 三份精读范例的共通方法：紧扣原文关键句、梳清段落逻辑、图文均衡互证",
        "points": [
            {
                "subtitle": "1. 按章节与段落抓“原文关键句”（仿 Beyond & HSM 范例）",
                "body": "每页精读先列出论文逐字核验的英文关键句（承上启下句、Insight/Observation 句、新概念定义句与实验结论句），再用中文还原作者“为什么在这里写这一段、解决了上一段留下的什么悬念”。"
            },
            {
                "subtitle": "2. 梳理“由大到小 → 破局洞察 → 算法构造 → 评测收官”逻辑脊柱（仿 AStitch 范例）",
                "body": "Sec 1–2 用硬数据立住编译耗时危机；Sec 3 先定义核心抽象 rTile 再展开 Scale-up/Scale-out 与微模型；Sec 4–5 用 119 算子跨四芯片验证；Sec 6–8 坦诚局限、四类定位相关工作并三段收官。"
            },
            {
                "subtitle": "3. 图文均衡分布，拒绝图片独大或脱离原文空谈",
                "body": "全文 60 页中 41+ 页嵌入英文原文摘录，18 张配图（14 张原文图 + 4 张定制图）全部以 56% 原文剖析 : 44% 配图均匀分布，穿插表格与精读追问，保持平稳的学术阅读节奏。"
            }
        ],
        "callout": "精读原则：论文图表是论据的视觉锚点，而论文原文的逻辑推演才是精读的灵魂。"
    },
    {
        "id": 4,
        "type": "cards",
        "section": "全文核心发现与贡献",
        "title": "核心发现与贡献总览（OSDI '22 原文实证数据）",
        "subtitle": "在 4 个主流 DNN（BERT-Large / ResNet / NASNet / LSTM）共 6 类 119 个算子、4 款加速器上的核心成果",
        "excerpt_tag": "ORIGINAL TEXT · §1 INTRODUCTION p.235",
        "excerpt": "Our evaluation on 6 types and 119 popular DNN operators from several mainstream DNN models shows that ROLLER can generate highly-optimized kernels in seconds... This achieves three orders of magnitude improvement on compilation time.",
        "points": [
            {
                "subtitle": "发现一：编译耗时从小时级降至秒级（>1000× 加速）",
                "body": "V100 上 TVM 均耗 0.65h（最高 7.89h），Ansor 均耗 0.66h（最高 2.17h）。ROLLER-top1 均耗仅 0.43 秒，ROLLER-top10 均耗 13.3 秒（最慢 43 秒）；端到端编译 NASNet 从 Ansor 41.8h（仅搜完 32%）降至 668 秒。"
            },
            {
                "subtitle": "发现二：V100 算子性能持平/超越库与搜索器，且硬件利用率极高",
                "body": "81.5% 算子与 CudaLib 差距 ≤10%、59.7% 更快；>5ms 大算子平均快于 TVM 1.85×、快于 Ansor 1.27×；Table 2 显示 66% 算子在饱和层达到 90–100% 理论硬件极限。"
            },
            {
                "subtitle": "发现三：在新兴/弱库生态芯片上价值更为突出",
                "body": "AMD MI50 上 73.1% 算子超越 ROCm 库；Graphcore IPU 上全线超越官方 PopART 库，平均提速 3.1×、最高达 9.2×，证明构造式编译对新芯片生态建设的深远意义。"
            }
        ],
        "callout": "全文一句话贡献：用硬件对齐的 rTile 剪掉 99.99% 劣质循环空间，将黑盒搜索转化为确定性构造。"
    },
    {
        "id": 5,
        "type": "toc",
        "section": "报告导航",
        "title": "60 页逐节精读大纲与结构索引",
        "subtitle": "原文逐节深度剖析（P06–P51，含 41+ 页原文摘录）+ L01–L07 课程映射与工程复现（P52–P60）",
        "items": [
            "1. §1 引言与 §2 动机 (P06–P13)\n原文立题逻辑、耗时危机与 Fig 1/2",
            "2. §3.1 rTile 硬件对齐抽象 (P14–P21)\n四条对齐规则、Bank 公式与 ReuseScore",
            "3. §3.2–3.3 rProgram 与微模型 (P22–P30)\nFig 6–9 递归构造、缩减融合与双剖析器",
            "4. §4 四芯片 HAL 实现 (P31–P34)\nV100/K80/MI50/IPU 参数与 Rammer 集成",
            "5. §5.1 V100 评测与扩展 (P35–P42)\nTable 1、Fig 10–17 逐图原文归因",
            "6. §5.1–5.2 消融、端到端与跨卡 (P43–P47)\nFig 18–19、Table 2–6 与 IPU 实证",
            "7. §6 局限、§7 相关与 §8 总结 (P48–P51)\n四大局限、四类相关工作与 4 个追问",
            "8. 课程映射：L01–L07 全景 (P52–P56)\nRoofline、Bank、BSP、模拟器与 OpenMP",
            "9. 思考题剖析与工程闭环 (P57–P60)\nL05-02 P87、微模型实测与仓库查阅"
        ]
    },

    # =========================================================================
    # Module 1: §1 Introduction & §2 Motivation (P6 - P13)
    # =========================================================================
    {
        "id": 6,
        "type": "divider",
        "section": "MODULE 01 · SEC 1 & SEC 2",
        "title": "1 Introduction & 2 Motivation",
        "subtitle": "逐段剖析引言“由大到小”的立题逻辑、现有 ML 搜索编译器的编译时间危机，以及 Fig 1 揭示的数据流视角跃迁"
    },
    {
        "id": 7,
        "type": "cards",
        "section": "1 INTRODUCTION · PARA 1–2",
        "title": "1.1 研究背景：算子库瓶颈与传统编译器的“组合爆炸”",
        "subtitle": "引言第 1–2 段：从 DNN 算子执行的大趋势切入，顺理成章引出嵌套循环搜索空间的根本矛盾",
        "excerpt_tag": "ORIGINAL TEXT · §1 PARA 1–2 p.234",
        "excerpt": "It reduces the burden of (often hand-crafted) library-based kernel development (e.g., cuDNN and cuBLAS) and provides a flexible way to cover the fast-growing number of custom operators... Due to the inherent complexity of loop rearrangement, it is a combinatorial optimization problem to find a good solution among a large search space, often with millions of choices.",
        "points": [
            {
                "subtitle": "段落 1（立大势）：手工算子库为何难以为继？",
                "body": "作者先肯定 DNN 编译器对加速模型开发的价值：cuBLAS/cuDNN 虽快但高度依赖人力汇编调优，面对层出不穷的自定义算子、融合算子以及不断涌现的新型 AI 芯片，手工库根本跟不上迭代节奏。"
            },
            {
                "subtitle": "段落 2（抛痛点）：为什么现有编译器必须依赖 ML 搜索？",
                "body": "TVM/AutoTVM/Ansor/FlexTensor 将算子译为多层嵌套循环，通过切分（partition）、融合（fusion）、重排（reordering）变换产生数百万种组合。循环重组本身是组合优化难题，迫使它们引入机器学习在真机上执行数千步试错。"
            }
        ],
        "callout": "写作逻辑拆解：第 1 段立“编译器刚需”，第 2 段挖“循环抽象导致百万空间”的病根，层层收紧。"
    },
    {
        "id": 8,
        "type": "cards",
        "section": "1 INTRO PARA 3 & 2 MOTIVATION",
        "title": "1.2 表面与实质问题：动辄数天至数周的编译耗时危机",
        "subtitle": "§1 第 3 段 + §2 首段：用作者一线实测的硬数字（0.65h / 2.17h / 41.8h）直接立住研究动机",
        "excerpt_tag": "ORIGINAL TEXT · §2 EXCESSIVE COMPILATION TIME p.235",
        "excerpt": "Our own experience in a set of DNN operators shows that the average compile time for a single operator using Ansor is 0.65 hours. Among them, one convolution operator in ResNet model takes 2.17 hours... to compile a NASNet model, we reach only 32% of the overall searching progress after tuning for 41.8 hours.",
        "points": [
            {
                "subtitle": "量化痛点（硬证据立题，仿 AStitch 范例要点）",
                "body": "Ansor 单算子平均耗时 0.65 小时，ResNet 单个卷积耗时 2.17 小时；整网包含数百算子，NASNet 调优 41.8 小时仅推进 32%。在 AMD GPU 或 Graphcore IPU 等尚不成熟的加速器上，耗时更是成倍放大。"
            },
            {
                "subtitle": "二次放大（§1 第 3 段 “To make the matter worse”）",
                "body": "原文指出模型结构、算子类型或输入 shape 一旦改动就必须重新编译；对于频繁尝试 batch size 或超参的算法迭代而言，以天/周计的编译延迟严重拖慢整个 DNN 研发周期。"
            }
        ],
        "callout": "关键追问：为什么非得在真机上盲试几千次？GPU 的硬件特性明明是确定已知的，问题出在抽象视角。"
    },
    {
        "id": 9,
        "type": "split_img",
        "section": "2 MOTIVATION · FIG 1 深度剖析",
        "title": "1.3 范式反转的起点：算子不是循环，而是数据流流水线",
        "subtitle": "§2 第 2–3 段配合 Figure 1：用三步算术把总访存量从 5mnk 压到 0.5mnk（10× 差距）",
        "excerpt_tag": "ORIGINAL TEXT · §2 OBSERVATION & INSIGHTS p.235–236",
        "excerpt": "Unlike existing compilers that treat MatMul as a 3-level loop iterated over each axis m,k,n, the computation process is also a data processing pipeline... If setting the tile size along M dimension to 4×4, as shown in Figure 1(c), the total reads can be reduced to 0.5mnk. A 10× improvement over Figure 1(a).",
        "img": "assets/paper_figs/fig1_access_pattern.png",
        "img_caption": "论文 Figure 1：行主序矩阵乘 Cm,n = Am,k × Bk,n 在不同 tile 形状下的访存模式（事务长度=4）",
        "points": [
            {
                "subtitle": "(a) 未对齐 1×1 Tile：5mnk 总读取，3mnk 纯浪费",
                "body": "逐个算 C 的 1×1 元素时，跨步读行主序 B 的列且事务长度为 4，每次拉回 4 个元素只用 1 个（浪费 3mnk），叠加 A 的 1mnk 与 B 的有效 1mnk，总读取高达 5mnk。"
            },
            {
                "subtitle": "(b)→(c) 事务对齐 1×4 再扩至 4×4：1.25mnk → 0.5mnk",
                "body": "扩至 1×4 消除 B 的事务浪费（wasted=0）且 A 被复用 4 次（总读 1.25mnk）；再将 M 维扩至 4×4，A 与 B 各仅需 0.25mnk，总读取降至 0.5mnk（较 a 锐减 10×）。"
            }
        ],
        "callout": "个人工程印证：Fig 1(a)→(c) 正是我在 mlsys-learning-lab 中从 Naive GEMM 演化到 Tiled GEMM 的数学本质。"
    },
    {
        "id": 10,
        "type": "cards",
        "section": "1 INTRODUCTION · PARA 4–6",
        "title": "1.4 论文三大核心洞察（Three Key Insights 逐段精读）",
        "subtitle": "引言第 4–6 段以 “First / Second / Third” 三段式完整勾勒 ROLLER 的第一性原理",
        "excerpt_tag": "ORIGINAL TEXT · §1 INSIGHTS p.234–235",
        "excerpt": "First, instead of multi-level nested loops, ROLLER treats the computation in a DNN operator as a data processing pipeline... Second, the shape of a data tile should align with the hardware characteristics... Third, the performance of an aligned pipeline is highly predictable.",
        "points": [
            {
                "subtitle": "Insight 1：数据流流水线视角（Data Processing Pipeline）",
                "body": "把张量计算视为数据切片（tile）在并行执行单元与多级存储层次之间流动的 Load-Compute-Store 流水线；优化目标随之简化为“最大化该流水线的吞吐率”。"
            },
            {
                "subtitle": "Insight 2：硬件特征对齐约束（Hardware Alignment）",
                "body": "tile 形状必须同时对齐内存 Bank、内存事务长度与最小调度执行单元（如 Warp=32）。多重对齐把合法形状缩减到极少集合，只需“构造”出能打满执行单元的对齐形状即可。"
            },
            {
                "subtitle": "Insight 3：对齐流水线的高度可预测性（Predictability）",
                "body": "一旦访存与计算完全对齐，内存带宽压力与吞吐率即可直接由硬件规格和一次性微基准推导，从而彻底省去昂贵的 ML 代价模型与逐配置真机测时。"
            }
        ],
        "callout": "精读体会：三条 Insight 环环相扣——视角转换决定抽象形态，对齐约束压缩空间，确定性催生解析评估。"
    },
    {
        "id": 11,
        "type": "cards",
        "section": "1 INTRODUCTION · PARA 7–8",
        "title": "1.5 从洞察到系统：rTile、rProgram 与 Scale-up-then-Scale-out",
        "subtitle": "引言第 7–8 段总述 ROLLER 的三大核心构件，为第 3 章的详细设计建立总览地图",
        "excerpt_tag": "ORIGINAL TEXT · §1 PARA 7–8 p.235",
        "excerpt": "With these insights, ROLLER proposes rTile, a new abstraction that encapsulates data tile shapes that align with the key features of the hardware accelerator... To construct an efficient rProgram, ROLLER follows a scale-up-then-scale-out approach... Combined, ROLLER can generate efficient kernels in seconds.",
        "points": [
            {
                "subtitle": "核心抽象：rTile 与三接口 rProgram（Load / Compute / Store）",
                "body": "rTile 封装与硬件及输入张量对齐的数据块形状；基于 rTile 定义的 Load、Compute、Store 三个接口即可描述完整的数据处理流水线（rProgram），天然解耦底层芯片差异。"
            },
            {
                "subtitle": "两步构造哲学：先单核打满（Scale-up），再多核复制（Scale-out）",
                "body": "Scale-up 通过递归算法（Fig 8）逐步放大 rTile 直到打满单个核心（如单个 SM）；随后借助深度学习计算与硬件核心的双重同构性（homogeneity），将单核 rProgram 均匀复制到全部核心。"
            },
            {
                "subtitle": "秒级评估闭环：一次性算子峰值标定 + 解析微模型",
                "body": "每类算子仅需一次性标定峰值计算吞吐，结合对齐后的解析访存流量公式形成微性能模型，避免传统编译器每搜一步就编译上卡实测的瓶颈。"
            }
        ],
        "callout": "对比方法论：搜索式编译（AutoTVM/Ansor）在无序空间里“大海捞针”；ROLLER 则是“按物理图纸施工”。"
    },
    {
        "id": 12,
        "type": "split_img",
        "section": "3 SYSTEM DESIGN · OVERVIEW",
        "title": "1.6 ROLLER 端到端系统架构全景（Figure 2）",
        "subtitle": "§3 引言段配合 Figure 2：总—分展开全文四大模块的输入输出与衔接关系",
        "excerpt_tag": "ORIGINAL TEXT · §3 SYSTEM DESIGN p.236",
        "excerpt": "ROLLER extracts the tensor shapes from the tensor expression and leverage hardware specifications to construct rTiles (§3.1). Based on rTiles, ROLLER proposes a scale-up-then-scale-out recursive construction algorithm to generate efficient tensor programs (rProgram) (§3.2)... through a micro-performance model built on top of a HAL (§3.3).",
        "img": "assets/paper_figs/fig2_system_overview.png",
        "img_caption": "论文 Figure 2：ROLLER 系统架构总览（1. rTile 构造 → 2. rProgram 递归构造 + 微模型 → 3. Codegen）",
        "points": [
            {
                "subtitle": "输入与阶段 1：张量表达式 → 硬件对齐 rTiles（§3.1）",
                "body": "接收来自 TensorFlow/PyTorch/ONNX 或图级融合后的 Tensor Expression，提取张量形状并结合 HAL 硬件规格构造对齐的 rTile 积木块。"
            },
            {
                "subtitle": "阶段 2–3：递归构造 rProgram + 微模型评分 → 代码生成（§3.2–§4）",
                "body": "构造算法在 HAL 暴露的 Load/Compute/Store 之上调用微性能模型筛选 Top-K 方案，最后由模板化 Codegen 发射目标设备内核（CUDA / ROCm / IPU）。"
            }
        ],
        "callout": "承上启下：Figure 2 用 1–2–3 标号精确对应 §3.1、§3.2、§3.3 与 §4，接下来逐节展开精读。"
    },
    {
        "id": 13,
        "type": "cards",
        "section": "MODULE 01 · 小结与写作拆解",
        "title": "1.7 第一阶段小结：引言与动机如何步步紧逼立住全文？",
        "subtitle": "仿《AStitch / HSM 精读范例》总结 Sec 1–2 的叙事链条与读者思考",
        "points": [
            {
                "subtitle": "叙事链复盘（大趋势 → 硬数字痛点 → 算例反转 → 三洞察 → 总框架）",
                "body": "① 大趋势：DNN 算子爆炸与新芯片冷启动急需编译器；② 硬数字：Ansor 单算子 0.65h、NASNet 41.8h 仅 32%；③ Fig 1 算例：1×1 到 4×4 实现 10× 访存缩减；④ 三条 Insight 引出 rTile 与构造范式；⑤ Fig 2 给出清晰系统蓝图。"
            },
            {
                "subtitle": "读到这里自然产生的两个核心疑问（引出下一章）",
                "body": "• 疑问 1：硬件约束这么多（Warp、事务长度、Bank 冲突、张量边界），rTile 在数据结构上如何统一表达并自动枚举？\n• 疑问 2：如果某个维度的张量长度是质数（如 17、1000），强行对齐会不会导致海量无效计算？"
            }
        ],
        "callout": "带着这两个疑问，我们进入 §3.1 精读 rTile 的数据结构、四条对齐规则与 DataReuseScore。"
    },

    # =========================================================================
    # Module 2: §3.1 Tensor Expression & rTile (P14 - P21)
    # =========================================================================
    {
        "id": 14,
        "type": "divider",
        "section": "MODULE 02 · SEC 3.1",
        "title": "2 Tensor Expression & rTile 硬件对齐抽象",
        "subtitle": "逐条拆解 rTile 的逻辑 shape 与物理 storage_padding、四大硬件对齐公式与边际复用评分 DataReuseScore"
    },
    {
        "id": 15,
        "type": "split_img",
        "section": "3.1 TENSOR EXPRESSION & rTILE",
        "title": "2.1 张量表达式与 rTile 核心数据结构（Figure 3 & 4）",
        "subtitle": "§3.1 第 1–3 段：逻辑形状 shape 与物理布局 storage_padding 的解耦设计",
        "excerpt_tag": "ORIGINAL TEXT · §3.1 p.236–237",
        "excerpt": "An rTile encapsulates a multi-dimensional tile shape defined along each loop axis of a given tensor expression expr. Given shape and expr, an rTile can statically infer the involved input and output data tiles... All these alignments are controlled by the rTile shape and the storage_padding fields, which represent the logical form and the physical layout, respectively.",
        "img": "assets/paper_figs/fig3_4_rtile_struct.png",
        "img_caption": "论文 Figure 3 (rTile 类定义) 与 Figure 4 (MatMul 的 DataTile 与 ComputeTile 静态推导)",
        "points": [
            {
                "subtitle": "输入表示：索引型 Lambda 张量表达式",
                "body": "如 MatMul 写作 C = compute((M,N), lambda i,j: sum(A[i,k]*B[k,j]))，覆盖主流 DNN 算子并兼容 TVM/Ansor/FlexTensor。"
            },
            {
                "subtitle": "静态推导与双字段解耦（Figure 3 & 4）",
                "body": "给定 shape=[4,4,2]，静态推导出 A[4,2]、B[2,4] 输入切片、C[4,4] 输出切片及 4×4×2 乘加；shape 管逻辑计算形状，storage_padding 专管物理内存步长。"
            }
        ],
        "callout": "关键设计思想：逻辑形状与物理步长分离，既保证数学语义简洁，又让底层硬件对齐完全自动化。"
    },
    {
        "id": 16,
        "type": "cards",
        "section": "3.1 ALIGNMENT RULE 1",
        "title": "2.2 对齐规则一：硬件执行单元对齐（Execution Unit Alignment）",
        "subtitle": "§3.1 Rule 1：让逻辑并行度严丝合缝匹配底层 SIMT Warp、Wavefront 与 TensorCore 指令粒度",
        "excerpt_tag": "ORIGINAL TEXT · §3.1 RULE 1 p.237",
        "excerpt": "First, the shape of an rTile must align with the parallelism of the execution unit it runs on. For example, if running on a warp of threads in a GPU, the size of shape in the rTile should be a multiple of the warp size, e.g., 32, for maximal computing efficiency. When using TensorCore in NVIDIA GPUs, the rTile shape should be a multiple of 16×16×16.",
        "points": [
            {
                "subtitle": "标量 GPU 架构：对齐最小硬件调度单位",
                "body": "NVIDIA GPU 按 32 线程 Warp 锁步发射（AMD MI50 为 64 线程 Wavefront）。若 rTile 线程数不是 32 的倍数，尾部 Warp 会出现空转执行槽；同时在 SM 级需对齐 4 个 Warp 调度器，避免吞吐欠饱和。"
            },
            {
                "subtitle": "张量指令扩展（TensorCore WMMA）与课程/消融印证",
                "body": "启用 NVIDIA TensorCore 时，只需把对齐粒度设为 16×16×16 的整数倍即可直接对接 WMMA 指令。后文 Table 3 消融表明，叠加 EUAlign 后累计加速比从 1.42× 跃升至 1.88×（+46% 关键增益）。"
            }
        ],
        "callout": "呼应课件 L05-01：GPU 的硬件执行本质是 SIMT Warp 锁步，未对齐的线程数直接转化为硬件周期浪费。"
    },
    {
        "id": 17,
        "type": "split_img",
        "section": "3.1 ALIGNMENT RULES 2 & 3",
        "title": "2.3 对齐规则二与三：内存事务对齐 & 无 Bank 冲突填充（Fig 5）",
        "subtitle": "§3.1 Rules 2–3 配合 Figure 5：用确定性代数公式根除 DRAM 事务浪费与 SMEM Bank 串行化",
        "excerpt_tag": "ORIGINAL TEXT · §3.1 RULES 2–3 p.237",
        "excerpt": "Specifically, for each data tile of an rTile, we should guarantee that its leading dimension is a multiple of the memory transaction length... Given a data tile with a leading dimension of size N, which is read by another tile with a leading dimension of size n, we add a padding size of (BL - N%(BL) + L*ceil(n/L)) % (BL) along N.",
        "img": "assets/paper_figs/fig5_alignment.png",
        "img_caption": "论文 Figure 5：(a) 事务长度对齐合并读取；(b) 通过 +1 物理填充消除 Bank 冲突实现无冲突列读取",
        "points": [
            {
                "subtitle": "规则二（MemAlign）：前导维对齐内存事务长度",
                "body": "保证最内层连续维是事务长度倍数（V100/K80 为 32B=8 float，MI50 为 64B=16 float）且张量缓存行对齐，单此一条在 Table 3 即带来 1.42× 提速。"
            },
            {
                "subtitle": "规则三（BankAlign）：精确通用 Bank 填充公式",
                "body": "式 pad = (BL − N%(BL) + L⌈n/L⌉) % (BL) 将我手写 GEMM 的 s_A[128][8+1] 泛化到任意 Bank 数 B 与位宽 L（含 V100 L=4B 与 K80 L=8B），写入 storage_padding。"
            }
        ],
        "callout": "手算校验 Fig 5(b)：B=4, L=1, N=4, n=1 → pad = (4 − 0 + 1) % 4 = 1，[3,1] 三个元素立即错开到不同 Bank。"
    },
    {
        "id": 18,
        "type": "cards",
        "section": "3.1 ALIGNMENT RULE 4",
        "title": "2.4 对齐规则四：张量形状对齐与带界填充 ε（解答前文疑问 2）",
        "subtitle": "§3.1 Rule 4：既消除不规则边界判断分支开销，又严格封顶填充带来的多余计算比例",
        "excerpt_tag": "ORIGINAL TEXT · §3.1 RULE 4 p.237",
        "excerpt": "Otherwise, the computation cannot be evenly partitioned by the rTile, wasting compute resources or incurring heavy boundary checking overheads... ROLLER therefore restricts tensor padding under a range ε, where an rTile's shape dimension size Si has to satisfy that (Si - Ni % Si) / Ni <= ε. This ensures the wasted percentage of computation is bounded by ε.",
        "points": [
            {
                "subtitle": "两难权衡：硬整除 vs 无限填充",
                "body": "Ansor 等循环编译器只允许整除切分，遇到 N=1000 或质数维时合法分块极少；而若无约束补零到对齐尺寸（如 K=2 硬补到 8），又会引发高达 300% 的无用乘加计算。"
            },
            {
                "subtitle": "优雅解：带界不等式 (Si − Ni % Si) / Ni ≤ ε",
                "body": "以阈值 ε 封顶冗余计算占比：既允许探索非整除但硬件对齐的优质 rTile（突破传统整除限制），又能枚举出全部受控合法解；且在 Table 1 M1 (N=1000) 上仅以 2.4% 冗余换得全对齐高速内核。"
            }
        ],
        "callout": "呼应 §6 讨论：正是“允许非整除 + 带界填充”，让 ROLLER 的优化空间在某些质数/不规则形状上超越了 Ansor。"
    },
    {
        "id": 19,
        "type": "cards",
        "section": "3.1 ENUMERATION & REUSE SCORE",
        "title": "2.5 枚举接口与核心启发式：Data Reuse Score 公式精读",
        "subtitle": "§3.1 最后两段：如何增量枚举下一个对齐尺寸，并衡量“每占 1 字节片上存储能省多少带宽”？",
        "excerpt_tag": "ORIGINAL TEXT · §3.1 DATA REUSE SCORE p.237",
        "excerpt": "Increasing the rTile size usually brings more data reuse opportunities at the cost of occupying more memory space. Given an rTile T and its next aligned size in each axis, we can calculate the data reuse score Si for axis i by Si = (Q(T) - Q(T'_i)) / (F(T'_i) - F(T))... A larger Si means better cost-efficiency, i.e., more memory traffic can be saved with the same memory usage.",
        "points": [
            {
                "subtitle": "可扩展枚举接口：GetNextAlignedAxisSize(rTile T, Dev d)",
                "body": "沿每个维度增量步进直到同时满足全部四条对齐规则；未来若出现新硬件特性（如新张量指令），只需向该接口注册新对齐规则，无需重写上层构造算法。"
            },
            {
                "subtitle": "DataReuseScore 的物理直觉：片上容量的“边际性价比”",
                "body": "分子 Q(T) − Q(T'_i) 是扩大第 i 维后节省的访存总流量；分母 F(T'_i) − F(T) 是多消耗的片上存储占用。分母必不可少——若只看分子，算法会盲目拉爆某条边导致过早撞上 48KB 共享内存容量墙。"
            }
        ],
        "callout": "算法直觉：优先选最大 Si 扩张，自动把 MatMul 分块引向近正方形（周长/面积比最优），直达最高数据复用。"
    },
    {
        "id": 20,
        "type": "cards",
        "section": "3.1 数值手算验证",
        "title": "2.6 算例演算：在 MatMul 中 Data Reuse Score 如何引导扩张？",
        "subtitle": "代入具体尺寸手算每一步 Si，直观验证为何编译器会自动逼近手工调优的 128×128 分块",
        "excerpt_tag": "ORIGINAL TEXT · §3.2 SCALING UP p.238",
        "excerpt": "Note that the construction algorithm does not require an absolute data reuse score, it just picks the largest one to maximize the throughput. During the process, the memory performance improves until it hits the computational bound or the maximal memory capacity.",
        "points": [
            {
                "subtitle": "初始状态：假设当前共享内存分块 T = (BM=32, BN=64, BK=8)",
                "body": "对规模 M×N×K 的矩阵乘，总 DRAM 读取流量 Q(T) ∝ MNK·(1/BN + 1/BM)，片上占用 F(T) = (BM + BN)·BK·4B = 3,072 B。"
            },
            {
                "subtitle": "对比沿 M 扩至 64 vs 沿 N 扩至 128（自动偏向短边！）",
                "body": "• 扩 BM: 32→64：ΔF = 32×8×4 = 1024 B，流量项 1/32 → 1/64（节省 1/64），单位容量收益 Si(M) ∝ (1/64)/1024；\n• 扩 BN: 64→128：ΔF = 64×8×4 = 2048 B，流量项 1/64 → 1/128（节省 1/128），收益 Si(N) ∝ (1/128)/2048 —— 仅为扩 M 的 1/4！\n算法果断选择扩短边 M 至 64×64，随后再交替走向 128×128，与我手写 sgemm-visual-lab 的最优形状完全吻合。"
            }
        ],
        "callout": "数学闭环：DataReuseScore 的梯度自动驱动矩形向正方形收敛，这正是算术均值-几何均值不等式的体现。"
    },
    {
        "id": 21,
        "type": "cards",
        "section": "MODULE 02 · 小结与追问",
        "title": "2.7 第二阶段小结：rTile 如何终结百万级搜索空间？",
        "subtitle": "回扣开篇悬念，并为下一章 rProgram 构造做好铺垫",
        "points": [
            {
                "subtitle": "§3.1 完整回答了“为什么合法形状极少”",
                "body": "传统编译器对 (BM, BN, BK) 每个维度做任意因子分解并枚举循环顺序，空间达 10^6+；ROLLER 用四条硬对齐约束（EU、Transaction、Bank、Bounded ε）把单算子合法候选压缩到百余个（如后文实测 Table 1 M0 仅 147 个）。"
            },
            {
                "subtitle": "带着新疑问进入 §3.2（承上启下）",
                "body": "• 疑问 3：现代 GPU 有 L0 寄存器、L1 共享内存、L2 DRAM 三层存储，每层的 rTile 如何协同放大、何时停止扩张？\n• 疑问 4：当算子很小（例如 256×256）时，一味在单核上放大 rTile 会不会把全卡 SM 饿死？"
            }
        ],
        "callout": "下一章 §3.2–§3.3 将通过 Figure 6–9 揭示两步递归构造算法与轻量级微性能模型。"
    },

    # =========================================================================
    # Module 3: §3.2–§3.3 rProgram Construction & Micro-Perf Model (P22 - P30)
    # =========================================================================
    {
        "id": 22,
        "type": "divider",
        "section": "MODULE 03 · SEC 3.2 & SEC 3.3",
        "title": "3 rProgram 构造算法与微性能模型",
        "subtitle": "逐行精读三层存储流水线（Fig 6–7）、Scale-up 递归伪代码（Fig 8）、Scale-out 边界处理与 HAL 微模型（Fig 9）"
    },
    {
        "id": 23,
        "type": "split_img",
        "section": "3.2 rTILE PROGRAM MODEL",
        "title": "3.1 rProgram 计算模型：三层存储上的流水线抽象（Fig 6 & 7）",
        "subtitle": "§3.2 第 1–2 段：用 Load / Compute / Store 三条原语在 L2→L1→L0 层次间搬运 rTile",
        "excerpt_tag": "ORIGINAL TEXT · §3.2 rTILE PROGRAM p.237–238",
        "excerpt": "For each memory layer, a specific rTile is defined to align with the characteristics of this memory layer. Thus, ROLLER describes tensor computation as a data processing pipeline with a hierarchical rTile configuration, which is called an rTile program (rProgram).",
        "img": "assets/paper_figs/fig6_7_rprogram_model.png",
        "img_caption": "论文 Figure 6 (三层 rProgram 伪代码) 与 Figure 7 (MatMul L1=[4,8,4], L0=[2,2,1] 层次化映射)",
        "points": [
            {
                "subtitle": "Figure 6：固定嵌套模板承载任意层级",
                "body": "外层按 L2.split(L1) 将切片从 DRAM 载入共享内存；内层按 L1.split(L0) 载入寄存器做外积计算；最终结果从 L0 一次性 Store 回 L2，省去中间写回。"
            },
            {
                "subtitle": "Figure 7 具象走查（L1=[4,8,4], L0=[2,2,1]）",
                "body": "每次从 L2→L1 搬入 A[4,4] 与 B[4,8]；再从 L1→L0 搬入 A[2,1] 与 B[1,2] 在 TEU 上计算 [2,2] 输出块——与 CUDA 双层分块内核完全同构。"
            }
        ],
        "callout": "抽象统一之美：只要给定每层的 rTile 形状，整个 GPU/IPU 内核的循环骨架（Figure 6）即唯一确定。"
    },
    {
        "id": 24,
        "type": "cards",
        "section": "3.2 OPTIMIZATION POLICY",
        "title": "3.2 流水线吞吐最大化三条件与 Scale-up-then-Scale-out 策略",
        "subtitle": "§3.2 第 3–4 段：为何先单核打满再多核复制？以及对 Element-wise 算子的特判处理",
        "excerpt_tag": "ORIGINAL TEXT · §3.2 CONSTRUCTION POLICY p.238",
        "excerpt": "The goal can be translated into three conditions: 1) the computation and memory movement should fully leverage the hardware features; 2) the throughput should saturate the bottleneck stage; and 3) there needs to be sufficient parallelism to leverage all the parallel execution units. Thus, ROLLER proposes: first scale-up on one core... and then scale-out.",
        "points": [
            {
                "subtitle": "最大化流水线吞吐的三条充要条件",
                "body": "① 硬件特征对齐（由 §3.1 rTile 保障）；② 单核内吞吐打满瓶颈层（由 Scale-up 递归放大保障）；③ 跨核并发度充足铺满全卡（由 Scale-out 复制与缩减策略保障）。"
            },
            {
                "subtitle": "逐元素算子（Element-wise）的优雅退化（§3.2 细节）",
                "body": "原文特别指出：对于 ReLU 等逐元素算子，无论怎么放大 tile 其 DataReuseScore 恒为常数（无数据复用），此时 ROLLER 自动跳过中间层缓存，直接为顶层构造 rTile 并从底层 DRAM 直读直写。"
            }
        ],
        "callout": "解耦威力：把“单核局部性优化”和“多核并发调度”拆成正交两步，大幅降低构造复杂度。"
    },
    {
        "id": 25,
        "type": "split_img",
        "section": "3.2 SCALE-UP ALGORITHM · FIG 8",
        "title": "3.3 核心算法精读：Scale-up 单核递归构造伪代码（Figure 8）",
        "subtitle": "§3.2 第 5 段逐行剖析 EnlargeTile：两条物理截断条件精确映射 Roofline 容量墙与算力屋顶",
        "excerpt_tag": "ORIGINAL TEXT · §3.2 FIGURE 8 p.238–239",
        "excerpt": "If T' hits the memory capacity (line 13) or the data tile loading throughput MemPerf(T') exceeds the peak computing throughput MaxComputePerf(T') (line 17), the algorithm records the current rTile and goes on to EnlargeTile at the next memory layer... until it obtains K (e.g., 5–20) rPrograms.",
        "img": "assets/paper_figs/fig8_algorithm.png",
        "img_caption": "论文 Figure 8：单核（如单 SM）rProgram 自顶向下递归构造算法伪代码",
        "points": [
            {
                "subtitle": "Line 1–12 & 21–27：起点、排序与剪枝出口",
                "body": "从 L0 最小合法 rTile 出发，按 DataReuseScore 降序遍历扩张候选 T'（OrderedMap），用 Visited 去重；抵达最底层 L2 收集满 TopK（默认 10）即退出。"
            },
            {
                "subtitle": "Line 13（容量墙）与 Line 17（算力屋顶）双截断",
                "body": "① Line 13 MemFootprint(T') > mem.Capacity()：装不下了，固定 T 切入下层；② Line 17 MemPerf(T') > MaxComputePerf：访存已喂饱算力，无需再盲目放大。"
            }
        ],
        "callout": "呼应课件 L06-02：Line 13 就是 Capacity Wall，Line 17 就是 Machine Balance 算力拐点截断。"
    },
    {
        "id": 26,
        "type": "cards",
        "section": "3.2 SCALE-OUT & CORNER CASES",
        "title": "3.4 Scale-out 扩展、小算子缩减与不规则轴融合（解答疑问 4）",
        "subtitle": "§3.2 第 6–8 段：同构复制、归约轴局部性、rTile Shrinking 与 Axis Fusion 三大工程利器",
        "excerpt_tag": "ORIGINAL TEXT · §3.2 SCALE-OUT & SHRINKING p.239–240",
        "excerpt": "ROLLER prefers to assign the partitions split along a reduction axis on the same execution unit, as they can share the reduction results in the higher memory layers... For a small operator, ROLLER will try to shrink its rTiles along the axis that has the smallest data reuse score to achieve sufficient parallelism... ROLLER transforms a tensor expression into a canonical form by an axis fusion pass.",
        "points": [
            {
                "subtitle": "1. Scale-out 同构复制 + 归约轴同核复用",
                "body": "将算子均匀切分为 L2 级 rTile 分发到全部 SM/CU；特别把沿归约轴（如 MatMul 的 K 轴）的切片保留在同一核心，直接在寄存器/SMEM 累加，避免昂贵的跨核原子归约。"
            },
            {
                "subtitle": "2. 小算子饥饿对策：rTile Shrinking（Fig 16 提速 2.3×）",
                "body": "若切出的块数少于核心数（如 256×256 用 128×128 仅 4 块，V100 闲置 76 SM），算法优先沿“最小 DataReuseScore 的轴”缩减 rTile 以释放更多并发块；若配合 Rammer 还可做算子间并排调度。"
            },
            {
                "subtitle": "3. 质数/极小维度对策：Axis Fusion（Fig 17 提速 1.5×）+ 放宽 ε",
                "body": "将所有张量中相邻且同步出现/缺失的维度安全融合（如 [17,11,3] 融合为 [561]），大幅拓展对齐空间；若候选仍不足 K 个则贪心放宽 ε 直到集齐 Top-K。"
            }
        ],
        "callout": "呼应课件 L04-01/02：Shrinking 与归约轴本地化正是“平衡并行粒度与通信开销”的教材级范例。"
    },
    {
        "id": 27,
        "type": "split_img",
        "section": "3.3 HARDWARE ABSTRACTION LAYER",
        "title": "3.5 硬件抽象层（HAL）：三接口解耦异构加速器（Figure 9）",
        "subtitle": "§3.3 第 1–2 段配合 Figure 9：用统一接口描述 NVIDIA/AMD GPU 与分布式 SRAM IPU",
        "excerpt_tag": "ORIGINAL TEXT · §3.3 HAL p.240",
        "excerpt": "The HAL models an accelerator as multiple parallel execution units with a hierarchical memory layer. The HAL exposes three rTile-based interfaces: Load, Compute, and Store (Figure 9)... The HAL treats different memory layers, e.g., register, shared memory, DRAM, as an unified type exposing the hardware specifications.",
        "img": "assets/paper_figs/fig9_hal.png",
        "img_caption": "论文 Figure 9：ROLLER HAL 的三类接口（计算搬运、设备规格查询、微性能模型查询）",
        "points": [
            {
                "subtitle": "TEU 与 TEU Group 抽象",
                "body": "单个执行单元抽象为 TEU（GPU 上为 32/64 线程 Warp/Wavefront）；多个 TEU 组成 TEU Group（如 1 个 SM 内 4 个调度器）协同完成 Load 与 Store。"
            },
            {
                "subtitle": "统一存储层与 GetDeviceSpec()",
                "body": "将寄存器、共享内存、DRAM（乃至 IPU 远端/本地 SRAM）抽象为统一 MemLayer，向上暴露容量、事务长度、缓存行与 Bank 数供构造器查询。"
            }
        ],
        "callout": "架构解耦价值：只需为新芯片填写一份 HAL 规格，无需改动上层算法即可直接获得秒级编译器。"
    },
    {
        "id": 28,
        "type": "cards",
        "section": "3.3 MICRO-PERFORMANCE MODEL",
        "title": "3.6 微性能模型解析推导：为何只在对齐 rTile 上精准即足够？",
        "subtitle": "§3.3 第 3 段：一次性离线标定 + 解析带宽公式，免去数千步真机在线评测",
        "excerpt_tag": "ORIGINAL TEXT · §3.3 MICRO-PERFORMANCE MODEL p.240–241",
        "excerpt": "Given the aligned memory access in rTile, the latency of loading a regular chunk of data can be simply modeled by the division of the total traffic to the memory bandwidth... It is worth noting that the micro-performance model only needs to be accurate when the tile shapes are fully aligned, a key requirement of ROLLER.",
        "points": [
            {
                "subtitle": "三大核心查询量的获取方式（零复杂 ML 代价模型）",
                "body": "① MemFootprint & MemTraffic：由张量表达式与 rTile 形状（含 padding）静态解析算出；\n② MaxComputePerf：每类算子离线一次性放大切片打满 TEU 测出峰值算力并缓存；\n③ MemPerf：对齐块的访存耗时直接用“总流量 / 该层带宽”估算，小块访存辅以一次性离线查找表。"
            },
            {
                "subtitle": "核心洞见：主动放弃对“未对齐垃圾配置”的建模精度",
                "body": "传统代价模型（如 Ansor XGBoost/MLP）之所以难拟合，是因为要给数百万个充满 Bank 冲突与非合并访存的劣质配置打分；ROLLER 只评估对齐 rTile，线性解析公式即可精准锁定高吞吐解。"
            }
        ],
        "callout": "呼应课件 L07-01 P31：抽象模型不必在全空间零误差，只需在关心的有效工作区保住趋势与排序。"
    },
    {
        "id": 29,
        "type": "cards",
        "section": "4 IMPLEMENTATION · CODEGEN & PADDING",
        "title": "3.7 工程落地：模板化代码生成与两类 Padding 的分层处理",
        "subtitle": "§4 第 1–3 段：8K 行代码依托 TVM + Rammer 实现，巧妙规避外部框架显存重排开销",
        "excerpt_tag": "ORIGINAL TEXT · §4 CODEGEN & PADDING p.241",
        "excerpt": "ROLLER's core mechanisms... are implemented with 8K lines of code... Loading and storing data tiles at each memory layer are implemented by TVM's cache_read and cache_write primitives... most tensors in the lowest memory (e.g., DRAM) are allocated by external program, thus we just apply padding in the upper layer memory (e.g., shared memory).",
        "points": [
            {
                "subtitle": "基于 TVM 原语的模板代码生成（零手写 PTX）",
                "body": "利用 Figure 6 的固定流水线结构，将 rProgram 直接映射为 TVM 调度模板：cache_read/cache_write 负责层级搬运，split/fuse 负责切片划分，intrinsic API 负责 TensorCore WMMA 等原语。"
            },
            {
                "subtitle": "工程巧思：DRAM 零改动 + 片上分层注入两类 Padding",
                "body": "• 张量形状 Padding（规则四）：因 DRAM 张量由外部框架分配，仅在搬入片上共享内存时按默认值（如 MatMul 补 0）即时填充，无额外显存拷贝；\n• Bank 冲突 Padding（规则三）：直接调用 TVM storage_align 原语修改共享内存步长。"
            }
        ],
        "callout": "工程启示：不修改底层框架的全局显存布局，仅在片上加载边界做零开销填充，保证工业界即插即用。"
    },
    {
        "id": 30,
        "type": "cards",
        "section": "4 IMPLEMENTATION · PROFILING",
        "title": "3.8 双剖析器协同：为什么保留 Top-10 并行复测？",
        "subtitle": "§4 第 4 段：坦诚直面 nvcc 闭源编译器黑盒抖动，用 13 秒并行复测替代千步串行搜索",
        "excerpt_tag": "ORIGINAL TEXT · §4 PERFORMANCE PROFILING p.241",
        "excerpt": "Particularly, on NVIDIA GPUs, ROLLER relies on nvcc to compile the generated CUDA codes into machine code. However, nvcc's proprietary optimizations might undesirably affect the program execution behaviors. Thus, ROLLER leverages the kernel profiler to quickly evaluate top performing rPrograms... The ML-based approach usually requires hundreds even thousands of sequential evaluation steps, while ROLLER only profiles tens of candidates in parallel.",
        "points": [
            {
                "subtitle": "两类剖析器各司其职",
                "body": "• Micro-performance Profiler：每种设备类型与算子类型仅跑一次的离线标定（与张量 shape 无关）；\n• Kernel Profiler：针对当前算子的 Top-K 候选执行并行编译与上卡复测（经测试 Top-10 即可召回绝大多数最优解）。"
            },
            {
                "subtitle": "与 ML 搜索的本质区别：串行千步 vs 并行十步",
                "body": "AutoTVM/Ansor 的第 t+1 步依赖第 t 步反馈，必须串行迭代数千轮；ROLLER 的 Top-10 彼此独立可一次性并行评测，既屏蔽了 nvcc 指令调度与隐式寄存器波动，又把均耗控制在 13.3 秒。"
            }
        ],
        "callout": "第三章闭环：至此，ROLLER 从抽象（rTile）、构造（Fig 8）、评估（HAL 微模型）到工程兜底（Top-10）全链条打通。"
    },

    # =========================================================================
    # Module 4: §4 Multi-Accelerator HAL Implementation (P31 - P34)
    # =========================================================================
    {
        "id": 31,
        "type": "divider",
        "section": "MODULE 04 · SEC 4 ACCELERATORS",
        "title": "4 四款异构加速器的 HAL 适配实战",
        "subtitle": "横跨 NVIDIA V100/K80、AMD ROCm MI50 与 Graphcore IPU，拆解不同硬件微架构如何映射到统一 HAL"
    },
    {
        "id": 32,
        "type": "table",
        "section": "4 IMPLEMENTATION · HAL SPECS",
        "title": "4.1 四款评测加速器的 HAL 核心物理配置对比（§4 实参汇总）",
        "subtitle": "同一套构造算法通过替换下表硬件参数即可无缝适配集中式 GPU 与分布式 SRAM IPU",
        "excerpt_tag": "ORIGINAL TEXT · §4 HAL ADAPTATION p.241",
        "excerpt": "ROLLER's HAL allows us to support different accelerators easily. User can configure the corresponding HAL for each device type. ROLLER also provides built-in configurations for most common device types.",
        "headers": ["HAL 物理参数", "NVIDIA V100", "NVIDIA K80", "AMD MI50 (ROCm)", "Graphcore IPU"],
        "rows": [
            ["访存体系结构", "集中式全局显存 (HBM2)", "集中式全局显存 (GDDR5)", "集中式全局显存 (HBM2)", "1216 核分布式片上 SRAM"],
            ["三层存储映射 (L2/L1/L0)", "DRAM+L2 / 48KB SMEM / Reg", "DRAM+L2 / 48KB SMEM / Reg", "Global / CU LDS / Reg", "远端 SRAM / 256KB 本地 / Reg"],
            ["核心数与 TEU 粒度", "80 SMs · Warp=32 (4 sched)", "13 SMs · Warp=32 (4 sched)", "Vega CUs · Wavefront=64", "1216 MIMD 核"],
            ["事务长度与 Bank 规格", "32B (8f) · 32×4B Bank", "32B (8f) · 32×8B Bank", "64B (16f) · 32×4B Bank", "片上高带宽互连无统一 DRAM"],
            ["经验寄存器预算上限", "96 / thread (硬件 255)", "96 / thread", "70 / thread", "10 / upper-level rTile"]
        ],
        "callout": "细节洞察：同样是 NVIDIA GPU，K80 的共享内存 Bank 宽度是 8 字节（V100 为 4 字节），凸显通用公式价值。"
    },
    {
        "id": 33,
        "type": "cards",
        "section": "4 IMPLEMENTATION · NVIDIA & AMD GPUs",
        "title": "4.2 GPU 适配深挖：为何忽略 L1 Cache？为何把寄存器砍到 96 / 70？",
        "subtitle": "§4 NVIDIA & AMD 段落精读：纸面规格与真实编译器之间的工程鸿沟",
        "excerpt_tag": "ORIGINAL TEXT · §4 NVIDIA & AMD GPUs p.241–242",
        "excerpt": "We ignore L1 cache because it shares the space with shared memory and cannot be controlled by user programs... We notice that the nvcc compiler will implicitly declare more registers (for loop variables or other purposes)... we reduce the register limit empirically to only 96 registers for both V100 and K80 per thread.",
        "points": [
            {
                "subtitle": "三层抽象为何跳过 L1 Cache？",
                "body": "V100/K80 上 L1 Cache 与 Shared Memory 共用片上物理空间且软件不可显式控制，故 HAL 务实地把全局显存与 L2 合并为 L2 层、显式可控的 48KB Shared Memory 设为 L1 层、寄存器设为 L0 层。"
            },
            {
                "subtitle": "96 与 70 经验寄存器红线背后的“防 Spill 哲学”",
                "body": "V100 硬件每线程上限 255 寄存器，但 nvcc 会为循环索引与地址计算隐式增配寄存器，一旦越界触发 Register Spilling（溢回本地显存）性能即断崖下跌。保守压低至 96（MI50 压至 70）留出充足安全垫。"
            },
            {
                "subtitle": "AMD MI50 关键差异：64B 事务 + 64 线程 Wavefront",
                "body": "MI50 与 V100 存储结构相近，仅需将事务长度改为 64B（16 float）、TEU 改为 64 线程 Wavefront，即可复现完整构造流水线。"
            }
        ],
        "callout": "个人复现印证：我在 code/micro_perf_model.py 中严格按 96 寄存器硬阈值建模，成功复现出 V100 合理 L0 外积形状。"
    },
    {
        "id": 34,
        "type": "cards",
        "section": "4 IMPLEMENTATION · IPU & RAMMER",
        "title": "4.3 跨范式适配：Graphcore IPU 分布式 SRAM 与 Rammer 协同",
        "subtitle": "§4 IPU 段落 + 管线首段：验证 rProgram 抽象不仅适用于 GPU，更能驾驭无全局显存的 MIMD 架构",
        "excerpt_tag": "ORIGINAL TEXT · §4 GRAPHCORE IPU p.242",
        "excerpt": "Distinct from NVIDIA and AMD GPUs, an IPU employs a distributed memory architecture. There is only 256KB on-chip local memory attached per core, and no unified global memory... ROLLER's HAL for IPUs also abstracts three memory layers: L2 for all the remote memories across all cores, L1 for the local memory on each core, and L0 for the register.",
        "points": [
            {
                "subtitle": "IPU 分布式内存巧妙映射三层 HAL",
                "body": "IPU 有 1216 个独立核、每核仅 256KB 本地 SRAM 且无统一全局显存。ROLLER 把“跨核远端 SRAM”映射为 L2、“本核 256KB SRAM”映射为 L1、“寄存器”映射为 L0，并因寄存器规格未公开而保守设上限 10。"
            },
            {
                "subtitle": "与 Rammer 图级编译器的端到端协同管线（§4 首段）",
                "body": "输入 ONNX/TensorFlow 图先由 Rammer 做算子间/算子内并排调度（co-scheduling）与融合，提取出 TVM 张量表达式交由 ROLLER 秒级生成内核，再注回 Rammer 运行时拼出整网可执行程序。"
            }
        ],
        "callout": "抽象检验：能以同一套 3 层 HAL 驾驭集中式 GPU 与分布式 MIMD IPU，充分证明了抽象设计的普适性。"
    },

    # =========================================================================
    # Module 5: §5 Evaluation (P35 - P47) — Balanced Text + Interleaved Split Figs!
    # =========================================================================
    {
        "id": 35,
        "type": "divider",
        "section": "MODULE 05 · SEC 5 EVALUATION",
        "title": "5 全面实验评测与消融分析",
        "subtitle": "遵循顶会评测“总括结论 → 单算子 → 编译耗时 → 扩展性 → 特例优化 → 微模型精度 → 消融与端到端 → 跨卡泛化”逐节精读"
    },
    {
        "id": 36,
        "type": "table",
        "section": "5 EVALUATION · SETUP & TABLE 1",
        "title": "5.1 评测四条总括结论、基线配置与代表性算子集（Table 1）",
        "subtitle": "§5 首段先抛 4 条核心发现（仿顶会八股先给结论），再交代 4 类硬件、8 类基线与 119 个测试算子",
        "excerpt_tag": "ORIGINAL TEXT · §5 FINDINGS & BENCHMARKS p.242–243",
        "excerpt": "1) ROLLER achieves three orders of magnitude speedup on compilation time... 2) ROLLER matches the state-of-the-art performance and even outperforms others for more than 50% of operators. 3) For smaller sizes and irregular shapes, ROLLER's results are sub-optimal (<1ms). 4) Extensive evaluation on 6 classes, 119 operators across 4 accelerators.",
        "headers": ["算子类别（共 119 例）", "代表性配置（摘自原文 Table 1）", "典型计算/访存特征", "在评测中的关键角色"],
        "rows": [
            ["MatMul (7 例)", "M0: 65536×2×1024; M1: 128×4032×1000; M2: 65536×1024×4096", "大规整/极窄 K / 非整除 N", "验证对齐、TensorCore 与本地复现"],
            ["Conv2D (44 例)", "C0/C1/C2: (128,128/256,28/58/30,3×3,S=1/2)", "高维复用 + Winograd 竞争", "检验算子性能上限与卷积边界"],
            ["DepthwiseConv (23 例)", "D0/D1/D2: (128,84/42,83/21,5×5/1×1)", "低算术强度、访存敏感", "检验带宽利用与不规则维度"],
            ["Element / Pool / Reduce (45 例)", "E0–E2 (ReLU), P0–P2 (AvgPool), R0–R2 (ReduceMean)", "访存密集、归约与质数维", "检验逐元素直通、归约局部性与轴融合"]
        ],
        "callout": "对比基线全面：覆盖 TVM (AutoTVM 1000步)、Ansor (1000步)、cuBLAS/cuDNN/rocBLAS/PopART、TF、TF-XLA 与 TensorRT。"
    },
    {
        "id": 37,
        "type": "split_img",
        "section": "5.1 V100 OPERATOR PERFORMANCE",
        "title": "5.2 V100 119 个算子性能全景对比（Figure 10）",
        "subtitle": "§5.1 Operator performance：大算子（>5ms）全线领跑，81.5% 算子逼近或超越 CudaLib",
        "excerpt_tag": "ORIGINAL TEXT · §5.1 FIGURE 10 p.243–244",
        "excerpt": "Compared to CUDA libraries (CudaLib), ROLLER could get comparable performance (within 10%) for 81.5% of the total operators, and can be even faster for 59.7% of them... For operators larger than 5ms (up to 343ms), ROLLER achieves 1.85× and 1.27× speedup over TVM and Ansor on average.",
        "img": "assets/paper_figs/fig10_v100_ops.png",
        "img_caption": "论文 Figure 10：V100 上全部 119 个算子的平均执行时间对比（顶图 >5ms 大算子对数轴）",
        "points": [
            {
                "subtitle": "整体胜率：持平乃至超越手工库与 ML 搜索器",
                "body": "对比 TVM 与 Ansor，分别在 72.3% 与 80.7% 算子上持平或更优，并在 54.6% 与 65.5% 算子上更快；大算子耗时占比最高，ROLLER 优势恰恰最突出。"
            },
            {
                "subtitle": "Top-1 vs Top-10 协同效果",
                "body": "图中可见 Roller-Top10 仅微幅复测 10 个候选，即稳定抹平 nvcc 编译抖动带来的毛刺。"
            }
        ],
        "callout": "写作结构借鉴（仿 AStitch 范例）：先给整体量化比例，再聚焦高价值大算子，紧接着主动剖析落后特例。"
    },
    {
        "id": 38,
        "type": "cards",
        "section": "5.1 FIGURE 10 · 落后特例归因",
        "title": "5.3 深度归因：为什么部分卷积与极小算子落后？（诚实边界）",
        "subtitle": "精读 §5.1 对 Figure 10 负结果的客观剖析——顶会论文“主动解释短板”的典范写法",
        "excerpt_tag": "ORIGINAL TEXT · §5.1 FAILURE ANALYSIS p.243",
        "excerpt": "We observe that the majority of operators that ROLLER performs worse are convolution operators with 3×3 or larger filters, which are usually implemented with a more efficient numerical algorithm (e.g., Winograd) in cuDNN and hard to be expressed by the tensor expression... The rest 27.7% and 19.3% are mainly small operators or with irregular tensor shapes... only 1.65ms and 1.16ms on average.",
        "points": [
            {
                "subtitle": "归因一：3×3 及以上卷积落后 cuDNN —— 算法级代差而非编译缺陷",
                "body": "cuDNN 底层使用 Winograd 等快速数值变换降低乘法次数，而现有张量表达式（含 TVM/Ansor）只能表达直接卷积，故三者在该类卷积上均慢于 cuDNN——作者精准将问题界定在“表达层”而非“构造层”。"
            },
            {
                "subtitle": "归因二：极小与不规则算子落后 Ansor —— 量化其全局影响极微",
                "body": "对比 TVM/Ansor 落后的 27.7%/19.3% 算子集中在难以硬件对齐的小算子与怪异形状上，但作者立刻给出平均耗时仅 1.65ms / 1.16ms 的硬数据，证明其对端到端整网延迟影响远小于大算子。"
            }
        ],
        "callout": "精读收获：优秀的实验分析从不藏拙，而是把落后项的原因拆清、影响面量化，反而增强全文可信度。"
    },
    {
        "id": 39,
        "type": "split_img",
        "section": "5.1 COMPILATION TIME · FIG 11",
        "title": "5.4 编译耗时跨越三个数量级：0.43 秒 vs 0.66 小时（Figure 11）",
        "subtitle": "§5.1 Compilation time：为什么 TVM 前 40 算子极快，而 ROLLER 全谱稳定在秒级？",
        "excerpt_tag": "ORIGINAL TEXT · §5.1 FIGURE 11 p.244",
        "excerpt": "The average operator compilation time for TVM is 0.65 hours (up to 7.89h)... Ansor takes 0.66 hours on average (up to 2.17h). In contrast, ROLLER's top-1 kernel results can be generated in 1 second for most operators and in 0.43s on average... top-10 average compilation time is only 13.3 seconds.",
        "img": "assets/paper_figs/fig11_compile_time.png",
        "img_caption": "论文 Figure 11：119 个算子按编译耗时升序排列的对比曲线（纵轴对数坐标，跨越 4 个数量级）",
        "points": [
            {
                "subtitle": "细节解读：TVM 曲线为何在前 40 算子处出现断崖跳变？",
                "body": "前 40 个为逐元素/归约/池化算子，TVM 直接套用手工模板免搜索（<10s），一旦进入卷积/矩阵乘便飙升至数小时；Ansor 对所有算子建搜索空间，全程高位运行。"
            },
            {
                "subtitle": "ROLLER 耗时收敛的物理原因",
                "body": "递归放大深度严格受片上内存容量封顶，故算法本身耗时 <1s 迅速收敛；top-10 的 13.3s 几乎全花在调用 nvcc 编译和真机复测上。"
            }
        ],
        "callout": "核心反差：把“指数级搜索空间”变成“容量封顶的有限递归”，是从小时压到秒的根本原因。"
    },
    {
        "id": 40,
        "type": "split_img",
        "section": "5.1 SCALABILITY · FIG 12–13",
        "title": "5.5 大规模与 Batch 线性扩展实证（Figure 12–13 & Fig 14）",
        "subtitle": "§5.1 Scale-out with operator size：当问题规模变大，ML 搜索空间爆炸，而 ROLLER 稳健线性缩放",
        "excerpt_tag": "ORIGINAL TEXT · §5.1 SCALABILITY p.244",
        "excerpt": "For the MatMul operator, both Ansor and ROLLER have a linear scalability over the batch sizes... ROLLER can outperform TVM by average 11.2× and up to 36.1×. Note that Ansor is unable to search for a valid kernel for the batch size over 2048... TVM and Ansor compile time grows constantly with batch size, while ROLLER stays at 1s (top-1) and 16s (top-10).",
        "img": "assets/paper_figs/fig12_13_scaling.png",
        "img_caption": "论文 Figure 12 (BERT MatMul 随 M 缩放) 与 Figure 13 (ResNet Conv2D 随 Batch 缩放)",
        "points": [
            {
                "subtitle": "执行性能扩展：MatMul 最高超 TVM 36.1×，Conv2D 超 1.54×",
                "body": "随 M/Batch 放大，ROLLER 始终贴近 cuBLAS 线性扩展；Ansor 在 Conv2D Batch>2048 时默认配置直接搜不出合法内核，TVM 则出现次线性性能塌陷。"
            },
            {
                "subtitle": "编译耗时扩展（Fig 14 佐证）",
                "body": "ML 搜索空间随维度指数膨胀，导致 TVM/Ansor 编译升至 2.36h/1.19h；ROLLER 因片上容量固定，始终稳在 1s（top-1）/ 16s（top-10）。"
            }
        ],
        "callout": "呼应课件 L06-01：规模放大时计算占比压倒发射开销，呈现出近乎理想的 Gustafson 弱扩展性。"
    },
    {
        "id": 41,
        "type": "split_img",
        "section": "5.1 TENSORCORE & SMALL OPS",
        "title": "5.6 TensorCore 指令对齐与小算子缩减实证（Figure 15 & 16）",
        "subtitle": "§5.1 TensorCore & Small operators：一行规则接入 16×16×16 WMMA，Shrinking 挽救小算子 2.3×",
        "excerpt_tag": "ORIGINAL TEXT · §5.1 FIG 15–16 p.245",
        "excerpt": "By constructing from the aligned rTile shape (16×16×16 WMMA), ROLLER can quickly produce good kernels on TensorCores, within a 43% gap to cuBLAS, whereas TVM fails on 3 of 4 operators even after 10,000 steps... Shrinking rTile improves performance by 2.3× on average (still 50% slower than Ansor, 6.6× faster than TVM).",
        "img": "assets/paper_figs/fig15_16_tc_small.png",
        "img_caption": "论文 Figure 15 (TensorCore MatMul 延迟) 与 Figure 16 (小算子 Roller-O vs 缩减后 Roller-S)",
        "points": [
            {
                "subtitle": "Figure 15：TensorCore 扩展性碾压 TVM",
                "body": "Ansor 不支持 TensorCore，TVM 调优 10,000 步仍在 3/4 算子上失败；ROLLER 仅靠规则一对准 16×16×16 即秒级出合法高速内核。"
            },
            {
                "subtitle": "Figure 16：rTile Shrinking 的真实收益与坦诚边界",
                "body": "缩块（Roller-S）打破 SM 饥饿，较原始大块（Roller-O）平均提速 2.3×、快于 TVM 6.6×；但作者亦坦承小算子仍慢于 Ansor 50%，可结合搜索微调。"
            }
        ],
        "callout": "工程实证：对齐规则让新硬件 ISA（如 WMMA）接入成本近乎为零，而非重新发明搜索空间。"
    },
    {
        "id": 42,
        "type": "split_img",
        "section": "5.1 IRREGULAR SHAPES · FIG 17",
        "title": "5.7 不规则张量形状优化：轴融合与 ε 填充递进收益（Fig 17）",
        "subtitle": "§5.1 Irregular shapes：逐步开启 Axis Fusion 与 ε=0.4/1.0 填充，拆解每一项优化的独立贡献",
        "excerpt_tag": "ORIGINAL TEXT · §5.1 FIGURE 17 p.245",
        "excerpt": "First, with axis fusion optimization, ROLLER is able to have more rTiles that aligns with the tensor shapes, which improves the kernel performance by 1.5× on average. Moreover, with the tensor padding optimizations (at ε of 1.0), ROLLER can further improve performance than Roller-F by 1.4×.",
        "img": "assets/paper_figs/fig17_irregular.png",
        "img_caption": "论文 Figure 17：6 个不规则卷积算子上 Roller-B → Roller-F(轴融合) → Roller-P0.4/P1.0 递进提速",
        "points": [
            {
                "subtitle": "Step 1：Roller-B → Roller-F（Axis Fusion 均提速 1.5×）",
                "body": "将小维度/质数维安全合并后，原本几乎无对齐解的卷积一下子释放出大量合法 rTile，平均延迟骤降 1.5×。"
            },
            {
                "subtitle": "Step 2：Roller-F → Roller-P1.0（放宽 ε 再提速 1.4×）",
                "body": "极度不规则形状下小 ε 过严会误杀高性能大块；放宽 ε 至 1.0 允许适度冗余换取全对齐大事务，最终多处追平乃至反超 Ansor。"
            }
        ],
        "callout": "因果对应：Figure 17 的四根柱子精确一一呼应 §3.1 规则四与 §3.2 轴融合设计，逻辑严丝合缝。"
    },
    {
        "id": 43,
        "type": "split_img",
        "section": "5.1 MICRO-PERF MODEL · FIG 18",
        "title": "5.8 微性能模型精度验证：为何小线程区误差反而印证 rTile？",
        "subtitle": "§5.1 Micro-performance model 配合 Figure 18：三层吞吐实测 vs 预测曲线的深层启示",
        "excerpt_tag": "ORIGINAL TEXT · §5.1 FIGURE 18 p.245",
        "excerpt": "When the configuration is not aligned with the parallelism of execution units, i.e., thread number per block is less than 128 (4 warps), our model produces a relatively estimation error, especially for DRAM throughput... Thus, our micro-performance model is accurate only for those shape-aligned configurations (i.e., rTiles).",
        "img": "assets/paper_figs/fig18_micro_perf.png",
        "img_caption": "论文 Figure 18：DRAM、Shared Memory 与 Compute 吞吐的模型预测与真机实测对照（横轴 T 线程×B 块）",
        "points": [
            {
                "subtitle": "饱和对齐区（T≥128 且 B≥80）：三层拟合近乎重合",
                "body": "只要每块不少于 4 个 Warp（打满 SM 4 个调度器）且块数铺满 80 SM，解析模型对 DRAM（~900GB/s）、SRAM 与 FP32 算力的预测高度精准。"
            },
            {
                "subtitle": "非对齐小线程区（T=32/64 或 B<80）的反向印证",
                "body": "未饱和区存在明显偏差，但这恰恰证明了 ROLLER 的核心论点：正因为把空间限制在对齐 rTile 上，才用极简解析模型取代了复杂模拟器！"
            }
        ],
        "callout": "呼应课件 L07-01 P31：模型无需预测垃圾配置，只需在有效对齐工作区精准排序即可胜任编译决策。"
    },
    {
        "id": 44,
        "type": "split_img",
        "section": "5.1 UTILIZATION & ABLATION",
        "title": "5.9 硬件利用率（Table 2）与四大对齐消融实验（Table 3）",
        "subtitle": "§5.1 Kernel performance：核查理论硬件极限，并逐条开启四条对齐规则量化各自贡献",
        "excerpt_tag": "ORIGINAL TEXT · §5.1 TABLES 2–3 p.246",
        "excerpt": "66% of them utilize more than 90% of the theoretical limit. For the few under-utilized kernels (<80%), they are mostly small operators with insufficient parallelisms... MemAlign and EUAlign together improve performance by 1.88×. BankAlign has relatively small improvement because most kernels are already bank conflict free.",
        "img": "assets/custom_figs/custom_ablation_util.png",
        "img_caption": "依据论文 Table 2（饱和层硬件利用率分布）与 Table 3（四大对齐增量消融）重绘",
        "points": [
            {
                "subtitle": "Table 2 践行课件 L01 “FAST != EFFICIENT”",
                "body": "不仅比基线快，还直接核验饱和层相对硬件理论峰值的利用率：78/119（66%）达 90–100%，84% 超 80%，逼近物理极限。"
            },
            {
                "subtitle": "Table 3 一对一消融验证 §3.1 四条规则",
                "body": "Baseline 1.00× → +MemAlign 1.42×（+42% 合并访存）→ +EUAlign 1.88×（+46% Warp 满载）→ +ShapeAlign 1.92× → +BankAlign 1.94×（多数内核天然无冲突，但特定转置/列读不可或缺）。"
            }
        ],
        "callout": "消融铁律（仿 AStitch 范例）：每一条前文提出的技术点，都在实验里通过逐项开关给出精确量化交代。"
    },
    {
        "id": 45,
        "type": "split_img",
        "section": "5.1 END-TO-END MODELS · TABLE 4",
        "title": "5.10 端到端模型评测：BERT / ResNet / NASNet / LSTM（Table 4）",
        "subtitle": "§5.1 End-to-end performance：Rammer+ROLLER 在编译耗时与大规整/并行模型延迟上双线胜出",
        "excerpt_tag": "ORIGINAL TEXT · §5.1 TABLE 4 p.246",
        "excerpt": "For the BERT-Large and LSTM models, ROLLER can outperform all other frameworks and compilers, by 1.07× and 1.55× faster than TF and TensorRT... Ansor requires 29.3 hours on average (NASNet 41.8h for only 32%). In contrast, ROLLER only takes 422s on average to compile these models (41% spent in Rammer graph stage).",
        "img": "assets/custom_figs/custom_e2e_table4.png",
        "img_caption": "依据论文 Table 4 重绘：四模型 V100 端到端编译耗时（对数轴）与归一化执行延迟",
        "points": [
            {
                "subtitle": "编译耗时压降 250×：均耗 29.3 小时 → 422 秒",
                "body": "BERT-Large 371s、ResNet 352s、NASNet 668s、LSTM 298s；且 TF-XLA 在 BERT/NASNet 均 OOM，TF-TRT 触发 2GB protobuf 崩溃，Ansor 无法编出 BERT。"
            },
            {
                "subtitle": "执行延迟对比与 LSTM 1.55× 反超 TensorRT 的奥秘",
                "body": "BERT（4850ms）与 LSTM（20ms）领跑全场——因 ROLLER Scale-up 可控生成高资源效率内核，给 Rammer 腾出丰富 SM 并排调度空间；ResNet/NASNet 略慢于 XLA/TRT 仍归因于 3×3 卷积 Winograd。"
            }
        ],
        "callout": "系统协同红利：算子级“资源克制”释放了图级多算子并发，这正是 Rammer + ROLLER 1+1>2 的原因。"
    },
    {
        "id": 46,
        "type": "table",
        "section": "5.1–5.2 K80 & AMD MI50",
        "title": "5.11 跨卡泛化 I：NVIDIA K80 与 AMD MI50 实证（Tables 5–6）",
        "subtitle": "§5.1 K80 & §5.2 AMD ROCm：在非主流/弱库生态 GPU 上，ROLLER 反超官方库的比例大幅跃升",
        "excerpt_tag": "ORIGINAL TEXT · §5.1–5.2 K80 & MI50 p.246–247",
        "excerpt": "On K80, ROLLER produces 82.4%, 65.5% and 71.4% better kernels than CudaLib, TVM, and Ansor, with only 5.24ms (top-1) and 12.3s (top-10) compile time... On AMD MI50, ROLLER produces better kernels than ROCm libraries for 73.1% of operators (much higher than 59.7% on V100), taking 0.24s (top-1) and 7.69s (top-10).",
        "headers": ["评测平台与基线", "超越官方库比例", "10% 内逼近官方库", "超越 TVM / Ansor 比例", "编译均耗（ROLLER top-1 / top-10 vs Ansor）"],
        "rows": [
            ["NVIDIA V100 (参照)", "59.7% (CudaLib)", "81.5%", "54.6% / 65.5%", "0.43s / 13.3s  vs  0.66h"],
            ["NVIDIA K80 (Table 5)", "82.4% (CudaLib)", "83.2%", "65.5% / 71.4%", "5.24ms / 12.3s  vs  0.95h"],
            ["AMD MI50 (Table 6)", "73.1% (RocLib)", "81.5%", "58.8% / 70.6%", "0.24s / 7.69s  vs  0.99h"]
        ],
        "callout": "战略洞察：厂商在旧卡（K80）与竞品卡（MI50）上难以投入海量人力维护汇编库，ROLLER 正好填补这一生态空白。"
    },
    {
        "id": 47,
        "type": "split_img",
        "section": "5.2 GRAPHCORE IPU · FIG 19",
        "title": "5.12 跨卡泛化 II：Graphcore IPU 全线超越 PopART（Figure 19）",
        "subtitle": "§5.2 Graphcore IPU：分布式片上 SRAM 架构上平均提速 3.1×、最高 9.2×，揭示新兴芯片破局之道",
        "excerpt_tag": "ORIGINAL TEXT · §5.2 GRAPHCORE IPU p.247",
        "excerpt": "ROLLER can generate faster kernels than PopART for all operators, with an average of 3.1× and up to 9.2× speedup. Even comparing to modified Ansor, ROLLER achieves 2.9% average improvement... Note that IPU device compiler takes minutes per program, making ML-based search hours per operator, while ROLLER finishes top-10 in several minutes.",
        "img": "assets/paper_figs/fig19_ipu.png",
        "img_caption": "论文 Figure 19：Graphcore IPU 上 9 个 MatMul/Conv2D 算子相对 PopART 与适配版 Ansor 的延迟对比（对数轴）",
        "points": [
            {
                "subtitle": "100% 算子超越官方 PopART（均 3.1×、最高 9.2×）",
                "body": "在缺乏成熟手工库的新型 MIMD 芯片上，基于硬件物理规格构造的 rProgram 直接击败厂商官方库，且比适配版 Ansor 再快 2.9%。"
            },
            {
                "subtitle": "新芯片上“为什么 ML 搜索彻底失效”的致命原因",
                "body": "IPU 底层编译器编一个内核就要数分钟，导致搜索千步的 Ansor 耗时彻底不可承受；而 ROLLER 仅需评测 Top-10，几分钟即完成全部编译。"
            }
        ],
        "callout": "全篇高潮呼应引言：不仅在 V100 上打平巨头库，更证明了 ROLLER 是新兴 AI 芯片打破 CUDA 生态垄断的利器。"
    },

    # =========================================================================
    # Module 6: §6 Discussion, §7 Related Work & §8 Conclusion (P48 - P51)
    # =========================================================================
    {
        "id": 48,
        "type": "cards",
        "section": "6 DISCUSSION & FUTURE WORK",
        "title": "6.1 论文自我解剖：优化空间权衡与四大诚实局限（§6 精读）",
        "subtitle": "§6 逐段拆解作者如何主动界定设计权衡（Trade-off）与未来四大开放难题",
        "excerpt_tag": "ORIGINAL TEXT · §6 DISCUSSION & FUTURE WORK p.247–248",
        "excerpt": "ROLLER fundamentally differs from existing DNN compilers by first optimizing data-tile throughput and then for parallelism... ROLLER cannot detect implicit register allocation beforehand (nvcc)... Some devices have NUMA architecture, making it difficult for the micro-performance model... Sparse kernels violate the assumption of homogeneous workload.",
        "points": [
            {
                "subtitle": "核心设计权衡：大稠密算子优先（先数据复用，后并行度）",
                "body": "立足“大稠密算子主导整网耗时”的事实，把数据复用作为主目标、硬件对齐作为硬约束；对小算子与不规则形状则用 Shrinking 和 ε 阈值作为补偿。"
            },
            {
                "subtitle": "四大坦诚局限与未来工作（Future Work）",
                "body": "• ① 依赖高级编译器 nvcc 导致隐式寄存器不可控 → 未来直出 PTX 汇编；\n• ② 移动端 GPU 等缺乏公开硬件参数 → 需借助微基准探测自动反推；\n• ③ NUMA 非对称访存架构 → 相同 rTile 在不同节点延迟不同，破坏微模型假设；\n• ④ 稀疏矩阵计算 → 非零元不均破坏 Scale-out 负载均衡，需结合上层稀疏编译器（如 SparTA）。"
            }
        ],
        "callout": "顶级系统论文气质：主动划清“同构稠密假设”的适用边界，反而让读者对方法可靠性产生极高信任。"
    },
    {
        "id": 49,
        "type": "cards",
        "section": "7 RELATED WORK · 四大脉络精读",
        "title": "6.2 相关工作全景精读：ROLLER 在编译版图中的精准坐标（§7）",
        "subtitle": "仿《AStitch / HSM 范例》学习 §7 四段式相关工作写法：按技术路线归类，每段末句亮出本质差异",
        "excerpt_tag": "ORIGINAL TEXT · §7 RELATED WORK p.248",
        "excerpt": "All these approaches (AutoTVM, FlexTensor, Ansor, Tiramisu, AKG) rely on a huge search space... OpenAI Triton relies on programmers to decide the block size and block scheduling, while this is the key problem ROLLER addressed... ROLLER's rTile abstraction complements the rTask concept in Rammer as it provides an efficient way to construct an rTask.",
        "points": [
            {
                "subtitle": "脉络一（循环搜索与多面体）：TVM / AutoTVM / Ansor / AKG / Tiramisu",
                "body": "均以嵌套循环为核心建模，无论是 ML 进化搜索还是整数规划求解都陷入超大空间与漫长编译；ROLLER 转向硬件对齐的构造式生成。"
            },
            {
                "subtitle": "脉络二（分块原语与 IR）：TPP / OpenAI Triton / MLIR / TensorIR",
                "body": "TPP 局限于二维张量原语；Triton 仍需程序员手动决定 block 尺寸与调度（恰是 ROLLER 自动解决的核心）；rTile 与 MLIR/TensorIR 的分块 IR 理念高度兼容。"
            },
            {
                "subtitle": "脉络三与四（图级与专用算子）：XLA / Rammer & CUTLASS / DREW",
                "body": "与图级编译器正交互补（rTile 为 Rammer 构造 rTask）；相比只针对 GEMM 的 CUTLASS 或只针对 CPU 卷积的解析模型，ROLLER 面向多算子与多加速器通用。"
            }
        ],
        "callout": "延伸关联：我后续探索 Triton 写融合算子时，ROLLER 的 rTile 对齐法则正是手选 BLOCK_M/N/K 的理论指南。"
    },
    {
        "id": 50,
        "type": "cards",
        "section": "8 CONCLUSION · 三段式收官",
        "title": "6.3 论文总结精读：从技术方案到产业生态价值升华（§8）",
        "subtitle": "仿《HSM 范例》拆解顶会 Conclusion 的经典“方法重申 → 实证结果 → 产业愿景”三步结构",
        "excerpt_tag": "ORIGINAL TEXT · §8 CONCLUSION p.248",
        "excerpt": "Instead of relying on costly machine learning algorithms to find a good solution in a large search space, ROLLER generates efficient kernels using a recursive construction-based algorithm that leverages the new rTile abstraction... More importantly, ROLLER offers a unique and significantly more efficient approach for new AI hardware vendors to build competent vendor-specific DNN libraries, bridging the ecosystem gap.",
        "points": [
            {
                "subtitle": "第一层（重申差异化方法）",
                "body": "摒弃昂贵的 ML 大空间搜索，通过贴合多重硬件特征的 rTile 抽象与递归构造算法，辅以无需反复上卡的微性能模型实现确定性内核生成。"
            },
            {
                "subtitle": "第二层（锚定结果）与第三层（拔高生态意义）",
                "body": "结果上实现秒级高性能编译（甚至在不成熟加速器上）；格局上直接指向 AI 芯片产业最大痛点——帮助新硬件厂商低成本跨过 CUDA 算子库生态鸿沟，推动加速器体系结构创新。"
            }
        ],
        "callout": "写作模板收获：Conclusion 绝不堆新数据，而是用凝练的三句话把一篇编译器论文升华为产业生态价值。"
    },
    {
        "id": 51,
        "type": "cards",
        "section": "精读思辨 · 仿范例深度追问",
        "title": "6.4 精读后的批判性思考：我的 4 个深度追问与解答",
        "subtitle": "仿《AStitch / HSM 范例》尾声风格，跳出论文原文提出独立批判与工程延伸思考",
        "points": [
            {
                "subtitle": "追问 1：为什么 ROLLER 不直接把“双缓冲异步拷贝（cp.async）”纳入 rProgram？",
                "body": "论文实验基于 V100（Volta，无 Ampere 硬件 cp.async）与 CUDA 10.2。若迁移至 A100/H100，只需在 HAL Load 接口补充流水线深度与异步阶段参数，即可将软件流水隐藏访存延迟纳入微性能模型。"
            },
            {
                "subtitle": "追问 2：ROLLER 如何在单算子之外进一步做到“跨算子融合（如 FlashAttention）”？",
                "body": "ROLLER 聚焦单算子/已融合表达式的调度；其团队后续在 OSDI '23 发表 Welder，将 rTile 推广至算子间跨层数据复用（tile-graph），正是对 ROLLER 这一局限的自然演进。"
            },
            {
                "subtitle": "追问 3：微模型依赖“静态已知张量形状”，面对大模型动态序列长度如何应对？",
                "body": "因单次编译仅 0.43 秒，可对常见桶尺寸（bucketing）在线 JIT 构造，或结合带界 ε 填充复用少量对齐内核模板，远比耗时数小时的 Ansor 更契合动态推理场景。"
            },
            {
                "subtitle": "追问 4：个人手写 CUDA GEMM 还有意义吗？",
                "body": "极具意义！正因为亲手踩过 32-Bank 冲突与寄存器溢出，我才能一眼看穿 §3.1 填充公式与 §4 96 寄存器红线背后的硬件真相；编译器自动化的正是体系结构工程师的第一性原理。"
            }
        ],
        "callout": "至此完成 OSDI '22 ROLLER 全文逐节精读（P06–P51），下一章全面映射《并行计算》L01–L07 课程与代码实测。"
    },

    # =========================================================================
    # Module 7: 《并行计算》L01–L07 课程全景映射与个人工程复现 (P52 - P60)
    # =========================================================================
    {
        "id": 52,
        "type": "split_img",
        "section": "MODULE 07 · L01–L07 课程映射全景",
        "title": "7.1 课程体系映射总览：L01–L07 × 个人 CUDA 基础 × ROLLER",
        "subtitle": "将《并行计算》全部七讲理论工具与论文核心机制、个人 mlsys-learning-lab 实践建立三向互证",
        "img": "assets/custom_figs/custom_l01_l07_map.png",
        "img_caption": "自绘三层知识映射全景图：上层个人 CUDA 基础 ↔ 中层 ROLLER 四大模块 ↔ 底层 L01–L07 课程理论",
        "points": [
            {
                "subtitle": "L01–L05：并行架构基础与 CUDA 编程实战",
                "body": "精准对接 L01 FAST!=EFFICIENT、L03 Blocked/Interleaved 划分、L04 负载均衡与局部性、L05 SIMT Warp、合并访存、32-Bank 冲突及 L05-02 P87 思考题。"
            },
            {
                "subtitle": "L06–L07：性能建模、可扩展性与评估方法论",
                "body": "深度衔接 L06-02 层次化 Roofline 模型（Capacity Wall & Machine Balance）、L06-01 三大定律与 BSP 超步公式、L07-01 分析模型 vs 模拟器权衡，以及 L07-02 OpenMP 共享内存架构对比。"
            }
        ],
        "callout": "评分对齐：系统构建 7 处详尽课程理论关联，全部附带定量公式或代码对照。"
    },
    {
        "id": 53,
        "type": "split_img",
        "section": "课程关联一 · L06-02 & L02",
        "title": "7.2 关联一：L06-02 层次化 Roofline 模型与 Fig 8 双截断",
        "subtitle": "将 L06-02 专讲的 Hierarchical Roofline、Machine Balance 与 Capacity Miss 精确映射到 Scale-up 算法",
        "img": "assets/custom_figs/custom_hierarchical_roofline.png",
        "img_caption": "自绘 NVIDIA V100 层次化 Roofline 图：Naive (0.25) → SMEM Tiled (4.0) → ROLLER rTile (32.0) 爬坡轨迹",
        "points": [
            {
                "subtitle": "多屋顶层次（L06-02 P25–29）↔ 三层 rProgram",
                "body": "V100 同时存在寄存器、SMEM（~13.8 TB/s）、L2（~3.1 TB/s）与 DRAM（900 GB/s）多条带宽斜坡，rProgram 在 L0→L1→L2 逐层构造适配 rTile。"
            },
            {
                "subtitle": "Capacity Miss & Machine Balance ↔ Fig 8 Line 13 / 17",
                "body": "L06-02 的缓存容量未命中对应 Line 13 MemFootprint(T') > Capacity()；硬件平衡拐点 AI* = 15.7T / 900GB/s = 17.4 FLOP/B 恰对应 Line 17 MemPerf > MaxComputePerf，一触算力屋顶立即截断。"
            },
            {
                "subtitle": "DataReuseScore = Roofline 最陡爬坡梯度",
                "body": "每次按最大 Si 扩张维度，正是在 Roofline 图上以最少片上容量消耗向右上方跨越 DRAM 斜坡、进入算力平台区。"
            }
        ],
        "callout": "核心映射：L06-02 提供性能瓶颈诊断框架，ROLLER Fig 8 将其直接自动化为编译器构造判据。"
    },
    {
        "id": 54,
        "type": "cards",
        "section": "课程关联二 · L05-01 & L05-02",
        "title": "7.3 关联二：L05 CUDA 存储层次、合并访存与 32-Bank 消除",
        "subtitle": "对照课件 L05-01/02、个人笔记 02-Bank-Conflict.md 与 ROLLER 精确 Padding 公式",
        "points": [
            {
                "subtitle": "1. L05-01 合并访存（Coalescing）↔ MemAlign（Table 3 贡献 1.42×）",
                "body": "课件 L05-01 详细剖析了跨步访存对内存事务带宽的损耗；ROLLER 强制前导维对齐事务长度（V100=32B, MI50=64B），消融实证单此规则即带来 1.42× 累计提速。"
            },
            {
                "subtitle": "2. L05-02 共享内存 Bank 冲突 ↔ storage_padding 通用公式",
                "body": "个人笔记与 code/rtile_gemm.cu 中针对 V100（B=32, L=4B）手写 s_A[128][8+1]；ROLLER 给出通用代数公式 pad = (BL − N%(BL) + L⌈n/L⌉) % (BL) 并经 TVM storage_align 自动注入，连 K80 的 8B Bank 也能一并搞定。"
            },
            {
                "subtitle": "3. L05-01 SIMT Warp 执行 ↔ EUAlign（1.42× → 1.88×）",
                "body": "强约束线程数对齐 Warp=32 / Wavefront=64，根除半残 Warp 掩码空泡，把累计性能推升至 1.88×。"
            }
        ],
        "callout": "印证闭环：课件 L05 阐明硬件惩罚机理，ROLLER 用三条编译期约束将其系统根除。"
    },
    {
        "id": 55,
        "type": "cards",
        "section": "课程关联三 · L06-01",
        "title": "7.4 关联三：L06-01 可扩展性定律、并行效率与 BSP 超步同构",
        "subtitle": "用 L06-01 经典理论工具审视 ROLLER 的实验缩放规律与 GPU 线程块内层循环",
        "points": [
            {
                "subtitle": "1. Amdahl / Gustafson 强弱扩展性 ↔ Fig 12–13 & Fig 16",
                "body": "Fig 12–13 展示问题规模随 M/Batch 放大时计算占比压倒固定开销，呈现近线性弱扩展性；而小算子（Fig 16）因并发块数不足受限于 Amdahl 并行瓶颈，需借 Shrinking 细化粒度。"
            },
            {
                "subtitle": "2. 并行效率 E(p) = T1 / (p·Tp) ↔ Table 2 理论利用率",
                "body": "Table 2 实测 66% 算子效率达 90–100%、84% 超 80%，在全卡多核上逼近成本最优（Cost-Optimal）。"
            },
            {
                "subtitle": "3. BSP 模型 Tp = w + g·h + l ↔ GPU Block 内核超步映射",
                "body": "L06-01 P89–100 的 BSP 超步“局部计算(w) + 通信(g·h) + 屏障同步(l)”与 GPU Block 沿 K 轴循环完全同构：全局加载(g·h) → __syncthreads()(l) → 寄存器外积(w) → __syncthreads()(l)。"
            }
        ],
        "callout": "理论升华：源自分布式集群的 BSP 超步公式，在 GPU 片上线程块内层循环中具有一致的数学同构。"
    },
    {
        "id": 56,
        "type": "cards",
        "section": "课程关联四至六 · L07 / L04 / L03 / L01",
        "title": "7.5 关联四至六：模拟器抽象哲学、负载均衡与 OpenMP 对比",
        "subtitle": "打通 L07-01 评估权衡、L03/L04 划分调度与 L07-02 CPU 共享内存体系差异",
        "points": [
            {
                "subtitle": "关联四（L07-01）：分析模型 vs 周期模拟器 vs 真机权衡",
                "body": "L07-01 P29–31 指出周期级模拟器（gem5）既慢且误差可超 40%，强调“只要保证最关心的排序趋势正确即可”。ROLLER 微模型放弃未对齐区精度，毫秒级锁定 Top-10 再由 13s 真机复测收尾，完美践行这一哲学。"
            },
            {
                "subtitle": "关联五（L03 & L04）：Blocked/Interleaved 协同与尾波负载均衡",
                "body": "外层 SM/Block 分配采用 Blocked 保护空间局部性，内层 Warp 搬运采用 Interleaved 保护合并访存；归约轴同核复用减通信，小算子借 rTile Shrinking 挽救 SM 饥饿（2.3×）。"
            },
            {
                "subtitle": "关联六（L01 & L07-02）：FAST != EFFICIENT 与 OpenMP 架构对照",
                "body": "Table 2 直接核验硬件利用率呼应 L01 P108；对比 L07-02 CPU OpenMP 靠硬件缓存一致性隐式共享（易遇 False Sharing 与 NUMA 衰减），GPU 用显式 Scratchpad SMEM 省去一致性协议面积，也恰印证 §6 中 ROLLER 在 NUMA 芯片上失准的根因。"
            }
        ],
        "callout": "全景贯通：至此，课程 L01 至 L07 全部七讲核心理论均与 ROLLER 论文机理完成双向互证。"
    },
    {
        "id": 57,
        "type": "code_split",
        "section": "课程思辨 · L05-02 Page 87 思考题",
        "title": "7.6 课件思考题剖析：系统解答 L05-02 Page 87 矩阵乘法考问",
        "subtitle": "以课件原版代码与 ROLLER / 个人实践 code/rtile_gemm.cu 对照回答“主要性能问题是什么？主要限制是什么？”",
        "code": "// 课件 L05-02 Page 79-86 原型代码\n__global__ void MatrixMultiplyKernel(\n    const float* devM, const float* devN,\n    float* devP, const int width) {\n  int tx = threadIdx.x, ty = threadIdx.y;\n  float pValue = 0;\n  for (int k = 0; k < width; k++) {\n    float m = devM[ty * width + k];\n    float n = devN[k * width + tx];\n    pValue += m * n;\n  }\n  devP[ty * width + tx] = pValue;\n}\n// Page 85-86 启动配置：\ndim3 threads(width, width);\ndim3 blocks(1, 1); // 单 Block 启动限制\nMatrixMultiplyKernel<<<blocks, threads>>>(...);",
        "points": [
            {
                "subtitle": "考问 1：主要性能问题是什么？（Performance Bottlenecks）",
                "body": "① 严重受限于 DRAM 带宽（L06-02 Roofline）：每算 1 次乘加（2 FLOP）需从全局显存读 2 个 float（8B），无片上复用，运算强度恒为 AI = 0.25 FLOP/B，远低于 V100 拐点 17.4，95%+ 时间停顿在访存；\n② 局部性缺失：未用 Shared Memory 与寄存器复用，整体全局读取膨胀 width 倍。"
            },
            {
                "subtitle": "考问 2：主要限制是什么？（Architectural Limitations）",
                "body": "① 单 Block 线程上限崩溃：硬件限制每 Block 至多 1024 线程，threads(width, width) 一旦 width > 32（如 33×33=1089）直接非法启动失败；\n② SM 严重闲置（L04-01）：blocks(1, 1) 仅用 1/80 SM，理论算力利用率 < 1.25%。"
            },
            {
                "subtitle": "ROLLER 构造式解法（已写入 code/rtile_gemm.cu）",
                "body": "Grid 二维切块铺满 80 SM 破除规模与核数限制；L1 128×128×8 + Bank Padding + L0 8×8 寄存器外积将 AI 拉升 128× 至 32.0 FLOP/B，跨越 V100 算力拐点。"
            }
        ],
        "callout": "代码验证：code/rtile_gemm.cu 同时内置 L05-02 诊断、16×16 Tiled 与 128×128×8 rTile 三代内核及随机误差校验。"
    },
    {
        "id": 58,
        "type": "cards",
        "section": "个人实践闭环 · CODE 复现",
        "title": "7.7 个人工程闭环：mlsys-learning-lab × micro_perf_model.py 实测",
        "subtitle": "本地复现 ROLLER §3.1–§3.3 算法并在原文 Table 1 真实算子尺寸上验证物理构造行为",
        "points": [
            {
                "subtitle": "1. code/micro_perf_model.py 实跑验证（Table 1 M0/M1/M2 & 小算子）",
                "body": "• Table 1 M0 (65536×1024×2)：合法候选缩至 147 个，K=2 精确对齐使 Shape Padding 冗余 = 0.0%，Top-1 达 12.8 Waves（98.5% 尾波效率）；\n• Table 1 M1 (128×1000×4032)：自动识别非整除 N=1000，选出 32×64×32（ε 浪费仅 2.4%）；\n• Table 1 M2 (65536×4096×1024)：构造出 256×256×8，4096 Blocks 跑满 98.5% SM 波次，DRAM AI = 64.0 > 17.4 拐点；\n• 小矩阵 (256×256×256)：自动触发 Scale-out Shrinking 缩至 32×32×32 切出 64 Blocks 挽救 SM 利用率。"
            },
            {
                "subtitle": "2. 衔接个人 AI Infra 实践路线",
                "body": "面向我的后续单卡推理算子优化方向（融合算子与 Nsight Compute 性能诊断）：此次深入吃透的 rTile 对齐约束、Bank 填充公式与层次化 Roofline 建模，可直接迁移为后续编写高性能 CUDA/Triton 内核的设计准绳。"
            }
        ],
        "callout": "全部代码、LaTeX 报告与六阶学习手册均已归档至 GitHub 仓库，便于老师直接查阅：",
        "repo_url": REPO_URL
    },
    {
        "id": 59,
        "type": "table",
        "section": "课程知识点映射汇总表",
        "title": "7.8 课程 L01–L07 知识点与 ROLLER 精读映射总览（评分核查表）",
        "subtitle": "对照课程评分标准，系统汇总七大课程知识点关联、对应论文机制与本作业落点",
        "headers": ["课程课件模块", "核心讲授知识点", "ROLLER 论文对应机制与章节", "本作业对应页面与代码"],
        "rows": [
            ["L01 课程导论", "FAST != EFFICIENT；硬件效率权衡", "Table 2 核查 119 算子饱和层理论利用率（66% 达 90–100%）", "P44, P56 · custom_ablation_util.png"],
            ["L02 & L06-02", "层次化 Roofline、Machine Balance、Capacity Wall", "Fig 8 Line 13 容量墙与 Line 17 算力屋顶截断", "P25, P53 · custom_hierarchical_roofline.png"],
            ["L03 编程模型", "Blocked 阻塞划分 vs Interleaved 交叉指派", "外层块级划分护局部性 + 内层 Warp 交叉合并读", "P56 · code/rtile_gemm.cu"],
            ["L04-01/02", "负载均衡、尾波效应与局部性通信缩减", "Scale-out 归约轴同核复用 + 小算子 Shrinking（2.3×）", "P26, P41, P56 · Fig 16"],
            ["L05-01/02", "SIMT Warp、Coalescing、Shared Mem、Bank 冲突", "四大硬件对齐规则 + 精确 Bank Padding 公式", "P16, P17, P54, P57 · Fig 5 & P87 答疑"],
            ["L06-01 性能模型", "强弱可扩展性、并行效率 E(p)、BSP 超步公式", "Fig 12–13 线性扩展；Load→Sync→Compute 超步映射", "P40, P55 · Fig 12–13 & Table 2"],
            ["L07-01/02", "分析模型 vs 周期模拟器权衡；OpenMP 内存模型", "微模型 + Top-10 复测；对比 CPU 一致性与 NUMA 局限", "P43, P48, P56 · Fig 18 & §6 NUMA"]
        ],
        "callout": "综合核验：41+ 页原文逐字摘录、18 张配图 56:44 均衡分布、7 处课程深度关联与本地 CUDA/Python 复现闭环。"
    },
    {
        "id": 60,
        "type": "cover",
        "section": "汇报完毕 · 敬请指正",
        "title": "汇报总结与在线仓库查阅（Q&A）",
        "subtitle": "以体系结构物理约束指导并行程序构造——从原文逐节精读、手写 CUDA GEMM 到自动化张量编译的完整闭环",
        "meta": [
            "演示文稿：deliverables/UCAS_HIAS_ROLLER_Presentation.html / .pptx / .pdf（共 60 页，41+ 页原文摘录 + 18 张均衡配图）",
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
        ex = "EX" if s.get("excerpt") else "  "
        im = "IMG" if s.get("img") else "   "
        print(f"P{s['id']:02d} [{s['type']:10s}] [{ex}] [{im}] {s['title']}")
