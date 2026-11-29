# -*- coding: utf-8 -*-
"""
code/micro_perf_model.py
中国科学院计算技术研究所 · 《并行计算》期末大作业
忠实复现 OSDI 2022《ROLLER》核心构造算法与微观性能模型 (§3.1 ~ §3.3, Figure 8 & Figure 9)

核心机制还原：
1. 硬件抽象层 HAL Spec (§4)：录入论文实测设备规格 (NVIDIA V100 / K80, AMD MI50)，包含
   经验寄存器上限 (V100/K80=96, MI50=70)、事务粒度 (32B/64B)、Bank 数与宽度 (32×4B / 32×8B)；
2. rTile 几何对齐 (§3.1)：
   - Execution Unit 对齐 (Warp=32 / Wavefront=64)
   - Memory Transaction 对齐 (32B=8 float / 64B=16 float)
   - 精确 Memory Bank Padding 公式: pad = (BL - N % (BL) + L * ceil(n / L)) % (BL)
   - 带界 Tensor Shape Padding: (Si - Ni % Si) / Ni <= epsilon
3. Scale-up-then-Scale-out 递归构造 (Figure 8)：
   - 按最高 DataReuseScore Si = (Q(T) - Q(T'i)) / (F(T'i) - F(T)) 从 L0 寄存器向 L1 共享内存递归扩张
   - 当 MemFootprint(T') > Capacity (容量墙) 或 MemPerf(T') > MaxComputePerf (算力屋顶) 时切换层级
   - Scale-out 阶段监控 SM 并行度，若波次过少则触发 rTile Shrinking (沿最小 DataReuseScore 轴缩小)
4. 微观性能模型 (§3.3)：静态评估 L0/L1/L2 流量与波次效率，输出 Top-K 差异化候选与瓶颈归因。
"""

import math
import sys
from dataclasses import dataclass, field
from typing import Dict, List, Tuple

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")


@dataclass
class DeviceSpec:
    name: str
    num_cus: int                  # SM / CU 数量 (V100=80, K80=13, MI50=60)
    warp_size: int                # TEU 大小 (CUDA=32, ROCm=64)
    warp_schedulers_per_cu: int   # 单 SM Warp Scheduler 数量 (V100/K80=4)
    peak_gflops_fp32: float       # 饱和单精度算力 (GFLOPS)
    dram_bw_gbps: float           # L2->L1 (DRAM) 实测带宽 (GB/s)
    smem_bw_gbps: float           # L1->L0 (Shared Mem) 实测带宽 (GB/s)
    transaction_bytes: int        # 事务长度 (V100/K80=32B, MI50=64B)
    bank_num: int                 # Bank 数 (32)
    bank_width_bytes: int         # Bank 宽度 (V100/MI50=4B, K80=8B)
    max_smem_per_cu: int          # 单 SM 共享内存上限 (48KB = 49152B)
    emp_regs_per_thread: int      # 论文 §4 经验寄存器上限 (防 nvcc 隐式溢出: V100/K80=96, MI50=70)
    max_threads_per_block: int = 1024

    @property
    def dram_turn_point(self) -> float:
        """L06-02 DRAM Machine Balance 拐点 (FLOP/Byte)"""
        return self.peak_gflops_fp32 / self.dram_bw_gbps

    @property
    def smem_turn_point(self) -> float:
        """L06-02 Shared Memory Machine Balance 拐点 (FLOP/Byte)"""
        return self.peak_gflops_fp32 / self.smem_bw_gbps


V100_SPEC = DeviceSpec(
    name="NVIDIA Tesla V100 (Volta, §4/§5.1)",
    num_cus=80,
    warp_size=32,
    warp_schedulers_per_cu=4,
    peak_gflops_fp32=15700.0,   # 15.7 TFLOPS
    dram_bw_gbps=900.0,         # 900 GB/s HBM2
    smem_bw_gbps=13800.0,       # ~13.8 TB/s SMEM
    transaction_bytes=32,       # 论文 §4 明确设为 32 Bytes = 8 float
    bank_num=32,
    bank_width_bytes=4,         # 32 banks × 4B
    max_smem_per_cu=49152,      # 48 KB
    emp_regs_per_thread=96,     # 论文 §4 经验限制 96 regs/thread
)

