# -*- coding: utf-8 -*-
"""
scripts/build_presentation.py
遵循项目 DESIGN.md（VoltAgent/awesome-design-md: Google Gemini 暖米白 + 柔天蓝微光 + 悬浮药丸
× 学术出版风 × Linear 发丝线精度 + 高斯模糊悬浮控制栏，严禁液态玻璃）：
输出：
1. deliverables/UCAS_HIAS_ROLLER_Presentation.html  (60 页离线自包含交互式演示文稿，通过 audit-html)
2. deliverables/UCAS_HIAS_ROLLER_Presentation.pdf   (60 页高清 PDF，本地霞鹜文楷嵌入)
3. deliverables/UCAS_HIAS_ROLLER_Presentation.pptx  (60 页原生可编辑逐节精读 PPTX)
"""

import os
import re
import sys
import html
import subprocess
from PIL import Image
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from slides_data import SLIDES, REPO_URL

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = r"D:\workspace\pc"
DELIV_DIR = os.path.join(BASE_DIR, "deliverables")
BUILD_DIR = os.path.join(BASE_DIR, "build")
VENDOR_WENKAI_CSS = os.path.join(BASE_DIR, ".cache", "vendor", "lxgw-wenkai", "package", "lxgwwenkaigbscreen.css")

os.makedirs(DELIV_DIR, exist_ok=True)
os.makedirs(BUILD_DIR, exist_ok=True)

# Gemini Warm Off-White + Soft Sky-Blue Glow × Linear Hairline Tokens (DESIGN.md)
C_WARM       = RGBColor(250, 249, 246)  # #FAF9F6 暖米白主画布
C_SHELL      = RGBColor(240, 244, 249)  # #F0F4F9 Gemini 冷暖壳底
C_WHITE      = RGBColor(255, 255, 255)  # #FFFFFF 纯白发丝线面板
C_BLUE       = RGBColor(26, 115, 232)   # #1A73E8 Gemini 主天蓝
C_DEEP       = RGBColor(11, 87, 208)    # #0B57D0 Gemini 深蓝锚点
C_SKY        = RGBColor(168, 199, 250)  # #A8C7FA 柔天蓝微光
C_WASH       = RGBColor(211, 227, 253)  # #D3E3FD 柔天蓝光晕边
C_TINT       = RGBColor(237, 244, 255)  # #EDF4FF 极浅天蓝胶囊底
C_HAIR       = RGBColor(227, 229, 232)  # #E3E5E8 Linear 1px 发丝线
C_INK        = RGBColor(31, 31, 31)     # #1F1F1F 深炭黑主文字
C_SUB        = RGBColor(68, 71, 70)     # #444746 次级正文
C_MUTED      = RGBColor(110, 114, 117)  # #6E7275 轻量辅助信息
C_CODE_BG    = RGBColor(244, 246, 250)  # #F4F6FA 代码面板底


def clean_text(s: str) -> str:
    s = s.replace("**", "")
    s = re.sub(r"`([^`]+)`", r"\1", s)
    return s


def add_picture_fit(slide, img_rel_path, box_left, box_top, box_w, box_h):
    abs_path = os.path.join(BASE_DIR, img_rel_path.replace("/", os.sep))
    if not os.path.exists(abs_path):
        print(f"  [WARN] Missing image: {abs_path}")
        return
    with Image.open(abs_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    box_ratio = box_w / box_h
    if ratio > box_ratio:
        w = box_w
        h = box_w / ratio
        left = box_left
        top = box_top + (box_h - h) / 2
    else:
        h = box_h
        w = box_h * ratio
        top = box_top
        left = box_left + (box_w - w) / 2
    slide.shapes.add_picture(abs_path, int(left), int(top), width=int(w), height=int(h))


def _set_bg(slide, color):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = color
    bg.line.fill.background()


def _add_sky_glow(slide, left, top, w, h, color=C_TINT):
    oval = slide.shapes.add_shape(MSO_SHAPE.OVAL, left, top, w, h)
    oval.fill.solid()
    oval.fill.fore_color.rgb = color
    oval.line.fill.background()


def _draw_header(slide, section, title, subtitle):
    # Warm off-white slide canvas
    _set_bg(slide, C_WARM)

    # Quiet Linear running header
    tb_l = slide.shapes.add_textbox(Inches(0.62), Inches(0.22), Inches(5.6), Inches(0.26))
    p_l = tb_l.text_frame.paragraphs[0]
    p_l.text = "UCAS HIAS · Parallel Computing Final Project"
    p_l.font.name = "Segoe UI"
    p_l.font.size = Pt(9.5)
    p_l.font.color.rgb = C_MUTED

    # Subtle Gemini sky-tinted section pill on top right
    pill_w = Inches(3.2)
    pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(13.333 - 0.62) - pill_w, Inches(0.18), pill_w, Inches(0.30))
    pill.adjustments[0] = 0.45
    pill.fill.solid()
    pill.fill.fore_color.rgb = C_TINT
    pill.line.color.rgb = C_WASH
    pill.line.width = Pt(0.6)
    tf_p = pill.text_frame
    tf_p.margin_left = tf_p.margin_right = Inches(0.10)
    tf_p.margin_top = tf_p.margin_bottom = Inches(0.02)
    tf_p.vertical_anchor = MSO_ANCHOR.MIDDLE
    pp = tf_p.paragraphs[0]
    pp.alignment = PP_ALIGN.CENTER
    pp.text = clean_text(section)
    pp.font.name = "Microsoft YaHei"
    pp.font.size = Pt(8.8)
    pp.font.bold = True
    pp.font.color.rgb = C_DEEP

    # Linear 1px hairline divider
    hr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.62), Inches(0.56), Inches(12.09), Inches(0.012))
    hr.fill.solid()
    hr.fill.fore_color.rgb = C_HAIR
    hr.line.fill.background()

    # Editorial negative-feeling crisp charcoal display title
    tb_t = slide.shapes.add_textbox(Inches(0.62), Inches(0.66), Inches(12.09), Inches(0.46))
    tb_t.text_frame.word_wrap = True
    pt = tb_t.text_frame.paragraphs[0]
    pt.text = clean_text(title)
    pt.font.name = "Microsoft YaHei"
    pt.font.size = Pt(18.5)
    pt.font.bold = True
    pt.font.color.rgb = C_INK

    if subtitle:
        tb_s = slide.shapes.add_textbox(Inches(0.62), Inches(1.13), Inches(12.09), Inches(0.34))
        tb_s.text_frame.word_wrap = True
        ps = tb_s.text_frame.paragraphs[0]
        ps.text = clean_text(subtitle)
        ps.font.name = "Microsoft YaHei"
        ps.font.size = Pt(10.6)
        ps.font.color.rgb = C_SUB


def _draw_footer(slide, slide_id, total):
    ln = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.62), Inches(7.04), Inches(12.09), Inches(0.012))
    ln.fill.solid()
    ln.fill.fore_color.rgb = C_HAIR
    ln.line.fill.background()

    tb_f = slide.shapes.add_textbox(Inches(0.62), Inches(7.10), Inches(9.5), Inches(0.28))
    pf = tb_f.text_frame.paragraphs[0]
    pf.text = "ROLLER (OSDI '22)  |  github.com/fakerUNcode/ucas-hias-parallel-computing-final"
    pf.font.name = "Segoe UI"
    pf.font.size = Pt(8.8)
    pf.font.color.rgb = C_MUTED

    tb_n = slide.shapes.add_textbox(Inches(11.35), Inches(7.10), Inches(1.36), Inches(0.28))
    pn = tb_n.text_frame.paragraphs[0]
    pn.alignment = PP_ALIGN.RIGHT
    pn.text = f"{slide_id:02d} / {total:02d}"
    pn.font.name = "Consolas"
    pn.font.size = Pt(9.2)
    pn.font.bold = True
    pn.font.color.rgb = C_BLUE


def _draw_callout(slide, callout_text, repo_url=None):
    if not callout_text and not repo_url:
        return
    # Gemini floating callout pill (#F0F4F9 with #D3E3FD soft sky border)
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.62), Inches(6.42), Inches(12.09), Inches(0.50))
    box.adjustments[0] = 0.28
    box.fill.solid()
    box.fill.fore_color.rgb = C_SHELL
    box.line.color.rgb = C_WASH
    box.line.width = Pt(0.85)

    # Small Gemini blue indicator dot
    dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(0.82), Inches(6.62), Inches(0.10), Inches(0.10))
    dot.fill.solid()
    dot.fill.fore_color.rgb = C_BLUE
    dot.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(1.02), Inches(6.45), Inches(11.52), Inches(0.44))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p = tf.paragraphs[0]
    if callout_text:
        r1 = p.add_run()
        r1.text = clean_text(callout_text)
        r1.font.name = "Microsoft YaHei"
        r1.font.size = Pt(9.8)
        r1.font.bold = True
        r1.font.color.rgb = C_INK
    if repo_url:
        r2 = p.add_run()
        r2.text = ("  " if callout_text else "") + repo_url
        r2.font.name = "Consolas"
        r2.font.size = Pt(9.6)
        r2.font.bold = True
        r2.font.underline = True
        r2.font.color.rgb = C_DEEP
        r2.hyperlink.address = repo_url


def _draw_excerpt_box(slide, x, y, w, h, tag, excerpt_text):
    """在原生 PPTX 中绘制与 HTML 一致的 Gemini 柔和壳底原文摘录块"""
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    box.adjustments[0] = 0.08
    box.fill.solid()
    box.fill.fore_color.rgb = C_SHELL
    box.line.color.rgb = C_WASH
    box.line.width = Pt(0.75)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x + Inches(0.06), y + Inches(0.08), Inches(0.045), h - Inches(0.16))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_BLUE
    bar.line.fill.background()

    tb = slide.shapes.add_textbox(x + Inches(0.18), y + Inches(0.05), w - Inches(0.28), h - Inches(0.10))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p0 = tf.paragraphs[0]
    p0.space_after = Pt(2)
    rt = p0.add_run()
    rt.text = tag or "ORIGINAL PAPER EXCERPT"
    rt.font.name = "Consolas"
    rt.font.size = Pt(7.8)
    rt.font.bold = True
    rt.font.color.rgb = C_DEEP

    p1 = tf.add_paragraph()
    p1.text = "“" + clean_text(excerpt_text) + "”"
    p1.font.name = "Segoe UI"
    p1.font.size = Pt(8.6 if len(excerpt_text) > 220 else 9.0)
    p1.font.italic = True
    p1.font.color.rgb = C_SUB


