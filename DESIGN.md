---
version: 2.0
name: ucas-hias-gemini-editorial-design-system
standard: VoltAgent/awesome-design-md (Gemini + Linear Hairline Editorial) + tech-orator v4
description: >-
  A luminous, quiet research presentation and visualization design system for
  the UCAS HIAS Parallel Computing Final Project (OSDI '22 ROLLER deep reading).
  Fuses Google Gemini's warm off-white chat shell, floating prompt pill, and soft
  sky-blue ambient glow with Linear's ultra-crisp 1px hairline precision and
  academic publication typography (LXGW WenKai prose + negative-tracking display
  headings). Interactive controls retain a Gaussian-blur floating pill dock with
  strictly zero Liquid Glass.

colors:
  light:
    canvas_warm: "#FAF9F6"
    shell_cool: "#F0F4F9"
    surface_pure: "#FFFFFF"
    surface_blur: "rgba(255, 255, 255, 0.82)"
    recessed: "#EEF3FA"
    accent_primary: "#1A73E8"
    accent_deep: "#0B57D0"
    accent_sky_soft: "#A8C7FA"
    accent_sky_wash: "#D3E3FD"
    accent_tint: "#EDF4FF"
    hairline: "#E3E5E8"
    hairline_sky: "rgba(26, 115, 232, 0.22)"
    ink_primary: "#1F1F1F"
    ink_secondary: "#444746"
    ink_muted: "#6E7275"
  dark:
    canvas_warm: "#131314"
    shell_cool: "#1E1F20"
    surface_pure: "#282A2C"
    surface_blur: "rgba(30, 31, 32, 0.84)"
    recessed: "#131314"
    accent_primary: "#8AB4F8"
    accent_deep: "#A8C7FA"
    accent_sky_soft: "#669DF6"
    accent_sky_wash: "rgba(138, 180, 248, 0.16)"
    accent_tint: "rgba(138, 180, 248, 0.12)"
    hairline: "rgba(227, 227, 227, 0.12)"
    hairline_sky: "rgba(138, 180, 248, 0.28)"
    ink_primary: "#E3E3E3"
    ink_secondary: "#C4C7C5"
    ink_muted: "#9AA0A6"

typography:
  cjk_editorial: '"LXGW WenKai Screen", "LXGW WenKai", "PingFang SC", "Microsoft YaHei", serif'
  display_sans: '"Segoe UI", "Microsoft YaHei", -apple-system, sans-serif'
  math_serif: '"KaTeX_Main", "KaTeX_Math", "Latin Modern Roman", serif'
  monospace: '"Consolas", "KaTeX_Typewriter", monospace'
  scale:
    cover_title: { size: "40px", weight: 700, lineHeight: 1.15, tracking: "-0.8px" }
    divider_title: { size: "38px", weight: 700, lineHeight: 1.18, tracking: "-0.6px" }
    slide_title: { size: "23px", weight: 700, lineHeight: 1.24, tracking: "-0.35px" }
    card_title: { size: "15px", weight: 700, lineHeight: 1.32, tracking: "-0.1px" }
    body_prose: { size: "13.5px", weight: 400, lineHeight: 1.54, tracking: "0.05px" }
    caption: { size: "11.5px", weight: 400, lineHeight: 1.40, tracking: "0.1px" }

radius:
  card: "12px"
  quote: "10px"
  figure: "14px"
  pill: "9999px"

elevation:
  level_0_depth_plane: "warm off-white canvas (#FAF9F6) + subtle sky-blue ambient aura + 4% matte SVG grain"
  level_1_hairline_surface: "1px hairline (#E3E5E8) on pure white (#FFFFFF) with whisper ambient shadow"
  level_2_blur_pill_dock: "floating Gemini pill (border-radius: 9999px) + backdrop-filter: blur(22px) + soft sky-blue rim glow"
  level_neg_recessed: "milled recessed track & segmented well (--recess-inner-shadow)"
---

# DESIGN.md — UCAS HIAS Gemini × Editorial Hairline Design System

## 1. Visual Theme & Atmosphere

- **Aesthetic Character**: Derived from **Google Gemini** in `VoltAgent/awesome-design-md` (*warm off-white chat shell, floating prompt pill, soft sky-blue glow*) fused with **academic publication typography** and **Linear hairline precision**.
- **Signature Departure from Heavy Templates**: Eliminates heavy solid dark-block covers and thick colored left-stripe cards. Instead uses airy warm off-white canvases (`#FAF9F6`), asymmetric 2-column editorial covers bathed in a delicate upper-right soft sky-blue glow (`#D3E3FD` / `#A8C7FA`), pure white hairline-framed surfaces (`1px solid #E3E5E8`), and Gemini floating pill bars for key repository links, takeaways, and interactive controls.
- **Material Guardrail**: Retain **localized Gaussian blur (`backdrop-filter: blur(22px–24px)`)** exclusively on the floating bottom navigation pill and slide directory drawer. **Liquid Glass is strictly banned.**

## 2. Color Palette & Semantic Roles

| Semantic Role | Light Mode (Default & PDF/PPTX) | Dark Mode (Interactive) | Functional Usage |
| :--- | :--- | :--- | :--- |
| **Warm Off-White Canvas** | `#FAF9F6` | `#131314` | Primary slide backdrop and figure outer paper shell |
| **Gemini Cool-Warm Shell** | `#F0F4F9` | `#1E1F20` | Soft secondary panels, paper excerpt boxes, table headers |
| **Pure Elevated Surface** | `#FFFFFF` | `#282A2C` | Content cards, figure frames, floating prompt pill |
| **Soft Sky-Blue Glow** | `#D3E3FD` / `#A8C7FA` | `rgba(138, 180, 248, 0.16)` | Cover/divider radial aura, floating pill rim glow, quote accent |
| **Gemini Primary Blue** | `#1A73E8` (Deep `#0B57D0`) | `#8AB4F8` (Deep `#A8C7FA`) | Section pills, numeric indices, hyperlinks, primary chart series |
| **Linear Hairline Rule** | `#E3E5E8` | `rgba(227, 227, 227, 0.12)` | All card outlines, header/footer dividers, chart grids |
| **Typography Ink** | `#1F1F1F` / `#444746` / `#6E7275` | `#E3E3E3` / `#C4C7C5` / `#9AA0A6` | High-contrast charcoal headings, LXGW WenKai body, metadata |

## 3. Typography Rules

- **Display Headings**: Tight negative-tracking sans (`Segoe UI` / `Microsoft YaHei`, `-0.35px` to `-0.8px`) in deep charcoal `#1F1F1F` for crisp Linear-style editorial authority.
- **Reading Prose & Commentary**: **LXGW WenKai Screen（霞鹜文楷）** for Chinese deep-reading exposition, paired with italic serif/sans inside `#F0F4F9` blocks for verbatim English excerpts from `osdi22-zhu_ROLLER.pdf`.
- **Technical Indices & Code**: `Consolas` with `font-variant-numeric: tabular-nums` for slide indices (`01 / 58`), chapter markers, and CUDA code listings.
- **LaTeX Technical Report**: Keeps classic `ctexart` **LXGW WenKai + KaTeX Computer Modern** academic styling untouched.

## 4. Component Stylings

- **Asymmetric Editorial Cover (P01 / P60)**: Warm `#FAF9F6` canvas with soft upper-right sky-blue radial glow; left 67% holds pill badge, negative-tracking title, subtitle, hairline divider, and a **Gemini Floating Prompt Pill** hosting the clickable GitHub repository URL; right 33% holds a hairline-separated academic publication colophon.
- **Airy Chapter Dividers**: Warm `#FAF9F6` canvas with soft sky-blue glow wash, oversized muted chapter index (`01`–`05`), crisp horizontal hairline rule, charcoal title, and subtitle.
- **First-Class Original Paper Excerpt Box (`.excerpt-box`)**: Calm `#F0F4F9` Gemini shell with a `3px solid #1A73E8` left hairline, uppercase monospace section tag (`ORIGINAL TEXT · §X.Y`), and italic Georgia/Segoe UI verbatim English paper excerpts across 40 reading slides.
- **Hairline Content Cards**: Pure white `#FFFFFF` with `1px solid #E3E5E8`, `12px` radius, subtle numbered index pill (`01`, `02`, `03`) in `#EDF4FF` / `#0B57D0`—zero heavy 4px solid side stripes.
- **Paper Excerpt Blocks (`.en-quote`)**: Calm `#F0F4F9` surface with a `2px solid #A8C7FA` left hairline and italic typography.
- **Gemini Floating Callout Pill**: Soft `#F0F4F9` / `#FFFFFF` pill (`border-radius: 14px`) with `1px solid #D3E3FD` sky border and whisper sky-blue glow shadow.
- **Academic Three-Line Tables (`booktabs`)**: `1.8px` charcoal top/bottom rules, `1px` `#1A73E8`/slate midrule beneath `#F0F4F9` header tint, zero vertical gridlines.
- **Gaussian-Blur Floating Pill Dock**: `border-radius: 9999px`, `backdrop-filter: blur(22px)`, single horizontal row (`white-space: nowrap`), milled recessed progress track and Light/Dark switch (`--recess-inner-shadow`).

## 5. Layout Principles

- **16:9 Slide Geometry (`16in × 9in` / `13.333in × 7.5in`)**: Consistent `4.6%` (`0.62in`) safe margins, quiet running header separated by a crisp `1px #E3E5E8` hairline.
- **Layout Rhythm Across 60 Slides (Zero Image Monopolies)**: Alternates evenly across asymmetric `cover`, airy `divider`, 3×3 `toc`, **56:44 balanced `split_img`** (left verbatim excerpt + analytical cards, right figure — zero `full_img` monopolies), `table` (`booktabs` + excerpt), `code_split`, and 2/3/4 hairline `cards` (+ excerpt).
- **Figure Hygiene**: All 14 cropped OSDI '22 figures and 4 custom Gemini-styled 300-DPI Matplotlib plots sit inside pure `#FFFFFF` hairline frames (`14px` radius) with `object-fit: contain`.

## 6. Depth & Elevation

1. **Level 0 — Warm Depth Plane**: `#FAF9F6` warm off-white backdrop + upper-right soft sky-blue radial aura + `3.5%` SVG matte paper grain + quiet monospace watermark (`ROLLER · OSDI '22`).
2. **Level 1 — Hairline Elevated Surfaces**: Pure `#FFFFFF` cards and slide canvas separated by `1px #E3E5E8` and subtle `--shadow-card`.
3. **Level 2 — Gaussian-Blur Floating Pill Chrome**: Bottom navigation pill dock and slide directory drawer float at `z-index: 30–40` with `backdrop-filter: blur(22px–24px)` and soft sky-blue ambient shadow.
4. **Level -1 — Milled Recessed Controls**: Progress track and segmented switches use `--surface-recessed` (`#EEF3FA`) + `--recess-inner-shadow`.

## 7. Do's and Don'ts

- **Do**: Preserve the full 58-slide verbatim-excerpt deep-reading narrative, L01–L07 mapping, L05-02 P87 diagnosis, personal CUDA GEMM engineering loop, and clickable GitHub URL.
- **Do**: Let whitespace, crisp 1px hairlines, and soft sky-blue glow carry hierarchy rather than heavy dark boxes.
- **Don't**: Never use Liquid Glass specular rims, harsh neon gradients, emojis (`💡`, `▶`, `■`), thick 4px solid side stripes, or hyperbolic AI phrases.
- **Don't**: Never leak raw LaTeX (`$$`, `\frac`) or raw Markdown (`**`) into rendered slides.

## 8. Responsive & Print Behavior

- **Desktop Interactive (`>= 980px`)**: Centered 16:9 slide with single-row floating Gemini Gaussian-blur pill dock, keyboard shortcuts (`ArrowLeft/Right`, `Space`, `Home`, `End`, `Escape`), Light/Dark toggle, and Overview mode.
- **Compact Viewports (`< 980px`)**: Pill dock adapts cleanly; directory drawer scales to `90vw`.
- **Print / PDF (`@media print`)**: Strips outer depth plane, floating dock, and drawer; locks exact `16in × 9in` per slide with `page-break-after: always` for deterministic 58-page PDF output with embedded `LXGWWenKaiGBScreen`.

## 9. Agent Prompt Guide

When regenerating figures or slides in this repository:
1. Source all light/dark hex tokens strictly from `colors.light` and `colors.dark` above (`#FAF9F6`, `#F0F4F9`, `#FFFFFF`, `#1A73E8`, `#0B57D0`, `#A8C7FA`, `#D3E3FD`, `#E3E5E8`, `#1F1F1F`).
2. Keep `scripts/extract_assets.py` (4 custom plots) and `scripts/build_presentation.py` (HTML/PDF/PPTX) visually synchronized.
3. Run `doc_audit.py audit-html` and inspect rendered PNGs of Cover, Divider, TOC, Split Figure, Code Split, and Live Dock before committing.
