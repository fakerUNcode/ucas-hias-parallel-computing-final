# -*- coding: utf-8 -*-
"""
extract_assets.py
1. 下载 OSDI 2022《ROLLER》官方 PDF 至 docs/osdi22-zhu_ROLLER.pdf（如尚未存在）
2. 精准裁剪论文原版高清图表至 assets/paper_figs/
3. 绘制 4 张 300-DPI 定制学术图表至 assets/custom_figs/
"""

import os
import sys
import urllib.request
import pymupdf
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch
import numpy as np

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

# 设置中文字体，避免方框乱码
plt.rcParams["font.sans-serif"] = ["Microsoft YaHei", "SimHei", "DejaVu Sans"]
plt.rcParams["axes.unicode_minus"] = False

BASE_DIR = r"D:\workspace\pc"
PAPER_PDF = os.path.join(BASE_DIR, "docs", "osdi22-zhu_ROLLER.pdf")
PAPER_FIGS_DIR = os.path.join(BASE_DIR, "assets", "paper_figs")
CUSTOM_FIGS_DIR = os.path.join(BASE_DIR, "assets", "custom_figs")

os.makedirs(PAPER_FIGS_DIR, exist_ok=True)
os.makedirs(CUSTOM_FIGS_DIR, exist_ok=True)


def ensure_paper_pdf():
    if os.path.exists(PAPER_PDF) and os.path.getsize(PAPER_PDF) > 500_000:
        print(f"论文 PDF 已存在: {PAPER_PDF} ({os.path.getsize(PAPER_PDF):,} bytes)")
        return
    url = "https://www.usenix.org/system/files/osdi22-zhu.pdf"
    print(f"正在下载论文 PDF: {url} ...")
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    data = urllib.request.urlopen(req, timeout=30).read()
    with open(PAPER_PDF, "wb") as f:
        f.write(data)
    print(f"下载完成: {PAPER_PDF} ({len(data):,} bytes)")


def crop_page_region(doc, page_num_1based, rect_coords, out_path, dpi=240):
    page = doc[page_num_1based - 1]
    clip = pymupdf.Rect(*rect_coords)
    # 限制不越出页面边界
    clip = clip & page.rect
    pix = page.get_pixmap(clip=clip, dpi=dpi, alpha=False)
    pix.save(out_path)
    print(f"  裁剪保存: {os.path.basename(out_path)} ({pix.width}x{pix.height} px)")


def concat_images_horizontal(path_left, path_right, out_path, pad=24):
    from PIL import Image
    im1 = Image.open(path_left)
    im2 = Image.open(path_right)
    h = max(im1.height, im2.height)
    # 按等高缩放第二张或居中放置
    scale2 = h / im2.height
    im2_r = im2.resize((int(im2.width * scale2), h), Image.Resampling.LANCZOS)
    canvas = Image.new("RGB", (im1.width + pad + im2_r.width, h), (255, 255, 255))
    canvas.paste(im1, (0, 0))
    canvas.paste(im2_r, (im1.width + pad, 0))
    canvas.save(out_path)
    print(f"  拼接保存: {os.path.basename(out_path)} ({canvas.width}x{canvas.height} px)")


