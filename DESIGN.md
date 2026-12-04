---
version: 1.0
name: ucas-hias-parallel-computing-design-system
standard: VoltAgent/awesome-design-md + tech-orator v4
description: >-
  An editorial, hairline-precision academic design system for the UCAS HIAS
  Parallel Computing Final Project (OSDI '22 ROLLER paper reading). Combines
  quiet software-craft documentation (Linear-inspired hairline surfaces and
  Anthropic-inspired sans-lead-in into calligraphic serif prose) with a strict
  3-tier Tone-on-Tone monochromatic palette, Gaussian blur floating controls,
  matte SVG paper texture, and LXGW WenKai Chinese typography.

colors:
  navy_tone:
    deep: "#1F3A5F"
    deep_dark: "#142640"
    step_2: "#436387"
    mid: "#6E8CA8"
    step_4: "#A5BCCF"
    light: "#DCE6EE"
    paper: "#F4F7FA"
    canvas: "#FCFDFE"
    ink: "#182940"
    ink_sub: "#4A5D73"
    hairline: "rgba(31, 58, 95, 0.14)"
  forest_tone:
    deep: "#2E463B"
    deep_dark: "#1E3028"
    mid: "#748E72"
    sage: "#9CAF88"
    light: "#E6EBE0"
    paper: "#F3F6EF"
    canvas: "#FCFDFB"
    ink: "#1F3028"
    ink_sub: "#475E52"

typography:
  cjk_editorial: '"LXGW WenKai Screen", "LXGW WenKai", "PingFang SC", "Microsoft YaHei", serif'
  display_sans: '"Microsoft YaHei", "Segoe UI", -apple-system, sans-serif'
  math_serif: '"KaTeX_Main", "KaTeX_Math", "Latin Modern Roman", serif'
  monospace: '"Consolas", "KaTeX_Typewriter", monospace'
  scale:
    cover_title: { size: "42px", weight: 800, lineHeight: 1.18, tracking: "-0.4px" }
    slide_title: { size: "24px", weight: 800, lineHeight: 1.24, tracking: "-0.2px" }
    slab_title:  { size: "15.5px", weight: 700, lineHeight: 1.32, tracking: "0px" }
    body_prose:  { size: "13.8px", weight: 400, lineHeight: 1.54, tracking: "0.1px" }
    caption:     { size: "11.5px", weight: 400, lineHeight: 1.40, tracking: "0.1px" }
    report_body: { size: "10.6pt", weight: 400, lineHeight: 1.72, tracking: "0px" }

elevation:
  level_0_depth_plane: "64px grid + subtle 4.5% SVG fractalNoise matte grain"
  level_1_matte_slab: "1px hairline border + 3.5px left tone accent + grounded ambient shadow"
  level_2_blur_dock: "backdrop-filter: blur(22px), matte translucent 78% surface, zero glossy rims"
  level_neg_recessed: "milled inset shadow (--recess-inner-shadow) for progress tracks & segmented controls"
---

# DESIGN.md — UCAS HIAS Parallel Computing Academic Design System

## 1. Visual Theme & Atmosphere

- **Aesthetic Character**: Quiet, technical, publication-grade research craft. Every slide, chart, and report page reads like a carefully typeset systems-architecture seminar handout rather than a marketing deck or AI-generated template.
- **Material Language**: **Gaussian Blur + Matte Tactile Texture Hybrid** — localized `backdrop-filter: blur(22px–24px)` reserved exclusively for floating interactive chrome (bottom presentation dock and slide directory drawer), paired with crisp matte paper surfaces, hairline borders, and subtle SVG paper grain. **Liquid Glass is strictly banned.**
- **Editorial Rhythm**: Sans-serif claim titles and section labels lead calmly into **LXGW WenKai（霞鹜文楷）** serif/calligraphic body text and Computer Modern mathematical notation.

## 2. Color Palette & Semantic Roles

Strictly enforce a **3-Tier Tone-on-Tone Monochromatic Palette** (single hue, three luminance steps, zero competing cross-hue accents):

| Tier / Role | Deep Navy System (Default) | Ink Forest System (Interactive Alternate) | Functional Usage |
| :--- | :--- | :--- | :--- |
| **Deep Tier (Primary Ink)** | `#1F3A5F` (Dark cover `#142640`) | `#2E463B` (Dark cover `#1E3028`) | Slide titles, cover/divider backdrops, primary accents, `booktabs` outer rules |
| **Mid Tier (Secondary)** | `#6E8CA8` (Bridge `#436387`) | `#748E72` / `#9CAF88` | Running headers/footers, secondary slab borders, secondary chart series, links |
| **Light Tier (Surface Wash)** | `#DCE6EE` (Paper `#F4F7FA`) | `#E6EBE0` (Paper `#F3F6EF`) | Depth-plane canvas, hairline borders, matte slab fills, table header tints |
| **Body Ink & Canvas** | Ink `#182940` / Canvas `#FCFDFE` | Ink `#1F3028` / Canvas `#FCFDFB` | High-contrast readable prose (WCAG AA >= 7:1) |

- **Dark Mode Adaptation**: Preserve the exact same single hue while inverting luminance tiers (`#101A28` canvas, `#162436` slide surface, `#1D2E44` matte slabs, `#DCE6EE` display ink) with automatic `prefers-color-scheme` sync plus manual `localStorage` toggle.

## 3. Typography Rules

- **LaTeX Report (PDF / `.tex`)**: Preserve **LXGW WenKai Screen（霞鹜文楷）** as the primary CJK typeface, paired with **KaTeX Computer Modern** (`KaTeX_Main` / `KaTeX_Math`) for all mathematics and `Consolas` for inline code.
- **Presentation Deck (Interactive HTML & PDF)**: Crisp `Microsoft YaHei` / `Segoe UI` for display headings and table headers; **LXGW WenKai Screen** for Chinese prose and paper-reading commentary; `Consolas` with `font-variant-numeric: tabular-nums` for counters, indices, and code listings.
- **Native PPTX**: Universal `Microsoft YaHei` + `Segoe UI` + `Consolas` matching the identical size scale and `#1F3A5F` / `#6E8CA8` / `#DCE6EE` hierarchy.

## 4. Component Stylings

- **Editorial Slabs (`slab`)**: Matte `--surface-slab` background, `1px` `--border-subtle` hairline border, `3.5px` left solid accent rule (`--tone-deep` for primary block, `--tone-mid` for secondary blocks), sharp `2px–3px` corners (never bubbly SaaS cards).
- **Paper Excerpt Highlights (`.en-quote`)**: Subtle tinted inline block (`--quote-bg`, italic serif/sans) distinguishing authentic English excerpts from `osdi22-zhu_ROLLER.pdf` from Chinese analytical commentary.
- **Academic Three-Line Tables (`booktabs`)**: `2px` `--tone-deep` top/bottom rules, `1.2px` midrule beneath header, light `--tbl-head-bg` header tint, zero vertical gridlines.
- **Floating Control Dock & Drawer**: `backdrop-filter: blur(22px–24px)` over `--surface-blur`, single horizontal row on desktop (`>= 980px`), milled recessed progress track and segmented switches (`--recess-inner-shadow`).
- **Academic Callout Strip**: Matte paper footer strip with `4px` `--tone-mid` left rule and clickable monospace repository hyperlink (zero emojis).

## 5. Layout Principles

- **16:9 Slide Geometry (`16in × 9in` / `13.333in × 7.5in`)**: Consistent `4.8%` (`0.65in`) horizontal safe margins, quiet running header (`UCAS HIAS · Parallel Computing Final Project` left, section tag right), zero heavy solid top header bars.
- **Layout Diversity Across 58 Reading Slides**: Alternate purposefully among `cover`, `divider` (chapter transition), `toc` (3×3 module grid), `split_img` (left analytical slabs + right original paper figure), `full_img` (wide benchmark chart + dual synthesis slabs), `table` (`booktabs` comparison), `code_split` (matte code listing + line-by-line diagnosis), and `cards` (2/3/4 balanced slabs).
- **Whitespace Discipline**: Maintain generous padding around figures (`object-fit: contain`, zero aspect-ratio distortion) and avoid crowding text against card borders.

## 6. Depth & Elevation

1. **Level 0 — Depth Plane**: Fixed `64px × 64px` subtle coordinate grid + `4.5%` opacity SVG fractal-noise matte texture + quiet bottom-right watermark (`ROLLER · OSDI '22`).
2. **Level 1 — Matte Elevated Slide & Slabs**: Crisp `--shadow-card` grounding the 16:9 stage above the depth plane.
3. **Level 2 — Gaussian-Blur Floating Chrome**: Navigation dock and slide directory drawer float at `z-index: 30–40` with `backdrop-filter: blur(22px–24px)` and grounded `--shadow-float`.
4. **Level -1 — Milled Recessed Controls**: Progress track and segmented toggle wells use `--surface-recessed` + `--recess-inner-shadow` for unmistakable tactile affordance.

## 7. Do's and Don'ts

- **Do**: Keep every slide anchored to authentic `osdi22-zhu_ROLLER.pdf` excerpts, equations, and figures; pair each excerpt with analytical commentary and course/engineering links.
- **Do**: Use clickable hyperlinks (`https://github.com/fakerUNcode/ucas-hias-parallel-computing-final`) in Cover, Code Verification, Footer, and Closing slides, and in Report Title/Section 7.
- **Don't**: Never use Liquid Glass specular rims, neon cyan/teal/blue accents, Morandi cross-hue pinks/browns, emojis (`💡`, `▶`, `■`), or hyperbolic AI slogans ("降维打击", "核心王牌", "绝杀", "满分答卷").
- **Don't**: Never leak raw LaTeX (`$$`, `\frac`, `\gcd`) or raw Markdown (`**`) into PPTX or rendered PDFs.

## 8. Responsive & Print Behavior

- **Interactive Desktop (`>= 980px`)**: Centered 16:9 stage with single-row Gaussian-blur bottom dock, keyboard shortcuts (`ArrowLeft/Right`, `Space`, `Home`, `End`, `Escape`), and toggleable scrollable Overview mode.
- **Compact Viewports (`< 980px`)**: Dock wraps cleanly; drawer adapts to `90vw`.
- **Print / PDF (`@media print`)**: Automatically strips depth-plane chrome, dock, and drawer; locks exact `16in × 9in` per slide with `page-break-after: always` for 100% deterministic 58-page PDF output.

## 9. Agent Prompt Guide

When updating or regenerating any visual artifact in this repository:
1. Read `DESIGN.md` first and source all colors exclusively from `colors.navy_tone` (and `colors.forest_tone` for the alternate interactive theme).
2. Keep `scripts/extract_assets.py`, `scripts/build_presentation.py`, and `scripts/build_report.py` strictly synchronized with the token table above.
3. Validate interactive HTML with `doc_audit.py audit-html`, Markdown with `doc_audit.py audit-md --strict-jargon --strict-portability --check-depth`, and visually inspect rendered PDF pages before committing.
