# -*- coding: utf-8 -*-
"""
build_presentation.py
将 slides_data.py 的 58 页多版式结构化数据渲染为：
1. 大作业_论文精读_ROLLER_OSDI2022.pptx (16:9 高清可编辑原生 PPTX，含图表、原生表格、代码块)
2. 大作业_论文精读_ROLLER_OSDI2022.html (高保真响应式网页版幻灯片)
3. 大作业_论文精读_ROLLER_OSDI2022.pdf (通过 Edge Headless 导出 58 页零溢出标准 PDF)
并同步至 docs/ 目录。
"""

import os
import re
import sys
import html
import shutil
import subprocess
from PIL import Image
import pptx
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

from slides_data import SLIDES

if sys.stdout.encoding and sys.stdout.encoding.lower() != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

BASE_DIR = r"D:\workspace\pc"

# 调色板 (中科院计算所深蓝学术风)
C_NAVY_DARK  = RGBColor(15, 23, 42)     # #0F172A 深海蓝
C_NAVY_BAR   = RGBColor(27, 54, 93)     # #1B365D 计算所深蓝
C_BLUE_CARD  = RGBColor(37, 99, 235)    # #2563EB 强调蓝
C_TEAL       = RGBColor(13, 148, 136)   # #0D9488 科技青
C_CARD_BG    = RGBColor(248, 250, 252)  # #F8FAFC 卡片浅灰
C_CARD_LINE  = RGBColor(226, 232, 240)  # #E2E8F0 边框灰
C_CALLOUT_BG = RGBColor(240, 253, 250)  # #F0FDFA 呼应底色
C_CALLOUT_TX = RGBColor(15, 118, 110)   # #0F766E 呼应字色
C_TEXT_MAIN  = RGBColor(15, 23, 42)     # #0F172A 正文黑
C_TEXT_SUB   = RGBColor(71, 85, 105)    # #475569 副标题灰
C_TEXT_LIGHT = RGBColor(255, 255, 255)  # 纯白
C_GOLD       = RGBColor(245, 158, 11)   # #F59E0B 金黄
C_CODE_BG    = RGBColor(15, 23, 42)     # 代码深底


def clean_plain_text(s: str) -> str:
    """清理任何意外的 Markdown 标记，确保 PPTX 文本纯净无符号泄漏"""
    s = s.replace("**", "")
    # 去除反引号保留内容
    s = re.sub(r"`([^`]+)`", r"\1", s)
    return s


def add_picture_fit(slide, img_rel_path, box_left, box_top, box_w, box_h):
    """按图像原始宽高比居中放入指定矩形框，绝不变形"""
    abs_path = os.path.join(BASE_DIR, img_rel_path.replace("/", os.sep))
    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"Missing image: {abs_path}")
    with Image.open(abs_path) as im:
        iw, ih = im.size
    ratio_img = iw / ih
    ratio_box = box_w / box_h
    if ratio_img > ratio_box:
        w = box_w
        h = box_w / ratio_img
        left = box_left
        top = box_top + (box_h - h) / 2
    else:
        h = box_h
        w = box_h * ratio_img
        top = box_top
        left = box_left + (box_w - w) / 2
    # 画外框白底
    frame = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, box_left, box_top, box_w, box_h)
    frame.fill.solid()
    frame.fill.fore_color.rgb = RGBColor(255, 255, 255)
    frame.line.color.rgb = C_CARD_LINE
    frame.line.width = Pt(1)
    slide.shapes.add_picture(abs_path, left, top, width=w, height=h)


def _draw_header(slide, section_tag, title, subtitle):
    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.45))
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_NAVY_BAR
    bar.line.fill.background()
    p_bar = bar.text_frame.paragraphs[0]
    p_bar.text = "  中国科学院计算技术研究所 · 《并行计算》课程期末大作业 · OSDI '22 ROLLER 论文精读"
    p_bar.font.name = "Microsoft YaHei"
    p_bar.font.size = Pt(10.5)
    p_bar.font.bold = True
    p_bar.font.color.rgb = C_TEXT_LIGHT

    badge = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(0.56), Inches(3.8), Inches(0.28))
    badge.fill.solid()
    badge.fill.fore_color.rgb = C_TEAL
    badge.line.fill.background()
    p_b = badge.text_frame.paragraphs[0]
    p_b.text = section_tag
    p_b.font.name = "Microsoft YaHei"
    p_b.font.size = Pt(9.5)
    p_b.font.bold = True
    p_b.font.color.rgb = C_TEXT_LIGHT
    p_b.alignment = PP_ALIGN.CENTER

    tb_title = slide.shapes.add_textbox(Inches(0.65), Inches(0.86), Inches(12.0), Inches(0.48))
    tb_title.text_frame.word_wrap = True
    p_t = tb_title.text_frame.paragraphs[0]
    p_t.text = clean_plain_text(title)
    p_t.font.name = "Microsoft YaHei"
    p_t.font.size = Pt(19.5)
    p_t.font.bold = True
    p_t.font.color.rgb = C_TEXT_MAIN

    tb_sub = slide.shapes.add_textbox(Inches(0.65), Inches(1.34), Inches(12.0), Inches(0.36))
    tb_sub.text_frame.word_wrap = True
    p_s = tb_sub.text_frame.paragraphs[0]
    p_s.text = clean_plain_text(subtitle)
    p_s.font.name = "Microsoft YaHei"
    p_s.font.size = Pt(11.5)
    p_s.font.color.rgb = C_TEXT_SUB