def extract_paper_figures():
    print("\n=== 开始精准裁剪论文原图 ===")
    doc = pymupdf.open(PAPER_PDF)

    # 先通过 block 定位确认关键图顶部，再使用精确坐标框裁剪
    specs = [
        ("fig1_access_pattern.png", 3, (312, 52, 566, 206)),
        ("fig2_system_overview.png", 4, (48, 52, 302, 228)),
        ("fig3_4_rtile_struct.png", 4, (312, 52, 564, 302)),
        ("fig5_alignment.png", 5, (48, 52, 300, 222)),
        ("fig6_7_rprogram_model.png", 6, (48, 52, 302, 384)),
        ("fig8_algorithm.png", 6, (312, 52, 562, 428)),
        ("fig9_hal.png", 7, (312, 52, 560, 222)),
        ("fig10_v100_ops.png", 10, (48, 52, 566, 350)),
        ("fig11_compile_time.png", 11, (48, 52, 300, 190)),
        ("_fig12_tmp.png", 11, (48, 192, 300, 324)),
        ("_fig13_tmp.png", 11, (312, 52, 564, 198)),
        ("fig15_16_tc_small.png", 12, (48, 52, 300, 252)),
        ("fig17_irregular.png", 12, (312, 52, 564, 154)),
        ("fig18_micro_perf.png", 12, (312, 156, 564, 388)),
        ("fig19_ipu.png", 14, (48, 166, 300, 268)),
    ]

    for fname, pno, coords in specs:
        out = os.path.join(PAPER_FIGS_DIR, fname)
        crop_page_region(doc, pno, coords, out, dpi=240)

    # 拼接 Fig 12 和 Fig 13
    f12 = os.path.join(PAPER_FIGS_DIR, "_fig12_tmp.png")
    f13 = os.path.join(PAPER_FIGS_DIR, "_fig13_tmp.png")
    f12_13 = os.path.join(PAPER_FIGS_DIR, "fig12_13_scaling.png")
    try:
        concat_images_horizontal(f12, f13, f12_13)
        os.remove(f12)
        os.remove(f13)
    except Exception as e:
        print(f"PIL 拼接失败，改用 pymupdf 拼接: {e}")
        # 使用 matplotlib 拼接
        im1 = plt.imread(f12)
        im2 = plt.imread(f13)
        fig, axes = plt.subplots(1, 2, figsize=(10, 3.6), dpi=240)
        axes[0].imshow(im1); axes[0].axis("off")
        axes[1].imshow(im2); axes[1].axis("off")
        plt.tight_layout(pad=0.3)
        plt.savefig(f12_13, dpi=240, bbox_inches="tight", facecolor="white")
        plt.close(fig)
        os.remove(f12)
        os.remove(f13)
        print(f"  matplotlib 拼接保存: fig12_13_scaling.png")