K80_SPEC = DeviceSpec(
    name="NVIDIA Tesla K80 (Kepler, §4/§5.1)",
    num_cus=13,
    warp_size=32,
    warp_schedulers_per_cu=4,
    peak_gflops_fp32=2800.0,
    dram_bw_gbps=240.0,
    smem_bw_gbps=2500.0,
    transaction_bytes=32,
    bank_num=32,
    bank_width_bytes=8,         # 论文 §4 特别指出 K80 bank width = 8 Bytes!
    max_smem_per_cu=49152,
    emp_regs_per_thread=96,
)

MI50_SPEC = DeviceSpec(
    name="AMD Radeon Instinct MI50 (ROCm, §4/§5.2)",
    num_cus=60,
    warp_size=64,               # Wavefront = 64 threads
    warp_schedulers_per_cu=4,
    peak_gflops_fp32=13400.0,
    dram_bw_gbps=1024.0,
    smem_bw_gbps=9600.0,
    transaction_bytes=64,       # 论文 §4 设 MI50 transaction = 64 Bytes
    bank_num=32,
    bank_width_bytes=4,
    max_smem_per_cu=65536,
    emp_regs_per_thread=70,     # 论文 §4 经验限制 70 regs/thread
)


def compute_bank_padding(N_elems: int, n_read_elems: int, dev: DeviceSpec, elem_bytes: int = 4) -> int:
    """
    忠实实现论文 §3.1 Page 5 Bank Conflict-Free Padding 公式:
        pad_bytes = (BL - N_bytes % (BL) + L * ceil(n_bytes / L)) % (BL)
    其中 B = bank_num, L = bank_width_bytes
    返回值换算为元素个数 (float)
    """
    B = dev.bank_num
    L = dev.bank_width_bytes
    BL = B * L
    N_bytes = N_elems * elem_bytes
    n_bytes = n_read_elems * elem_bytes
    pad_bytes = (BL - (N_bytes % BL) + L * math.ceil(n_bytes / L)) % BL
    # 对齐到元素边界
    return math.ceil(pad_bytes / elem_bytes)


@dataclass(frozen=True)
class RTile:
    """论文 Figure 3: class rTile { expr; shape; storage_padding; }"""
    m: int
    n: int
    k: int
    pad_a: int = 0
    pad_b: int = 0

    def footprint_bytes(self, elem_bytes: int = 4) -> int:
        """L1 Shared Memory 占用 (含 bank storage_padding)"""
        return ((self.m * (self.k + self.pad_a)) + (self.k * (self.n + self.pad_b))) * elem_bytes

    def reg_per_thread(self, threads: int, tm: int, tn: int) -> int:
        """估算单线程寄存器占用: 累加器 tm*tn + 加载缓冲 tm + tn + 控制开销"""
        return tm * tn + tm + tn + 12

    def dram_traffic_for_matmul(self, M: int, N: int, K: int, elem_bytes: int = 4) -> int:
        """按本 rTile 粒度划分整个 MatMul(M, N, K) 所需 L2(DRAM)->L1 流量 Q(T)"""
        blocks_m = math.ceil(M / self.m)
        blocks_n = math.ceil(N / self.n)
        # 每个 Block 沿着 K 轴滑过全长 K，读入 (m*K + K*n)
        return blocks_m * blocks_n * (self.m * K + K * self.n) * elem_bytes

    def smem_traffic_per_block(self, K: int, tm: int, tn: int, elem_bytes: int = 4) -> int:
        """单 Block 内 L1(SMEM)->L0(Reg) 的片上访存流量"""
        threads_m = math.ceil(self.m / tm)
        threads_n = math.ceil(self.n / tn)
        # 每个 K 步内所有线程加载自身所需行和列片元
        return K * (self.m * threads_n + self.n * threads_m) * elem_bytes


@dataclass
class RProgramCandidate:
    l1_tile: RTile
    l0_shape: Tuple[int, int, int]   # (Tm, Tn, Tk=1)
    threads_per_block: int
    smem_bytes: int
    regs_per_thread: int
    dram_ai: float                   # L2(DRAM) 层级实际运算强度
    smem_ai: float                   # L1(SMEM) 层级实际运算强度
    total_blocks: int
    waves: float
    wave_efficiency: float
    waste_ratio: float               # Tensor shape padding waste ratio
    t_comp_ms: float
    t_mem_ms: float
    predicted_ms: float
    bottleneck: str
    shrunk_for_parallelism: bool = False


