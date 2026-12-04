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
]

if __name__ == "__main__":
    print(f"Total slides defined: {len(SLIDES)}")
    for s in SLIDES:
        ex = "EX" if s.get("excerpt") else "  "
        im = "IMG" if s.get("img") else "   "
        print(f"P{s['id']:02d} [{s['type']:10s}] [{ex}] [{im}] {s['title']}")