def _draw_hairline_card(slide, x, y, w, h, title, body, idx=None, font_sz=10.0, highlight=False):
    # Pure white Linear hairline surface with Gemini soft rounded corners (NO heavy 4px left stripe!)
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    card.adjustments[0] = 0.06
    card.fill.solid()
    card.fill.fore_color.rgb = C_WHITE
    card.line.color.rgb = C_WASH if highlight else C_HAIR
    card.line.width = Pt(0.95 if highlight else 0.75)

    tb = slide.shapes.add_textbox(x + Inches(0.20), y + Inches(0.11), w - Inches(0.38), h - Inches(0.20))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    p0 = tf.paragraphs[0]
    p0.space_after = Pt(4)
    if idx is not None:
        r_idx = p0.add_run()
        r_idx.text = f"{idx:02d}  "
        r_idx.font.name = "Consolas"
        r_idx.font.size = Pt(font_sz)
        r_idx.font.bold = True
        r_idx.font.color.rgb = C_BLUE
    r_t = p0.add_run()
    r_t.text = clean_text(title)
    r_t.font.name = "Microsoft YaHei"
    r_t.font.size = Pt(font_sz + 1.0)
    r_t.font.bold = True
    r_t.font.color.rgb = C_INK

    for line in clean_text(body).split("\n"):
        if not line.strip():
            continue
        p = tf.add_paragraph()
        p.text = line.strip()
        p.font.name = "Microsoft YaHei"
        p.font.size = Pt(font_sz)
        p.font.color.rgb = C_SUB
        p.space_after = Pt(2)


