# UCAS HIAS Parallel Computing Final Project

**English** | [简体中文](./README.zh-CN.md)

*Mechanism-level study of ROLLER (USENIX OSDI '22), hierarchical Roofline modeling, and hardware-aligned CUDA GEMM reproduction for the graduate course **Parallel Computing (L01–L07)** at Hangzhou Institute for Advanced Study, University of Chinese Academy of Sciences (UCAS HIAS).*

---

## 1. Overview

Deep neural network workloads spend over 90% of their floating-point operations and memory traffic on tensor operators such as GEMM and 2D convolution. Search-based tensor compilers (e.g., AutoTVM and Ansor) formulate operator code generation as a combinatorial loop-transformation search over millions of schedules, requiring hours per operator and days per model on physical hardware.

This project presents a systematic reading and experimental reproduction of **ROLLER** (*Fast and Efficient Tensor Compilation for Deep Learning*, USENIX OSDI '22, pp. 233–248). Rather than black-box search, ROLLER treats operators as `Load-Compute-Store` data-processing pipelines and introduces `rTile`—a hardware-aligned tile abstraction bounded by execution-unit width, memory transaction length, bank-conflict-free padding, and bounded tensor padding. Combined with a recursive `Scale-up-then-Scale-out` construction algorithm and an analytical micro-performance model, ROLLER reduces compilation time by more than three orders of magnitude (0.43 s top-1 mean on V100) while matching or outperforming vendor libraries and search-based compilers across NVIDIA V100/K80, AMD MI50, and Graphcore IPU.

All theoretical derivations and local code artifacts are explicitly anchored to the course syllabus (**L01–L07**) and my hands-on CUDA operator practice (`mlsys-learning-lab`, through multi-level tiled GEMM).

---

## 2. Primary Deliverables

| Artifact | Path | Description |
| :--- | :--- | :--- |
| **Interactive Deck (HTML)** | [`deliverables/UCAS_HIAS_ROLLER_Presentation.html`](./deliverables/UCAS_HIAS_ROLLER_Presentation.html) | 60-slide deep-reading offline presentation governed by [`DESIGN.md`](./DESIGN.md) (40 slides with verbatim OSDI '22 excerpts + 18 balanced 56:44 split figures, Gemini warm off-white × Linear hairline, Gaussian-blur floating pill dock) |
| **Presentation Deck (PPTX)** | [`deliverables/UCAS_HIAS_ROLLER_Presentation.pptx`](./deliverables/UCAS_HIAS_ROLLER_Presentation.pptx) | 60-slide section-by-section deep-reading deck (asymmetric editorial cover, verbatim paper excerpt boxes + 18 evenly interleaved figures, clickable repo links) |
| **Presentation Deck (PDF)** | [`deliverables/UCAS_HIAS_ROLLER_Presentation.pdf`](./deliverables/UCAS_HIAS_ROLLER_Presentation.pdf) | Print-ready 60-slide PDF export rendered with LXGW WenKai typography |
| **Design Specification** | [`DESIGN.md`](./DESIGN.md) | Visual & interaction token system adapted from VoltAgent `awesome-design-md` (Gemini + Linear Hairline) |
| **Technical Report (PDF)** | [`deliverables/UCAS_HIAS_ROLLER_Report.pdf`](./deliverables/UCAS_HIAS_ROLLER_Report.pdf) | LaTeX `ctexart`-styled report (LXGW WenKai + KaTeX Computer Modern math, `booktabs` tables) |
| **LaTeX Source** | [`deliverables/UCAS_HIAS_ROLLER_Report.tex`](./deliverables/UCAS_HIAS_ROLLER_Report.tex) | Compilable XeLaTeX (`ctexart` + `LXGW WenKai`) source file |
| **Markdown Report** | [`deliverables/UCAS_HIAS_ROLLER_Report.md`](./deliverables/UCAS_HIAS_ROLLER_Report.md) | Portable CommonMark/GFM manuscript audited for glossary expansion and depth |
| **Progressive Study Guide** | [`docs/learning/00-学习导航与总路线图.md`](./docs/learning/00-学习导航与总路线图.md) | Six-tier learning guide (L0–L5) from GPU hardware basics to ROLLER and defense Q&A |

---

## 3. Course Curriculum Mapping (L01–L07)

| Course Module | Key Concepts Covered | Mapping to ROLLER (OSDI '22) & Local Code |
| :--- | :--- | :--- |
| **L01** Introduction | `FAST != EFFICIENT`, hardware utilization | Table 2: 66% of 119 operators reach 90–100% theoretical limit; 84% exceed 80% |
| **L02 & L06-02** Architecture & Roofline | Hierarchical Roofline, Machine Balance, Capacity Miss | Fig 8 `EnlargeTile` stops at Capacity Wall (Line 13) or Compute Roof (Line 17); `AI* = 17.4` on V100 |
| **L03** Programming Models | Blocked vs. Interleaved data assignment | Blocked outer output partitioning for locality + Interleaved warp loading for coalescing |
| **L04-01/02** Load Balance & Locality | Static scheduling, tail waves, communication reduction | Scale-out reduction-axis locality + `rTile Shrinking` for small operators (Fig 16, 2.3x) |
| **L05-01/02** Data Parallel & CUDA | SIMT Warp, Coalescing, 32-Bank conflicts, P87 exercise | Alignment rules (1.94x ablation), exact Bank padding formula, full diagnosis of L05-02 P87 |
| **L06-01** Performance Laws & BSP | Strong/Weak scaling, efficiency `E(p)`, BSP `w + gh + l` | Linear batch scaling (Fig 12–13) and superstep isomorphism of `Load -> __syncthreads() -> Compute` |
| **L07-01/02** Simulation & OpenMP | Analytical models vs. cycle-accurate simulators; OpenMP | Micro-performance model ranking fidelity (L07-01 P31) and explicit GPU SMEM vs. CPU coherence/NUMA |

---

## 4. Repository Structure

```text
ucas-hias-parallel-computing-final/
├── README.md                                  # English primary documentation
├── README.zh-CN.md                            # Chinese documentation counterpart
├── DESIGN.md                                  # Visual & interaction design specification
├── deliverables/                              # Final submission artifacts (single source of truth)
│   ├── UCAS_HIAS_ROLLER_Presentation.html
│   ├── UCAS_HIAS_ROLLER_Presentation.pptx
│   ├── UCAS_HIAS_ROLLER_Presentation.pdf
│   ├── UCAS_HIAS_ROLLER_Report.pdf
│   ├── UCAS_HIAS_ROLLER_Report.tex
│   └── UCAS_HIAS_ROLLER_Report.md
├── code/                                      # Reproducible CUDA & Python implementations
│   ├── rtile_gemm.cu                          # Naive, 16x16 SMEM Tiled, and 128x128x8 rTile GEMM
│   ├── micro_perf_model.py                    # ROLLER rTile constructor & micro-performance simulator
│   └── README.md
├── docs/
│   ├── learning/                              # 6-tier progressive study notes (00–05)
│   ├── L01–L07 *.pdf                          # Course lecture slides
│   └── osdi22-zhu_ROLLER.pdf                  # Original USENIX OSDI '22 paper
├── assets/
│   ├── paper_figs/                            # 14 cropped figures from osdi22-zhu_ROLLER.pdf
│   └── custom_figs/                           # 4 high-DPI Gemini hairline analytical plots
├── scripts/                                   # Build scripts (extract_assets, slides_data, build_*)
└── 范例/                                      # Reference reading-deck samples from the course
```

---

## 5. Reproducibility

### 5.1 Python ROLLER Constructor & Micro-Performance Model (No GPU Required)

```bash
python code/micro_perf_model.py
```

Evaluates V100 specifications (`80 SMs`, `48 KB SMEM`, empirical `96 regs/thread` cap) on Table 1 MatMul shapes (`M0`, `M1`, `M2`), `1024^3`, and `256^3` (demonstrating automatic `rTile Shrinking`).

### 5.2 CUDA Three-Generation GEMM Benchmark (NVIDIA GPU + `nvcc`)

```bash
nvcc -O3 -std=c++17 code/rtile_gemm.cu -o rtile_gemm
./rtile_gemm
```

Compares Naive GEMM, 16x16 Shared Memory Tiled GEMM, and 128x128x8 Hardware-Aligned rTile GEMM with randomized floating-point inputs, sampled error verification, and runtime diagnosis of the L05-02 P86 single-block constraint.

### 5.3 Rebuilding Presentation & Report Artifacts

```bash
python scripts/extract_assets.py       # Re-render the 4 custom analytical figures
python scripts/build_presentation.py   # Rebuild 60-slide HTML, PPTX, and PDF into deliverables/
python scripts/build_report.py         # Rebuild LaTeX-styled PDF, .tex, and .md into deliverables/
```

---

## 6. Reference

```bibtex
@inproceedings{zhu2022roller,
  title     = {{ROLLER}: Fast and Efficient Tensor Compilation for Deep Learning},
  author    = {Zhu, Hongyu and Wu, Ruofan and Diao, Yijia and Ke, Shanbin and Li, Haoyu and Zhang, Chen and Xue, Jilong and Ma, Lingxiao and Xia, Yuqing and Cui, Wei and Yang, Fan and Yang, Mao and Zhou, Lidong and Cidon, Asaf and Pekhimenko, Gennady},
  booktitle = {16th USENIX Symposium on Operating Systems Design and Implementation (OSDI 22)},
  pages     = {233--248},
  year      = {2022}
}
```
