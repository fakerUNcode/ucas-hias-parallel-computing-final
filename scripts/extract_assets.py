# -*- coding: utf-8 -*-
"""
scripts/extract_assets.py
遵循项目 DESIGN.md（VoltAgent/awesome-design-md Gemini 暖米白 + 柔天蓝微光 × Linear 发丝线精度）：
绘制 4 张 300-DPI 出版级学术图表至 assets/custom_figs/
"""

import os
import sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch
import numpy as np

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

BASE_DIR = r"D:\workspace\pc"
CUSTOM_FIGS_DIR = os.path.join(BASE_DIR, "assets", "custom_figs")
os.makedirs(CUSTOM_FIGS_DIR, exist_ok=True)

# Gemini Warm Off-White + Soft Sky-Blue Glow × Linear Hairline Tokens (from DESIGN.md)
G_INK    = "#1F1F1F"  # 主炭黑文字
G_SUB    = "#444746"  # 次级文字
G_SLATE  = "#5F6368"  # 柔和石板灰（对照基准）
G_MUTED  = "#9AA0A6"  # 轻量基线
G_DEEP   = "#0B57D0"  # Gemini 深蓝锚点（ROLLER 主曲线/强调）
G_BLUE   = "#1A73E8"  # Gemini 主天蓝
G_SKY    = "#8AB4F8"  # 柔天蓝次级序列
G_WASH   = "#D3E3FD"  # 柔天蓝微光填充
G_TINT   = "#EDF4FF"  # 极浅天蓝胶囊底
G_SHELL  = "#F0F4F9"  # Gemini 冷暖壳底
G_WARM   = "#FAF9F6"  # 暖米白画布
G_HAIR   = "#E3E5E8"  # Linear 1px 发丝线


def _style_hairline_ax(ax):
    ax.set_facecolor(G_WARM)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.spines["left"].set_color(G_HAIR)
    ax.spines["bottom"].set_color(G_HAIR)
    ax.spines["left"].set_linewidth(0.9)
    ax.spines["bottom"].set_linewidth(0.9)
    ax.tick_params(colors=G_SUB, labelsize=8.8)