def _draw_callout(slide, callout_text):
    if not callout_text:
        return
    box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), Inches(6.50), Inches(12.03), Inches(0.50))
    box.fill.solid()
    box.fill.fore_color.rgb = C_CALLOUT_BG
    box.line.color.rgb = C_TEAL
    box.line.width = Pt(1.2)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.15)
    tf.margin_right = Inches(0.15)
    p = tf.paragraphs[0]
    p.text = "💡 " + clean_plain_text(callout_text)
    p.font.name = "Microsoft YaHei"
    p.font.size = Pt(10.5)
    p.font.bold = True
    p.font.color.rgb = C_CALLOUT_TX


def _draw_footer(slide, idx, total):
    line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(7.10), Inches(12.03), Inches(0.015))
    line.fill.solid()
    line.fill.fore_color.rgb = C_CARD_LINE
    line.line.fill.background()

    tb = slide.shapes.add_textbox(Inches(0.65), Inches(7.13), Inches(12.03), Inches(0.28))
    p = tb.text_frame.paragraphs[0]
    p.text = f"OSDI '22 · ROLLER: Fast and Efficient Tensor Compilation for Deep Learning   |   Page {idx} / {total}"
    p.font.name = "Microsoft YaHei"
    p.font.size = Pt(9)
    p.font.color.rgb = RGBColor(148, 163, 184)
    p.alignment = PP_ALIGN.RIGHT


def _draw_point_card(slide, x, y, w, h, sub, body, font_sz=10.5):
    card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, w, h)
    card.fill.solid()
    card.fill.fore_color.rgb = C_CARD_BG
    card.line.color.rgb = C_CARD_LINE
    card.line.width = Pt(1)

    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.16)
    tf.margin_right = Inches(0.16)
    tf.margin_top = Inches(0.10)
    tf.margin_bottom = Inches(0.08)

    p0 = tf.paragraphs[0]
    p0.text = "▶ " + clean_plain_text(sub)
    p0.font.name = "Microsoft YaHei"
    p0.font.size = Pt(font_sz + 1.5)
    p0.font.bold = True
    p0.font.color.rgb = C_BLUE_CARD
    p0.space_after = Pt(3)

    # 动态缩减过长文本字号防止溢出
    clean_b = clean_plain_text(body)
    eff_sz = font_sz
    if len(clean_b) > 220:
        eff_sz = max(9.0, font_sz - 1.0)
    if len(clean_b) > 300:
        eff_sz = max(8.5, font_sz - 1.5)

    for line in clean_b.split("\n"):
        p = tf.add_paragraph()
        p.text = line
        p.font.name = "Microsoft YaHei"
        p.font.size = Pt(eff_sz)
        p.font.color.rgb = C_TEXT_MAIN
        p.space_after = Pt(2)