def build_pptx(out_pptx):
    total = len(SLIDES)
    print(f"正在生成 {total} 页 Gemini 暖米白 × Linear 发丝线原生 PPTX ...")
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    for s in SLIDES:
        slide = prs.slides.add_slide(blank)
        stype = s.get("type", "cards")

        if stype == "cover":
            # Lightweight Asymmetric Editorial Cover on Warm Off-White (#FAF9F6) + Soft Sky-Blue Glow
            _set_bg(slide, C_WARM)
            _add_sky_glow(slide, Inches(7.8), Inches(-1.6), Inches(7.2), Inches(5.6), C_TINT)
            _add_sky_glow(slide, Inches(9.4), Inches(-0.9), Inches(4.8), Inches(3.8), C_WASH)

            # Top left pill badge
            pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(0.82), Inches(4.35), Inches(0.36))
            pill.adjustments[0] = 0.5
            pill.fill.solid()
            pill.fill.fore_color.rgb = C_WHITE
            pill.line.color.rgb = C_WASH
            pill.line.width = Pt(0.85)
            tf_p = pill.text_frame
            tf_p.vertical_anchor = MSO_ANCHOR.MIDDLE
            p_sec = tf_p.paragraphs[0]
            p_sec.alignment = PP_ALIGN.CENTER
            p_sec.text = s["section"]
            p_sec.font.name = "Segoe UI"
            p_sec.font.size = Pt(10.5)
            p_sec.font.bold = True
            p_sec.font.color.rgb = C_DEEP

            # Asymmetric Left Editorial Title Zone (62% width)
            tb_t = slide.shapes.add_textbox(Inches(0.75), Inches(1.42), Inches(7.65), Inches(2.25))
            tb_t.text_frame.word_wrap = True
            p_t = tb_t.text_frame.paragraphs[0]
            p_t.text = clean_text(s["title"])
            p_t.font.name = "Microsoft YaHei"
            p_t.font.size = Pt(31 if s["id"] == 1 else 29)
            p_t.font.bold = True
            p_t.font.color.rgb = C_INK

            tb_sub = slide.shapes.add_textbox(Inches(0.75), Inches(3.78), Inches(7.55), Inches(0.95))
            tb_sub.text_frame.word_wrap = True
            p_sub = tb_sub.text_frame.paragraphs[0]
            p_sub.text = clean_text(s.get("subtitle", ""))
            p_sub.font.name = "Microsoft YaHei"
            p_sub.font.size = Pt(13.5)
            p_sub.font.color.rgb = C_SUB

            # Linear horizontal hairline
            hl = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.75), Inches(4.92), Inches(7.35), Inches(0.015))
            hl.fill.solid()
            hl.fill.fore_color.rgb = C_HAIR
            hl.line.fill.background()

            # Gemini Floating Prompt Pill for GitHub Repository Link
            if s.get("repo_url"):
                rp = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.75), Inches(5.30), Inches(7.55), Inches(0.78))
                rp.adjustments[0] = 0.45
                rp.fill.solid()
                rp.fill.fore_color.rgb = C_WHITE
                rp.line.color.rgb = C_SKY
                rp.line.width = Pt(1.1)

                dot = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1.02), Inches(5.60), Inches(0.16), Inches(0.16))
                dot.fill.solid()
                dot.fill.fore_color.rgb = C_BLUE
                dot.line.fill.background()

                tb_r = slide.shapes.add_textbox(Inches(1.30), Inches(5.34), Inches(6.85), Inches(0.70))
                tf_r = tb_r.text_frame
                tf_r.word_wrap = True
                tf_r.vertical_anchor = MSO_ANCHOR.MIDDLE
                pr0 = tf_r.paragraphs[0]
                r_lbl = pr0.add_run()
                r_lbl.text = "GitHub Repository  (Code, Report & Learning Guide)\n"
                r_lbl.font.name = "Segoe UI"
                r_lbl.font.size = Pt(9.2)
                r_lbl.font.bold = True
                r_lbl.font.color.rgb = C_MUTED
                r_lnk = pr0.add_run()
                r_lnk.text = s["repo_url"]
                r_lnk.font.name = "Consolas"
                r_lnk.font.size = Pt(10.5)
                r_lnk.font.bold = True
                r_lnk.font.underline = True
                r_lnk.font.color.rgb = C_DEEP
                r_lnk.hyperlink.address = s["repo_url"]

            # Asymmetric Right Vertical Hairline + Academic Colophon Card
            vl = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(8.68), Inches(0.85), Inches(0.015), Inches(5.85))
            vl.fill.solid()
            vl.fill.fore_color.rgb = C_HAIR
            vl.line.fill.background()

            colophon = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(8.98), Inches(1.42), Inches(3.68), Inches(4.66))
            colophon.adjustments[0] = 0.05
            colophon.fill.solid()
            colophon.fill.fore_color.rgb = C_WHITE
            colophon.line.color.rgb = C_HAIR
            colophon.line.width = Pt(0.8)

            tb_m = slide.shapes.add_textbox(Inches(9.22), Inches(1.62), Inches(3.22), Inches(4.28))
            tf_m = tb_m.text_frame
            tf_m.word_wrap = True
            for i, m in enumerate(s.get("meta", [])):
                p = tf_m.paragraphs[0] if i == 0 else tf_m.add_paragraph()
                p.space_after = Pt(11)
                clean_m = clean_text(m)
                if "：" in clean_m:
                    k, v = clean_m.split("：", 1)
                    rk = p.add_run()
                    rk.text = k + "\n"
                    rk.font.name = "Microsoft YaHei"
                    rk.font.size = Pt(8.8)
                    rk.font.bold = True
                    rk.font.color.rgb = C_BLUE
                    rv = p.add_run()
                    rv.text = v.strip()
                    rv.font.name = "Microsoft YaHei"
                    rv.font.size = Pt(9.4)
                    rv.font.color.rgb = C_SUB
                else:
                    p.text = clean_m
                    p.font.name = "Microsoft YaHei"
                    p.font.size = Pt(9.4)
                    p.font.color.rgb = C_SUB

        elif stype == "divider":
            # Airy Asymmetric Warm Off-White Chapter Divider + Soft Sky Glow
            _set_bg(slide, C_WARM)
            _add_sky_glow(slide, Inches(8.2), Inches(-1.2), Inches(6.6), Inches(5.2), C_TINT)
            _add_sky_glow(slide, Inches(9.6), Inches(-0.5), Inches(4.2), Inches(3.4), C_WASH)

            # Giant faint chapter index watermark
            mod_match = re.search(r"MODULE\s*(\d+)", s["section"])
            chap_num = mod_match.group(1) if mod_match else f"{s['id']:02d}"
            tb_big = slide.shapes.add_textbox(Inches(9.6), Inches(1.2), Inches(3.0), Inches(2.6))
            p_big = tb_big.text_frame.paragraphs[0]
            p_big.alignment = PP_ALIGN.RIGHT
            p_big.text = chap_num
            p_big.font.name = "Consolas"
            p_big.font.size = Pt(110)
            p_big.font.bold = True
            p_big.font.color.rgb = C_WASH

            pill = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.95), Inches(2.05), Inches(3.6), Inches(0.36))
            pill.adjustments[0] = 0.5
            pill.fill.solid()
            pill.fill.fore_color.rgb = C_TINT
            pill.line.color.rgb = C_WASH
            pill.line.width = Pt(0.8)
            tf_p = pill.text_frame
            tf_p.vertical_anchor = MSO_ANCHOR.MIDDLE
            p_s = tf_p.paragraphs[0]
            p_s.alignment = PP_ALIGN.CENTER
            p_s.text = s["section"]
            p_s.font.name = "Segoe UI"
            p_s.font.size = Pt(10.5)
            p_s.font.bold = True
            p_s.font.color.rgb = C_DEEP

            tb_t = slide.shapes.add_textbox(Inches(0.95), Inches(2.65), Inches(9.8), Inches(1.25))
            tb_t.text_frame.word_wrap = True
            p_t = tb_t.text_frame.paragraphs[0]
            p_t.text = clean_text(s["title"])
            p_t.font.name = "Microsoft YaHei"
            p_t.font.size = Pt(34)
            p_t.font.bold = True
            p_t.font.color.rgb = C_INK

            hr = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.95), Inches(4.02), Inches(2.2), Inches(0.03))
            hr.fill.solid()
            hr.fill.fore_color.rgb = C_BLUE
            hr.line.fill.background()

            tb_sub = slide.shapes.add_textbox(Inches(0.95), Inches(4.26), Inches(9.5), Inches(1.1))
            tb_sub.text_frame.word_wrap = True
            p_sub = tb_sub.text_frame.paragraphs[0]
            p_sub.text = clean_text(s.get("subtitle", ""))
            p_sub.font.name = "Microsoft YaHei"
            p_sub.font.size = Pt(14.5)
            p_sub.font.color.rgb = C_SUB

            _draw_footer(slide, s["id"], total)

        elif stype == "toc":
            _draw_header(slide, s["section"], s["title"], s.get("subtitle", ""))
            items = s.get("items", [])
            rows = 3 if len(items) > 6 else 2
            cw = Inches(3.86)
            ch = Inches(1.52) if rows == 3 else Inches(2.15)
            gx, gy = Inches(0.25), Inches(0.20) if rows == 3 else Inches(0.28)
            start_x, start_y = Inches(0.62), Inches(1.66)
            for idx, item in enumerate(items[:rows * 3]):
                c, r = idx % 3, idx // 3
                cx = start_x + c * (cw + gx)
                cy = start_y + r * (ch + gy)
                lines = item.split("\n", 1)
                _draw_hairline_card(slide, cx, cy, cw, ch, lines[0], lines[1] if len(lines) > 1 else "",
                                    idx=idx + 1, font_sz=9.4 if rows == 3 else 10.6, highlight=(r == 0))
            _draw_footer(slide, s["id"], total)

        elif stype == "split_img":
            _draw_header(slide, s["section"], s["title"], s.get("subtitle", ""))
            points = s.get("points", [])
            callout = s.get("callout", "")
            excerpt = s.get("excerpt", "")
            excerpt_tag = s.get("excerpt_tag", "ORIGINAL TEXT · OSDI '22")
            top_y = Inches(1.60)
            avail_h = Inches(4.68) if callout else Inches(5.22)
            left_w = Inches(6.62)
            right_x = Inches(7.44)
            right_w = Inches(5.27)

            cur_y = top_y
            rem_h = avail_h
            if excerpt:
                ex_h = Inches(1.08) if len(excerpt) <= 210 else Inches(1.24)
                _draw_excerpt_box(slide, Inches(0.62), cur_y, left_w, ex_h, excerpt_tag, excerpt)
                cur_y += ex_h + Inches(0.10)
                rem_h -= (ex_h + Inches(0.10))

            n = max(len(points), 1)
            gap = Inches(0.10)
            card_h = (rem_h - gap * (n - 1)) / n
            for i, pt in enumerate(points):
                cy = cur_y + i * (card_h + gap)
                _draw_hairline_card(slide, Inches(0.62), cy, left_w, card_h,
                                    pt["subtitle"], pt["body"], idx=i + 1,
                                    font_sz=8.8 if (excerpt and n >= 3) else (9.3 if n >= 3 else 9.9),
                                    highlight=(i == 0))

            img_panel = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, right_x, top_y, right_w, avail_h)
            img_panel.adjustments[0] = 0.04
            img_panel.fill.solid()
            img_panel.fill.fore_color.rgb = C_WHITE
            img_panel.line.color.rgb = C_HAIR
            img_panel.line.width = Pt(0.8)
            add_picture_fit(slide, s["img"], right_x + Inches(0.12), top_y + Inches(0.12), right_w - Inches(0.24), avail_h - Inches(0.64))

            tb_cap = slide.shapes.add_textbox(right_x + Inches(0.08), top_y + avail_h - Inches(0.46), right_w - Inches(0.16), Inches(0.40))
            tb_cap.text_frame.word_wrap = True
            pc = tb_cap.text_frame.paragraphs[0]
            pc.alignment = PP_ALIGN.CENTER
            pc.text = clean_text(s.get("img_caption", ""))
            pc.font.name = "Microsoft YaHei"
            pc.font.size = Pt(8.5)
            pc.font.color.rgb = C_MUTED

            _draw_callout(slide, callout, s.get("repo_url"))
            _draw_footer(slide, s["id"], total)

        elif stype == "full_img":
            _draw_header(slide, s["section"], s["title"], s.get("subtitle", ""))
            callout = s.get("callout", "")
            top_y = Inches(1.60)
            img_h = Inches(3.26) if callout else Inches(3.64)

            img_panel = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.62), top_y, Inches(12.09), img_h)
            img_panel.adjustments[0] = 0.04
            img_panel.fill.solid()
            img_panel.fill.fore_color.rgb = C_WHITE
            img_panel.line.color.rgb = C_HAIR
            img_panel.line.width = Pt(0.8)
            add_picture_fit(slide, s["img"], Inches(0.80), top_y + Inches(0.08), Inches(11.73), img_h - Inches(0.44))

            tb_cap = slide.shapes.add_textbox(Inches(0.80), top_y + img_h - Inches(0.32), Inches(11.73), Inches(0.28))
            pc = tb_cap.text_frame.paragraphs[0]
            pc.alignment = PP_ALIGN.CENTER
            pc.text = clean_text(s.get("img_caption", ""))
            pc.font.name = "Microsoft YaHei"
            pc.font.size = Pt(8.6)
            pc.font.color.rgb = C_MUTED

            points = s.get("points", [])
            pt_y = top_y + img_h + Inches(0.12)
            pt_h = Inches(1.30) if callout else Inches(1.48)
            if len(points) == 2:
                for i, pt in enumerate(points):
                    cx = Inches(0.62) + i * Inches(6.16)
                    _draw_hairline_card(slide, cx, pt_y, Inches(5.93), pt_h, pt["subtitle"], pt["body"],
                                        idx=i + 1, font_sz=9.1, highlight=(i == 0))
            elif len(points) == 1:
                _draw_hairline_card(slide, Inches(0.62), pt_y, Inches(12.09), pt_h, points[0]["subtitle"], points[0]["body"],
                                    idx=1, font_sz=9.6, highlight=True)

            _draw_callout(slide, callout, s.get("repo_url"))
            _draw_footer(slide, s["id"], total)

        elif stype == "table":
            _draw_header(slide, s["section"], s["title"], s.get("subtitle", ""))
            headers = s["headers"]
            rows = s["rows"]
            n_r, n_c = len(rows) + 1, len(headers)
            excerpt = s.get("excerpt", "")
            excerpt_tag = s.get("excerpt_tag", "ORIGINAL TEXT · OSDI '22")
            top_y = Inches(1.62)
            avail_h = Inches(4.64) if s.get("callout") else Inches(5.12)
            if excerpt:
                ex_h = Inches(0.88)
                _draw_excerpt_box(slide, Inches(0.62), top_y, Inches(12.09), ex_h, excerpt_tag, excerpt)
                top_y += ex_h + Inches(0.12)
                avail_h -= (ex_h + Inches(0.12))
            tbl_shape = slide.shapes.add_table(n_r, n_c, Inches(0.62), top_y, Inches(12.09), avail_h)
            tbl = tbl_shape.table
            for c_idx, h_txt in enumerate(headers):
                cell = tbl.cell(0, c_idx)
                cell.fill.solid()
                cell.fill.fore_color.rgb = C_SHELL
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = cell.text_frame.paragraphs[0]
                p.text = clean_text(h_txt)
                p.font.name = "Microsoft YaHei"
                p.font.size = Pt(9.8)
                p.font.bold = True
                p.font.color.rgb = C_DEEP
            for r_idx, r_data in enumerate(rows):
                bg = C_WHITE if r_idx % 2 == 0 else C_WARM
                for c_idx, val in enumerate(r_data):
                    cell = tbl.cell(r_idx + 1, c_idx)
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = bg
                    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    p = cell.text_frame.paragraphs[0]
                    p.text = clean_text(val)
                    p.font.name = "Microsoft YaHei"
                    p.font.size = Pt(8.9 if len(rows) >= 6 else 9.4)
                    p.font.bold = (c_idx == 0)
                    p.font.color.rgb = C_INK if c_idx == 0 else C_SUB
            _draw_callout(slide, s.get("callout", ""), s.get("repo_url"))
            _draw_footer(slide, s["id"], total)

        elif stype == "code_split":
            _draw_header(slide, s["section"], s["title"], s.get("subtitle", ""))
            top_y = Inches(1.62)
            avail_h = Inches(4.64)
            code_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.62), top_y, Inches(5.32), avail_h)
            code_box.adjustments[0] = 0.04
            code_box.fill.solid()
            code_box.fill.fore_color.rgb = C_CODE_BG
            code_box.line.color.rgb = C_HAIR
            code_box.line.width = Pt(0.85)

            tb_c = slide.shapes.add_textbox(Inches(0.80), top_y + Inches(0.14), Inches(4.96), avail_h - Inches(0.24))
            tf_c = tb_c.text_frame
            tf_c.word_wrap = True
            for i, ln_txt in enumerate(s.get("code", "").split("\n")):
                p = tf_c.paragraphs[0] if i == 0 else tf_c.add_paragraph()
                p.text = ln_txt
                p.font.name = "Consolas"
                p.font.size = Pt(9.0)
                p.font.color.rgb = C_INK

            points = s.get("points", [])
            n = max(len(points), 1)
            gap = Inches(0.12)
            ch = (avail_h - gap * (n - 1)) / n
            for i, pt in enumerate(points):
                cy = top_y + i * (ch + gap)
                _draw_hairline_card(slide, Inches(6.14), cy, Inches(6.57), ch, pt["subtitle"], pt["body"],
                                    idx=i + 1, font_sz=9.2, highlight=(i == 0))

            _draw_callout(slide, s.get("callout", ""), s.get("repo_url"))
            _draw_footer(slide, s["id"], total)

        else:  # cards
            _draw_header(slide, s["section"], s["title"], s.get("subtitle", ""))
            points = s.get("points", [])
            callout = s.get("callout", "")
            excerpt = s.get("excerpt", "")
            excerpt_tag = s.get("excerpt_tag", "ORIGINAL TEXT · OSDI '22")
            top_y = Inches(1.60)
            avail_h = Inches(4.68) if (callout or s.get("repo_url")) else Inches(5.22)

            if excerpt:
                ex_h = Inches(0.96) if len(excerpt) <= 260 else Inches(1.12)
                _draw_excerpt_box(slide, Inches(0.62), top_y, Inches(12.09), ex_h, excerpt_tag, excerpt)
                top_y += ex_h + Inches(0.12)
                avail_h -= (ex_h + Inches(0.12))

            if len(points) == 2:
                ch = (avail_h - Inches(0.14)) / 2
                for i, pt in enumerate(points):
                    cy = top_y + i * (ch + Inches(0.14))
                    _draw_hairline_card(slide, Inches(0.62), cy, Inches(12.09), ch, pt["subtitle"], pt["body"],
                                        idx=i + 1, font_sz=10.0 if excerpt else 10.5, highlight=(i == 0))
            elif len(points) == 3:
                ch = (avail_h - Inches(0.20)) / 3
                for i, pt in enumerate(points):
                    cy = top_y + i * (ch + Inches(0.10))
                    _draw_hairline_card(slide, Inches(0.62), cy, Inches(12.09), ch, pt["subtitle"], pt["body"],
                                        idx=i + 1, font_sz=9.3 if excerpt else 9.8, highlight=(i == 0))
            elif len(points) >= 4:
                cw = Inches(5.93)
                ch = (avail_h - Inches(0.14)) / 2
                for i, pt in enumerate(points[:4]):
                    c, r = i % 2, i // 2
                    cx = Inches(0.62) + c * Inches(6.16)
                    cy = top_y + r * (ch + Inches(0.14))
                    _draw_hairline_card(slide, cx, cy, cw, ch, pt["subtitle"], pt["body"],
                                        idx=i + 1, font_sz=9.1 if excerpt else 9.6, highlight=(i == 0))

            _draw_callout(slide, callout, s.get("repo_url"))
            _draw_footer(slide, s["id"], total)

    prs.save(out_pptx)
    print(f"PPTX 保存成功: {out_pptx} ({os.path.getsize(out_pptx):,} bytes)")