def draw_custom_hierarchical_roofline():
    """图 A: NVIDIA V100 层次化 Roofline 模型 (Gemini 柔天蓝微光 × Linear 发丝线)"""
    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=300)
    fig.patch.set_facecolor("white")
    _style_hairline_ax(ax)

    ai = np.logspace(-1.2, 2.3, 600)
    peak_fp32 = 15.7
    y_dram = np.minimum(peak_fp32, ai * 0.9)
    y_l2   = np.minimum(peak_fp32, ai * 3.1)
    y_smem = np.minimum(peak_fp32, ai * 13.8)

    ax.loglog(ai, y_smem, ":",  color=G_SKY,   linewidth=1.9, label="Shared Memory Roofline (~13.8 TB/s)")
    ax.loglog(ai, y_l2,   "-.", color=G_BLUE,  linewidth=2.0, label="L2 Cache Roofline (~3.1 TB/s)")
    ax.loglog(ai, y_dram, "-",  color=G_DEEP,  linewidth=2.7, label="DRAM (HBM2) Roofline (900 GB/s)")

    turn_dram = peak_fp32 / 0.9
    ax.axvline(turn_dram, color=G_SKY, linestyle="--", linewidth=1.15)
    ax.text(turn_dram * 1.08, 0.24, f"Machine Balance\nAI* = {turn_dram:.1f} FLOP/B\n(L06-02)",
            fontsize=8.4, color=G_DEEP, fontweight="bold")

    ax.fill_between(ai[ai <= turn_dram], 0.1, y_dram[ai <= turn_dram], color=G_SHELL, alpha=0.65)
    ax.fill_between(ai[ai >= turn_dram], 0.1, y_dram[ai >= turn_dram], color=G_WASH, alpha=0.45)
    ax.text(0.36, 0.15, "Memory-Bound 访存受限区\n(受限于 DRAM 900 GB/s)", fontsize=8.6, color=G_SLATE, fontweight="bold")
    ax.text(30, 0.15, "Compute-Bound 算力受限区\n(FP32 15.7 TFLOPS 平台)", fontsize=8.6, color=G_DEEP, fontweight="bold")

    pts = [
        (0.25, 0.22, "1. Naive GEMM (L05-02)\nAI = 0.25, ~0.22 TFLOPS", G_SLATE, (-10, 26)),
        (4.0,  3.2,  "2. SMEM Tiled 16×16\nAI = 4.0, 仍位于斜坡区",      G_BLUE,  (14, -36)),
        (32.0, 13.8, "3. Register Tiled / ROLLER rTile\n128×128×8, AI = 32.0", G_DEEP, (-25, -56)),
    ]
    for x, y, txt, col, offset in pts:
        ax.scatter([x], [y], s=92, color=col, zorder=6, edgecolors="white", linewidth=1.8)
        ax.annotate(txt, xy=(x, y), xytext=offset, textcoords="offset points",
                    fontsize=8.2, fontweight="bold", color=col,
                    bbox=dict(boxstyle="round,pad=0.35", fc="white", ec=G_WASH if col != G_SLATE else G_HAIR, lw=1.1),
                    arrowprops=dict(arrowstyle="->", color=col, lw=1.2))

    ax.annotate("", xy=(3.7, 2.95), xytext=(0.28, 0.25),
                arrowprops=dict(arrowstyle="->", color=G_SKY, lw=1.6, ls="--"))
    ax.annotate("", xy=(28.5, 13.0), xytext=(4.4, 3.5),
                arrowprops=dict(arrowstyle="->", color=G_BLUE, lw=2.0, ls="-"))
    ax.text(2.2, 8.8, "ROLLER EnlargeTile\n沿最大 DataReuseScore 递进",
            fontsize=8.2, color=G_DEEP, fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.32", fc=G_TINT, ec=G_SKY, alpha=0.96, lw=0.9))

    ax.set_xlim(0.08, 180)
    ax.set_ylim(0.1, 25)
    ax.set_xlabel("Arithmetic Intensity / 运算强度 (FLOP / Byte)", fontsize=9.8, fontweight="bold", color=G_INK)
    ax.set_ylabel("Attainable Performance (TFLOPS, FP32)", fontsize=9.8, fontweight="bold", color=G_INK)
    ax.set_title("NVIDIA V100 层次化 Roofline 模型与 GEMM / ROLLER rTile 演进轨迹",
                 fontsize=11.4, fontweight="bold", color=G_INK, pad=12)
    ax.grid(True, which="both", linestyle="-", linewidth=0.45, color=G_HAIR, alpha=0.9)
    ax.legend(loc="upper left", fontsize=8.4, frameon=True, facecolor="white", edgecolor=G_HAIR)
    plt.tight_layout()
    plt.savefig(os.path.join(CUSTOM_FIGS_DIR, "custom_hierarchical_roofline.png"), dpi=300, facecolor="white")
    plt.close(fig)
    print("  Gemini 发丝线保存: custom_hierarchical_roofline.png")


def draw_custom_e2e_table4():
    """图 B: Table 4 端到端四模型 V100 编译耗时与推理延迟 (Gemini 暖米白 × 柔天蓝)"""
    models = ["BERT-Large", "ResNet", "NASNet", "LSTM"]
    ansor_compile_s = [30.9 * 3600, 33.4 * 3600, 41.8 * 3600, 11.3 * 3600]
    roller_compile_s = [371, 352, 668, 298]

    tf_ms = [5186, 131, 1041, 141]
    rammer_ansor_ms = [5466, 137, 1036, 48]
    rammer_roller_ms = [4850, 142, 1005, 20]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.5), dpi=300)
    fig.patch.set_facecolor("white")
    _style_hairline_ax(ax1)
    _style_hairline_ax(ax2)

    x = np.arange(len(models))
    w = 0.34

    b1 = ax1.bar(x - w/2, ansor_compile_s, w, label="Ansor / TVM (小时级)", color=G_WASH, edgecolor=G_SKY, hatch="///", linewidth=0.9)
    b2 = ax1.bar(x + w/2, roller_compile_s, w, label="ROLLER (秒级)", color=G_BLUE, edgecolor=G_DEEP, linewidth=0.9)
    ax1.set_yscale("log")
    ax1.set_ylim(50, 4.5e5)
    ax1.set_xticks(x)
    ax1.set_xticklabels(["BERT-Large\n(TVM 对照)", "ResNet", "NASNet\n(Ansor 仅32%)", "LSTM"], fontsize=8.6, color=G_INK)
    ax1.set_ylabel("端到端编译耗时 (秒, 对数坐标)", fontsize=9.6, fontweight="bold", color=G_INK)
    ax1.set_title("(a) Table 4: 端到端编译耗时对比 (V100)", fontsize=10.4, fontweight="bold", color=G_INK, pad=10)
    ax1.grid(axis="y", linestyle="-", linewidth=0.5, color=G_HAIR)
    ax1.legend(loc="upper right", fontsize=8.2, frameon=True, facecolor="white", edgecolor=G_HAIR)
    for rect, val_h in zip(b1, [30.9, 33.4, 41.8, 11.3]):
        ax1.text(rect.get_x() + rect.get_width()/2, rect.get_height()*1.18, f"{val_h}h",
                 ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=G_SLATE)
    for rect, val_s in zip(b2, roller_compile_s):
        ax1.text(rect.get_x() + rect.get_width()/2, rect.get_height()*1.18, f"{val_s}s",
                 ha="center", va="bottom", fontsize=8.2, fontweight="bold", color=G_DEEP)

    norm_tf = [1.0, 1.0, 1.0, 1.0]
    norm_ansor = [a/t for a, t in zip(rammer_ansor_ms, tf_ms)]
    norm_roller = [r/t for r, t in zip(rammer_roller_ms, tf_ms)]
    w2 = 0.26
    ax2.bar(x - w2, norm_tf, w2, label="TensorFlow (Baseline = 1.0)", color=G_SHELL, edgecolor=G_HAIR, linewidth=0.9)
    r2 = ax2.bar(x, norm_ansor, w2, label="Rammer + Ansor", color=G_SKY, edgecolor=G_BLUE, linewidth=0.8)
    r3 = ax2.bar(x + w2, norm_roller, w2, label="Rammer + ROLLER", color=G_DEEP, edgecolor=G_DEEP, linewidth=0.8)
    ax2.axhline(1.0, color=G_MUTED, linestyle=":", linewidth=1.0)
    ax2.set_xticks(x)
    ax2.set_xticklabels(models, fontsize=9.0, color=G_INK)
    ax2.set_ylabel("归一化执行延迟 (越低越好, TF = 1.0)", fontsize=9.6, fontweight="bold", color=G_INK)
    ax2.set_ylim(0, 1.48)
    ax2.set_title("(b) Table 4: V100 端到端模型执行延迟对比", fontsize=10.4, fontweight="bold", color=G_INK, pad=10)
    ax2.grid(axis="y", linestyle="-", linewidth=0.5, color=G_HAIR)
    ax2.legend(loc="upper right", fontsize=8.1, frameon=True, facecolor="white", edgecolor=G_HAIR)

    for rect, raw_ms in zip(r3, rammer_roller_ms):
        ax2.text(rect.get_x() + rect.get_width()*0.65, rect.get_height() + 0.025, f"{raw_ms}ms",
                 ha="center", va="bottom", fontsize=7.8, fontweight="bold", color=G_DEEP)
    for rect, raw_ms in zip(r2, rammer_ansor_ms):
        ax2.text(rect.get_x() + rect.get_width()*0.35, rect.get_height() + 0.095, f"{raw_ms}ms",
                 ha="center", va="bottom", fontsize=7.4, color=G_SLATE)

    plt.tight_layout()
    plt.savefig(os.path.join(CUSTOM_FIGS_DIR, "custom_e2e_table4.png"), dpi=300, facecolor="white")
    plt.close(fig)
    print("  Gemini 发丝线保存: custom_e2e_table4.png")


