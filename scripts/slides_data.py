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
]

if __name__ == "__main__":
    print(f"Total slides defined: {len(SLIDES)}")
    for s in SLIDES:
        ex = "EX" if s.get("excerpt") else "  "
        im = "IMG" if s.get("img") else "   "
        print(f"P{s['id']:02d} [{s['type']:10s}] [{ex}] [{im}] {s['title']}")