def build_pptx(out_pptx):
    print("正在生成 58 页多版式 PPTX ...")
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    total = len(SLIDES)

    for s in SLIDES:
        slide = prs.slides.add_slide(blank)
        stype = s.get("type", "cards")

        if stype == "cover":
            bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
            bg.fill.solid()
            bg.fill.fore_color.rgb = C_NAVY_DARK
            bg.line.fill.background()

            # 右侧科技青竖条装饰
            accent = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.22), Inches(7.5))
            accent.fill.solid()
            accent.fill.fore_color.rgb = C_TEAL
            accent.line.fill.background()

            tb1 = slide.shapes.add_textbox(Inches(0.95), Inches(0.85), Inches(11.5), Inches(0.45))
            p1 = tb1.text_frame.paragraphs[0]
            p1.text = "中国科学院计算技术研究所 · 《并行计算》课程期末大作业"
            p1.font.name = "Microsoft YaHei"
            p1.font.size = Pt(14)
            p1.font.bold = True
            p1.font.color.rgb = C_TEAL

            tb2 = slide.shapes.add_textbox(Inches(0.95), Inches(1.30), Inches(11.5), Inches(0.45))
            p2 = tb2.text_frame.paragraphs[0]
            p2.text = s["section"]
            p2.font.name = "Microsoft YaHei"
            p2.font.size = Pt(15)
            p2.font.bold = True
            p2.font.color.rgb = C_GOLD

            tb3 = slide.shapes.add_textbox(Inches(0.95), Inches(1.88), Inches(11.5), Inches(1.65))
            tb3.text_frame.word_wrap = True
            p3 = tb3.text_frame.paragraphs[0]
            p3.text = clean_plain_text(s["title"])
            p3.font.name = "Microsoft YaHei"
            p3.font.size = Pt(32)
            p3.font.bold = True
            p3.font.color.rgb = C_TEXT_LIGHT

            tb4 = slide.shapes.add_textbox(Inches(0.95), Inches(3.55), Inches(11.5), Inches(0.95))
            tb4.text_frame.word_wrap = True
            p4 = tb4.text_frame.paragraphs[0]
            p4.text = clean_plain_text(s["subtitle"])
            p4.font.name = "Microsoft YaHei"
            p4.font.size = Pt(16)
            p4.font.color.rgb = RGBColor(203, 213, 225)

            bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.95), Inches(4.65), Inches(11.4), Inches(0.03))
            bar.fill.solid()
            bar.fill.fore_color.rgb = C_TEAL
            bar.line.fill.background()

            tb5 = slide.shapes.add_textbox(Inches(0.95), Inches(4.85), Inches(11.5), Inches(2.2))
            tf5 = tb5.text_frame
            tf5.word_wrap = True
            for i, m in enumerate(s.get("meta", [])):
                p = tf5.paragraphs[0] if i == 0 else tf5.add_paragraph()
                p.text = "■ " + clean_plain_text(m)
                p.font.name = "Microsoft YaHei"
                p.font.size = Pt(12)
                p.font.color.rgb = RGBColor(148, 163, 184)
                p.space_after = Pt(5)

        elif stype == "divider":
            bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
            bg.fill.solid()
            bg.fill.fore_color.rgb = C_NAVY_BAR
            bg.line.fill.background()

            bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.1), Inches(2.35), Inches(1.8), Inches(0.07))
            bar.fill.solid()
            bar.fill.fore_color.rgb = C_TEAL
            bar.line.fill.background()

            tb_sec = slide.shapes.add_textbox(Inches(1.1), Inches(1.85), Inches(11.0), Inches(0.45))
            p_sec = tb_sec.text_frame.paragraphs[0]
            p_sec.text = s["section"]
            p_sec.font.name = "Microsoft YaHei"
            p_sec.font.size = Pt(15)
            p_sec.font.bold = True
            p_sec.font.color.rgb = C_GOLD

            tb_t = slide.shapes.add_textbox(Inches(1.1), Inches(2.65), Inches(11.2), Inches(1.4))
            tb_t.text_frame.word_wrap = True
            p_t = tb_t.text_frame.paragraphs[0]
            p_t.text = clean_plain_text(s["title"])
            p_t.font.name = "Microsoft YaHei"
            p_t.font.size = Pt(36)
            p_t.font.bold = True
            p_t.font.color.rgb = C_TEXT_LIGHT

            tb_s = slide.shapes.add_textbox(Inches(1.1), Inches(4.15), Inches(11.0), Inches(1.2))
            tb_s.text_frame.word_wrap = True
            p_s = tb_s.text_frame.paragraphs[0]
            p_s.text = clean_plain_text(s["subtitle"])
            p_s.font.name = "Microsoft YaHei"
            p_s.font.size = Pt(17)
            p_s.font.color.rgb = RGBColor(203, 213, 225)

            tb_f = slide.shapes.add_textbox(Inches(1.1), Inches(6.75), Inches(11.2), Inches(0.35))
            p_f = tb_f.text_frame.paragraphs[0]
            p_f.text = f"中国科学院计算技术研究所 · 《并行计算》   |   Page {s['id']} / {total}"
            p_f.font.name = "Microsoft YaHei"
            p_f.font.size = Pt(10)
            p_f.font.color.rgb = RGBColor(148, 163, 184)

        elif stype == "toc":
            _draw_header(slide, s["section"], s["title"], s["subtitle"])
            items = s.get("items", [])
            for idx, item in enumerate(items):
                r, c = idx // 3, idx % 3
                x = Inches(0.65) + c * Inches(4.08)
                y = Inches(1.90) + r * Inches(1.65)
                card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, x, y, Inches(3.86), Inches(1.45))
                card.fill.solid()
                card.fill.fore_color.rgb = C_CARD_BG
                card.line.color.rgb = C_TEAL if idx >= 6 else C_CARD_LINE
                card.line.width = Pt(1.5)
                tf = card.text_frame
                tf.word_wrap = True
                tf.vertical_anchor = MSO_ANCHOR.MIDDLE
                lines = item.split("\n")
                p0 = tf.paragraphs[0]
                p0.text = lines[0]
                p0.font.name = "Microsoft YaHei"
                p0.font.size = Pt(12.5)
                p0.font.bold = True
                p0.font.color.rgb = C_NAVY_BAR
                p0.alignment = PP_ALIGN.CENTER
                if len(lines) > 1:
                    p1 = tf.add_paragraph()
                    p1.text = lines[1]
                    p1.font.name = "Microsoft YaHei"
                    p1.font.size = Pt(10.5)
                    p1.font.color.rgb = C_TEXT_SUB
                    p1.alignment = PP_ALIGN.CENTER
            _draw_footer(slide, s["id"], total)

        elif stype == "split_img":
            _draw_header(slide, s["section"], s["title"], s["subtitle"])
            points = s.get("points", [])
            callout = s.get("callout", "")
            avail_h = Inches(4.60) if callout else Inches(5.15)
            top_y = Inches(1.78)
            left_w = Inches(6.05)
            gap = Inches(0.12)
            n_pts = len(points)
            card_h = (avail_h - gap * (n_pts - 1)) / max(n_pts, 1)
            for i, pt in enumerate(points):
                cy = top_y + i * (card_h + gap)
                _draw_point_card(slide, Inches(0.65), cy, left_w, card_h, pt["subtitle"], pt["body"], font_sz=10.0)

            # 右侧大图 + 图注
            img_x = Inches(6.88)
            img_w = Inches(5.80)
            img_h = avail_h - Inches(0.35)
            add_picture_fit(slide, s["img"], img_x, top_y, img_w, img_h)

            tb_cap = slide.shapes.add_textbox(img_x, top_y + img_h + Inches(0.03), img_w, Inches(0.32))
            tb_cap.text_frame.word_wrap = True
            p_cap = tb_cap.text_frame.paragraphs[0]
            p_cap.text = clean_plain_text(s.get("img_caption", ""))
            p_cap.font.name = "Microsoft YaHei"
            p_cap.font.size = Pt(9)
            p_cap.font.color.rgb = C_TEXT_SUB
            p_cap.alignment = PP_ALIGN.CENTER

            _draw_callout(slide, callout)
            _draw_footer(slide, s["id"], total)

        elif stype == "full_img":
            _draw_header(slide, s["section"], s["title"], s["subtitle"])
            top_y = Inches(1.74)
            img_h = Inches(3.62)
            add_picture_fit(slide, s["img"], Inches(0.65), top_y, Inches(12.03), img_h)

            tb_cap = slide.shapes.add_textbox(Inches(0.65), top_y + img_h + Inches(0.02), Inches(12.03), Inches(0.24))
            p_cap = tb_cap.text_frame.paragraphs[0]
            p_cap.text = clean_plain_text(s.get("img_caption", ""))
            p_cap.font.name = "Microsoft YaHei"
            p_cap.font.size = Pt(9)
            p_cap.font.color.rgb = C_TEXT_SUB
            p_cap.alignment = PP_ALIGN.CENTER

            points = s.get("points", [])
            card_y = top_y + img_h + Inches(0.27)
            card_h = Inches(1.40)
            if len(points) == 2:
                cw = Inches(5.92)
                _draw_point_card(slide, Inches(0.65), card_y, cw, card_h, points[0]["subtitle"], points[0]["body"], font_sz=9.5)
                _draw_point_card(slide, Inches(6.76), card_y, cw, card_h, points[1]["subtitle"], points[1]["body"], font_sz=9.5)
            _draw_footer(slide, s["id"], total)

        elif stype == "table":
            _draw_header(slide, s["section"], s["title"], s["subtitle"])
            headers = s.get("headers", [])
            rows = s.get("rows", [])
            callout = s.get("callout", "")
            tbl_top = Inches(1.82)
            tbl_h = Inches(4.45) if callout else Inches(5.0)
            n_rows = len(rows) + 1
            n_cols = len(headers)
            shape = slide.shapes.add_table(n_rows, n_cols, Inches(0.65), tbl_top, Inches(12.03), tbl_h)
            tbl = shape.table

            # 设置首列适中宽度
            col_w = int(Inches(12.03) / n_cols)
            for c_idx in range(n_cols):
                tbl.columns[c_idx].width = col_w

            for c_idx, h_txt in enumerate(headers):
                cell = tbl.cell(0, c_idx)
                cell.fill.solid()
                cell.fill.fore_color.rgb = C_NAVY_BAR
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = cell.text_frame.paragraphs[0]
                p.text = clean_plain_text(h_txt)
                p.font.name = "Microsoft YaHei"
                p.font.size = Pt(10.5)
                p.font.bold = True
                p.font.color.rgb = C_TEXT_LIGHT

            row_font = 9.5 if len(rows) >= 6 else 10.5
            for r_idx, row in enumerate(rows):
                bg_col = RGBColor(248, 250, 252) if r_idx % 2 == 0 else RGBColor(255, 255, 255)
                for c_idx, val in enumerate(row):
                    cell = tbl.cell(r_idx + 1, c_idx)
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = bg_col
                    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    p = cell.text_frame.paragraphs[0]
                    p.text = clean_plain_text(val)
                    p.font.name = "Microsoft YaHei"
                    p.font.size = Pt(row_font)
                    p.font.bold = (c_idx == 0)
                    p.font.color.rgb = C_NAVY_BAR if c_idx == 0 else C_TEXT_MAIN

            _draw_callout(slide, callout)
            _draw_footer(slide, s["id"], total)

        elif stype == "code_split":
            _draw_header(slide, s["section"], s["title"], s["subtitle"])
            callout = s.get("callout", "")
            avail_h = Inches(4.60) if callout else Inches(5.15)
            top_y = Inches(1.78)

            # 左侧代码框
            code_box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.65), top_y, Inches(5.30), avail_h)
            code_box.fill.solid()
            code_box.fill.fore_color.rgb = C_CODE_BG
            code_box.line.color.rgb = C_TEAL
            code_box.line.width = Pt(1.5)
            tf_c = code_box.text_frame
            tf_c.word_wrap = True
            tf_c.vertical_anchor = MSO_ANCHOR.TOP
            tf_c.margin_left = Inches(0.18)
            tf_c.margin_right = Inches(0.15)
            tf_c.margin_top = Inches(0.16)
            for idx_l, cl in enumerate(s.get("code", "").split("\n")):
                p = tf_c.paragraphs[0] if idx_l == 0 else tf_c.add_paragraph()
                p.text = cl
                p.font.name = "Consolas"
                p.font.size = Pt(10.0)
                p.font.color.rgb = RGBColor(226, 232, 240)
                p.space_after = Pt(2)

            # 右侧剖析卡片
            points = s.get("points", [])
            n_pts = len(points)
            gap = Inches(0.12)
            card_h = (avail_h - gap * (n_pts - 1)) / max(n_pts, 1)
            for i, pt in enumerate(points):
                cy = top_y + i * (card_h + gap)
                _draw_point_card(slide, Inches(6.12), cy, Inches(6.56), card_h, pt["subtitle"], pt["body"], font_sz=9.8)

            _draw_callout(slide, callout)
            _draw_footer(slide, s["id"], total)

        else:
            # cards 标准多卡片版式
            _draw_header(slide, s["section"], s["title"], s["subtitle"])
            points = s.get("points", [])
            callout = s.get("callout", "")
            top_y = Inches(1.78)
            avail_h = Inches(4.60) if callout else Inches(5.18)

            if len(points) == 2:
                card_h = (avail_h - Inches(0.16)) / 2
                for i, pt in enumerate(points):
                    cy = top_y + i * (card_h + Inches(0.16))
                    _draw_point_card(slide, Inches(0.65), cy, Inches(12.03), card_h, pt["subtitle"], pt["body"], font_sz=11.0)
            elif len(points) == 3:
                card_h = (avail_h - Inches(0.24)) / 3
                for i, pt in enumerate(points):
                    cy = top_y + i * (card_h + Inches(0.12))
                    _draw_point_card(slide, Inches(0.65), cy, Inches(12.03), card_h, pt["subtitle"], pt["body"], font_sz=10.2)
            elif len(points) >= 4:
                cw = Inches(5.90)
                ch = (avail_h - Inches(0.16)) / 2
                for i, pt in enumerate(points[:4]):
                    c, r = i % 2, i // 2
                    cx = Inches(0.65) + c * Inches(6.13)
                    cy = top_y + r * (ch + Inches(0.16))
                    _draw_point_card(slide, cx, cy, cw, ch, pt["subtitle"], pt["body"], font_sz=10.0)

            _draw_callout(slide, callout)
            _draw_footer(slide, s["id"], total)

    prs.save(out_pptx)
    print(f"PPTX 保存成功: {out_pptx} ({os.path.getsize(out_pptx):,} bytes)")