def format_html_text(txt: str) -> str:
    t = html.escape(clean_text(txt))
    # Highlight authentic English paper excerpts inside Gemini soft shell quote blocks
    t = re.sub(
        r"(?<![A-Za-z0-9_])&#x27;([A-Za-z][^&#\u4e00-\u9fff]{18,})&#x27;",
        r"<span class='en-quote'>“\1”</span>",
        t
    )
    t = t.replace("\n", "<br>")
    return t


SPARKLE_SVG = (
    '<svg class="gem-spark" viewBox="0 0 24 24" aria-hidden="true">'
    '<path d="M12 2.5C12.8 7.8 16.2 11.2 21.5 12C16.2 12.8 12.8 16.2 12 21.5'
    'C11.2 16.2 7.8 12.8 2.5 12C7.8 11.2 11.2 7.8 12 2.5Z" fill="currentColor"/>'
    '</svg>'
)


def build_interactive_html(out_html, asset_prefix="../", embed_local_wenkai=False):
    """
    生成遵循 DESIGN.md（Gemini 暖米白 + 柔天蓝微光 + 悬浮药丸 × 学术出版发丝线精度
    + 高斯模糊悬浮控制栏，严禁液态玻璃）且支持浅/深双主题与键盘导航的 58 页交互式 HTML。
    """
    total = len(SLIDES)
    wenkai_link = ""
    if embed_local_wenkai and os.path.exists(VENDOR_WENKAI_CSS):
        wenkai_uri = "file:///" + os.path.abspath(VENDOR_WENKAI_CSS).replace("\\", "/")
        wenkai_link = f'<link rel="stylesheet" href="{wenkai_uri}">'

    drawer_items = []
    for s in SLIDES:
        drawer_items.append(
            f'<button class="drawer-item" type="button" onclick="goSlide({s["id"] - 1})">'
            f'<span class="drawer-num">{s["id"]:02d}</span>'
            f'<span class="drawer-title">{html.escape(clean_text(s["title"]))}</span>'
            f'</button>'
        )

    slides_html = []
    for s in SLIDES:
        stype = s.get("type", "cards")
        sid = s["id"]
        sec = html.escape(clean_text(s["section"]))
        title = html.escape(clean_text(s["title"]))
        sub = html.escape(clean_text(s.get("subtitle", "")))
        callout = s.get("callout", "")
        repo_url = s.get("repo_url", "")

        if stype == "cover":
            meta_cards = []
            for m in s.get("meta", []):
                cm = clean_text(m)
                if "：" in cm:
                    k, v = cm.split("：", 1)
                    meta_cards.append(
                        f'<div class="colophon-row">'
                        f'<div class="colophon-key">{html.escape(k)}</div>'
                        f'<div class="colophon-val">{html.escape(v.strip())}</div>'
                        f'</div>'
                    )
                else:
                    meta_cards.append(f'<div class="colophon-row"><div class="colophon-val">{html.escape(cm)}</div></div>')
            repo_pill = (
                f'<a class="prompt-pill" href="{repo_url}" target="_blank" rel="noopener">'
                f'<span class="pill-icon">{SPARKLE_SVG}</span>'
                f'<span class="pill-copy">'
                f'<span class="pill-label">GitHub Repository · Code, Report &amp; Learning Guide</span>'
                f'<span class="pill-url">{repo_url}</span>'
                f'</span>'
                f'<span class="pill-arrow" aria-hidden="true">↗</span>'
                f'</a>'
            ) if repo_url else ""
            slides_html.append(f"""
<section class="slide slide-cover" data-idx="{sid - 1}">
  <div class="cover-glow" aria-hidden="true"></div>
  <div class="cover-grid">
    <div class="cover-main">
      <div class="cover-badge">{SPARKLE_SVG}<span>{sec}</span></div>
      <h1 class="cover-title">{title}</h1>
      <p class="cover-sub">{sub}</p>
      <div class="cover-rule"></div>
      {repo_pill}
    </div>
    <aside class="cover-colophon">
      <div class="colophon-head">PUBLICATION &amp; COURSE COLOPHON</div>
      {''.join(meta_cards)}
    </aside>
  </div>
  <div class="cover-foot">
    <span>UCAS HIAS · 2026 Autumn</span>
    <span class="slide-num-tab">{sid:02d} / {total:02d}</span>
  </div>
</section>""")
            continue

        if stype == "divider":
            mod_match = re.search(r"MODULE\s*(\d+)", s["section"])
            chap_num = mod_match.group(1) if mod_match else f"{sid:02d}"
            slides_html.append(f"""
<section class="slide slide-divider" data-idx="{sid - 1}">
  <div class="cover-glow" aria-hidden="true"></div>
  <div class="div-ghost" aria-hidden="true">{chap_num}</div>
  <div class="div-inner">
    <div class="cover-badge">{SPARKLE_SVG}<span>{sec}</span></div>
    <h1 class="div-title">{title}</h1>
    <div class="div-accent-rule"></div>
    <p class="div-sub">{sub}</p>
  </div>
  <div class="sl-foot">
    <span>UCAS HIAS · Parallel Computing Final Project</span>
    <span class="slide-num-tab">{sid:02d} / {total:02d}</span>
  </div>
</section>""")
            continue

        header_html = f"""
  <div class="top-meta">
    <span class="top-left">UCAS HIAS · Parallel Computing Final Project</span>
    <span class="top-pill">{sec}</span>
  </div>
  <div class="hdr-title-zone">
    <h2 class="sl-title">{title}</h2>
    {f'<p class="sl-sub">{sub}</p>' if sub else ''}
  </div>"""

        callout_html = ""
        if callout or repo_url:
            link_part = f' <a href="{repo_url}" target="_blank" rel="noopener">{repo_url}</a>' if repo_url else ""
            callout_html = (
                f'<div class="callout-pill">'
                f'<span class="callout-dot">{SPARKLE_SVG}</span>'
                f'<span class="callout-txt">{html.escape(clean_text(callout))}{link_part}</span>'
                f'</div>'
            )

        footer_html = f"""
  <div class="sl-foot">
    <span>ROLLER (OSDI '22) &nbsp;|&nbsp; <a href="{REPO_URL}" target="_blank" rel="noopener">github.com/fakerUNcode/ucas-hias-parallel-computing-final</a></span>
    <span class="slide-num-tab">{sid:02d} / {total:02d}</span>
  </div>"""

        excerpt = s.get("excerpt", "")
        excerpt_tag = html.escape(clean_text(s.get("excerpt_tag", "ORIGINAL TEXT · OSDI '22")))
        excerpt_html = (
            f'<div class="excerpt-box">'
            f'<div class="excerpt-tag">{excerpt_tag}</div>'
            f'<div class="excerpt-txt">“{html.escape(clean_text(excerpt))}”</div>'
            f'</div>'
        ) if excerpt else ""

        body_html = ""
        if stype == "toc":
            items = s.get("items", [])
            grid_cls = "toc-grid3" if len(items) > 6 else "toc-grid"
            cards = []
            for idx, item in enumerate(items):
                parts = item.split("\n", 1)
                t0 = html.escape(clean_text(parts[0]))
                b0 = html.escape(clean_text(parts[1])) if len(parts) > 1 else ""
                hi = " hi" if idx < 3 else ""
                cards.append(
                    f'<div class="h-card{hi}">'
                    f'<div class="card-head"><span class="idx-pill">{idx + 1:02d}</span><span class="card-t">{t0}</span></div>'
                    f'<div class="card-b">{b0}</div></div>'
                )
            body_html = f'<div class="{grid_cls}">{"".join(cards)}</div>'

        elif stype == "split_img":
            pts = s.get("points", [])
            compact = " compact" if (len(pts) >= 3 or (excerpt and len(pts) >= 2)) else ""
            cards = []
            for idx, pt in enumerate(pts):
                hi = " hi" if idx == 0 else ""
                cards.append(
                    f'<div class="h-card{hi}">'
                    f'<div class="card-head"><span class="idx-pill">{idx + 1:02d}</span>'
                    f'<span class="card-t">{html.escape(clean_text(pt["subtitle"]))}</span></div>'
                    f'<div class="card-b{compact}">{format_html_text(pt["body"])}</div></div>'
                )
            img_src = asset_prefix + s["img"]
            cap = html.escape(clean_text(s.get("img_caption", "")))
            body_html = f"""
<div class="split-wrap">
  <div class="cards-col">{excerpt_html}{''.join(cards)}</div>
  <div class="img-panel">
    <img src="{img_src}" alt="{cap}">
    <div class="img-cap">{cap}</div>
  </div>
</div>"""

        elif stype == "full_img":
            img_src = asset_prefix + s["img"]
            cap = html.escape(clean_text(s.get("img_caption", "")))
            pts = s.get("points", [])
            cards = []
            for idx, pt in enumerate(pts):
                hi = " hi" if idx == 0 else ""
                cards.append(
                    f'<div class="h-card{hi}">'
                    f'<div class="card-head"><span class="idx-pill">{idx + 1:02d}</span>'
                    f'<span class="card-t">{html.escape(clean_text(pt["subtitle"]))}</span></div>'
                    f'<div class="card-b compact">{format_html_text(pt["body"])}</div></div>'
                )
            pts_cls = "fullimg-pts single" if len(pts) == 1 else "fullimg-pts"
            body_html = f"""
<div class="fullimg-wrap">
  <div class="fullimg-box">
    <img src="{img_src}" alt="{cap}">
    <div class="img-cap">{cap}</div>
  </div>
  <div class="{pts_cls}">{''.join(cards)}</div>
</div>"""

        elif stype == "table":
            ths = "".join(f"<th>{html.escape(clean_text(h))}</th>" for h in s["headers"])
            trs = []
            for r in s["rows"]:
                tds = "".join(f"<td>{html.escape(clean_text(c))}</td>" for c in r)
                trs.append(f"<tr>{tds}</tr>")
            body_html = f'{excerpt_html}<div class="tbl-shell"><table class="tbl-book"><thead><tr>{ths}</tr></thead><tbody>{"".join(trs)}</tbody></table></div>'

        elif stype == "code_split":
            code_txt = html.escape(s.get("code", ""))
            pts = s.get("points", [])
            cards = []
            for idx, pt in enumerate(pts):
                hi = " hi" if idx == 0 else ""
                cards.append(
                    f'<div class="h-card{hi}">'
                    f'<div class="card-head"><span class="idx-pill">{idx + 1:02d}</span>'
                    f'<span class="card-t">{html.escape(clean_text(pt["subtitle"]))}</span></div>'
                    f'<div class="card-b compact">{format_html_text(pt["body"])}</div></div>'
                )
            body_html = f"""
<div class="code-wrap">
  <div class="code-shell">
    <div class="code-bar"><span class="code-lang">CUDA C++ · L05-02 P79–86</span></div>
    <pre class="code-box"><code>{code_txt}</code></pre>
  </div>
  <div class="cards-col">{''.join(cards)}</div>
</div>"""

        else:  # cards
            pts = s.get("points", [])
            grid_cls = "cards-grid2" if len(pts) >= 4 else "cards-col"
            compact = " compact" if (len(pts) >= 3 or (excerpt and len(pts) >= 2)) else ""
            cards = []
            for idx, pt in enumerate(pts):
                hi = " hi" if idx == 0 else ""
                cards.append(
                    f'<div class="h-card{hi}">'
                    f'<div class="card-head"><span class="idx-pill">{idx + 1:02d}</span>'
                    f'<span class="card-t">{html.escape(clean_text(pt["subtitle"]))}</span></div>'
                    f'<div class="card-b{compact}">{format_html_text(pt["body"])}</div></div>'
                )
            body_html = f'{excerpt_html}<div class="{grid_cls}">{"".join(cards)}</div>'

        slides_html.append(f"""
<section class="slide" data-idx="{sid - 1}">
  {header_html}
  <div class="sl-body">{body_html}</div>
  {callout_html}
  {footer_html}
</section>""")

    full_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="color-scheme" content="light dark">