def draw_custom_ablation_util():
    """图 C: Table 2 硬件利用率分布 + Table 3 四大对齐增量消融 (Gemini 暖米白 × 柔天蓝)"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.3), dpi=300)
    fig.patch.set_facecolor("white")
    _style_hairline_ax(ax1)
    _style_hairline_ax(ax2)

    buckets = ["60-70%\n(6 ops)", "70-80%\n(13 ops)", "80-90%\n(22 ops)", "90-100%\n(78 ops)"]
    pcts = [5, 11, 18, 66]
    colors = [G_SHELL, G_WASH, G_SKY, G_BLUE]
    bars = ax1.bar(buckets, pcts, color=colors, width=0.50, edgecolor=G_BLUE, linewidth=0.8)
    ax1.set_ylim(0, 78)
    ax1.set_ylabel("算子占比 (%)", fontsize=9.6, fontweight="bold", color=G_INK)
    ax1.set_title("(a) Table 2: 119 算子饱和层理论资源利用率", fontsize=10.4, fontweight="bold", color=G_INK, pad=10)
    ax1.grid(axis="y", linestyle="-", linewidth=0.5, color=G_HAIR)
    for b, p in zip(bars, pcts):
        ax1.text(b.get_x() + b.get_width()/2, p + 1.8, f"{p}%", ha="center", va="bottom",
                 fontsize=9.4, fontweight="bold", color=G_INK)
    ax1.annotate("84% 算子利用率 > 80%\n66% 位于 90%–100% 区间", xy=(3, 66), xytext=(1.05, 54),
                 fontsize=8.4, fontweight="bold", color=G_DEEP,
                 bbox=dict(boxstyle="round,pad=0.38", fc=G_TINT, ec=G_SKY, lw=1.0),
                 arrowprops=dict(arrowstyle="->", color=G_BLUE, lw=1.2))

    stages = ["Baseline\n(无对齐)", "+MemAlign\n(事务对齐)", "+EUAlign\n(Warp/EU)", "+ShapeAlign\n(ε 填充)", "+BankAlign\n(Bank 填充)"]
    speedups = [1.00, 1.42, 1.88, 1.92, 1.94]
    ax2.plot(stages, speedups, marker="o", markersize=8.2, linewidth=2.4, color=G_BLUE,
             markerfacecolor="white", markeredgecolor=G_DEEP, markeredgewidth=2.0)
    ax2.fill_between(range(len(stages)), 0.9, speedups, color=G_WASH, alpha=0.42)
    ax2.set_ylim(0.9, 2.15)
    ax2.set_ylabel("相对 Baseline 平均累计加速比 (×)", fontsize=9.6, fontweight="bold", color=G_INK)
    ax2.set_title("(b) Table 3: 四大对齐规则增量消融实验", fontsize=10.4, fontweight="bold", color=G_INK, pad=10)
    ax2.tick_params(axis="x", labelsize=8.3)
    ax2.grid(True, linestyle="-", linewidth=0.5, color=G_HAIR)
    for idx, val in enumerate(speedups):
        ax2.text(idx, val + 0.048, f"{val:.2f}×", ha="center", va="bottom",
                 fontsize=9.0, fontweight="bold", color=G_DEEP)

    plt.tight_layout()
    plt.savefig(os.path.join(CUSTOM_FIGS_DIR, "custom_ablation_util.png"), dpi=300, facecolor="white")
    plt.close(fig)
    print("  Gemini 发丝线保存: custom_ablation_util.png")


def draw_custom_l01_l07_map():
    """图 D: L01-L07 课程体系 × 个人 CUDA 基础 × ROLLER 模块全景映射图 (Gemini 轻盈胶囊 + 发丝线)"""
    fig, ax = plt.subplots(figsize=(11.5, 6.2), dpi=300)
    fig.patch.set_facecolor("white")
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 66)
    ax.axis("off")

    def card(x, y, w, h, title, body, card_bg, border_col, pill_bg, pill_col):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.45,rounding_size=1.4",
                           facecolor=card_bg, edgecolor=border_col, linewidth=1.05)
        ax.add_patch(p)
        th = 4.0
        tp = FancyBboxPatch((x + 0.8, y + h - th - 0.6), w - 1.6, th,
                            boxstyle="round,pad=0.2,rounding_size=1.2",
                            facecolor=pill_bg, edgecolor="none")
        ax.add_patch(tp)
        ax.text(x + w/2, y + h - th/2 - 0.6, title, ha="center", va="center",
                fontsize=8.8, fontweight="bold", color=pill_col)
        ax.text(x + w/2, y + (h - th - 0.8)/2, body, ha="center", va="center",
                fontsize=7.9, color=G_SUB, linespacing=1.46)

    # 顶层：个人基础（暖米白底 + 柔天蓝微光胶囊）
    card(4, 48.2, 92, 11.2,
         "个人实践基础：mlsys-learning-lab & AIInfraGuide（CUDA 算子至 GEMM 章节）",
         "Operator/CUDA 01–04: Host/Device → Global Coalescing → Shared Memory → Naive/Tiled GEMM → 32-Bank 冲突与 NCU\n"
         "sgemm-visual-lab: 多级分块 (128×128×8, Tm=8, Tn=8)  |  推理带宽笔记: Memory-Bound 与 Compute-Bound 分析",
         G_WARM, G_SKY, G_TINT, G_DEEP)

    # 中层：ROLLER 核心模块（纯白发丝线卡片 + 柔天蓝高亮胶囊）
    roller_cols = [
        (4,  "rTile 硬件对齐抽象 (§3.1)", "执行单元对齐 (Warp/TensorCore)\n32B / 64B 事务对齐\nBank Padding 精确公式\nε 带界张量形状填充"),
        (28, "Scale-up 递归构造 (§3.2)", "DataReuseScore = ΔQ / ΔF\nEnlargeTile 自顶向下扩张\nCapacity Wall 与 Roof 截断\n构造 Top-K = 10 rPrograms"),
        (52, "Scale-out 与边界适配 (§3.2)", "同构复制到全卡 SM / CU\n归约轴同核局部复用\n小算子 rTile Shrinking (2.3×)\n质数维 Axis Fusion (1.5×)"),
        (76, "HAL 与微性能模型 (§3.3–4)", "Load / Compute / Store 接口\n一次性离线标定 + 解析模型\nTop-10 复测容忍 nvcc 波动\n跨 V100 / K80 / MI50 / IPU"),
    ]
    for x, t, b in roller_cols:
        card(x, 25.8, 20, 17.2, t, b, "#FFFFFF", G_WASH, G_TINT, G_DEEP)

    # 底层：L01–L07 课程体系（Gemini 冷暖壳底 #F0F4F9 + 炭黑标题胶囊）
    course_cols = [
        (4,  "L05-01/02 CUDA 与数据并行", "SIMT Warp / 合并访存\n共享内存与 Bank 冲突\nL05-02 P87 思考题剖析"),
        (28, "L06-02 层次化 Roofline", "Machine Balance 拐点\nCapacity Miss 与算力屋顶\nL0 / L1 / L2 多级带宽上限"),
        (52, "L03/L04/L06-01 扩展与 BSP", "Blocked + Interleaved 协同\n负载均衡与强弱可扩展性\nBSP 超步 (w + gh + l) 映射"),
        (76, "L01/L07 评估与共享内存", "FAST != EFFICIENT 实证\n分析模型 vs 周期模拟器权衡\n对比 OpenMP 一致性与 NUMA"),
    ]
    for x, t, b in course_cols:
        card(x, 2.8, 20, 16.4, t, b, G_SHELL, G_HAIR, "#FFFFFF", G_INK)

    for x in [14, 38, 62, 86]:
        ax.annotate("", xy=(x, 43.6), xytext=(x, 47.7), arrowprops=dict(arrowstyle="<->", color=G_BLUE, lw=1.25))
        ax.annotate("", xy=(x, 19.7), xytext=(x, 25.2), arrowprops=dict(arrowstyle="<->", color=G_SKY, lw=1.25))

    ax.text(50, 63.4, "《并行计算》L01–L07 课程体系 × 个人 CUDA 基础 × ROLLER (OSDI '22) 知识映射",
            ha="center", va="center", fontsize=11.8, fontweight="bold", color=G_INK)
    plt.tight_layout(pad=0.3)
    plt.savefig(os.path.join(CUSTOM_FIGS_DIR, "custom_l01_l07_map.png"), dpi=300, facecolor="white")
    plt.close(fig)
    print("  Gemini 发丝线保存: custom_l01_l07_map.png")


if __name__ == "__main__":
    print("=== 按 DESIGN.md (Gemini 暖米白 + 柔天蓝微光 × Linear 发丝线) 重绘 4 张学术图表 ===")
    draw_custom_hierarchical_roofline()
    draw_custom_e2e_table4()
    draw_custom_ablation_util()
    draw_custom_l01_l07_map()
    print("完成！")