def format_html_text(txt: str) -> str:
    """将纯文本转义并格式化引文与换行，绝不残留任何裸 Markdown 或 LaTeX"""
    t = html.escape(clean_plain_text(txt))
    # 仅高亮真正的英文原句引述（前面不能是字母如 T'，且内部不含中文）
    t = re.sub(r"(?<![A-Za-z0-9_])&#x27;([A-Za-z][^&#\u4e00-\u9fff]{18,})&#x27;", r"<span class='en-quote'>“\1”</span>", t)
    t = t.replace("\n", "<br>")
    return t


def build_html(out_html, asset_prefix=""):
    print("正在生成 58 页高保真 HTML 幻灯片 ...")
    total = len(SLIDES)
    parts = ["""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>ROLLER (OSDI '22) 论文精读 · 中国科学院计算技术研究所《并行计算》期末大作业</title>
<style>
  @page { size: 16in 9in; margin: 0; }
  * { box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }
  body {
    margin: 0; padding: 0; background: #0b0f19;
    font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif;
    color: #0f172a;
  }
  .slide {
    width: 16in; height: 9in; max-width: 16in; max-height: 9in;
    margin: 0 auto 24px auto; background: #ffffff;
    position: relative; overflow: hidden; page-break-after: always;
    display: flex; flex-direction: column;
  }
  @media print {
    body { background: transparent; }
    .slide { margin: 0; }
  }
  /* 封面 */
  .slide-cover {
    background: radial-gradient(circle at top right, #1e293b, #0f172a 72%);
    color: #ffffff; padding: 0.95in 1.2in; justify-content: center;
    border-left: 18px solid #0d9488;
  }
  .cover-top { color: #0d9488; font-size: 19px; font-weight: 700; margin-bottom: 10px; }
  .cover-conf { color: #f59e0b; font-size: 21px; font-weight: 700; margin-bottom: 20px; }
  .cover-title { font-size: 46px; font-weight: 800; line-height: 1.18; margin-bottom: 16px; color: #ffffff; }
  .cover-sub { font-size: 23px; color: #cbd5e1; margin-bottom: 28px; line-height: 1.4; }
  .cover-div { height: 3px; width: 100%; background: linear-gradient(to right, #0d9488, #3b82f6, transparent); margin-bottom: 24px; }
  .cover-meta { list-style: none; padding: 0; margin: 0; }
  .cover-meta li { font-size: 16.5px; color: #94a3b8; margin-bottom: 9px; line-height: 1.4; }
  .cover-meta li::before { content: "■ "; color: #0d9488; font-size: 13px; margin-right: 6px; }

  /* 章节过渡页 */
  .slide-divider {
    background: linear-gradient(135deg, #1b365d 0%, #0f172a 100%);
    color: #ffffff; padding: 1.4in 1.3in; justify-content: center;
    border-left: 18px solid #0d9488;
  }
  .div-sec { color: #f59e0b; font-size: 20px; font-weight: 700; letter-spacing: 1px; margin-bottom: 14px; }
  .div-bar { width: 140px; height: 6px; background: #0d9488; border-radius: 3px; margin-bottom: 24px; }
  .div-title { font-size: 48px; font-weight: 800; margin-bottom: 18px; line-height: 1.2; }
  .div-sub { font-size: 23px; color: #cbd5e1; line-height: 1.45; max-width: 12in; }
  .div-foot { position: absolute; bottom: 0.45in; left: 1.3in; font-size: 14px; color: #94a3b8; }

  /* 标准页眉页脚 */
  .hdr-bar {
    height: 44px; background: #1b365d; color: #ffffff;
    display: flex; align-items: center; padding: 0 0.75in;
    font-size: 14px; font-weight: 600;
  }
  .hdr-meta { padding: 14px 0.75in 8px 0.75in; }
  .sec-badge {
    display: inline-block; background: #0d9488; color: #ffffff;
    font-size: 12px; font-weight: 700; padding: 3px 12px; border-radius: 5px; margin-bottom: 6px;
  }
  .sl-title { font-size: 27px; font-weight: 800; color: #0f172a; margin: 0 0 4px 0; line-height: 1.22; }
  .sl-sub { font-size: 15.5px; color: #475569; margin: 0; }
  .sl-body { flex: 1; padding: 6px 0.75in; display: flex; flex-direction: column; gap: 11px; overflow: hidden; }
  .sl-foot {
    height: 34px; border-top: 1px solid #e2e8f0; margin: 0 0.75in;
    display: flex; justify-content: space-between; align-items: center;
    font-size: 12px; color: #94a3b8;
  }
  .callout {
    margin: 2px 0.75in 8px 0.75in; background: #f0fdfa; border: 1.5px solid #0d9488;
    border-radius: 8px; padding: 9px 16px; font-size: 14.5px; font-weight: 700; color: #0f766e;
  }

  /* 卡片组 */
  .cards-col { display: flex; flex-direction: column; gap: 11px; height: 100%; }
  .cards-grid2 { display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 12px; height: 100%; }
  .pt-card {
    background: #f8fafc; border: 1.2px solid #cbd5e1; border-radius: 9px;
    padding: 12px 18px; display: flex; flex-direction: column; justify-content: center;
    flex: 1; overflow: hidden;
  }
  .pt-sub { font-size: 16.5px; font-weight: 700; color: #2563eb; margin-bottom: 5px; }
  .pt-sub::before { content: "▶ "; color: #0d9488; font-size: 12px; }
  .pt-txt { font-size: 14.2px; color: #1e293b; line-height: 1.48; }
  .pt-txt.compact { font-size: 13.2px; line-height: 1.42; }
  .en-quote { font-style: italic; color: #334155; background: #eef2ff; padding: 1px 4px; border-radius: 3px; }

  /* 左右图文分栏 */
  .split-wrap { display: grid; grid-template-columns: 1.05fr 0.95fr; gap: 18px; height: 100%; align-items: stretch; }
  .img-panel {
    background: #ffffff; border: 1.2px solid #cbd5e1; border-radius: 10px;
    padding: 10px; display: flex; flex-direction: column; align-items: center; justify-content: center;
    overflow: hidden;
  }
  .img-panel img { max-width: 100%; max-height: 4.95in; object-fit: contain; }
  .img-cap { font-size: 12px; color: #475569; margin-top: 6px; text-align: center; }

  /* 上大图下解析 */
  .fullimg-wrap { display: flex; flex-direction: column; gap: 10px; height: 100%; }
  .fullimg-box {
    background: #ffffff; border: 1.2px solid #cbd5e1; border-radius: 10px;
    padding: 8px; height: 4.25in; display: flex; flex-direction: column; align-items: center; justify-content: center;
  }
  .fullimg-box img { max-width: 100%; max-height: 3.78in; object-fit: contain; }
  .fullimg-pts { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; flex: 1; }

  /* 原生表格 */
  .tbl-wrap { width: 100%; border-collapse: collapse; font-size: 13.5px; }
  .tbl-wrap th {
    background: #1b365d; color: #ffffff; font-weight: 700; padding: 10px 12px;
    text-align: left; border: 1px solid #cbd5e1;
  }
  .tbl-wrap td { padding: 9px 12px; border: 1px solid #cbd5e1; color: #0f172a; line-height: 1.4; }
  .tbl-wrap tr:nth-child(even) td { background: #f8fafc; }
  .tbl-wrap td:first-child { font-weight: 700; color: #1b365d; }

  /* 目录九宫格 */
  .toc-grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 18px; height: 100%; padding: 8px 0; }
  .toc-card {
    background: #f8fafc; border: 1.5px solid #cbd5e1; border-radius: 10px;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    text-align: center; padding: 16px;
  }
  .toc-card.hl { border-color: #0d9488; background: #f0fdfa; }
  .toc-t { font-size: 17px; font-weight: 800; color: #1b365d; margin-bottom: 6px; }
  .toc-s { font-size: 14px; color: #475569; }

  /* 代码对比分栏 */
  .code-wrap { display: grid; grid-template-columns: 0.88fr 1.12fr; gap: 16px; height: 100%; }
  .code-box {
    background: #0f172a; color: #e2e8f0; border: 1.5px solid #0d9488; border-radius: 10px;
    padding: 14px 16px; font-family: Consolas, "Courier New", monospace;
    font-size: 13px; line-height: 1.45; white-space: pre-wrap; overflow: hidden;
  }
</style>
</head>
<body>
"""]

    for s in SLIDES:
        st = s.get("type", "cards")
        if st == "cover":
            meta_li = "".join([f"<li>{html.escape(clean_plain_text(m))}</li>" for m in s.get("meta", [])])
            parts.append(f"""
<div class="slide slide-cover">
  <div class="cover-top">中国科学院计算技术研究所 · 《并行计算》课程期末大作业</div>
  <div class="cover-conf">{html.escape(s['section'])}</div>
  <div class="cover-title">{html.escape(clean_plain_text(s['title']))}</div>
  <div class="cover-sub">{html.escape(clean_plain_text(s['subtitle']))}</div>
  <div class="cover-div"></div>
  <ul class="cover-meta">{meta_li}</ul>
</div>""")
        elif st == "divider":
            parts.append(f"""
<div class="slide slide-divider">
  <div class="div-sec">{html.escape(s['section'])}</div>
  <div class="div-bar"></div>
  <div class="div-title">{html.escape(clean_plain_text(s['title']))}</div>
  <div class="div-sub">{html.escape(clean_plain_text(s['subtitle']))}</div>
  <div class="div-foot">中国科学院计算技术研究所 · 《并行计算》期末大作业   |   Page {s['id']} / {total}</div>
</div>""")
        else:
            body_html = ""
            if st == "toc":
                cards = []
                for idx, it in enumerate(s.get("items", [])):
                    ls = it.split("\n")
                    cls = "toc-card hl" if idx >= 6 else "toc-card"
                    sub_h = f"<div class='toc-s'>{html.escape(ls[1])}</div>" if len(ls) > 1 else ""
                    cards.append(f"<div class='{cls}'><div class='toc-t'>{html.escape(ls[0])}</div>{sub_h}</div>")
                body_html = f"<div class='toc-grid'>{''.join(cards)}</div>"
            elif st == "split_img":
                pts_html = []
                for p in s.get("points", []):
                    cmp_cls = " compact" if len(p["body"]) > 170 or len(s.get("points", [])) >= 3 else ""
                    pts_html.append(f"<div class='pt-card'><div class='pt-sub'>{html.escape(clean_plain_text(p['subtitle']))}</div><div class='pt-txt{cmp_cls}'>{format_html_text(p['body'])}</div></div>")
                body_html = f"""
<div class="split-wrap">
  <div class="cards-col">{''.join(pts_html)}</div>
  <div class="img-panel">
    <img src="{asset_prefix}{s['img']}" alt="figure"/>
    <div class="img-cap">{html.escape(clean_plain_text(s.get('img_caption', '')))}</div>
  </div>
</div>"""
            elif st == "full_img":
                pts_html = []
                for p in s.get("points", []):
                    pts_html.append(f"<div class='pt-card'><div class='pt-sub'>{html.escape(clean_plain_text(p['subtitle']))}</div><div class='pt-txt compact'>{format_html_text(p['body'])}</div></div>")
                body_html = f"""
<div class="fullimg-wrap">
  <div class="fullimg-box">
    <img src="{asset_prefix}{s['img']}" alt="figure"/>
    <div class="img-cap">{html.escape(clean_plain_text(s.get('img_caption', '')))}</div>
  </div>
  <div class="fullimg-pts">{''.join(pts_html)}</div>
</div>"""
            elif st == "table":
                ths = "".join([f"<th>{html.escape(clean_plain_text(h))}</th>" for h in s.get("headers", [])])
                trs = []
                for r in s.get("rows", []):
                    tds = "".join([f"<td>{html.escape(clean_plain_text(v))}</td>" for v in r])
                    trs.append(f"<tr>{tds}</tr>")
                body_html = f"<table class='tbl-wrap'><thead><tr>{ths}</tr></thead><tbody>{''.join(trs)}</tbody></table>"
            elif st == "code_split":
                pts_html = []
                for p in s.get("points", []):
                    pts_html.append(f"<div class='pt-card'><div class='pt-sub'>{html.escape(clean_plain_text(p['subtitle']))}</div><div class='pt-txt compact'>{format_html_text(p['body'])}</div></div>")
                body_html = f"""
<div class="code-wrap">
  <pre class="code-box">{html.escape(s.get('code', ''))}</pre>
  <div class="cards-col">{''.join(pts_html)}</div>
</div>"""
            else:
                pts = s.get("points", [])
                wrap_cls = "cards-grid2" if len(pts) >= 4 else "cards-col"
                pts_html = []
                for p in pts[:4]:
                    cmp_cls = " compact" if len(p["body"]) > 200 or len(pts) >= 3 else ""
                    pts_html.append(f"<div class='pt-card'><div class='pt-sub'>{html.escape(clean_plain_text(p['subtitle']))}</div><div class='pt-txt{cmp_cls}'>{format_html_text(p['body'])}</div></div>")
                body_html = f"<div class='{wrap_cls}'>{''.join(pts_html)}</div>"

            callout_h = f"<div class='callout'>💡 {html.escape(clean_plain_text(s['callout']))}</div>" if s.get("callout") else ""
            parts.append(f"""
<div class="slide">
  <div class="hdr-bar">中国科学院计算技术研究所 · 《并行计算》课程期末大作业 · OSDI '22 ROLLER 论文精读</div>
  <div class="hdr-meta">
    <div class="sec-badge">{html.escape(s['section'])}</div>
    <h2 class="sl-title">{html.escape(clean_plain_text(s['title']))}</h2>
    <p class="sl-sub">{html.escape(clean_plain_text(s['subtitle']))}</p>
  </div>
  <div class="sl-body">{body_html}</div>
  {callout_h}
  <div class="sl-foot">
    <span>OSDI '22 · ROLLER: Fast and Efficient Tensor Compilation for Deep Learning</span>
    <span>Page {s['id']} / {total}</span>
  </div>
</div>""")

    parts.append("</body></html>")
    with open(out_html, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    print(f"HTML 保存成功: {out_html} ({os.path.getsize(out_html):,} bytes)")


def export_pdf(html_path, pdf_path):
    print(f"正在导出 PDF 幻灯片: {pdf_path} ...")
    abs_html = os.path.abspath(html_path).replace("\\", "/")
    abs_pdf = os.path.abspath(pdf_path)
    cmd = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "--headless",
        "--disable-gpu",
        "--allow-file-access-from-files",
        "--no-pdf-header-footer",
        f"--print-to-pdf={abs_pdf}",
        f"file:///{abs_html}"
    ]
    res = subprocess.run(cmd, capture_output=True)
    if not os.path.exists(abs_pdf) or os.path.getsize(abs_pdf) == 0:
        raise RuntimeError(f"Edge export failed: {res.stderr.decode('utf-8', errors='ignore')}")
    print(f"PDF 导出成功: {abs_pdf} ({os.path.getsize(abs_pdf):,} bytes)")


def build_all_presentations():
    pptx_name = "大作业_论文精读_ROLLER_OSDI2022.pptx"
    html_name = "大作业_论文精读_ROLLER_OSDI2022.html"
    pdf_name  = "大作业_论文精读_ROLLER_OSDI2022.pdf"

    deliv_dir = os.path.join(BASE_DIR, "deliverables")
    build_dir = os.path.join(BASE_DIR, "build")
    os.makedirs(deliv_dir, exist_ok=True)
    os.makedirs(build_dir, exist_ok=True)

    pptx_path = os.path.join(deliv_dir, pptx_name)
    html_path = os.path.join(build_dir, html_name)
    pdf_path  = os.path.join(deliv_dir, pdf_name)

    build_pptx(pptx_path)
    # HTML 位于 build/ 下，图片路径改为 ../assets/...
    build_html(html_path, asset_prefix="../")
    export_pdf(html_path, pdf_path)


if __name__ == "__main__":
    build_all_presentations()