<title>UCAS HIAS · ROLLER (OSDI '22) {total}-Slide Deep-Reading Deck</title>
{wenkai_link}
<script>
(function() {{
  try {{
    var savedTheme = localStorage.getItem('ucas_roller_theme');
    if (savedTheme === 'dark' || savedTheme === 'light') {{
      document.documentElement.setAttribute('data-theme', savedTheme);
    }} else if (window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches) {{
      document.documentElement.setAttribute('data-theme', 'dark');
    }}
  }} catch (e) {{}}
}})();
</script>
<style>
  :root {{
    color-scheme: light dark;
    /* Gemini Warm Off-White + Soft Sky-Blue Glow × Linear Hairline */
    --bg-warm: #FAF9F6;
    --bg-shell: #F0F4F9;
    --bg-stage: #F4F5F7;
    --bg-grid-line: rgba(26, 115, 232, 0.04);
    --bg-watermark: rgba(31, 31, 31, 0.032);

    --surface-card: #FFFFFF;
    --surface-elevated: #FFFFFF;
    --surface-blur: rgba(255, 255, 255, 0.82);
    --surface-recessed: #E9EFF8;

    --accent-primary: #1A73E8;
    --accent-deep: #0B57D0;
    --accent-sky: #A8C7FA;
    --accent-wash: #D3E3FD;
    --accent-tint: #EDF4FF;

    --border-hairline: #E3E5E8;
    --border-sky: rgba(26, 115, 232, 0.24);
    --text-main: #1F1F1F;
    --text-sub: #444746;
    --text-muted: #6E7275;
    --code-bg: #F4F6FA;
    --quote-bg: #F0F4F9;

    --shadow-card: 0 12px 34px -16px rgba(15, 23, 42, 0.12), 0 1px 3px rgba(15, 23, 42, 0.05);
    --shadow-pill: 0 12px 32px -10px rgba(26, 115, 232, 0.18), 0 2px 6px rgba(15, 23, 42, 0.05), 0 0 0 1px rgba(168, 199, 250, 0.48);
    --shadow-float: 0 16px 40px -12px rgba(26, 115, 232, 0.20), 0 2px 8px rgba(15, 23, 42, 0.06);
    --recess-inner-shadow:
      inset 1.5px 2px 6px rgba(15, 23, 42, 0.09),
      inset -1px -1px 2px rgba(255, 255, 255, 0.85);
    --ease-spring: cubic-bezier(0.34, 1.56, 0.64, 1);
  }}

  @media (prefers-color-scheme: dark) {{
    :root:not([data-theme="light"]) {{
      --bg-warm: #131314;
      --bg-shell: #1E1F20;
      --bg-stage: #0D0E10;
      --bg-grid-line: rgba(168, 199, 250, 0.04);
      --bg-watermark: rgba(227, 227, 227, 0.03);
      --surface-card: #1E1F20;
      --surface-elevated: #282A2C;
      --surface-blur: rgba(30, 31, 32, 0.84);
      --surface-recessed: #131314;
      --accent-primary: #8AB4F8;
      --accent-deep: #A8C7FA;
      --accent-sky: #669DF6;
      --accent-wash: rgba(138, 180, 248, 0.22);
      --accent-tint: rgba(138, 180, 248, 0.14);
      --border-hairline: rgba(227, 227, 227, 0.12);
      --border-sky: rgba(138, 180, 248, 0.30);
      --text-main: #E3E3E3;
      --text-sub: #C4C7C5;
      --text-muted: #9AA0A6;
      --code-bg: #18191B;
      --quote-bg: #25272A;
      --shadow-card: 0 18px 44px -14px rgba(0, 0, 0, 0.65), 0 1px 4px rgba(0, 0, 0, 0.4);
      --shadow-pill: 0 14px 36px -10px rgba(0, 0, 0, 0.65), 0 0 0 1px rgba(138, 180, 248, 0.26);
      --shadow-float: 0 18px 44px -12px rgba(0, 0, 0, 0.72), 0 0 0 1px rgba(138, 180, 248, 0.20);
      --recess-inner-shadow: inset 2px 3px 8px rgba(0, 0, 0, 0.65), inset -1px -1px 2px rgba(255, 255, 255, 0.05);
    }}
  }}

  [data-theme="dark"] {{
    --bg-warm: #131314;
    --bg-shell: #1E1F20;
    --bg-stage: #0D0E10;
    --bg-grid-line: rgba(168, 199, 250, 0.04);
    --bg-watermark: rgba(227, 227, 227, 0.03);
    --surface-card: #1E1F20;
    --surface-elevated: #282A2C;
    --surface-blur: rgba(30, 31, 32, 0.84);
    --surface-recessed: #131314;
    --accent-primary: #8AB4F8;
    --accent-deep: #A8C7FA;
    --accent-sky: #669DF6;
    --accent-wash: rgba(138, 180, 248, 0.22);
    --accent-tint: rgba(138, 180, 248, 0.14);
    --border-hairline: rgba(227, 227, 227, 0.12);
    --border-sky: rgba(138, 180, 248, 0.30);
    --text-main: #E3E3E3;
    --text-sub: #C4C7C5;
    --text-muted: #9AA0A6;
    --code-bg: #18191B;
    --quote-bg: #25272A;
    --shadow-card: 0 18px 44px -14px rgba(0, 0, 0, 0.65), 0 1px 4px rgba(0, 0, 0, 0.4);
    --shadow-pill: 0 14px 36px -10px rgba(0, 0, 0, 0.65), 0 0 0 1px rgba(138, 180, 248, 0.26);
    --shadow-float: 0 18px 44px -12px rgba(0, 0, 0, 0.72), 0 0 0 1px rgba(138, 180, 248, 0.20);
    --recess-inner-shadow: inset 2px 3px 8px rgba(0, 0, 0, 0.65), inset -1px -1px 2px rgba(255, 255, 255, 0.05);
  }}

  * {{ box-sizing: border-box; }}
  html, body {{
    margin: 0; padding: 0; height: 100%;
    font-family: "LXGW WenKai Screen", "LXGW WenKai", "PingFang SC", "Microsoft YaHei", serif;
    color: var(--text-main);
    background: var(--bg-stage);
    -webkit-font-smoothing: antialiased;
  }}

  /* ===== Level 0: Warm Off-White Depth Plane + Subtle Sky-Blue Glow + Matte Paper Grain ===== */
  .depth-plane {{
    position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden;
    background-color: var(--bg-stage);
    background-image:
      radial-gradient(ellipse 64% 48% at 84% 12%, rgba(168, 199, 250, 0.24) 0%, rgba(211, 227, 253, 0.08) 46%, transparent 76%),
      linear-gradient(to right, var(--bg-grid-line) 1px, transparent 1px),
      linear-gradient(to bottom, var(--bg-grid-line) 1px, transparent 1px);
    background-size: 100% 100%, 64px 64px, 64px 64px;
  }}
  .depth-grain {{ position: absolute; inset: 0; width: 100%; height: 100%; opacity: 0.032; }}
  .depth-watermark {{
    position: absolute; right: 2.5vw; bottom: 84px;
    font-family: Consolas, monospace; font-size: clamp(32px, 5vw, 68px);
    font-weight: 700; letter-spacing: 5px; color: var(--bg-watermark); user-select: none;
  }}

  /* ===== Stage & Slide Geometry ===== */
  .deck-stage {{
    position: relative; z-index: 2; min-height: 100vh;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    padding: 20px 24px 92px 24px;
  }}
  body.overview-mode .deck-stage {{ justify-content: flex-start; gap: 26px; padding-top: 26px; }}

  .slide {{
    width: min(94vw, 1460px); aspect-ratio: 16 / 9;
    background: var(--bg-warm);
    border: 1px solid var(--border-hairline);
    border-radius: 16px;
    box-shadow: var(--shadow-card);
    position: relative; display: none; flex-direction: column; overflow: hidden;
  }}
  .slide.active {{ display: flex; }}
  body.overview-mode .slide {{ display: flex; width: min(90vw, 1180px); }}

  /* ===== Asymmetric Editorial Cover (Gemini Warm Off-White + Soft Sky Glow) ===== */
  .slide-cover {{
    background: var(--bg-warm);
    padding: 4.8% 5.2% 3.2% 5.2%;
    justify-content: space-between;
  }}
  .cover-glow {{
    position: absolute; top: -18%; right: -8%; width: 58%; height: 68%;
    pointer-events: none; z-index: 0;
    background: radial-gradient(ellipse at center, rgba(168, 199, 250, 0.34) 0%, rgba(211, 227, 253, 0.14) 48%, transparent 74%);
  }}
  [data-theme="dark"] .cover-glow {{
    background: radial-gradient(ellipse at center, rgba(138, 180, 248, 0.18) 0%, rgba(26, 115, 232, 0.06) 48%, transparent 74%);
  }}
  .cover-grid {{
    position: relative; z-index: 1; flex: 1;
    display: grid; grid-template-columns: 1.72fr 1fr; gap: 4.5%; align-items: center;
  }}
  .cover-main {{ display: flex; flex-direction: column; justify-content: center; }}
  .cover-badge {{
    display: inline-flex; align-items: center; gap: 7px; width: fit-content;
    padding: 5px 14px; border-radius: 9999px;
    background: var(--surface-card); border: 1px solid var(--accent-wash);
    color: var(--accent-deep); font-family: "Segoe UI", sans-serif;
    font-size: 12.5px; font-weight: 600; letter-spacing: 0.2px;
    box-shadow: 0 2px 10px -4px rgba(26, 115, 232, 0.16);
    margin-bottom: 18px;
  }}
  .gem-spark {{ width: 14px; height: 14px; color: var(--accent-primary); flex-shrink: 0; }}
  .cover-title {{
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    font-size: clamp(26px, 3.1vw, 43px); font-weight: 700;
    letter-spacing: -0.7px; line-height: 1.15; color: var(--text-main);
    margin: 0 0 16px 0;
  }}
  .cover-sub {{
    font-size: clamp(14px, 1.32vw, 19px); color: var(--text-sub);
    line-height: 1.52; margin: 0 0 22px 0;
  }}
  .cover-rule {{ width: 100%; height: 1px; background: var(--border-hairline); margin-bottom: 22px; }}

  /* Gemini Floating Prompt Pill for GitHub Repo */
  .prompt-pill {{
    display: flex; align-items: center; gap: 12px; text-decoration: none;
    background: var(--surface-card); border: 1px solid var(--accent-sky);
    border-radius: 9999px; padding: 11px 20px;
    box-shadow: var(--shadow-pill);
    transition: transform 0.18s var(--ease-spring), border-color 0.18s ease;
  }}
  .prompt-pill:hover {{ transform: translateY(-2px); border-color: var(--accent-primary); }}
  .pill-icon {{
    width: 30px; height: 30px; border-radius: 50%;
    background: var(--accent-tint); display: flex; align-items: center; justify-content: center;
    flex-shrink: 0;
  }}
  .pill-copy {{ display: flex; flex-direction: column; gap: 2px; min-width: 0; flex: 1; }}
  .pill-label {{ font-family: "Segoe UI", sans-serif; font-size: 11px; font-weight: 600; color: var(--text-muted); }}
  .pill-url {{
    font-family: Consolas, monospace; font-size: 12.8px; font-weight: 700;
    color: var(--accent-deep); text-decoration: underline; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  }}
  .pill-arrow {{ font-family: "Segoe UI", sans-serif; font-size: 16px; color: var(--accent-primary); font-weight: 700; }}

  /* Asymmetric Right Academic Colophon */
  .cover-colophon {{
    border-left: 1px solid var(--border-hairline);
    padding-left: 7%; display: flex; flex-direction: column; gap: 13px;
  }}
  .colophon-head {{
    font-family: Consolas, monospace; font-size: 10.8px; font-weight: 700;
    letter-spacing: 1.2px; color: var(--text-muted);
    padding-bottom: 8px; border-bottom: 1px solid var(--border-hairline);
  }}
  .colophon-row {{ display: flex; flex-direction: column; gap: 3px; }}
  .colophon-key {{ font-family: "Segoe UI", "Microsoft YaHei", sans-serif; font-size: 11.2px; font-weight: 700; color: var(--accent-primary); }}
  .colophon-val {{ font-size: 12.6px; line-height: 1.48; color: var(--text-sub); }}
  .cover-foot {{
    position: relative; z-index: 1; padding-top: 10px; border-top: 1px solid var(--border-hairline);
    display: flex; justify-content: space-between; align-items: center;
    font-family: "Segoe UI", sans-serif; font-size: 11.5px; color: var(--text-muted);
  }}

  /* ===== Airy Chapter Divider Slide ===== */
  .slide-divider {{ background: var(--bg-warm); justify-content: space-between; }}
  .div-ghost {{
    position: absolute; top: 8%; right: 5.5%; z-index: 0; pointer-events: none;
    font-family: Consolas, monospace; font-size: clamp(96px, 11vw, 156px);
    font-weight: 700; color: var(--accent-wash); opacity: 0.72; line-height: 1;
  }}
  .div-inner {{
    position: relative; z-index: 1; flex: 1; padding: 0 7.5%;
    display: flex; flex-direction: column; justify-content: center; max-width: 82%;
  }}
  .div-title {{
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    font-size: clamp(28px, 3.1vw, 44px); font-weight: 700;
    letter-spacing: -0.6px; color: var(--text-main); margin: 0 0 18px 0; line-height: 1.18;
  }}
  .div-accent-rule {{ width: 92px; height: 3px; border-radius: 99px; background: var(--accent-primary); margin-bottom: 18px; }}
  .div-sub {{ font-size: clamp(15px, 1.45vw, 20px); color: var(--text-sub); line-height: 1.52; margin: 0; }}

  /* ===== Standard Content Slide Chrome (Linear Hairline) ===== */
  .top-meta {{
    display: flex; justify-content: space-between; align-items: center;
    padding: 11px 4.6% 7px 4.6%; border-bottom: 1px solid var(--border-hairline);
    font-size: 12px;
  }}
  .top-left {{ color: var(--text-muted); font-family: "Segoe UI", sans-serif; font-weight: 500; }}
  .top-pill {{
    background: var(--accent-tint); border: 1px solid var(--accent-wash);
    color: var(--accent-deep); border-radius: 9999px; padding: 2px 11px;
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif; font-size: 11.2px; font-weight: 700;
  }}

  .hdr-title-zone {{ padding: 10px 4.6% 6px 4.6%; }}
  .sl-title {{
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    font-size: clamp(18px, 1.72vw, 23.5px); font-weight: 700;
    letter-spacing: -0.35px; color: var(--text-main); margin: 0 0 3px 0; line-height: 1.24;
  }}
  .sl-sub {{ font-size: clamp(12px, 0.98vw, 14px); color: var(--text-sub); margin: 0; }}

  .sl-body {{ flex: 1; padding: 6px 4.6%; display: flex; flex-direction: column; gap: 10px; overflow: hidden; }}
  .sl-foot {{
    height: 34px; border-top: 1px solid var(--border-hairline); margin: 0 4.6%;
    display: flex; justify-content: space-between; align-items: center;
    font-family: "Segoe UI", sans-serif; font-size: 11.2px; color: var(--text-muted);
  }}
  .sl-foot a {{ color: var(--text-muted); text-decoration: none; }}
  .sl-foot a:hover {{ color: var(--accent-primary); text-decoration: underline; }}
  .slide-num-tab {{ font-family: Consolas, monospace; font-variant-numeric: tabular-nums; font-weight: 700; color: var(--accent-primary); }}

  /* Gemini Floating Callout Pill */
  .callout-pill {{
    margin: 2px 4.6% 7px 4.6%; display: flex; align-items: center; gap: 9px;
    background: var(--bg-shell); border: 1px solid var(--accent-wash);
    border-radius: 12px; padding: 7px 14px;
    font-size: 12.8px; color: var(--text-main); font-weight: 600;
  }}
  .callout-dot {{ display: inline-flex; align-items: center; color: var(--accent-primary); flex-shrink: 0; }}
  .callout-txt a {{ color: var(--accent-deep); font-family: Consolas, monospace; text-decoration: underline; margin-left: 8px; }}

  /* First-Class Original Paper Excerpt Box (Gemini Soft Shell + Sky Hairline) */
  .excerpt-box {{
    background: var(--bg-shell);
    border: 1px solid var(--accent-wash);
    border-left: 3px solid var(--accent-primary);
    border-radius: 10px;
    padding: 8px 14px;
    flex-shrink: 0;
  }}
  .excerpt-tag {{
    font-family: Consolas, monospace;
    font-size: 10.2px;
    font-weight: 700;
    letter-spacing: 0.6px;
    color: var(--accent-deep);
    margin-bottom: 3px;
    text-transform: uppercase;
  }}
  .excerpt-txt {{
    font-family: Georgia, "Segoe UI", serif;
    font-style: italic;
    font-size: 12.1px;
    line-height: 1.44;
    color: var(--text-sub);
  }}

  /* ===== Hairline De-Boxed Content Cards ===== */
  .cards-col {{ display: flex; flex-direction: column; gap: 8px; flex: 1; min-height: 0; }}
  .cards-grid2 {{ display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 10px; flex: 1; min-height: 0; }}
  .h-card {{
    background: var(--surface-card);
    border: 1px solid var(--border-hairline);
    border-radius: 12px;
    padding: 9px 15px;
    display: flex; flex-direction: column; justify-content: center;
    flex: 1; min-height: 0; overflow: hidden;
    box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03);
  }}
  .h-card.hi {{ border-color: var(--accent-wash); }}
  .card-head {{ display: flex; align-items: baseline; gap: 8px; margin-bottom: 3px; }}
  .idx-pill {{
    font-family: Consolas, monospace; font-variant-numeric: tabular-nums;
    font-size: 10.8px; font-weight: 700; color: var(--accent-deep);
    background: var(--accent-tint); padding: 1px 6px; border-radius: 6px; flex-shrink: 0;
  }}
  .card-t {{
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    font-size: 14.2px; font-weight: 700; letter-spacing: -0.1px; color: var(--text-main);
  }}
  .card-b {{ font-size: 13.0px; color: var(--text-sub); line-height: 1.48; }}
  .card-b.compact {{ font-size: 12.1px; line-height: 1.42; }}
  .en-quote {{
    display: inline-block; margin: 2px 0;
    font-style: italic; color: var(--text-sub);
    background: var(--quote-bg); border-left: 2px solid var(--accent-sky);
    padding: 2px 8px; border-radius: 4px;
  }}

  /* Balanced 56:44 Split Figure Panels (Text + Verbatim Quote & Figure Coexist Equally) */
  .split-wrap {{ display: grid; grid-template-columns: 1.14fr 0.86fr; gap: 13px; flex: 1; min-height: 0; align-items: stretch; }}
  .img-panel {{
    background: #FFFFFF; border: 1px solid var(--border-hairline); border-radius: 14px;
    padding: 10px; display: flex; flex-direction: column; align-items: center; justify-content: center; overflow: hidden; min-height: 0;
  }}
  .img-panel img {{ max-width: 100%; max-height: 85%; object-fit: contain; }}
  .img-cap {{ font-size: 11.2px; color: #5F6368; margin-top: 6px; text-align: center; line-height: 1.35; }}

  .fullimg-wrap {{ display: flex; flex-direction: column; gap: 9px; height: 100%; }}
  .fullimg-box {{
    background: #FFFFFF; border: 1px solid var(--border-hairline); border-radius: 14px;
    padding: 8px; height: 64%; display: flex; flex-direction: column; align-items: center; justify-content: center; overflow: hidden;
  }}
  .fullimg-box img {{ max-width: 100%; max-height: 88%; object-fit: contain; }}
  .fullimg-pts {{ display: grid; grid-template-columns: 1fr 1fr; gap: 11px; flex: 1; }}
  .fullimg-pts.single {{ grid-template-columns: 1fr; }}

  /* Booktabs Table */
  .tbl-shell {{
    background: var(--surface-card); border: 1px solid var(--border-hairline);
    border-radius: 14px; padding: 10px 14px; overflow: hidden;
  }}
  .tbl-book {{ width: 100%; border-collapse: collapse; font-size: 12.8px; border-top: 1.8px solid var(--text-main); border-bottom: 1.8px solid var(--text-main); }}
  .tbl-book th {{
    background: var(--bg-shell); color: var(--accent-deep);
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif; font-weight: 700;
    padding: 8.5px 10px; text-align: left; border-bottom: 1px solid var(--accent-sky);
  }}
  .tbl-book td {{ padding: 8px 10px; border-bottom: 0.6px solid var(--border-hairline); color: var(--text-sub); line-height: 1.42; }}
  .tbl-book tr:nth-child(even) td {{ background: var(--bg-warm); }}
  .tbl-book td:first-child {{ font-weight: 700; color: var(--text-main); }}

  /* TOC & Code Split */
  .toc-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); grid-template-rows: repeat(2, 1fr); gap: 13px; height: 100%; padding: 6px 0; }}
  .toc-grid3 {{ display: grid; grid-template-columns: repeat(3, 1fr); grid-template-rows: repeat(3, 1fr); gap: 11px; height: 100%; padding: 3px 0; }}
  .code-wrap {{ display: grid; grid-template-columns: 0.88fr 1.12fr; gap: 13px; height: 100%; }}
  .code-shell {{
    background: var(--code-bg); border: 1px solid var(--border-hairline);
    border-radius: 14px; overflow: hidden; display: flex; flex-direction: column;
  }}
  .code-bar {{
    padding: 7px 14px; background: var(--bg-shell); border-bottom: 1px solid var(--border-hairline);
    font-family: Consolas, monospace; font-size: 11px; font-weight: 700; color: var(--accent-deep);
  }}
  .code-box {{
    color: var(--text-main); padding: 12px 14px; font-family: Consolas, monospace;
    font-size: 12px; line-height: 1.48; white-space: pre-wrap; overflow: hidden; margin: 0; flex: 1;
  }}

  /* ===== Level 2: Gemini Gaussian-Blur Floating Pill Dock + Milled Recessed Controls ===== */
  .control-dock {{
    position: fixed; bottom: 16px; left: 50%; transform: translateX(-50%);
    z-index: 30; display: flex; align-items: center; gap: 9px;
    padding: 7px 15px; border-radius: 9999px;
    background: var(--surface-blur);
    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
    border: 1px solid var(--border-sky);
    box-shadow: var(--shadow-pill);
    width: max-content; max-width: 96vw; flex-wrap: nowrap; justify-content: center;
  }}
  @media (max-width: 980px) {{
    .control-dock {{ flex-wrap: wrap; border-radius: 20px; width: auto; }}
  }}
  .dock-btn {{
    border: 1px solid var(--border-hairline); background: var(--surface-elevated);
    color: var(--text-main); border-radius: 9999px; padding: 5px 12px;
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    font-size: 12px; font-weight: 600; cursor: pointer; white-space: nowrap; flex-shrink: 0;
    transition: transform 0.16s var(--ease-spring), border-color 0.16s ease, box-shadow 0.16s ease;
  }}
  .dock-btn:hover {{ transform: translateY(-1.5px); border-color: var(--accent-sky); }}
  .dock-btn:active {{ transform: translateY(1px) scale(0.98); box-shadow: var(--recess-inner-shadow); }}
  .dock-counter {{
    font-family: Consolas, monospace; font-variant-numeric: tabular-nums;
    font-size: 12px; font-weight: 700; color: var(--accent-deep); min-width: 56px; text-align: center;
    white-space: nowrap; flex-shrink: 0;
  }}

  /* Milled Recessed Track & Segmented Well (Level -1) */
  .recessed-track {{
    width: 116px; height: 8px; border-radius: 9999px; flex-shrink: 0;
    background: var(--surface-recessed);
    box-shadow: var(--recess-inner-shadow);
    cursor: pointer; position: relative; overflow: hidden;
  }}
  .recessed-fill {{
    height: 100%; width: 2%; background: linear-gradient(90deg, var(--accent-sky), var(--accent-primary));
    border-radius: 9999px; transition: width 0.22s ease;
  }}
  .segmented-well {{
    display: inline-flex; padding: 3px; border-radius: 9999px; gap: 3px; flex-shrink: 0;
    background: var(--surface-recessed);
    box-shadow: var(--recess-inner-shadow);
  }}
  .seg-btn {{
    border: none; background: transparent; color: var(--text-sub);
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    font-size: 11.8px; font-weight: 600; padding: 4px 11px; border-radius: 9999px;
    white-space: nowrap; flex-shrink: 0;
    cursor: pointer; transition: background 0.16s ease, color 0.16s ease;
  }}
  .seg-btn.active {{
    background: var(--surface-elevated); color: var(--accent-deep);
    box-shadow: 0 1px 3px rgba(15, 23, 42, 0.12);
  }}

  /* Gaussian Blur Slide Directory Drawer */
  .slide-drawer {{
    position: fixed; top: 18px; right: 18px; bottom: 84px; width: 350px; max-width: 90vw;
    z-index: 40; border-radius: 18px; padding: 14px;
    background: var(--surface-blur);
    backdrop-filter: blur(24px);
    -webkit-backdrop-filter: blur(24px);
    border: 1px solid var(--border-sky);
    box-shadow: var(--shadow-float);
    display: none; flex-direction: column; gap: 8px;
  }}
  .slide-drawer.open {{ display: flex; }}
  .drawer-head {{
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 8px; border-bottom: 1px solid var(--border-hairline);
    font-family: "Segoe UI", "Microsoft YaHei", sans-serif;
    font-weight: 700; font-size: 13.5px; color: var(--text-main);
  }}
  .drawer-list {{ overflow-y: auto; display: flex; flex-direction: column; gap: 4px; }}
  .drawer-item {{
    display: flex; align-items: center; gap: 8px; text-align: left;
    border: 1px solid transparent; background: transparent; color: var(--text-sub);
    padding: 6px 9px; border-radius: 10px; cursor: pointer; font-size: 12px;
  }}
  .drawer-item:hover, .drawer-item.active {{
    background: var(--accent-tint); border-color: var(--accent-wash); color: var(--accent-deep);
  }}
  .drawer-num {{ font-family: Consolas, monospace; font-variant-numeric: tabular-nums; font-weight: 700; color: var(--accent-primary); flex-shrink: 0; }}
  .drawer-title {{ overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }}

  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ transition: none !important; animation: none !important; }}
  }}

  /* Deterministic 16:9 PDF Print Export */
  @page {{ size: 16in 9in; margin: 0; }}
  @media print {{
    html, body {{ background: var(--bg-warm) !important; }}
    .depth-plane, .control-dock, .slide-drawer {{ display: none !important; }}
    .deck-stage {{ display: block !important; padding: 0 !important; min-height: auto !important; }}
    .slide {{
      display: flex !important; width: 16in !important; height: 9in !important;
      aspect-ratio: auto !important; border: none !important; border-radius: 0 !important;
      box-shadow: none !important; page-break-after: always; break-after: page;
    }}
    .slide:last-child {{ page-break-after: auto; break-after: auto; }}
  }}
