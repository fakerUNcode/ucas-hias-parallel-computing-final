# -*- coding: utf-8 -*-
"""
scripts/slides_data.py
UCAS HIAS · Parallel Computing Final Project
论文精读：USENIX OSDI 2022 (CCF-A)
《ROLLER: Fast and Efficient Tensor Compilation for Deep Learning》

36 页机制导向（Mechanism-First）精读演示文稿结构化数据：
- 严格遵循 tech-orator 审美与写作规范：每页标题即完整论断、克制学术语气、零 Emoji、零夸张套话；
- 100% 忠于 OSDI '22 原文数据（15 位作者、Table 1–6、Figure 1–19），内嵌 14 张原图 + 4 张同色系自绘图；
- 在封面、代码复现页与结语页嵌入可点击 GitHub 仓库链接，便于任课老师直接核验源码与报告。
"""

REPO_URL = "https://github.com/fakerUNcode/ucas-hias-parallel-computing-final"

SLIDES = [
    # -------------------------------------------------------------------------
    # P01 - P03: 封面、选题契合、结构导览
    # -------------------------------------------------------------------------
    {
        "id": 1,
        "type": "cover",
        "section": "UCAS HIAS · Parallel Computing Final Project",
        "title": "ROLLER: Fast and Efficient Tensor Compilation for Deep Learning",
        "subtitle": "基于硬件对齐平铺（rTile）的构造式张量编译机制精读与 L01–L07 性能建模映射",
        "meta": [
            "论文出处：16th USENIX OSDI 2022 (CCF-A, pp. 233–248)",
            "论文作者：Hongyu Zhu, Ruofan Wu, Yijia Diao, Shanbin Ke, Haoyu Li, Chen Zhang, Jilong Xue, Lingxiao Ma, Yuqing Xia, Wei Cui, Fan Yang, Mao Yang, Lidong Zhou, Asaf Cidon, Gennady Pekhimenko",
            "课程归属：中国科学院大学杭州高等研究院（UCAS HIAS）· 《并行计算》期末大作业",
            "个人基础：mlsys-learning-lab（CUDA 算子实战至 GEMM 章节）与课程 L01–L07 知识体系"
        ],
        "repo_url": REPO_URL
    },
    {
        "id": 2,
        "type": "cards",
        "section": "01 · 选题动机与基础契合",
        "title": "选题契合度：以 GEMM 手写痛点衔接课程 L01–L07 性能建模主线",
        "subtitle": "立足已掌握的 CUDA 算子基础（至 GEMM 章节，不预设未学的 Attention/Transformer 前向），切入张量编译底层机制",
        "points": [
            {
                "subtitle": "工程痛点来源：手写 CUDA GEMM 的参数耦合难题",
                "body": "在 mlsys-learning-lab 与本地 CUDA 实验中，我依次实现了 Naive GEMM、16×16 Shared Memory Tiled GEMM 与 128×128×8 Register Tiled GEMM（Tm=8, Tn=8）。调试过程中，分块大小、32-Bank 填充与寄存器占用高度耦合，人工试错成本极高。ROLLER 将这类体系结构约束形式化为编译构造规则，直接解答了手工调优背后的物理原因。"
            },
            {
                "subtitle": "课程知识交汇：贯通 L01–L07 全部核心模块",
                "body": "本学期课件在 L01–L05（局部性、负载均衡、CUDA 矩阵乘）基础上，补充了 L06-01（可扩展性定律与 BSP 超步）、L06-02（层次化 Roofline 模型）与 L07-01（分析模型与模拟器权衡）。ROLLER 的 Scale-up 终止条件与微性能模型恰好是 L06–L07 理论在现代编译器中的典型工程实现。"
            }
        ],
        "callout": "汇报主线：拆解 ROLLER 如何用硬件对齐约束取代盲目搜索（P04–P28），再逐项映射至课程 L01–L07 与本地复现代码（P29–P35）。"
    },
    {
        "id": 3,
        "type": "toc",
        "section": "01 · 报告结构",
        "title": "全篇结构索引：问题切入 → 构造机制 → 实验评估 → 课程映射",
        "subtitle": "共 36 页，按“核心矛盾—抽象定义—算法流程—实证数据—课程对照”展开",
        "items": [
            "一、背景与核心洞察 (P04–P06)\n搜索式编译耗时瓶颈与 Fig 1 流水线视角",
            "二、rTile 对齐与复用评分 (P07–P10)\n四条硬件对齐准则、Bank 公式与 DataReuseScore",
            "三、构造算法与 HAL 微模型 (P11–P16)\nFig 8 递归算法、小算子缩减与四芯片 HAL",
            "四、评测数据与消融分析 (P17–P26)\n119 算子、Table 2–6、TensorCore 与 IPU 跨平台",
            "五、局限边界与批判思考 (P27–P28)\nnvcc 寄存器黑盒、NUMA 局限与四项延伸追问",
            "六、课程 L01–L07 映射与复现 (P29–P36)\n层次化 Roofline、L05-02 P87 解答与代码仓库"
        ]
    },

    # -------------------------------------------------------------------------
    # P04 - P06: 问题引入与核心洞察 (§1 - §2)
    # -------------------------------------------------------------------------
    {
        "id": 4,
        "type": "cards",
        "section": "02 · 研究背景与问题 (§1–§2)",
        "title": "现有基于搜索的张量编译器在百万级循环空间中耗时达数小时至数天",
        "subtitle": "论文 §2 实测揭示 AutoTVM 与 Ansor 在单算子与整网编译上的时间瓶颈",
        "points": [
            {
                "subtitle": "手工库的覆盖瓶颈与搜索式编译器的兴起",
                "body": "原文：'It reduces the burden of library-based kernel development (e.g., cuDNN and cuBLAS) and provides a flexible way to cover the fast-growing number of custom operators.'\n分析：面对层出不穷的定制算子与新型加速器，手工汇编库难以穷举；TVM、AutoTVM 与 Ansor 将算子视作多层嵌套循环，通过切分、重排与融合构造出百万级调度组合空间。"
            },
            {
                "subtitle": "实测编译代价：以小时乃至天计的在线硬件试错（§2）",
                "body": "原文：'The average compile time for a single operator using Ansor is 0.65 hours. One convolution operator in ResNet takes 2.17 hours... to compile a NASNet model, we reach only 32% of the overall searching progress after tuning for 41.8 hours.'\n分析：机器学习搜索需要数千步迭代，每步都须生成源码、调用设备编译器并在真机实测。一旦输入形状或 Batch Size 变化就必须重编，严重拖慢模型迭代与新硬件适配。"
            }
        ],
        "callout": "核心症结：传统编译器将底层加速器视作不可知黑盒，将大量编译与测时预算浪费在违背硬件物理约束的无效配置上。"
    },
    {
        "id": 5,
        "type": "split_img",
        "section": "02 · 关键观察 (§2 · Fig 1)",
        "title": "将算子视为数据流流水线：仅改变切片对齐方式即可令访存下降 10 倍",
        "subtitle": "定量拆解 Figure 1：行主序矩阵乘 Cm,n = Am,k × Bk,n（假设硬件内存事务长度为 4）",
        "img": "assets/paper_figs/fig1_access_pattern.png",
        "img_caption": "Figure 1: 不同 Tile 形状下的矩阵乘法访存模式与总读取量对比",
        "points": [
            {
                "subtitle": "(a) 未对齐 1×1 Tile：总读 5mnk，其中 3mnk 纯浪费",
                "body": "逐元素计算 C 时，读 A 一行耗 1mnk，跨步读 B 一列每次被迫触发长度 4 的事务（有效仅 1/4，浪费 3mnk），总读取达 5mnk。"
            },
            {
                "subtitle": "(b) 事务对齐 1×4 Tile：总读降至 1.25mnk（零浪费）",
                "body": "沿 N 维扩至 4，单次读 B 恰好用满整条事务（wasted=0，占 1mnk），同时 A 的元素被复用 4 次（占 0.25mnk），合计 1.25mnk。"
            },
            {
                "subtitle": "(c) 双向复用 4×4 Tile：总读骤降至 0.5mnk（累计降 10×）",
                "body": "再沿 M 维扩至 4 使 B 也复用 4 次，A 与 B 各占 0.25mnk，总访存仅 0.5mnk，比未对齐减少一个数量级。"
            }
        ],
        "callout": "工程对应：Fig 1(a)→(c) 正是从 Naive GEMM 演化至 Shared Memory / Register Tiling 的精确访存数学刻画。"
    },
    {
        "id": 6,
        "type": "split_img",
        "section": "02 · 系统总览 (§3 · Fig 2)",
        "title": "三条物理洞察支撑 ROLLER 从“黑盒搜索”转向“硬件对齐构造”",
        "subtitle": "对照 Figure 2：由张量表达式与硬件规格直接构造 rTile、rProgram 并静态评估吞吐",
        "img": "assets/paper_figs/fig2_system_overview.png",
        "img_caption": "Figure 2: ROLLER 端到端系统架构与三阶段构造流程",
        "points": [
            {
                "subtitle": "洞察一：Load-Compute-Store 数据流流水线",
                "body": "不再围绕复杂循环重排做组合优化，而是将算子视为多级存储间的数据块搬运与计算流水线，目标是饱和瓶颈级吞吐。"
            },
            {
                "subtitle": "洞察二：硬件物理对齐大幅收敛候选空间",
                "body": "同时满足执行单元（Warp/TensorCore）、内存事务与 Bank 规则的合法切片寥寥无几，可直接按规则构造而无需盲搜。"
            },
            {
                "subtitle": "洞察三：对齐流水线的性能具备高度可预测性",
                "body": "消除非对齐与冲突噪声后，访存与计算吞吐可由硬件规格与一次性离线微基准解析推导，免去千次真机测时。"
            }
        ],
        "callout": "设计解耦：跨设备移植只需更新底层 Hardware Abstraction Layer（HAL）规格表，核心构造算法保持不变。"
    },

    # -------------------------------------------------------------------------
    # P07 - P10: rTile 抽象、四大对齐规则与 DataReuseScore (§3.1)
    # -------------------------------------------------------------------------
    {
        "id": 7,
        "type": "split_img",
        "section": "03 · 核心抽象 (§3.1 · Fig 3–4)",
        "title": "rTile 将逻辑切分形状与物理存储填充封装为统一编译对象",
        "subtitle": "解析 Figure 3 与 Figure 4：由计算切片 [i, j, k] 自动推导输入输出数据切片",
        "img": "assets/paper_figs/fig3_4_rtile_struct.png",
        "img_caption": "Figure 3 & 4: rTile 数据结构及其对 MatMul 输入输出 DataTile 的推导关系",
        "points": [
            {
                "subtitle": "索引级张量表达式输入",
                "body": "采用 Halide/TVM 风格的索引 lambda 表达式（如 C = compute((M,N), lambda i,j: sum(A[i,k]*B[k,j]))），统一覆盖 MatMul、Conv、Pooling、Reduction 与 Element-wise 算子。"
            },
            {
                "subtitle": "rTile 核心成员与切片推导",
                "body": "1. shape：描述逻辑计算切片维度（如 MatMul 中的 [i, j, k]）；\n2. storage_padding：记录物理存储时的行尾填充偏移（消除 Bank 冲突）；\n3. GetInputDataTiles / GetOutputDataTiles：由 [i, j, k] 自动推出输入 A[i, k]、B[k, j] 与输出 C[i, j]。"
            }
        ],
        "callout": "抽象价值：将“逻辑算什么”与“物理怎么摆”绑定在一起，避免后续代码生成破坏对齐性质。"
    },
    {
        "id": 8,
        "type": "split_img",
        "section": "03 · 硬件对齐规则 (§3.1 · Fig 5)",
        "title": "对齐规则一与二：匹配执行单元粒度与内存突发事务长度",
        "subtitle": "对照 Figure 5(a)：消除半空闲 Warp 空泡与非对齐全局内存空读",
        "img": "assets/paper_figs/fig5_alignment.png",
        "img_caption": "Figure 5: (a) 内存事务对齐加载示意；(b) Bank 无冲突精确填充示意",
        "points": [
            {
                "subtitle": "规则一：硬件执行单元对齐（EUAlign）",
                "body": "GPU 上以 32 线程 Warp（AMD MI50 为 64 线程 Wavefront）为最小发射单位，TensorCore 指令固定要求 16×16×16 矩阵片元，单 SM 内并行度需对齐调度器数量（V100 为 4）。rTile 维度必须与上述物理单元成整数倍。"
            },
            {
                "subtitle": "规则二：内存事务对齐（MemAlign, Fig 5a）",
                "body": "每个 DataTile 的最内层连续维（Leading Dimension）必须是内存事务长度整数倍（V100/K80 为 32 Bytes = 8 float，MI50 为 64 Bytes）。配合缓存对齐分配，确保一次突发加载零浪费字节。"
            }
        ],
        "callout": "实证权重：论文 Table 3 消融显示，仅开启 MemAlign 与 EUAlign 即可将基线平均性能提升至 1.88×。"
    },
    {
        "id": 9,
        "type": "cards",
        "section": "03 · 硬件对齐规则 (§3.1)",
        "title": "对齐规则三与四：通用 Bank 填充公式与带界张量形状对齐",
        "subtitle": "用统一模运算替代手写 +1 补丁，并用阈值 ε 严格约束不规则形状的填充冗余",
        "points": [
            {
                "subtitle": "规则三：Bank 无冲突精确填充公式（BankAlign, Fig 5b）",
                "body": "设片上内存含 B 个 Bank、单 Bank 宽 L 字节；下层块前导维长 N 被上层前导维长 n 的块跨步读取时，沿 N 维注入填充：\n    pad = (BL − N mod (BL) + L · ⌈n / L⌉) mod (BL)\n实例演算：① 图 5(b) [3,4] 跨 4 Bank 被 [3,1] 读：B=4, L=1, N=4, n=1 → pad = 1；② V100（B=32, L=4B）上 N=128B, n=4B → pad = 4B（1 float），且可直接泛化至 K80 的 L=8B 架构。"
            },
            {
                "subtitle": "规则四：张量形状带界填充（ShapeAlign）",
                "body": "当输入维长 Ni（如 N=1000）无法被切片维度 Si 整除时，允许在片上内存补零以消除内循环边界分支，但强制限制冗余计算比例：\n    (Si − (Ni mod Si)) / Ni ≤ ε\n全局 DRAM 由外部框架分配不作改动，仅在 Shared Memory 搬运阶段补默认值（如 MatMul 补 0）。"
            }
        ],
        "callout": "工程实现：规则三通过 TVM 内置 storage_align 原语自动注入，规则四通过阈值 ε 防止大块填充造成算力空耗。"
    },
    {
        "id": 10,
        "type": "cards",
        "section": "03 · 边际复用指标 (§3.1)",
        "title": "DataReuseScore 以单位缓存成本的流量降幅引导分块自动趋向近正方形",
        "subtitle": "量化多维扩张优先级，避免盲目拉长单轴导致过早撞上 48 KB 共享内存上限",
        "points": [
            {
                "subtitle": "核心定义与物理含义",
                "body": "经 GetNextAlignedAxisSize(T, d) 枚举第 i 轴下一合法对齐尺寸得到 T'i，定义该轴的数据复用得分：\n    Si = [ Q(T) − Q(T'i) ] / [ F(T'i) − F(T) ]\n其中 Q(T) 为按粒度 T 执行时的下层总访存流量（MemTraffic），F(T) 为当前层存储空间占用（MemFootprint）。分母约束片上空间增量，分子度量全局流量节省。"
            },
            {
                "subtitle": "对比手算实例（1024³ MatMul，当前 L1 块 m=16, n=64, k=8）",
                "body": "该配置下总流量 Q = 4MNK(1/m + 1/n)，占用 F = 4k(m + n)：\n• 扩短边 m (16→32)：ΔF = 512 B，ΔQ = 0.125 MNK；\n• 扩长边 n (64→128)：ΔF = 2048 B（多耗 4× 空间），ΔQ = 0.03125 MNK（少省 4× 流量）。\n两者得分相差 16 倍，算法自然优先补齐短边，自动收敛至高复用近正方形块。"
            }
        ],
        "callout": "理论联系：DataReuseScore 本质上是多维张量空间中沿 Roofline 算术强度爬升的最陡边际梯度。"
    },

    # -------------------------------------------------------------------------
    # P11 - P16: rProgram、Scale-up/out 递归构造、HAL 与工程落地 (§3.2 - §4)
    # -------------------------------------------------------------------------
    {
        "id": 11,
        "type": "split_img",
        "section": "04 · 流水线程序 (§3.2 · Fig 6–7)",
        "title": "rProgram 以 Load / Compute / Store 三原语统一表达三层存储数据流",
        "subtitle": "解析 Figure 6 与 Figure 7：从 L2 (DRAM) 经 L1 (SMEM) 至 L0 (Register) 的层级映射",
        "img": "assets/paper_figs/fig6_7_rprogram_model.png",
        "img_caption": "Figure 6 & 7: 三层存储架构上的 rProgram 伪代码及 MatMul 分层数据流映射",
        "points": [
            {
                "subtitle": "规范化三层循环骨架（Fig 6）",
                "body": "外层按 L1_rtile 切分 L2_rtile，调用 Load 将块从全局内存搬入共享内存；内层按 L0_rtile 切分 L1_rtile，加载至寄存器执行 Compute；最后由 Store 将累加结果从 L0 直接写回 L2。"
            },
            {
                "subtitle": "MatMul 切片流转实例（Fig 7）",
                "body": "设定 L1=[4,8,4]、L0=[2,2,1]：先由 L2→L1 搬入 A[4,4] 与 B[4,8]；再由 L1→L0 每次读入 A[2,1] 与 B[1,2] 完成外积计算，最终写回 C[2,2]。"
            }
        ],
        "callout": "结构同构：Fig 6 与本地 code/rtile_gemm.cu 中三阶段核函数（全局搬运→共享内存→寄存器外积→写回）完全一致。"
    },
    {
        "id": 12,
        "type": "split_img",
        "section": "04 · 递归构造算法 (§3.2 · Fig 8)",
        "title": "Scale-up 递归算法以容量墙与算力屋顶为双截断条件自顶向下填满单核",
        "subtitle": "逐行解析 Figure 8 EnlargeTile：从 L0 寄存器逐层下沉至 L2 全局显存并收集 Top-K 候选",
        "img": "assets/paper_figs/fig8_algorithm.png",
        "img_caption": "Figure 8: ROLLER 单核（如单 SM）Scale-up 递归构造算法伪代码",
        "points": [
            {
                "subtitle": "初始化与候选排序（Line 1–10, 21–27）",
                "body": "从最顶层（mem = L0 寄存器）最小对齐 rTile 起步，每步经 GetNextRTileShapes 按 DataReuseScore 降序枚举下一合法候选 T'，抵达最底层即记录 rProgram，收集满 TopK（默认 10）个退出。"
            },
            {
                "subtitle": "停止条件 A：容量墙截断（Line 13）",
                "body": "若 MemFootprint(T') > mem.Capacity()，表明当前层片上容量已满，固定最大合法配置 T 并递归进入下一更低存储层 mem.Next()。"
            },
            {
                "subtitle": "停止条件 B：算力屋顶截断（Line 17）",
                "body": "若 MemPerf(T') > MaxComputePerf(T'.expr)，表明访存供给速度已饱和计算峰值，继续放大无计算收益，立即固定 T' 并切入下一层。"
            }
        ],
        "callout": "课程映射预告：Line 13 与 Line 17 精确对应 L06-02 课件的 Capacity Wall 与 Compute Roof 两条物理边界。"
    },
    {
        "id": 13,
        "type": "cards",
        "section": "04 · 多核扩展与边界处理 (§3.2)",
        "title": "Scale-out 均匀复制至全卡，并用 Shrinking 与 Axis Fusion 兜底小/异构算子",
        "subtitle": "解决大算子跨 SM 局部性保持、小算子核心饥饿以及质数小维度无法对齐三类场景",
        "points": [
            {
                "subtitle": "常规大算子：同构 Scale-out 与归约轴同核复用",
                "body": "借助 DNN 计算与 GPU SM 的同构性，按最底层 rTile 切分整个算子并均匀分发至所有核心。优先将沿归约轴（如 K 维）切分的分区留在同一执行单元上，以在片上高层共享部分和，消除跨核归约通信。"
            },
            {
                "subtitle": "小算子并行度不足：rTile Shrinking（Fig 16 提速 2.3×）",
                "body": "当大块切分出的总 Block 数远小于 SM 总数（如 80 个 SM 仅分到 4 块）时，沿 DataReuseScore 最小的轴逐步缩小 rTile，以轻微降低单块复用换取全卡核心并发。"
            },
            {
                "subtitle": "不规则小维度：Axis Fusion 与放宽 ε（Fig 17 提速 1.5×）",
                "body": "针对如 [17, 11, 3] 这类无法直接对齐 32B 事务的质数维度，检查所有相关张量中同时相邻出现的轴并安全融合为 [561]，必要时逐步放宽填充界 ε 直到构造出 K 个合法程序。"
            }
        ],
        "callout": "策略分工：大算子靠 Scale-up 追复用上限，小算子靠 Shrinking 保并行度，质数维度靠 Axis Fusion 创造对齐空间。"
    },
    {
        "id": 14,
        "type": "split_img",
        "section": "04 · HAL 与微性能模型 (§3.3–§4 · Fig 9)",
        "title": "两级 Profiler 结合解析微模型与 Top-10 并行复测，兼顾秒级速度与编译器稳健性",
        "subtitle": "解析 Figure 9 接口设计，以及为何不完全依赖 Top-1 静态预测",
        "img": "assets/paper_figs/fig9_hal.png",
        "img_caption": "Figure 9: ROLLER 硬件抽象层（HAL）与微性能模型核心接口",
        "points": [
            {
                "subtitle": "HAL 抽象与一次性离线微基准（Micro-performance Profiler）",
                "body": "以 TEU（单 Warp/Wavefront）和 TEU Group（线程块）屏蔽底层差异。每种设备与算子类型仅离线测一次饱和算力 MaxComputePerf 与各层带宽并缓存；构造时 MemPerf = MemTraffic / Bandwidth 纯解析计算。"
            },
            {
                "subtitle": "为何保留 Top-10 并行上卡精选（Kernel Profiler）",
                "body": "生成的 CUDA 源码交由闭源 nvcc 编译时，隐式循环变量寄存器分配与指令调度难以静态预测（作者经验对比 Top-10/20/50 后选定 K=10）。并行实测 10 个候选均耗 13.3 秒，即可过滤编译器黑盒波动。"
            }
        ],
        "callout": "工程取舍：微模型负责秒级剪掉 99.99% 无效空间，Top-10 小窗复测负责兜底吸收设备编译器的不可控噪声。"
    },
    {
        "id": 15,
        "type": "table",
        "section": "04 · 跨硬件适配 (§4)",
        "title": "四款异构加速器的 HAL 核心物理配置表（忠于论文 §4 原文参数）",
        "subtitle": "仅需更换设备规格配置表，核心构造算法即可跨 NVIDIA GPU、AMD ROCm 与 Graphcore IPU 通用",
        "headers": ["HAL 物理配置项", "NVIDIA V100 (Volta)", "NVIDIA K80 (Kepler)", "AMD MI50 (ROCm)", "Graphcore IPU"],
        "rows": [
            ["计算核心与 TEU", "80 SMs, Warp=32 (4 sched/SM)", "13 SMs, Warp=32 (4 sched/SM)", "Vega CUs, Wavefront=64", "1216 核 MIMD 分布式"],
            ["三层存储映射", "L2(Global/L2) · L1(SMEM) · L0", "L2(Global/L2) · L1(SMEM) · L0", "Global · LDS · Reg", "L2(跨核远程) · L1(256KB) · L0"],
            ["全局事务长度", "32 Bytes (8 float)", "32 Bytes (8 float)", "64 Bytes (16 float)", "分布式片上互连"],
            ["Bank 数与位宽", "32 Banks × 4 Bytes", "32 Banks × 8 Bytes", "32 Banks × 4 Bytes", "片上本地 SRAM"],
            ["L1 片上容量上限", "48 KB / SM", "48 KB / SM", "64 KB / CU (LDS)", "256 KB / Core"],
            ["单线程经验寄存器上限", "96 (硬件上限 255)", "96 (硬件上限 255)", "70", "10 (保守安全上限)"]
        ],
        "callout": "关键工程细节：K80 的 Bank 宽为 8B（区别于 V100 的 4B）；为防 nvcc 隐式寄存器溢出，V100 预算保守压至 96。"
    },
    {
        "id": 16,
        "type": "cards",
        "section": "04 · 系统实现 (§4)",
        "title": "约 8K 行核心代码集成 TVM 原语与 Rammer 运行时，打通整网编译",
        "subtitle": "复用成熟调度原语避免重复造轮子，并借 Rammer 解决小算子整网并发",
        "points": [
            {
                "subtitle": "基于 TVM Schedule Primitives 的代码发射",
                "body": "整个 ROLLER 核心实现约 8,000 行代码：Load/Store 映射至 TVM 的 cache_read / cache_write，rTile 切分映射至 split / fuse，Bank 对齐直接调用 storage_align，TensorCore 计算调用 TVM intrinsic API。"
            },
            {
                "subtitle": "与 Rammer (OSDI '20) 协同实现整网部署",
                "body": "输入 ONNX / TensorFlow 冻结图后，先由 Rammer 执行图级跨算子并发调度（rTask co-scheduling），再将 ROLLER 构造的高效内核注入运行时。论文同时指出：TVM 单跑 BERT-Large 因默认 Dense 布局不同（NT vs NN）比 Rammer+TVM 慢约 2.6×。"
            }
        ],
        "callout": "系统定位：ROLLER 专注单（融合）算子的核内构造，与 Rammer 的算子间并发调度形成正交互补。"
    },

    # -------------------------------------------------------------------------
    # P17 - P26: 全面实验评测 (§5 · Table 1-6 & Fig 10-19)
    # -------------------------------------------------------------------------
    {
        "id": 17,
        "type": "table",
        "section": "05 · 实验配置 (§5 · Table 1)",
        "title": "评测覆盖 4 个主流模型共 6 类 119 个真实算子（Batch = 128）",
        "subtitle": "基准来源：BERT-Large、ResNet、NASNet、LSTM；对比 CudaLib、TVM (1000 步) 与 Ansor (1000 步)",
        "headers": ["算子类别（共 119 个）", "数量", "Table 1 代表性配置实例", "硬件考察重点"],
        "rows": [
            ["MatMul", "7", "M0(65536,2,1024) · M1(128,4032,1000) · M2(65536,1024,4096)", "瘦长 K=2 / 非整除 N=1000 / 大计算密度"],
            ["Conv2D", "44", "C0(128,128,28²,3×3) · C1(58²,S=2) · C2(256,30²,S=2)", "高维空间映射与不同卷积步长"],
            ["DepthwiseConv", "23", "D0(128,84,83²,5×5,S=2) · D1(42 ch) · D2(1×1)", "低算术强度、典型访存受限算子"],
            ["Element-wise (ReLU)", "28", "E0(128,1008,42²) · E1(256,14²) · E2(1024,14²)", "纯内存带宽上限与轴融合测试"],
            ["AvgPool", "13", "P0(128,168,83²) · P1(128,617,21²,K=3) · P2(42 ch)", "奇异质数通道（617）对齐鲁棒性"],
            ["ReduceMean", "4", "R0(128,512,1024,axis=2) · R1(65536,1024) · R2(4032,11²)", "归约轴同核局部性与并行归约效率"]
        ],
        "callout": "测量口径：每算子重复执行 1,000 次取平均耗时以分摊框架会话开销；同时汇报 Roller-Top1 与 Roller-Top10。"
    },
    {
        "id": 18,
        "type": "full_img",
        "section": "05 · V100 算子性能 (§5.1 · Fig 10)",
        "title": "V100 全量 119 算子：81.5% 逼近 CudaLib，大算子平均快于 Ansor 1.27×",
        "subtitle": "对比商业库（cuBLAS/cuDNN）与搜索型编译器（TVM / Ansor）的逐算子执行延迟",
        "img": "assets/paper_figs/fig10_v100_ops.png",
        "img_caption": "Figure 10: NVIDIA V100 上全部 119 个算子的平均内核执行耗时（ms，越低越好）",
        "points": [
            {
                "subtitle": "对比 CudaLib：59.7% 更优，81.5% 差距在 10% 以内",
                "body": "少数落后集中于 3×3 及以上卷积——cuDNN 采用了 Winograd 数值算法，难以由通用张量表达式直接表达（TVM 与 Ansor 在此类算子上同样落后）。"
            },
            {
                "subtitle": "对比 TVM / Ansor：大型耗时算子优势显著",
                "body": "总体分别在 72.3% / 80.7% 算子上持平或更优；在最耗时的 15 个大算子（>5ms，最高 343ms）上，平均比 TVM 快 1.85×、比 Ansor 快 1.27×。"
            }
        ]
    },
    {
        "id": 19,
        "type": "split_img",
        "section": "05 · 编译耗时对比 (§5.1 · Fig 11)",
        "title": "V100 编译速度提升超 3 个数量级：Top-1 均耗 0.43 秒，Top-10 均耗 13.3 秒",
        "subtitle": "对比 Figure 11（对数坐标）：小时级黑盒搜索与秒级硬件构造的代差",
        "img": "assets/paper_figs/fig11_compile_time.png",
        "img_caption": "Figure 11: 119 个算子按编译耗时升序排列（对数纵轴，单位：秒）",
        "points": [
            {
                "subtitle": "TVM 与 Ansor 的小时级编译开销",
                "body": "• TVM：均耗 0.65 小时（最高 7.89 小时；前 40 个简单算子因手写模板 <10s）；\n• Ansor：全算子自动建空间搜索，均耗 0.66 小时（最高 2.17 小时）。"
            },
            {
                "subtitle": "ROLLER 稳定在秒级且几乎不受算子变大拖累",
                "body": "• Roller-top1：绝大多数 < 1s，均值仅 0.43 秒；\n• Roller-top10：均值 13.3 秒（最慢 43 秒，主要花在 nvcc 编译与 10 个候选上卡复测）。因片上容量有硬上限，递归深度迅速收敛。"
            }
        ],
        "callout": "实际意义：将单算子编译从离线批处理任务压缩至开发调试可接受的秒级反馈。"
    },
    {
        "id": 20,
        "type": "full_img",
        "section": "05 · 规模扩展性 (§5.1 · Fig 12–13)",
        "title": "Batch 规模扩展测试：ROLLER 保持线性缩放，Ansor 在 Conv2D >2048 失败",
        "subtitle": "选取 BERT-Large MatMul（M=512~16K）与 ResNet Conv2D（Batch=128~8192）测试强弱扩展性",
        "img": "assets/paper_figs/fig12_13_scaling.png",
        "img_caption": "Figure 12 (BERT MatMul) 与 Figure 13 (ResNet Conv2D) 随规模增长的执行耗时对比",
        "points": [
            {
                "subtitle": "Figure 12: BERT MatMul 紧贴 cuBLAS 线性扩展",
                "body": "M 由 512 增至 16K，ROLLER 与 cuBLAS 曲线几乎重合；TVM 在部分规模剧烈抖动，ROLLER 平均比 TVM 快 11.2×（Batch=1024 时高达 36.1×）。"
            },
            {
                "subtitle": "Figure 13: ResNet Conv2D 大 Batch 稳健领先",
                "body": "平均比 Ansor 快 1.25×、比 TVM 快 1.54×。当 Batch 超过 2048 后，Ansor 在默认配置下无法搜出合法内核，TVM 则出现亚线性退化。"
            }
        ]
    },
    {
        "id": 21,
        "type": "split_img",
        "section": "05 · TensorCore 与小算子 (§5.1 · Fig 15–16)",
        "title": "TensorCore 与小算子评测：rTile Shrinking 提速 2.3×，同时坦诚与极限的差距",
        "subtitle": "客观呈现 ROLLER 在专用矩阵单元与极低并行度小算子上的表现边界",
        "img": "assets/paper_figs/fig15_16_tc_small.png",
        "img_caption": "Figure 15 (TensorCore MatMul) 与 Figure 16 (小算子 Shrinking 对比)",
        "points": [
            {
                "subtitle": "TensorCore 评测（Fig 15）",
                "body": "对齐 16×16×16 片元后，ROLLER 在 4 个大 MatMul 上均可稳定生成合法代码（与高度手工调优的 cuBLAS 差距在 43% 以内）；TVM 即便增至 10,000 步仍在 3/4 算子上失败，Ansor 当时不支持 TensorCore。"
            },
            {
                "subtitle": "小算子 Shrinking 权衡（Fig 16）",
                "body": "启用缩块（Roller-S vs Roller-O）平均提速 2.3×、比 TVM 快 6.6×；但小算子仍慢于 Ansor 约 50%——作者明确指出，此类算子适合在构造基础上叠加小范围搜索微调。"
            }
        ],
        "callout": "审慎边界：规则构造擅长高规律、高并行度算子；面对极小或高度不规则边界，构造与轻量搜索结合更合理。"
    },
    {
        "id": 22,
        "type": "split_img",
        "section": "05 · 不规则形状 (§5.1 · Fig 17)",
        "title": "Axis Fusion 与有界填充 ε 令不规则卷积性能提升 1.5× 并逐步逼近 Ansor",
        "subtitle": "针对小维度、非 2 幂次卷积算子（C9, C12, C13, C15, C28, C36）的渐进消融验证",
        "img": "assets/paper_figs/fig17_irregular.png",
        "img_caption": "Figure 17: 不规则形状下基线（Roller-B）、轴融合（Roller-F）与 ε 填充（P0.4 / P1.0）对比",
        "points": [
            {
                "subtitle": "Axis Fusion（Roller-F vs Roller-B）：平均提速 1.5×",
                "body": "将相邻小维度合并为单一较大连续维度后，显著增加了满足硬件事务与 Warp 对齐的合法 rTile 候选，避免被迫使用极小低效分块。"
            },
            {
                "subtitle": "渐进放宽填充容忍度 ε（0.4 → 1.0）",
                "body": "在不规则形状无法满足小 ε 时，允许适当增加零填充比例（Roller-P0.4 / P1.0）以换取更规整的访存与计算流水线，整体性能进一步逼近 Ansor。"
            }
        ],
        "callout": "权衡逻辑：用可控比例的冗余零计算，换取消除分支发散与恢复合并访存的更大吞吐收益。"
    },
    {
        "id": 23,
        "type": "split_img",
        "section": "05 · 微性能模型验证 (§5.1 · Fig 18)",
        "title": "微性能模型在饱和区间与实测 DRAM / SRAM / Compute 吞吐高度吻合",
        "subtitle": "扫描每块线程数 T（32–1024）与总块数 B（10–2560），检验解析建模准确度",
        "img": "assets/paper_figs/fig18_micro_perf.png",
        "img_caption": "Figure 18: 不同 (T, B) 配置下微性能模型预测值与 V100 实测吞吐对比",
        "points": [
            {
                "subtitle": "饱和平台高度贴合实测曲线",
                "body": "• 底部 Compute (GFLOPS)：模型与实测几乎全程重合；\n• 中部 SRAM (GB/s)：T ≥ 128 后稳定贴合在 ~12,000 GB/s 平台；\n• 顶部 DRAM (GB/s)：B 占满核心后迅速收敛至 ~820 GB/s 实测峰值。"
            },
            {
                "subtitle": "未饱和区的小偏差解释了 Top-10 复测的必要性",
                "body": "在 T=32 且 B 较小时，模型略微高估内存吞吐（源于小规模发射调度非线性延迟）。由于 ROLLER 构造目标始终指向饱和区，排序保真度完全满足筛选 Top-10 的需求。"
            }
        ],
        "callout": "呼应 L07-01 P31：分析模型无需对每点绝对耗时零误差，只要在关注的高性能区间保持准确排序即可。"
    },
    {
        "id": 24,
        "type": "full_img",
        "section": "05 · 利用率与消融 (§5.1 · Table 2 & 3)",
        "title": "66% 算子利用率达 90–100%，内存事务与执行单元对齐贡献最主要加速",
        "subtitle": "汇总论文 Table 2（饱和层硬件利用率分布）与 Table 3（四大对齐规则增量消融）",
        "img": "assets/custom_figs/custom_ablation_util.png",
        "img_caption": "依据论文 Table 2 与 Table 3 原文数据绘制（低饱和同色系配色）",
        "points": [
            {
                "subtitle": "Table 2：84% 算子利用率超过 80%",
                "body": "在 119 个算子的瓶颈饱和层，78 个（66%）达理论硬件极限的 90–100%，22 个（18%）达 80–90%；低于 80% 的 19 个主要为并行度不足的小算子。"
            },
            {
                "subtitle": "Table 3：四条规则增量消融（1.00× → 1.94×）",
                "body": "+MemAlign（1.42×）与 +EUAlign（1.88×）贡献了最核心收益；+ShapeAlign 增至 1.92×；+BankAlign 增至 1.94×（因多数核函数在前序对齐后冲突已较少）。"
            }
        ]
    },
    {
        "id": 25,
        "type": "full_img",
        "section": "05 · 端到端模型 (§5.1 · Table 4)",
        "title": "端到端四模型 V100 评测：编译时间缩至数分钟，LSTM 与 BERT-Large 延迟领先",
        "subtitle": "对比 TensorFlow、TF-XLA、TF-TRT、Ansor、Rammer+Ansor 与 Rammer+ROLLER",
        "img": "assets/custom_figs/custom_e2e_table4.png",
        "img_caption": "依据论文 Table 4 原文数据绘制：端到端编译耗时（对数秒）与推理延迟对比",
        "points": [
            {
                "subtitle": "大型模型编译耗时与稳定性优势",
                "body": "BERT-Large 上 XLA 爆显存（OOM）、TRT 超 2GB protobuf 失败、Ansor 无法生成合法程序（改用 TVM 耗时 30.9h）；NASNet 上 Ansor 搜 41.8h 仅完成 32%。ROLLER 四模型均在 298–668 秒内编完。"
            },
            {
                "subtitle": "端到端推理延迟对比",
                "body": "BERT-Large 上 Rammer+Roller 达 4,850 ms（优于 TF 5,186 ms 与 Rammer+Ansor 5,466 ms）；LSTM 借算子间并发降至 20 ms（对比 TF 141 ms 快 7×，优于 TRT 31 ms 与 Rammer+Ansor 48 ms）。"
            }
        ]
    },
    {
        "id": 26,
        "type": "split_img",
        "section": "05 · 跨平台泛化 (§5.2 · Table 5–6 & Fig 19)",
        "title": "在生态较薄弱的芯片上收益更突出：MI50 73.1% 超官方库，IPU 最高快 9.2×",
        "subtitle": "对比 NVIDIA K80、AMD ROCm MI50 与 Graphcore IPU 三款截然不同的硬件平台",
        "img": "assets/paper_figs/fig19_ipu.png",
        "img_caption": "Figure 19: Graphcore IPU 上 MatMul 与 Conv2D 算子耗时对比（对数纵轴）",
        "points": [
            {
                "subtitle": "NVIDIA K80 (Table 5) 与 AMD MI50 (Table 6)",
                "body": "• K80：超越 CudaLib / TVM / Ansor 比例分别为 82.4% / 65.5% / 71.4%，top-1 编译均耗 5.24 ms，top-10 仅 12.3s；\n• AMD MI50：超越官方 RocLib 达 73.1%（高于 V100 的 59.7%，因 ROCm 库相对不成熟），top-1 仅 0.24s，top-10 仅 7.69s。"
            },
            {
                "subtitle": "Graphcore IPU（Fig 19）：全线优于 PopART",
                "body": "在 1216 核分布式片上内存架构上，ROLLER 在全部评测算子上快于官方 PopART（平均 3.1×、最高 9.2×），比魔改 Ansor 平均快 2.9%，且无需数小时搜索。"
            }
        ],
        "callout": "生态意义：为新兴 AI 芯片提供无需数年手工调库即可获得高吞吐算子栈的编译路径。"
    },

    # -------------------------------------------------------------------------
    # P27 - P28: 局限性、相关工作与批判思考 (§6 - §8)
    # -------------------------------------------------------------------------
    {
        "id": 27,
        "type": "table",
        "section": "06 · 定位与边界 (§6–§7)",
        "title": "相关工作四象限定位与论文 §6 坦诚暴露的四项现实边界",
        "subtitle": "厘清 ROLLER 在张量编译谱系中的坐标及其明确不适用的场景",
        "headers": ["对比维度 / 流派", "代表系统", "核心特点", "与 ROLLER 的关系及局限边界"],
        "rows": [
            ["ML 搜索式编译器", "TVM / AutoTVM / FlexTensor / Ansor", "百万级循环空间 + 真机测时寻优", "ROLLER 提速 >1000×；但极小算子仍落后 Ansor ~50%"],
            ["多面体模型", "Tiramisu / AKG / Tensor Comp.", "循环转为整数规划，依赖分析严密", "求解慢且难以刻画 Warp/Bank/TensorCore 等微架构对齐"],
            ["块级语言与 IR", "Triton / TPPs / MLIR / TensorIR", "提供块级编程抽象或可调度 IR", "Triton 仍需手动设块尺寸与调度，ROLLER 可为其自动决策"],
            ["图级调度与库", "XLA / Rammer / CUTLASS", "跨算子共调度或手工模板库", "与 Rammer 互补；单算子构造暂不覆盖跨算子 Tile-Graph"],
            ["ROLLER 自身边界 (§6)", "nvcc / 移动 GPU / NUMA / 稀疏", "依赖高级编译器与同构稠密假设", "需保守压低寄存器(96)；非透明设备、NUMA 与稀疏负载下失准"]
        ],
        "callout": "演进脉络：rTile 奠定的对齐平铺思想随后由 Welder (OSDI '23) 扩展至全计算图 Tile-Graph 级联融合。"
    },
    {
        "id": 28,
        "type": "cards",
        "section": "06 · 批判性思考",
        "title": "精读追问：从工程与体系结构视角审视 ROLLER 的四个深层问题",
        "subtitle": "跳出论文叙事，结合个人并行计算与推理优化背景提出独立审视",
        "points": [
            {
                "subtitle": "1. Top-10 复测能否被彻底消除？",
                "body": "V100 上 top-1 编译仅 0.43s，开启 top-10 升至 13.3s，根因在于 nvcc 闭源寄存器分配。只有绕过高级编译器直出 PTX/SASS 汇编，才能实现真正的零实机静态最优。"
            },
            {
                "subtitle": "2. 单算子最优 rTile 对多算子融合是否必然最优？",
                "body": "当两个算子前后衔接时，前驱算子的局部最优输出块未必匹配后继算子的输入复用需求，强行独立构造会引发中间张量落回 DRAM（Welder OSDI '23 的出发点）。"
            },
            {
                "subtitle": "3. 对动态变长推理负载（如 LLM Decode）的适用性？",
                "body": "在线推理中序列长度频繁变化，0.43s 放在单次请求关键路径仍不可接受，但非常适合按常见分桶尺寸提前离线/异步 JIT 预编译。"
            },
            {
                "subtitle": "4. 多 Chiplet / NUMA 芯片下的微性能模型扩展？",
                "body": "现代多芯粒加速器已显现显著的跨 Die 带宽不对称（NUMA），需在 HAL 中引入拓扑距离矩阵才能保持微模型排序精度。"
            }
        ],
        "callout": "批判价值：看清假设边界（稠密、同构、单算子、高级编译器封装），才能判断何时复用、何时改进。"
    },

    # -------------------------------------------------------------------------
    # P29 - P36: L01-L07 课程全景映射、P87 解答、代码实证与结语
    # -------------------------------------------------------------------------
    {
        "id": 29,
        "type": "full_img",
        "section": "07 · 课程知识映射总览 (L01–L07)",
        "title": "课程关联全景：ROLLER 机制与《并行计算》L01–L07 的七维对应",
        "subtitle": "对照 L01 第 6 页评分标准（要求至少两处课程细节关联），构建覆盖全七讲的体系映射",
        "img": "assets/custom_figs/custom_l01_l07_map.png",
        "img_caption": "自绘知识映射图谱：mlsys-learning-lab 基础 × ROLLER 模块 × 课程 L01–L07",
        "points": [
            {
                "subtitle": "L01–L05：架构局部性、负载均衡与 CUDA 编程",
                "body": "贯穿 FAST != EFFICIENT、Blocked/Interleaved 划分、Warp 对齐、Coalescing、32-Bank 填充与 L05-02 P87 思考题剖析。"
            },
            {
                "subtitle": "L06–L07：性能建模、层次化 Roofline 与评估方法",
                "body": "衔接 L06-02 多级 Roofline 与容量墙、L06-01 三大定律与 BSP 超步、L07-01 分析模型权衡及 L07-02 OpenMP 共享内存对比。"
            }
        ]
    },
    {
        "id": 30,
        "type": "split_img",
        "section": "07 · 课程关联一 (L02 & L06-02)",
        "title": "L06-02 层次化 Roofline 模型正是 ROLLER Scale-up 递归截断的理论母体",
        "subtitle": "将 Machine Balance 拐点与 Capacity Miss 精确对应至 Figure 8 Line 13 与 Line 17",
        "img": "assets/custom_figs/custom_hierarchical_roofline.png",
        "img_caption": "自绘 V100 层次化 Roofline 图：Naive (0.25) → Tiled (4.0) → rTile (32.0) 演进路径",
        "points": [
            {
                "subtitle": "多级屋顶（L06-02 P25–29）↔ 三层 rProgram",
                "body": "V100 具有 DRAM (900 GB/s)、L2 (~3.1 TB/s) 与 SMEM (~13.8 TB/s) 多级带宽斜坡；ROLLER 在 L0/L1/L2 各层构造独立 rTile 逐级抬升算术强度。"
            },
            {
                "subtitle": "Capacity Miss 与拐点 AI* ↔ Fig 8 双终止条件",
                "body": "L06-02 P41 容量未命中对应 Line 13 容量墙；机器平衡拐点 AI* = 15.7T / 900GB/s ≈ 17.4 FLOP/B 对应 Line 17 算力屋顶——128×128 分块将 AI 推至 32.0 跨入算力区。"
            }
        ],
        "callout": "对照总结：L06-02 给出性能瓶颈的几何诊断模型，ROLLER Fig 8 将该模型直接转化为自动化分块停止条件。"
    },
    {
        "id": 31,
        "type": "cards",
        "section": "07 · 课程关联二 (L05-01 & L05-02)",
        "title": "L05 CUDA 存储层次、合并访存与 32-Bank 冲突在 ROLLER 中的形式化落地",
        "subtitle": "对比课件 L05-01/02、个人笔记 02-Bank-Conflict.md 与论文 §3.1 对齐规则",
        "points": [
            {
                "subtitle": "L05-01 合并访存与 SIMT Warp ↔ MemAlign + EUAlign (1.88×)",
                "body": "课件 L05-01 强调跨步访存导致内存事务碎裂、非整 Warp 导致掩码空转。ROLLER 在 §3.1 将事务长度（32B/64B）与 Warp/Wavefront 宽度写为刚性约束，Table 3 消融实证两项合计带来 1.88× 加速。"
            },
            {
                "subtitle": "L05-02 共享内存与 Bank 冲突 ↔ 通用填充公式",
                "body": "我在 02-Bank-Conflict.md 与 rtile_gemm.cu 中针对 V100（B=32, L=4B）手动声明 s_A[128][8+1]；ROLLER 用通用式 (BL − N mod BL + L⌈n/L⌉) mod BL 自动推导并经 storage_align 注入，连 K80（L=8B）亦可无缝适配。"
            }
        ],
        "callout": "认知深化：手写 CUDA 时需人工排查的微架构陷阱，在构造式编译器中成为编译期可静态验证的代数不变量。"
    },
    {
        "id": 32,
        "type": "cards",
        "section": "07 · 课程关联三与四 (L06-01 & L07-01)",
        "title": "L06-01 可扩展性/BSP 超步模型与 L07-01 评估模拟权衡的精准呼应",
        "subtitle": "运用新增 L06-01 与 L07-01 课程理论解释 ROLLER 的执行结构与建模选择",
        "points": [
            {
                "subtitle": "关联三（L06-01）：三大定律、并行效率与 BSP 超步同构",
                "body": "• 强弱扩展性：Fig 12–13 随规模增大保持线性加速呼应 Gustafson 弱扩展；Table 2 66% 算子效率达 90–100% 呼应 E(p) 成本最优；\n• BSP 超步映射（L06-01 P89–100）：超步公式 Tp = w + g·h + l 与 GPU 块内沿 K 轴循环完全同构——Load(g·h) → __syncthreads()(l) → 外积 Compute(w) → __syncthreads()(l)。"
            },
            {
                "subtitle": "关联四（L07-01）：分析模型 vs 周期级模拟器权衡",
                "body": "L07-01 P29–31 指出周期级全系统模拟器（如 gem5）既慢且误差可达 40%+，并总结“只要最希望观察的现象（排序趋势）正确即可”。ROLLER 微模型虽在 T=32 未饱和区有偏差（Fig 18），但毫秒级保排序进入 Top-10 已足以替代昂贵的实机/周期模拟。"
            }
        ],
        "callout": "理论贯通：L06-01 的 BSP 同步模型与 L07-01 的模型抽象观，为理解 GPU 内核循环与编译器代价模型提供了统一框架。"
    },
    {
        "id": 33,
        "type": "cards",
        "section": "07 · 课程关联五与六 (L03 / L04 / L01 / L07-02)",
        "title": "任务划分、负载均衡与 GPU 显式 SMEM 相对 CPU OpenMP 的架构对比",
        "subtitle": "横向串联 L03 Blocked/Interleaved、L04 负载均衡、L01 效率观与 L07-02 OpenMP 共享内存",
        "points": [
            {
                "subtitle": "L03 & L04：Blocked/Interleaved 协同与跨 SM 负载均衡",
                "body": "• 外层 Block 分配采用 Blocked（连续块保局部性），内层 Warp 加载采用 Interleaved（步长 1 轮流读保 Coalescing）；\n• Scale-out 将归约轴留在同核避免跨核通信，小算子通过 Shrinking 化解核心闲置尾波（Fig 16 提速 2.3×）。"
            },
            {
                "subtitle": "L01 & L07-02：FAST != EFFICIENT 与 OpenMP 架构边界",
                "body": "• Table 2 直接按理论硬件上限核验利用率，呼应 L01 P108 效率观；\n• 对比 L07-02 CPU OpenMP 依赖硬件缓存一致性（易踩 False Sharing 伪共享且受 NUMA 局部性制约），GPU 改用显式可控 SMEM 省去一致性协议面积；而 ROLLER §6 也同样指出了 NUMA 架构下微模型失准的边界。"
            }
        ],
        "callout": "体系对比：理解 CPU 一致性缓存与 GPU 显式片上存储的权衡，是读懂现代异构并行架构的关键。"
    },
    {
        "id": 34,
        "type": "code_split",
        "section": "07 · 课件思考题解答 (L05-02 Page 87)",
        "title": "L05-02 P87 矩阵乘法思考题系统剖析：性能病灶、硬件上限与 rTile 解法",
        "subtitle": "逐项诊断课件 P79–86 原型代码并对照本地 code/rtile_gemm.cu 中的三代演进实现",
        "code": "// 课件 L05-02 Page 79–86 原型代码\n__global__ void MatrixMultiplyKernel(\n    const float* devM, const float* devN,\n    float* devP, const int width) {\n  int tx = threadIdx.x, ty = threadIdx.y;\n  float pValue = 0;\n  for (int k = 0; k < width; k++) {\n    float m = devM[ty * width + k];\n    float n = devN[k * width + tx];\n    pValue += m * n;\n  }\n  devP[ty * width + tx] = pValue;\n}\n// Page 85–86 启动配置：\ndim3 threads(width, width);\ndim3 blocks(1, 1);\nMatrixMultiplyKernel<<<blocks, threads>>>(...);",
        "points": [
            {
                "subtitle": "1. 主要性能问题（Bandwidth-Bound & 低复用）",
                "body": "无片上共享内存与寄存器复用，每算 1 乘加（2 FLOP）须读全局显存 8 字节，AI 恒为 0.25 FLOP/B（远低于 V100 拐点 17.4），95%+ 时间停顿在 DRAM 等待；且内层标量累加缺乏指令级并行。"
            },
            {
                "subtitle": "2. 主要体系结构限制（1024 线程上限 & 单 SM）",
                "body": "① 单 Block 上限 1024 线程，width > 32 时启动直接触发 cudaErrorInvalidConfiguration 崩溃；② blocks(1, 1) 将计算锁死在 1/80 个 SM 上，整卡核心利用率不足 1.25%。"
            },
            {
                "subtitle": "3. ROLLER 范式解法（见 code/rtile_gemm.cu）",
                "body": "Grid 二维切块铺满全卡 SM；L1 128×128×8 共享内存（加 Bank Padding）配合 L0 8×8 寄存器外积将 AI 放大 128× 至 32.0 FLOP/B。"
            }
        ],
        "callout": "代码校验：code/rtile_gemm.cu 内置随机浮点初始化、抽样误差检验及对 P86 单 Block 上限的运行时诊断。"
    },
    {
        "id": 35,
        "type": "table",
        "section": "08 · 本地代码复现与仓库查阅",
        "title": "本地复现 ROLLER 构造器在论文 Table 1 真实形状上的实跑验证",
        "subtitle": "运行 python code/micro_perf_model.py（V100 规格：80 SM, 48 KB SMEM, 96 经验寄存器）实测结果",
        "headers": ["测试形状 (M, N, K)", "合法解数", "Top-1 (L1 / L0 / Th)", "Bank Padding & SMEM", "DRAM AI 与波次特征"],
        "rows": [
            ["Table 1 M0 (65536,1024,2)", "147", "(256×256×2) / (8×8) / 1024", "padA=31, padB=8 (35.1 KB)", "AI=64.0, 12.8 Waves (98.5%), 0% 冗余"],
            ["Table 1 M1 (128,1000,4032)", "360", "(32×64×32) / (8×8) / 32", "padA=1, padB=8 (13.1 KB)", "AI=10.4, 0.80 Waves, N=1000 仅 2.4% 冗余"],
            ["Table 1 M2 (65536,4096,1024)", "433", "(256×256×8) / (8×8) / 1024", "padA=25, padB=8 (41.3 KB)", "AI=64.0, 51.2 Waves (98.5%), Compute-Bound"],
            ["基准方块 (1024,1024,1024)", "433", "(32×256×32) / (8×8) / 128", "padA=1, padB=8 (37.1 KB)", "Top-2 达 AI=21.3 (>17.4 拐点), 1.6 Waves"],
            ["小矩阵 (256,256,256)", "433", "(32×32×32) / (4×4) / 64", "padA=1, padB=4 (8.6 KB)", "自动触发 Shrinking 切出 64 块救活 80% SM"]
        ],
        "callout": "完整代码、LaTeX 报告源码与 6 篇分层学习文档均已开源至 GitHub 仓库，欢迎老师点击下方链接审阅：",
        "repo_url": REPO_URL
    },
    {
        "id": 36,
        "type": "cover",
        "section": "汇报完毕 · 敬请各位老师批评指正",
        "title": "Summary & Repository Artifacts",
        "subtitle": "以体系结构物理约束指导并行程序构造——从手写 CUDA GEMM 到自动化张量编译的闭环思考",
        "meta": [
            "核心收获 1：用 rTile 硬件对齐替代盲目搜索，将编译开销压缩三个数量级（0.66h → 0.43s），同时保持高资源利用率",
            "核心收获 2：通过 L01–L07 全七讲课程映射，打通了 Roofline 建模、Bank 消除、BSP 超步与轻量性能评估的统一视角",
            "全部成果归档：deliverables/（本 36 页汇报 PPT/PDF + 霞鹜文楷 LaTeX 学术报告）、code/（CUDA 与 Python 复现）、docs/learning/（6 篇分层教程）"
        ],
        "repo_url": REPO_URL
    }
]

if __name__ == "__main__":
    print(f"Total slides: {len(SLIDES)}")
    for s in SLIDES:
        print(f"P{s['id']:02d} [{s['type']:10s}] {s['title']}")