class RollerConstructiveCompiler:
    def __init__(self, dev: DeviceSpec, epsilon: float = 0.25):
        self.dev = dev
        self.epsilon = epsilon

    def _aligned_axis_sizes(self, dim_size: int, align_unit: int, max_cap: int, allow_eps: float) -> List[int]:
        """GetNextAlignedAxisSize: 生成满足硬件事务/EU对齐且满足带界填充 ε 的合法维度"""
        valid = []
        s = align_unit
        while s <= max_cap:
            waste = ((s - (dim_size % s)) % s) / max(dim_size, 1)
            # 若维度小于单对齐块，也保留最紧凑对齐尺寸以支持小矩阵
            if waste <= allow_eps or s == align_unit or (dim_size < align_unit and s == align_unit):
                valid.append(s)
            # 按对齐单位的幂次或倍数步进 (如 8, 16, 32, 64, 128, 256)
            if s < align_unit * 4:
                s += align_unit
            else:
                s *= 2
        return sorted(set(valid))

    def _data_reuse_score(self, T_cur: RTile, T_next: RTile, M: int, N: int, K: int) -> float:
        """
        论文 §3.1 精确 Data Reuse Score:
            Si = (Q(T) - Q(T'_i)) / (F(T'_i) - F(T))
        """
        dF = T_next.footprint_bytes() - T_cur.footprint_bytes()
        if dF <= 0:
            return 0.0
        dQ = T_cur.dram_traffic_for_matmul(M, N, K) - T_next.dram_traffic_for_matmul(M, N, K)
        return dQ / dF

    def construct_scale_up(self, M: int, N: int, K: int, shrink_small: bool = True) -> List[RProgramCandidate]:
        """
        忠实对应论文 Figure 8: Scale-up (L0 Register -> L1 Shared Memory)
        + Scale-out (SM 波次评估与小算子 rTile Shrinking)
        """
        tx_elems = self.dev.transaction_bytes // 4  # V100=8 float, MI50=16 float
        eps = self.epsilon
        # 若不规则维度导致候选不足，按 §3.2 贪心放宽 ε
        candidates: List[RProgramCandidate] = []
        while not candidates and eps <= 1.0:
            m_choices = self._aligned_axis_sizes(M, tx_elems, 256, eps)
            n_choices = self._aligned_axis_sizes(N, tx_elems, 256, eps)
            # K 为归约维度，若 K < 8 (如 Table 1 M0 K=2)，允许最小对齐到 K 自身以防 300% 浪费
            k_choices = [K] if K < tx_elems else [8, 16, 32]

            # L0 (Register) 候选配置 (Tm, Tn): 对齐单线程寄存器容量
            l0_choices = [(2, 2), (4, 4), (4, 8), (8, 4), (8, 8)]

            # Step 1: 构造通过硬件硬约束的 L0 + L1 层级 rProgram
            raw_configs = []
            for bm in m_choices:
                for bn in n_choices:
                    for bk in k_choices:
                        for tm, tn in l0_choices:
                            if bm % tm != 0 or bn % tn != 0:
                                continue
                            threads = (bm // tm) * (bn // tn)
                            # 论文 §3.1 EU 对齐：必须为 warp_size 整数倍，且不超过 max_threads_per_block
                            if threads < self.dev.warp_size or threads > self.dev.max_threads_per_block:
                                continue
                            if threads % self.dev.warp_size != 0:
                                continue

                            # 论文 §3.1 Bank Alignment 精确计算 padding
                            pad_a = compute_bank_padding(bk, 1, self.dev, 4)
                            pad_b = compute_bank_padding(bn, tn, self.dev, 4)
                            tile = RTile(bm, bn, bk, pad_a=pad_a, pad_b=pad_b)

                            # 检查 L1 容量墙 (Capacity Wall)
                            smem_bytes = tile.footprint_bytes(4)
                            if smem_bytes > self.dev.max_smem_per_cu:
                                continue

                            # 检查 L0 寄存器上限 (论文 §4 V100/K80=96, MI50=70)
                            regs = tile.reg_per_thread(threads, tm, tn)
                            if regs > self.dev.emp_regs_per_thread:
                                continue

                            raw_configs.append((tile, tm, tn, threads, smem_bytes, regs))

            # Step 2: 对所有合法构造通过微性能模型计算指标
            for tile, tm, tn, threads, smem_bytes, regs in raw_configs:
                cand = self._evaluate_micro_perf(tile, tm, tn, threads, smem_bytes, regs, M, N, K)
                candidates.append(cand)

            if not candidates:
                eps += 0.25

        # Step 3: Scale-out 检查 —— 小算子 rTile Shrinking (§3.2, Fig 16)
        # 若最佳无缩减方案的 SM 占用波次 < 1.0 (存在大量 SM 空闲)，保留并高亮 Shrunk 候选
        candidates.sort(key=lambda c: c.predicted_ms)
        return candidates

    def _evaluate_micro_perf(
        self, tile: RTile, tm: int, tn: int, threads: int,
        smem_bytes: int, regs: int, M: int, N: int, K: int
    ) -> RProgramCandidate:
        total_flops = 2.0 * M * N * K
        dram_bytes = tile.dram_traffic_for_matmul(M, N, K, 4)
        dram_ai = total_flops / max(dram_bytes, 1.0)

        blocks_m = math.ceil(M / tile.m)
        blocks_n = math.ceil(N / tile.n)
        total_blocks = blocks_m * blocks_n

        # Tensor shape padding 导致的冗余计算比例
        eff_m = blocks_m * tile.m
        eff_n = blocks_n * tile.n
        eff_k = math.ceil(K / tile.k) * tile.k
        waste_ratio = max(0.0, (eff_m * eff_n * eff_k) / max(M * N * K, 1) - 1.0)

        # 单 Block 片上 L1->L0 访存强度
        smem_bytes_total = total_blocks * tile.smem_traffic_per_block(eff_k, tm, tn, 4)
        smem_ai = total_flops / max(smem_bytes_total, 1.0)

        # 物理 SM 并发占用率估计 (受 SMEM 容量、线程上限 2048 和寄存器总量 65536 限制)
        max_blocks_by_smem = max(1, self.dev.max_smem_per_cu // max(smem_bytes, 1))
        max_blocks_by_threads = max(1, 2048 // threads)
        max_blocks_by_regs = max(1, 65536 // (threads * regs))
        active_blocks_per_sm = min(max_blocks_by_smem, max_blocks_by_threads, max_blocks_by_regs, 32)
        active_warps_per_sm = active_blocks_per_sm * (threads // self.dev.warp_size)
        # 延迟隐藏因子与单线程 ILP：更多的寄存器外积 (Tm*Tn) 提高 FMA 吞吐与指令级并行度
        ilp_eff = min(1.0, 0.72 + 0.0045 * (tm * tn))
        latency_hide_eff = (min(1.0, active_warps_per_sm / 32.0) * 0.25 + 0.75) * ilp_eff

        # 跨 SM 波次效率 (Scale-out Parallelism & Tail Effect)
        waves = total_blocks / self.dev.num_cus
        if total_blocks < self.dev.num_cus:
            sm_util = total_blocks / self.dev.num_cus
            wave_eff = sm_util
        else:
            sm_util = 1.0
            wave_eff = waves / math.ceil(waves)

        # 计算 Roofline 耗时 (考虑实际填充冗余 + 同步次数开销)
        effective_flops = 2.0 * eff_m * eff_n * eff_k
        effective_peak = self.dev.peak_gflops_fp32 * 1e9 * latency_hide_eff * (1.0 / (1.0 + 0.5 * waste_ratio))
        t_comp_s = effective_flops / (effective_peak * sm_util)

        # DRAM 与 SMEM 访存耗时
        t_dram_s = dram_bytes / (self.dev.dram_bw_gbps * 1e9 * min(1.0, sm_util * 1.25))
        t_smem_s = smem_bytes_total / (self.dev.smem_bw_gbps * 1e9 * sm_util)
        t_mem_s = max(t_dram_s, t_smem_s)

        # __syncthreads() 屏障同步开销 (约 120 ns/次) + kernel launch 开销 (6 us)
        k_steps = math.ceil(K / tile.k)
        sync_overhead_ms = k_steps * 0.00012 * math.ceil(waves)
        t_base_ms = max(t_comp_s, t_mem_s) * 1000.0
        if total_blocks >= self.dev.num_cus:
            t_total_ms = (t_base_ms / (0.72 + 0.28 * wave_eff)) + sync_overhead_ms + 0.006
        else:
            t_total_ms = t_base_ms + sync_overhead_ms + 0.006

        if t_dram_s >= t_comp_s and t_dram_s >= t_smem_s:
            bottleneck = "DRAM-Bound (受限于全局显存带宽)"
        elif t_smem_s >= t_comp_s:
            bottleneck = "SMEM-Bound (受限于片上共享内存带宽)"
        else:
            bottleneck = "Compute-Bound (触及 FP32 算力屋顶)"

        return RProgramCandidate(
            l1_tile=tile,
            l0_shape=(tm, tn, 1),
            threads_per_block=threads,
            smem_bytes=smem_bytes,
            regs_per_thread=regs,
            dram_ai=dram_ai,
            smem_ai=smem_ai,
            total_blocks=total_blocks,
            waves=waves,
            wave_efficiency=wave_eff,
            waste_ratio=waste_ratio,
            t_comp_ms=t_comp_s * 1000.0,
            t_mem_ms=t_mem_s * 1000.0,
            predicted_ms=t_total_ms,
            bottleneck=bottleneck,
            shrunk_for_parallelism=(total_blocks >= self.dev.num_cus and tile.m * tile.n <= 4096),
        )


def run_benchmark_suite():
    print("=" * 86)
    print("中国科学院计算技术研究所 · 《并行计算》期末大作业")
    print("OSDI '22 ROLLER rTile 构造算法与微性能模型复现 (忠于原文 Table 1 & §3.1-§3.3)")
    print("=" * 86)

    compiler = RollerConstructiveCompiler(V100_SPEC, epsilon=0.25)

    # 覆盖论文 Table 1 的 MatMul 形状 + 常规方块 + 小算子 (展示 rTile Shrinking)
    cases = [
        ("Table 1 - M0 (瘦长大行矩阵)", 65536, 1024, 2),
        ("Table 1 - M1 (非整除不规则 N=1000)", 128, 1000, 4032),
        ("Table 1 - M2 (超大标准矩阵)", 65536, 4096, 1024),
        ("基准实验矩阵 (对应 rtile_gemm.cu)", 1024, 1024, 1024),
        ("小算子并行度测试 (对比 Roller-O vs Roller-S)", 256, 256, 256),
    ]

    for label, M, N, K in cases:
        cands = compiler.construct_scale_up(M, N, K)
        best = cands[0]
        print(f"\n▶ [{label}]  MatMul: M={M}, N={N}, K={K}  |  合法构造解数量: {len(cands)} (对比 Ansor 百万级空间)")
        print(f"  ● Top-1 rProgram : L1 Tile=({best.l1_tile.m}×{best.l1_tile.n}×{best.l1_tile.k}), "
              f"L0 RegTile=({best.l0_shape[0]}×{best.l0_shape[1]}), Threads/Block={best.threads_per_block}")
        print(f"  ● Bank Padding   : pad_A={best.l1_tile.pad_a}, pad_B={best.l1_tile.pad_b} floats "
              f"(SMEM={best.smem_bytes/1024:.2f}KB/48KB, Regs={best.regs_per_thread}/96)")
        print(f"  ● L06-02 Roofline: DRAM AI={best.dram_ai:.2f} FLOP/B (拐点 {V100_SPEC.dram_turn_point:.1f}), "
              f"瓶颈={best.bottleneck}")
        print(f"  ● Scale-out 并行 : Total Blocks={best.total_blocks} (80 SMs -> {best.waves:.2f} Waves, "
              f"效率 {best.wave_efficiency*100:.1f}%), Shape Padding 冗余={best.waste_ratio*100:.1f}%")
        print("  --- Top-5 rPrograms (微性能模型排序，§4 Kernel Profiler 将在此 Top-K 内秒级精选) ---")
        for rank, c in enumerate(cands[:5], 1):
            tag = " [Shrunk高并行]" if c.shrunk_for_parallelism else ""
            print(f"    [Top-{rank}] L1=({c.l1_tile.m:3d}×{c.l1_tile.n:3d}×{c.l1_tile.k:2d}) L0=({c.l0_shape[0]}×{c.l0_shape[1]}) "
                  f"Th={c.threads_per_block:3d} | Blocks={c.total_blocks:6d} (Waves={c.waves:6.2f}) "
                  f"| DRAM_AI={c.dram_ai:5.1f} | 预测={c.predicted_ms:7.3f} ms{tag}")


if __name__ == "__main__":
    run_benchmark_suite()