</style>
</head>
<body>
  <div class="depth-plane" aria-hidden="true">
    <svg class="depth-grain" viewBox="0 0 200 200" preserveAspectRatio="none">
      <filter id="matteNoise">
        <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch"/>
      </filter>
      <rect width="200" height="200" filter="url(#matteNoise)"/>
    </svg>
    <div class="depth-watermark">ROLLER · OSDI '22</div>
  </div>

  <main class="deck-stage" id="deckStage">
    {''.join(slides_html)}
  </main>

  <aside class="slide-drawer" id="slideDrawer" aria-label="幻灯片目录">
    <div class="drawer-head">
      <span>汇报目录（{total} 页精读）</span>
      <button class="dock-btn" type="button" onclick="toggleDrawer()">关闭</button>
    </div>
    <div class="drawer-list" id="drawerList">
      {''.join(drawer_items)}
    </div>
  </aside>

  <nav class="control-dock" aria-label="幻灯片演示控制栏">
    <button class="dock-btn" type="button" onclick="prevSlide()">上一页</button>
    <span class="dock-counter" id="slideCounter">01 / {total:02d}</span>
    <div class="recessed-track" id="progressTrack" onclick="scrubProgress(event)" title="点击跳转页码">
      <div class="recessed-fill" id="progressFill"></div>
    </div>
    <button class="dock-btn" type="button" onclick="nextSlide()">下一页</button>

    <div class="segmented-well" role="group" aria-label="视图模式">
      <button class="seg-btn active" id="modePresent" type="button" onclick="setMode('present')">演示</button>
      <button class="seg-btn" id="modeOverview" type="button" onclick="setMode('overview')">总览</button>
    </div>

    <div class="segmented-well" role="group" aria-label="明暗主题">
      <button class="seg-btn active" id="themeLight" type="button" onclick="setTheme('light')">浅色</button>
      <button class="seg-btn" id="themeDark" type="button" onclick="setTheme('dark')">深色</button>
    </div>

    <button class="dock-btn" type="button" onclick="toggleDrawer()">目录</button>
  </nav>