def draw_custom_hierarchical_roofline():
    """
    自绘图 1: NVIDIA V100 层次化 Roofline 模型与 GEMM/ROLLER 演进轨迹 (呼应 L06-02)
    """
    fig, ax = plt.subplots(figsize=(9.5, 5.4), dpi=300)
    ai = np.logspace(-1.2, 2.3, 600)

    peak_fp32 = 15.7  # TFLOPS
    bw_dram = 0.9     # TB/s (900 GB/s)
    bw_l2 = 3.1       # TB/s (V100 L2 ~3.1 TB/s)
    bw_smem = 13.8    # TB/s (V100 Shared Memory ~13.8 TB/s)

    y_dram = np.minimum(peak_fp32, ai * bw_dram)
    y_l2 = np.minimum(peak_fp32, ai * bw_l2)
    y_smem = np.minimum(peak_fp32, ai * bw_smem)

    # 绘制层次化三条 Roofline
    ax.loglog(ai, y_smem, "--", color="#0D9488", linewidth=2.2, label="Shared Memory Roofline (~13.8 TB/s)")
    ax.loglog(ai, y_l2, "-.", color="#2563EB", linewidth=2.2, label="L2 Cache Roofline (~3.1 TB/s)")
    ax.loglog(ai, y_dram, "-", color="#1B365D", linewidth=3.0, label="DRAM (HBM2) Roofline (900 GB/s)")

    # 算力屋顶辅助线与 Machine Balance 拐点
    turn_dram = peak_fp32 / bw_dram  # 17.44 FLOP/Byte
    ax.axvline(turn_dram, color="#94A3B8", linestyle=":", linewidth=1.3)
    ax.text(turn_dram * 1.06, 0.25, f"Machine Balance\nAI* = {turn_dram:.1f} FLOP/B\n(L06-02 P07)",
            fontsize=8.5, color="#475569", fontweight="bold")

    # 阴影划分区域
    ax.fill_between(ai[ai <= turn_dram], 0.1, y_dram[ai <= turn_dram], color="#FEE2E2", alpha=0.28)
    ax.fill_between(ai[ai >= turn_dram], 0.1, y_dram[ai >= turn_dram], color="#CCFBF1", alpha=0.25)
    ax.text(0.42, 0.16, "Memory-Bound 访存受限区\n(受限于 DRAM 900 GB/s)", fontsize=9, color="#B91C1C", fontweight="bold")
    ax.text(32, 0.16, "Compute-Bound 算力受限区\n(15.7 TFLOPS 屋顶)", fontsize=9, color="#0F766E", fontweight="bold")

    # 演进轨迹散点 (L05-02 Naive -> 个人 16x16 Tiled -> 个人 128x128x8 Register Tiled -> ROLLER EnlargeTile)
    pts = [
        (0.25, 0.22, "① L05-02 Naive GEMM\n(AI=0.25, ~0.22 TFLOPS)", "#DC2626", (-12, 24)),
        (4.0,  3.2,  "② 个人 gemm_tiled.cu\n(16×16 SMEM, AI=4.0)", "#D97706", (16, -34)),
        (32.0, 13.8, "③ 个人 sgemm-visual-lab &\nROLLER rTile (128×128×8, AI=32.0)", "#0D9488", (-15, -55)),
    ]
    for x, y, txt, col, offset in pts:
        ax.scatter([x], [y], s=110, color=col, zorder=6, edgecolors="white", linewidth=1.8)
        ax.annotate(txt, xy=(x, y), xytext=offset, textcoords="offset points",
                    fontsize=8.5, fontweight="bold", color=col,
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=col, lw=1.2),
                    arrowprops=dict(arrowstyle="->", color=col, lw=1.3))

    # 演进箭头
    ax.annotate("", xy=(3.7, 2.95), xytext=(0.28, 0.25),
                arrowprops=dict(arrowstyle="->", color="#64748B", lw=1.8, ls="--"))
    ax.annotate("", xy=(28.5, 13.0), xytext=(4.4, 3.5),
                arrowprops=dict(arrowstyle="->", color="#0D9488", lw=2.2, ls="-"))
    ax.text(2.5, 8.8, "ROLLER EnlargeTile 递归\n沿最高 DataReuseScore 爬坡",
            fontsize=8.3, color="#0F766E", fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.25", fc="white", ec="#0D9488", alpha=0.95, lw=0.9))

    ax.set_xlim(0.08, 180)
    ax.set_ylim(0.1, 25)
    ax.set_xlabel("Arithmetic Intensity / 运算强度 (FLOP / Byte)  [对数坐标]", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax.set_ylabel("Attainable Performance (TFLOPS, FP32)", fontsize=10.5, fontweight="bold", color="#0F172A")
    ax.set_title("NVIDIA V100 层次化 Roofline 模型与 GEMM / ROLLER rTile 演进路径 (呼应课件 L06-02)",
                 fontsize=12, fontweight="bold", color="#1B365D", pad=12)
    ax.grid(True, which="both", linestyle="--", linewidth=0.5, alpha=0.5)
    ax.legend(loc="upper left", fontsize=8.8, frameon=True, facecolor="white", edgecolor="#CBD5E1")
    plt.tight_layout()
    out = os.path.join(CUSTOM_FIGS_DIR, "custom_hierarchical_roofline.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"  自绘图保存: custom_hierarchical_roofline.png")


def draw_custom_e2e_table4():
    """
    自绘图 2: 论文 Table 4 端到端四模型 V100 编译耗时与推理执行时间对比 (100% 忠于原文数字)
    """
    models = ["BERT-Large", "ResNet", "NASNet", "LSTM"]
    # Table 4 编译时间 (换算为秒)
    ansor_compile_s = [30.9 * 3600, 33.4 * 3600, 41.8 * 3600, 11.3 * 3600]  # BERT 为 TVM 30.9h (Ansor失败)
    roller_compile_s = [371, 352, 668, 298]

    # Table 4 执行时间 (ms)
    tf_ms = [5186, 131, 1041, 141]
    rammer_ansor_ms = [5466, 137, 1036, 48]
    rammer_roller_ms = [4850, 142, 1005, 20]

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.2, 4.6), dpi=300)
    x = np.arange(len(models))
    w = 0.34

    # 左图：编译时间 (对数坐标，秒)
    b1 = ax1.bar(x - w/2, ansor_compile_s, w, label="Ansor / TVM (小时级)", color="#EF4444", alpha=0.88)
    b2 = ax1.bar(x + w/2, roller_compile_s, w, label="ROLLER (秒级)", color="#0D9488", alpha=0.95)
    ax1.set_yscale("log")
    ax1.set_ylim(50, 4e5)
    ax1.set_xticks(x)
    ax1.set_xticklabels(["BERT-Large\n(TVM对照*)", "ResNet", "NASNet\n(Ansor仅32%*)", "LSTM"], fontsize=9, fontweight="bold")
    ax1.set_ylabel("端到端编译耗时 (秒, 对数坐标)", fontsize=10, fontweight="bold")
    ax1.set_title("(a) Table 4: 端到端编译耗时对比 (提速 136× ~ 341×)", fontsize=10.5, fontweight="bold", color="#1B365D")
    ax1.grid(axis="y", linestyle="--", alpha=0.5)
    ax1.legend(loc="upper right", fontsize=8.5)

    for rect, val_h in zip(b1, [30.9, 33.4, 41.8, 11.3]):
        ax1.text(rect.get_x() + rect.get_width()/2, rect.get_height()*1.15, f"{val_h}h",
                 ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#B91C1C")
    for rect, val_s in zip(b2, roller_compile_s):
        ax1.text(rect.get_x() + rect.get_width()/2, rect.get_height()*1.15, f"{val_s}s",
                 ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#0F766E")

    # 右图：相对于 TensorFlow 基线的归一化执行延迟 (TF=1.0，越低越快)
    norm_tf = [1.0, 1.0, 1.0, 1.0]
    norm_ansor = [a/t for a, t in zip(rammer_ansor_ms, tf_ms)]
    norm_roller = [r/t for r, t in zip(rammer_roller_ms, tf_ms)]
    w2 = 0.26
    r1 = ax2.bar(x - w2, norm_tf, w2, label="TensorFlow (Baseline=1.0)", color="#94A3B8")
    r2 = ax2.bar(x, norm_ansor, w2, label="Rammer + Ansor", color="#3B82F6")
    r3 = ax2.bar(x + w2, norm_roller, w2, label="Rammer + ROLLER", color="#0D9488")
    ax2.axhline(1.0, color="#64748B", linestyle=":", linewidth=1.2)
    ax2.set_xticks(x)
    ax2.set_xticklabels(models, fontsize=9.5, fontweight="bold")
    ax2.set_ylabel("归一化执行延迟 (越低越好, TF=1.0)", fontsize=10, fontweight="bold")
    ax2.set_ylim(0, 1.48)
    ax2.set_title("(b) Table 4: V100 端到端模型执行延迟对比", fontsize=10.5, fontweight="bold", color="#1B365D")
    ax2.grid(axis="y", linestyle="--", alpha=0.5)
    ax2.legend(loc="upper right", fontsize=8.3)

    for rect, raw_ms in zip(r3, rammer_roller_ms):
        ax2.text(rect.get_x() + rect.get_width()*0.65, rect.get_height() + 0.025, f"{raw_ms}ms",
                 ha="center", va="bottom", fontsize=7.8, fontweight="bold", color="#0F766E")
    for rect, raw_ms in zip(r2, rammer_ansor_ms):
        ax2.text(rect.get_x() + rect.get_width()*0.35, rect.get_height() + 0.095, f"{raw_ms}ms",
                 ha="center", va="bottom", fontsize=7.5, color="#1D4ED8")

    plt.tight_layout()
    out = os.path.join(CUSTOM_FIGS_DIR, "custom_e2e_table4.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"  自绘图保存: custom_e2e_table4.png")


def draw_custom_ablation_util():
    """
    自绘图 3: Table 2 硬件利用率分布 + Table 3 对齐规则累计加速消融实验
    """
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(11.0, 4.4), dpi=300)

    # 左图: Table 2 (119 个算子在饱和层的理论硬件利用率分布)
    buckets = ["60-70%\n(6 ops)", "70-80%\n(13 ops)", "80-90%\n(22 ops)", "90-100%\n(78 ops)"]
    pcts = [5, 11, 18, 66]
    colors = ["#CBD5E1", "#93C5FD", "#3B82F6", "#0D9488"]
    bars = ax1.bar(buckets, pcts, color=colors, width=0.55, edgecolor="#1E293B", linewidth=0.8)
    ax1.set_ylim(0, 78)
    ax1.set_ylabel("算子占比 (%)", fontsize=10, fontweight="bold")
    ax1.set_title("(a) Table 2: 119 个算子饱和层硬件资源利用率分布", fontsize=10.5, fontweight="bold", color="#1B365D")
    ax1.grid(axis="y", linestyle="--", alpha=0.5)
    for b, p in zip(bars, pcts):
        ax1.text(b.get_x() + b.get_width()/2, p + 1.8, f"{p}%", ha="center", va="bottom", fontsize=10, fontweight="bold", color="#0F172A")
    ax1.annotate("84% 算子利用率 > 80%\n66% 逼近 90%~100% 物理极限!", xy=(3, 66), xytext=(1.15, 56),
                 fontsize=8.8, fontweight="bold", color="#0F766E",
                 bbox=dict(boxstyle="round,pad=0.35", fc="#F0FDFA", ec="#0D9488"),
                 arrowprops=dict(arrowstyle="->", color="#0D9488", lw=1.4))

    # 右图: Table 3 对齐消融实验累计加速
    stages = ["Baseline\n(无对齐)", "+MemAlign\n(事务对齐)", "+EUAlign\n(Warp/EU对齐)", "+ShapeAlign\n(ε-Padding)", "+BankAlign\n(Bank填充)"]
    speedups = [1.00, 1.42, 1.88, 1.92, 1.94]
    ax2.plot(stages, speedups, marker="o", markersize=9, linewidth=2.8, color="#1B365D", markerfacecolor="#0D9488")
    ax2.fill_between(range(len(stages)), 0.9, speedups, color="#0D9488", alpha=0.12)
    ax2.set_ylim(0.9, 2.15)
    ax2.set_ylabel("相对 Baseline 平均累计加速比 (×)", fontsize=10, fontweight="bold")
    ax2.set_title("(b) Table 3: 四大硬件对齐规则增量消融实验", fontsize=10.5, fontweight="bold", color="#1B365D")
    ax2.tick_params(axis="x", labelsize=8.5)
    ax2.grid(True, linestyle="--", alpha=0.5)
    for idx, val in enumerate(speedups):
        ax2.text(idx, val + 0.045, f"{val:.2f}×", ha="center", va="bottom", fontsize=9.5, fontweight="bold", color="#1B365D")

    plt.tight_layout()
    out = os.path.join(CUSTOM_FIGS_DIR, "custom_ablation_util.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"  自绘图保存: custom_ablation_util.png")


def draw_custom_l01_l07_map():
    """
    自绘图 4: 《并行计算》L01-L07 课程体系 × 个人 mlsys-learning-lab 基础 × ROLLER 模块全景映射图
    """
    fig, ax = plt.subplots(figsize=(11.5, 6.2), dpi=300)
    ax.set_xlim(0, 100)
    ax.set_ylim(0, 66)
    ax.axis("off")

    def box(x, y, w, h, title, body, fc, ec, title_col="white", body_col="#0F172A"):
        p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.6,rounding_size=1.2",
                           facecolor=fc, edgecolor=ec, linewidth=1.6)
        ax.add_patch(p)
        # 标题条
        th = 4.2
        tp = FancyBboxPatch((x, y + h - th), w, th, boxstyle="round,pad=0.6,rounding_size=1.0",
                            facecolor=ec, edgecolor=ec, linewidth=1.0)
        ax.add_patch(tp)
        ax.text(x + w/2, y + h - th/2, title, ha="center", va="center", fontsize=9.2, fontweight="bold", color=title_col)
        ax.text(x + w/2, y + (h - th)/2, body, ha="center", va="center", fontsize=8.0, color=body_col, linespacing=1.42)

    # 顶层：个人工程基础
    box(4, 48.5, 92, 11,
        "个人科研与工程基石：mlsys-learning-lab & AIInfraGuide (GEMM 及前置算子)",
        "• Operator/CUDA 01-04: Host/Device → Global Coalescing → Shared Memory → Naive/Tiled GEMM → 32-Bank 冲突与 NCU\n"
        "• sgemm-visual-lab: 多级分块 (BM=128, BN=128, BK=8, Tm=8, Tn=8)  |  LLM 推理笔记: Bandwidth vs Compute-bound",
        "#EFF6FF", "#1D4ED8")

    # 中层：ROLLER 核心架构 4 模块
    roller_cols = [
        (4,  "rTile 硬件对齐抽象 (§3.1)", "EU 对齐 (Warp/TensorCore)\n32B/64B 事务对齐\nBank Padding 公式\nε-界张量填充", "#F0FDFA", "#0D9488"),
        (28, "Scale-up 递归构造 (§3.2)", "DataReuseScore = ΔQ/ΔF\nEnlargeTile 逐层扩张\n受限于 Capacity 与 Roofline\n生成 Top-K=10 rPrograms", "#F0FDFA", "#0D9488"),
        (52, "Scale-out 与异构调度 (§3.2)", "同构复制到全卡 SM/CU\nReduction 轴同核局部复用\n小算子 rTile Shrinking (2.3×)\nAxis Fusion 合并小维度", "#F0FDFA", "#0D9488"),
        (76, "HAL 与微性能模型 (§3.3-4)", "Load / Compute / Store\n一次性离线基准 + 解析估算\nTop-K 并行上卡防 nvcc 波动\n跨 V100 / K80 / MI50 / IPU", "#F0FDFA", "#0D9488"),
    ]
    for x, t, b, fc, ec in roller_cols:
        box(x, 26, 20, 17, t, b, fc, ec)

    # 底层：L01-L07 七讲课程映射
    course_cols = [
        (4,  "L05-01/02 CUDA & 数据并行", "SIMT Warp / Coalescing\nShared Mem & Bank 冲突\n正面回答 L05-02 P87 思考题", "#FFFBEB", "#D97706"),
        (28, "L06-02 层次化 Roofline 模型", "Machine Balance 拐点\nCapacity Wall & Compute Roof\nL0/L1/L2 多级带宽上限", "#FEF2F2", "#DC2626"),
        (52, "L03/L04/L06-01 扩展与 BSP", "Blocked+Interleaved 协同\n负载平衡 & 强弱可扩展性\nBSP 超步 (w + gh + l) 映射", "#F8FAFC", "#475569"),
        (76, "L07-01/02 评估与共享内存", "分析模型 vs 周期模拟器\n排序保真与精度/速度权衡\n对比 CPU OpenMP NUMA", "#F8FAFC", "#475569"),
    ]
    for x, t, b, fc, ec in course_cols:
        box(x, 3, 20, 16, t, b, fc, ec)

    # 箭头连接
    for x in [14, 38, 62, 86]:
        ax.annotate("", xy=(x, 43.8), xytext=(x, 48.2), arrowprops=dict(arrowstyle="<->", color="#2563EB", lw=1.6))
        ax.annotate("", xy=(x, 19.8), xytext=(x, 25.2), arrowprops=dict(arrowstyle="<->", color="#0D9488", lw=1.6))

    ax.text(50, 63.5, "《并行计算》L01–L07 课程体系 × 个人 CUDA 基础 × OSDI '22 ROLLER 全景关联图谱",
            ha="center", va="center", fontsize=12.5, fontweight="bold", color="#1B365D")
    plt.tight_layout(pad=0.3)
    out = os.path.join(CUSTOM_FIGS_DIR, "custom_l01_l07_map.png")
    plt.savefig(out, dpi=300, facecolor="white")
    plt.close(fig)
    print(f"  自绘图保存: custom_l01_l07_map.png")


if __name__ == "__main__":
    ensure_paper_pdf()
    extract_paper_figures()
    print("\n=== 开始绘制 4 张高清原创学术图表 ===")
    draw_custom_hierarchical_roofline()
    draw_custom_e2e_table4()
    draw_custom_ablation_util()
    draw_custom_l01_l07_map()
    print("\n全部视觉资产生成完毕！")