<script>
var slides = Array.prototype.slice.call(document.querySelectorAll('.slide'));
var drawerBtns = Array.prototype.slice.call(document.querySelectorAll('.drawer-item'));
var total = slides.length;
var current = 0;

function pad2(n) {{ return n < 10 ? '0' + n : String(n); }}

function renderSlideState() {{
  slides.forEach(function(el, i) {{
    if (i === current) el.classList.add('active');
    else el.classList.remove('active');
  }});
  drawerBtns.forEach(function(el, i) {{
    if (i === current) el.classList.add('active');
    else el.classList.remove('active');
  }});
  var ctr = document.getElementById('slideCounter');
  if (ctr) ctr.textContent = pad2(current + 1) + ' / ' + pad2(total);
  var fill = document.getElementById('progressFill');
  if (fill) fill.style.width = (((current + 1) / total) * 100).toFixed(2) + '%';
}}

function goSlide(idx) {{
  current = Math.max(0, Math.min(total - 1, idx));
  renderSlideState();
  if (document.body.classList.contains('overview-mode') && slides[current]) {{
    slides[current].scrollIntoView({{ behavior: 'smooth', block: 'center' }});
  }}
}}

function prevSlide() {{ goSlide(current - 1); }}
function nextSlide() {{ goSlide(current + 1); }}

function scrubProgress(ev) {{
  var track = document.getElementById('progressTrack');
  if (!track) return;
  var rect = track.getBoundingClientRect();
  var ratio = Math.max(0, Math.min(1, (ev.clientX - rect.left) / rect.width));
  goSlide(Math.round(ratio * (total - 1)));
}}

function setMode(mode) {{
  var isOv = (mode === 'overview');
  document.body.classList.toggle('overview-mode', isOv);
  document.getElementById('modePresent').classList.toggle('active', !isOv);
  document.getElementById('modeOverview').classList.toggle('active', isOv);
}}

function setTheme(theme) {{
  document.documentElement.setAttribute('data-theme', theme);
  try {{ localStorage.setItem('ucas_roller_theme', theme); }} catch (e) {{}}
  document.getElementById('themeLight').classList.toggle('active', theme === 'light');
  document.getElementById('themeDark').classList.toggle('active', theme === 'dark');
}}

function toggleDrawer() {{
  var dr = document.getElementById('slideDrawer');
  if (dr) dr.classList.toggle('open');
}}

document.addEventListener('keydown', function(e) {{
  if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') {{
    if (!document.body.classList.contains('overview-mode')) {{ e.preventDefault(); nextSlide(); }}
  }} else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{
    if (!document.body.classList.contains('overview-mode')) {{ e.preventDefault(); prevSlide(); }}
  }} else if (e.key === 'Home') {{
    goSlide(0);
  }} else if (e.key === 'End') {{
    goSlide(total - 1);
  }} else if (e.key === 'Escape') {{
    var dr = document.getElementById('slideDrawer');
    if (dr) dr.classList.remove('open');
  }}
}});

(function() {{
  var activeTheme = document.documentElement.getAttribute('data-theme') || 'light';
  document.getElementById('themeLight').classList.toggle('active', activeTheme !== 'dark');
  document.getElementById('themeDark').classList.toggle('active', activeTheme === 'dark');

  if (window.matchMedia) {{
    var mq = window.matchMedia('(prefers-color-scheme: dark)');
    if (mq.addEventListener) {{
      mq.addEventListener('change', function(ev) {{
        try {{
          if (!localStorage.getItem('ucas_roller_theme')) {{
            setTheme(ev.matches ? 'dark' : 'light');
          }}
        }} catch (err) {{}}
      }});
    }}
  }}
  renderSlideState();
}})();
</script>
</body>
</html>
"""
    with open(out_html, "w", encoding="utf-8") as f:
        f.write(full_doc)
    print(f"HTML 交互演示保存成功: {out_html} ({os.path.getsize(out_html):,} bytes)")


def export_pdf(html_path, pdf_path):
    print(f"正在导出 {len(SLIDES)} 页高清 PDF: {pdf_path} ...")
    abs_html = os.path.abspath(html_path).replace("\\", "/")
    abs_pdf = os.path.abspath(pdf_path)
    cmd = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "--headless",
        "--disable-gpu",
        "--allow-file-access-from-files",
        "--virtual-time-budget=6000",
        "--no-pdf-header-footer",
        f"--print-to-pdf={abs_pdf}",
        f"file:///{abs_html}"
    ]
    res = subprocess.run(cmd, capture_output=True)
    if not os.path.exists(abs_pdf) or os.path.getsize(abs_pdf) == 0:
        raise RuntimeError(f"Edge export failed: {res.stderr.decode('utf-8', errors='ignore')}")
    print(f"PDF 导出成功: {abs_pdf} ({os.path.getsize(abs_pdf):,} bytes)")


def build_all_presentations():
    pptx_path       = os.path.join(DELIV_DIR, "UCAS_HIAS_ROLLER_Presentation.pptx")
    deliver_html    = os.path.join(DELIV_DIR, "UCAS_HIAS_ROLLER_Presentation.html")
    print_html_tmp  = os.path.join(BUILD_DIR, "UCAS_HIAS_ROLLER_Presentation_print.html")
    pdf_path        = os.path.join(DELIV_DIR, "UCAS_HIAS_ROLLER_Presentation.pdf")

    only_pptx = "--only-pptx" in sys.argv
    if not only_pptx:
        build_interactive_html(deliver_html, asset_prefix="../", embed_local_wenkai=False)
        build_interactive_html(print_html_tmp, asset_prefix="../", embed_local_wenkai=True)
        export_pdf(print_html_tmp, pdf_path)

    staged_pptx = os.path.join(BUILD_DIR, "UCAS_HIAS_ROLLER_Presentation.staged.pptx")
    try:
        build_pptx(pptx_path)
        if os.path.exists(staged_pptx):
            os.remove(staged_pptx)
    except PermissionError:
        build_pptx(staged_pptx)
        print(f"[WARN] 目标 PPTX 正被其他程序占用，已暂存至: {staged_pptx}")
        raise SystemExit(2)


if __name__ == "__main__":
    build_all_presentations()
