# -*- coding: utf-8 -*-
"""
scripts/build_presentation.py
严格遵循 DESIGN.md（VoltAgent awesome-design-md 范式）与 tech-orator 视觉及交互规范：
- 高斯模糊 (backdrop-filter: blur(...)) + 实色/微噪点哑光质感视效混用（严禁液态玻璃）
- 纯粹同色系三档渐变（深蓝 #1F3A5F -> 雾蓝 #6E8CA8 -> 月白 #DCE6EE，支持切换墨绿 #2E463B -> 鼠尾草 #9CAF88 -> 奶绿 #E6EBE0）
- 浅色 / 深色双主题自适应 + 铣削内凹槽控件 + 键盘/按钮/目录抽屉交互演示
输出：
1. deliverables/UCAS_HIAS_ROLLER_Presentation.pptx  (58 页原生可编辑逐节精读 PPTX)
2. deliverables/UCAS_HIAS_ROLLER_Presentation.html  (离线自包含交互式演示文稿，通过 doc_audit.py audit-html)
3. deliverables/UCAS_HIAS_ROLLER_Presentation.pdf   (58 页高清 PDF，本地霞鹜文楷嵌入)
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

# 同色系三档渐变：深蓝 #1F3A5F -> 雾蓝 #6E8CA8 -> 月白 #DCE6EE
C_DEEP       = RGBColor(31, 58, 95)     # #1F3A5F
C_DEEP_DARK  = RGBColor(20, 38, 64)     # #142640
C_MID        = RGBColor(110, 140, 168)  # #6E8CA8
C_LIGHT      = RGBColor(220, 230, 238)  # #DCE6EE
C_PAPER      = RGBColor(245, 248, 251)  # #F5F8FB
C_CANVAS     = RGBColor(252, 253, 254)  # #FCFDFE
C_INK        = RGBColor(24, 41, 64)     # #182940
C_SUB        = RGBColor(74, 93, 115)    # #4A5D73
C_WHITE      = RGBColor(255, 255, 255)
C_CODE_BG    = RGBColor(246, 248, 250)


def clean_text(s: str) -> str:
    s = s.replace("**", "")
    s = re.sub(r"`([^`]+)`", r"\1", s)
    return s


def add_picture_fit(slide, img_rel_path, box_left, box_top, box_w, box_h):
    abs_path = os.path.join(BASE_DIR, img_rel_path.replace("/", os.sep))
    if not os.path.exists(abs_path):
        raise FileNotFoundError(f"Missing image: {abs_path}")
    with Image.open(abs_path) as im:
        iw, ih = im.size
    ratio_img = iw / ih
    pad = Inches(0.08)
    inner_w = box_w - 2 * pad
    inner_h = box_h - 2 * pad
    if ratio_img > (inner_w / inner_h):
        w = inner_w
        h = inner_w / ratio_img
        left = box_left + pad
        top = box_top + pad + (inner_h - h) / 2
    else:
        h = inner_h
        w = inner_h * ratio_img
        top = box_top + pad
        left = box_left + pad + (inner_w - w) / 2

    frame = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, box_left, box_top, box_w, box_h)
    frame.fill.solid()
    frame.fill.fore_color.rgb = C_WHITE
    frame.line.color.rgb = C_LIGHT
    frame.line.width = Pt(0.8)
    slide.shapes.add_picture(abs_path, left, top, width=w, height=h)


def _draw_canvas_and_header(slide, section_tag, title, subtitle):
    bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
    bg.fill.solid()
    bg.fill.fore_color.rgb = C_CANVAS
    bg.line.fill.background()

    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.05))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = C_DEEP
    top_bar.line.fill.background()

    tb_l = slide.shapes.add_textbox(Inches(0.65), Inches(0.18), Inches(6.5), Inches(0.28))
    p_l = tb_l.text_frame.paragraphs[0]
    p_l.text = "UCAS HIAS · Parallel Computing Final Project"
    p_l.font.name = "Segoe UI"
    p_l.font.size = Pt(9.5)
    p_l.font.color.rgb = C_MID

    tb_r = slide.shapes.add_textbox(Inches(7.0), Inches(0.18), Inches(5.68), Inches(0.28))
    p_r = tb_r.text_frame.paragraphs[0]
    p_r.text = section_tag
    p_r.font.name = "Microsoft YaHei"
    p_r.font.size = Pt(9.5)
    p_r.font.bold = True
    p_r.font.color.rgb = C_DEEP
    p_r.alignment = PP_ALIGN.RIGHT

    hl = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(0.49), Inches(12.03), Inches(0.012))
    hl.fill.solid()
    hl.fill.fore_color.rgb = C_LIGHT
    hl.line.fill.background()

    tb_t = slide.shapes.add_textbox(Inches(0.65), Inches(0.60), Inches(12.03), Inches(0.54))
    tb_t.text_frame.word_wrap = True
    p_t = tb_t.text_frame.paragraphs[0]
    p_t.text = clean_text(title)
    p_t.font.name = "Microsoft YaHei"
    p_t.font.size = Pt(18.5)
    p_t.font.bold = True
    p_t.font.color.rgb = C_DEEP

    tb_s = slide.shapes.add_textbox(Inches(0.65), Inches(1.16), Inches(12.03), Inches(0.36))
    tb_s.text_frame.word_wrap = True
    p_s = tb_s.text_frame.paragraphs[0]
    p_s.text = clean_text(subtitle)
    p_s.font.name = "Microsoft YaHei"
    p_s.font.size = Pt(11.0)
    p_s.font.color.rgb = C_SUB


def _draw_slab(slide, x, y, w, h, sub, body, font_sz=10.5, accent_color=None):
    if accent_color is None:
        accent_color = C_DEEP
    card = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    card.fill.solid()
    card.fill.fore_color.rgb = C_PAPER
    card.line.color.rgb = C_LIGHT
    card.line.width = Pt(0.75)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, Inches(0.045), h)
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent_color
    bar.line.fill.background()

    tf = card.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.margin_left = Inches(0.20)
    tf.margin_right = Inches(0.16)
    tf.margin_top = Inches(0.11)
    tf.margin_bottom = Inches(0.08)

    p0 = tf.paragraphs[0]
    p0.text = clean_text(sub)
    p0.font.name = "Microsoft YaHei"
    p0.font.size = Pt(font_sz + 1.2)
    p0.font.bold = True
    p0.font.color.rgb = C_DEEP
    p0.space_after = Pt(4)

    clean_b = clean_text(body)
    eff_sz = font_sz
    if len(clean_b) > 200:
        eff_sz = max(9.2, font_sz - 0.8)
    if len(clean_b) > 280:
        eff_sz = max(8.8, font_sz - 1.3)

    for line in clean_b.split("\n"):
        p = tf.add_paragraph()
        p.text = line
        p.font.name = "Microsoft YaHei"
        p.font.size = Pt(eff_sz)
        p.font.color.rgb = C_INK
        p.space_after = Pt(2.5)


def _draw_callout(slide, text, repo_url=None):
    if not text and not repo_url:
        return
    y = Inches(6.46)
    h = Inches(0.52)
    box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), y, Inches(12.03), h)
    box.fill.solid()
    box.fill.fore_color.rgb = C_PAPER
    box.line.color.rgb = C_LIGHT
    box.line.width = Pt(0.75)

    bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), y, Inches(0.05), h)
    bar.fill.solid()
    bar.fill.fore_color.rgb = C_MID
    bar.line.fill.background()

    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf.margin_left = Inches(0.18)
    tf.margin_right = Inches(0.15)
    p = tf.paragraphs[0]
    r1 = p.add_run()
    r1.text = clean_text(text) + ("  " if repo_url else "")
    r1.font.name = "Microsoft YaHei"
    r1.font.size = Pt(10.2)
    r1.font.bold = True
    r1.font.color.rgb = C_DEEP

    if repo_url:
        r2 = p.add_run()
        r2.text = repo_url
        r2.font.name = "Consolas"
        r2.font.size = Pt(10.0)
        r2.font.bold = True
        r2.font.underline = True
        r2.font.color.rgb = C_DEEP
        r2.hyperlink.address = repo_url


def _draw_footer(slide, idx, total):
    hl = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(7.08), Inches(12.03), Inches(0.012))
    hl.fill.solid()
    hl.fill.fore_color.rgb = C_LIGHT
    hl.line.fill.background()

    tb_l = slide.shapes.add_textbox(Inches(0.65), Inches(7.12), Inches(8.8), Inches(0.28))
    p_l = tb_l.text_frame.paragraphs[0]
    p_l.text = "ROLLER (OSDI '22)  |  github.com/fakerUNcode/ucas-hias-parallel-computing-final"
    p_l.font.name = "Segoe UI"
    p_l.font.size = Pt(8.8)
    p_l.font.color.rgb = C_MID

    tb_r = slide.shapes.add_textbox(Inches(10.5), Inches(7.12), Inches(2.18), Inches(0.28))
    p_r = tb_r.text_frame.paragraphs[0]
    p_r.text = f"{idx} / {total}"
    p_r.font.name = "Segoe UI"
    p_r.font.size = Pt(9.0)
    p_r.font.bold = True
    p_r.font.color.rgb = C_SUB
    p_r.alignment = PP_ALIGN.RIGHT


def build_pptx(out_pptx):
    total = len(SLIDES)
    print(f"正在生成 {total} 页纯同色系 PPTX ...")
    prs = pptx.Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    for s in SLIDES:
        slide = prs.slides.add_slide(blank)
        stype = s.get("type", "cards")

        if stype == "cover":
            bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
            bg.fill.solid()
            bg.fill.fore_color.rgb = C_DEEP_DARK
            bg.line.fill.background()

            rail = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.16), Inches(7.5))
            rail.fill.solid()
            rail.fill.fore_color.rgb = C_MID
            rail.line.fill.background()

            tb_sec = slide.shapes.add_textbox(Inches(0.95), Inches(0.95), Inches(11.4), Inches(0.4))
            p_sec = tb_sec.text_frame.paragraphs[0]
            p_sec.text = s["section"]
            p_sec.font.name = "Segoe UI"
            p_sec.font.size = Pt(13)
            p_sec.font.bold = True
            p_sec.font.color.rgb = C_MID

            tb_t = slide.shapes.add_textbox(Inches(0.95), Inches(1.50), Inches(11.4), Inches(1.65))
            tb_t.text_frame.word_wrap = True
            p_t = tb_t.text_frame.paragraphs[0]
            p_t.text = clean_text(s["title"])
            p_t.font.name = "Microsoft YaHei"
            p_t.font.size = Pt(31)
            p_t.font.bold = True
            p_t.font.color.rgb = C_WHITE

            tb_sub = slide.shapes.add_textbox(Inches(0.95), Inches(3.25), Inches(11.4), Inches(0.90))
            tb_sub.text_frame.word_wrap = True
            p_sub = tb_sub.text_frame.paragraphs[0]
            p_sub.text = clean_text(s["subtitle"])
            p_sub.font.name = "Microsoft YaHei"
            p_sub.font.size = Pt(15.5)
            p_sub.font.color.rgb = C_LIGHT

            rule = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.95), Inches(4.25), Inches(11.4), Inches(0.02))
            rule.fill.solid()
            rule.fill.fore_color.rgb = C_MID
            rule.line.fill.background()

            tb_m = slide.shapes.add_textbox(Inches(0.95), Inches(4.48), Inches(11.4), Inches(1.95))
            tf_m = tb_m.text_frame
            tf_m.word_wrap = True
            for i, m in enumerate(s.get("meta", [])):
                p = tf_m.paragraphs[0] if i == 0 else tf_m.add_paragraph()
                p.text = "—  " + clean_text(m)
                p.font.name = "Microsoft YaHei"
                p.font.size = Pt(11.5)
                p.font.color.rgb = RGBColor(196, 210, 224)
                p.space_after = Pt(5)

            if s.get("repo_url"):
                rbox = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.95), Inches(6.48), Inches(11.4), Inches(0.46))
                rbox.fill.solid()
                rbox.fill.fore_color.rgb = C_DEEP
                rbox.line.color.rgb = C_MID
                rbox.line.width = Pt(0.8)
                tf_r = rbox.text_frame
                tf_r.vertical_anchor = MSO_ANCHOR.MIDDLE
                tf_r.margin_left = Inches(0.18)
                pr = tf_r.paragraphs[0]
                run_lbl = pr.add_run()
                run_lbl.text = "GitHub Repository (Code, Report & Learning Guide):  "
                run_lbl.font.name = "Segoe UI"
                run_lbl.font.size = Pt(10.5)
                run_lbl.font.color.rgb = C_LIGHT
                run_url = pr.add_run()
                run_url.text = s["repo_url"]
                run_url.font.name = "Consolas"
                run_url.font.size = Pt(10.5)
                run_url.font.bold = True
                run_url.font.underline = True
                run_url.font.color.rgb = C_WHITE
                run_url.hyperlink.address = s["repo_url"]

        elif stype == "divider":
            bg = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(7.5))
            bg.fill.solid()
            bg.fill.fore_color.rgb = C_DEEP
            bg.line.fill.background()

            rail = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(0.16), Inches(7.5))
            rail.fill.solid()
            rail.fill.fore_color.rgb = C_MID
            rail.line.fill.background()

            tb_sec = slide.shapes.add_textbox(Inches(1.1), Inches(1.95), Inches(11.0), Inches(0.45))
            p_sec = tb_sec.text_frame.paragraphs[0]
            p_sec.text = s["section"]
            p_sec.font.name = "Segoe UI"
            p_sec.font.size = Pt(14)
            p_sec.font.bold = True
            p_sec.font.color.rgb = C_LIGHT

            bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1.1), Inches(2.48), Inches(1.6), Inches(0.05))
            bar.fill.solid()
            bar.fill.fore_color.rgb = C_MID
            bar.line.fill.background()

            tb_t = slide.shapes.add_textbox(Inches(1.1), Inches(2.74), Inches(11.2), Inches(1.35))
            tb_t.text_frame.word_wrap = True
            p_t = tb_t.text_frame.paragraphs[0]
            p_t.text = clean_text(s["title"])
            p_t.font.name = "Microsoft YaHei"
            p_t.font.size = Pt(34)
            p_t.font.bold = True
            p_t.font.color.rgb = C_WHITE

            tb_s = slide.shapes.add_textbox(Inches(1.1), Inches(4.18), Inches(11.0), Inches(1.15))
            tb_s.text_frame.word_wrap = True
            p_s = tb_s.text_frame.paragraphs[0]
            p_s.text = clean_text(s["subtitle"])
            p_s.font.name = "Microsoft YaHei"
            p_s.font.size = Pt(16)
            p_s.font.color.rgb = C_LIGHT

            tb_f = slide.shapes.add_textbox(Inches(1.1), Inches(6.75), Inches(11.2), Inches(0.35))
            p_f = tb_f.text_frame.paragraphs[0]
            p_f.text = f"UCAS HIAS · Parallel Computing Final Project   |   {s['id']} / {total}"
            p_f.font.name = "Segoe UI"
            p_f.font.size = Pt(9.5)
            p_f.font.color.rgb = C_MID

        elif stype == "toc":
            _draw_canvas_and_header(slide, s["section"], s["title"], s["subtitle"])
            items = s.get("items", [])
            rows_n = 3 if len(items) > 6 else 2
            row_step = Inches(1.68) if rows_n == 3 else Inches(2.25)
            card_h = Inches(1.48) if rows_n == 3 else Inches(1.95)
            top_y = Inches(1.76) if rows_n == 3 else Inches(1.85)
            for idx, item in enumerate(items):
                r, c = idx // 3, idx % 3
                x = Inches(0.65) + c * Inches(4.08)
                y = top_y + r * row_step
                ls = item.split("\n")
                _draw_slab(slide, x, y, Inches(3.86), card_h, ls[0], ls[1] if len(ls) > 1 else "",
                           font_sz=10.5 if rows_n == 3 else 11.0,
                           accent_color=C_DEEP if idx < 6 else C_MID)
            _draw_footer(slide, s["id"], total)

        elif stype == "split_img":
            _draw_canvas_and_header(slide, s["section"], s["title"], s["subtitle"])
            points = s.get("points", [])
            callout = s.get("callout", "")
            avail_h = Inches(4.65) if callout else Inches(5.20)
            top_y = Inches(1.66)
            left_w = Inches(6.02)
            gap = Inches(0.12)
            n_pts = len(points)
            card_h = (avail_h - gap * (n_pts - 1)) / max(n_pts, 1)
            for i, pt in enumerate(points):
                cy = top_y + i * (card_h + gap)
                _draw_slab(slide, Inches(0.65), cy, left_w, card_h, pt["subtitle"], pt["body"], font_sz=10.0,
                           accent_color=C_DEEP if i == 0 else C_MID)

            img_x = Inches(6.88)
            img_w = Inches(5.80)
            img_h = avail_h - Inches(0.32)
            add_picture_fit(slide, s["img"], img_x, top_y, img_w, img_h)

            tb_cap = slide.shapes.add_textbox(img_x, top_y + img_h + Inches(0.03), img_w, Inches(0.30))
            tb_cap.text_frame.word_wrap = True
            p_cap = tb_cap.text_frame.paragraphs[0]
            p_cap.text = clean_text(s.get("img_caption", ""))
            p_cap.font.name = "Microsoft YaHei"
            p_cap.font.size = Pt(8.8)
            p_cap.font.color.rgb = C_SUB
            p_cap.alignment = PP_ALIGN.CENTER

            _draw_callout(slide, callout, s.get("repo_url"))
            _draw_footer(slide, s["id"], total)

        elif stype == "full_img":
            _draw_canvas_and_header(slide, s["section"], s["title"], s["subtitle"])
            top_y = Inches(1.62)
            img_h = Inches(3.68)
            add_picture_fit(slide, s["img"], Inches(0.65), top_y, Inches(12.03), img_h)

            tb_cap = slide.shapes.add_textbox(Inches(0.65), top_y + img_h + Inches(0.02), Inches(12.03), Inches(0.24))
            p_cap = tb_cap.text_frame.paragraphs[0]
            p_cap.text = clean_text(s.get("img_caption", ""))
            p_cap.font.name = "Microsoft YaHei"
            p_cap.font.size = Pt(8.8)
            p_cap.font.color.rgb = C_SUB
            p_cap.alignment = PP_ALIGN.CENTER

            points = s.get("points", [])
            card_y = top_y + img_h + Inches(0.28)
            card_h = Inches(1.40)
            if len(points) == 2:
                cw = Inches(5.92)
                _draw_slab(slide, Inches(0.65), card_y, cw, card_h, points[0]["subtitle"], points[0]["body"], font_sz=9.6, accent_color=C_DEEP)
                _draw_slab(slide, Inches(6.76), card_y, cw, card_h, points[1]["subtitle"], points[1]["body"], font_sz=9.6, accent_color=C_MID)
            _draw_footer(slide, s["id"], total)

        elif stype == "table":
            _draw_canvas_and_header(slide, s["section"], s["title"], s["subtitle"])
            headers = s.get("headers", [])
            rows = s.get("rows", [])
            callout = s.get("callout", "")
            tbl_top = Inches(1.70)
            tbl_h = Inches(4.52) if (callout or s.get("repo_url")) else Inches(5.10)
            n_rows = len(rows) + 1
            n_cols = len(headers)
            shape = slide.shapes.add_table(n_rows, n_cols, Inches(0.65), tbl_top, Inches(12.03), tbl_h)
            tbl = shape.table
            col_w = int(Inches(12.03) / n_cols)
            for ci in range(n_cols):
                tbl.columns[ci].width = col_w

            for ci, h_txt in enumerate(headers):
                cell = tbl.cell(0, ci)
                cell.fill.solid()
                cell.fill.fore_color.rgb = C_LIGHT
                cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                p = cell.text_frame.paragraphs[0]
                p.text = clean_text(h_txt)
                p.font.name = "Microsoft YaHei"
                p.font.size = Pt(10.2)
                p.font.bold = True
                p.font.color.rgb = C_DEEP

            row_font = 9.4 if len(rows) >= 6 else 10.0
            for ri, row in enumerate(rows):
                bg_c = C_WHITE if ri % 2 == 0 else C_PAPER
                for ci, val in enumerate(row):
                    cell = tbl.cell(ri + 1, ci)
                    cell.fill.solid()
                    cell.fill.fore_color.rgb = bg_c
                    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
                    p = cell.text_frame.paragraphs[0]
                    p.text = clean_text(val)
                    p.font.name = "Microsoft YaHei"
                    p.font.size = Pt(row_font)
                    p.font.bold = (ci == 0)
                    p.font.color.rgb = C_DEEP if ci == 0 else C_INK

            _draw_callout(slide, callout, s.get("repo_url"))
            _draw_footer(slide, s["id"], total)

        elif stype == "code_split":
            _draw_canvas_and_header(slide, s["section"], s["title"], s["subtitle"])
            callout = s.get("callout", "")
            avail_h = Inches(4.65) if callout else Inches(5.20)
            top_y = Inches(1.66)

            code_box = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), top_y, Inches(5.30), avail_h)
            code_box.fill.solid()
            code_box.fill.fore_color.rgb = C_CODE_BG
            code_box.line.color.rgb = C_MID
            code_box.line.width = Pt(1.0)
            tf_c = code_box.text_frame
            tf_c.word_wrap = True
            tf_c.vertical_anchor = MSO_ANCHOR.TOP
            tf_c.margin_left = Inches(0.18)
            tf_c.margin_right = Inches(0.14)
            tf_c.margin_top = Inches(0.16)
            for li, cl in enumerate(s.get("code", "").split("\n")):
                p = tf_c.paragraphs[0] if li == 0 else tf_c.add_paragraph()
                p.text = cl
                p.font.name = "Consolas"
                p.font.size = Pt(9.8)
                p.font.color.rgb = C_DEEP if cl.strip().startswith("//") else C_INK
                p.space_after = Pt(2)

            points = s.get("points", [])
            n_pts = len(points)
            gap = Inches(0.12)
            card_h = (avail_h - gap * (n_pts - 1)) / max(n_pts, 1)
            for i, pt in enumerate(points):
                cy = top_y + i * (card_h + gap)
                _draw_slab(slide, Inches(6.12), cy, Inches(6.56), card_h, pt["subtitle"], pt["body"], font_sz=9.8,
                           accent_color=C_DEEP if i == 0 else C_MID)

            _draw_callout(slide, callout, s.get("repo_url"))
            _draw_footer(slide, s["id"], total)

        else:
            _draw_canvas_and_header(slide, s["section"], s["title"], s["subtitle"])
            points = s.get("points", [])
            callout = s.get("callout", "")
            top_y = Inches(1.66)
            avail_h = Inches(4.65) if (callout or s.get("repo_url")) else Inches(5.22)

            if len(points) == 2:
                ch = (avail_h - Inches(0.16)) / 2
                for i, pt in enumerate(points):
                    cy = top_y + i * (ch + Inches(0.16))
                    _draw_slab(slide, Inches(0.65), cy, Inches(12.03), ch, pt["subtitle"], pt["body"], font_sz=11.0,
                               accent_color=C_DEEP if i == 0 else C_MID)
            elif len(points) == 3:
                ch = (avail_h - Inches(0.24)) / 3
                for i, pt in enumerate(points):
                    cy = top_y + i * (ch + Inches(0.12))
                    _draw_slab(slide, Inches(0.65), cy, Inches(12.03), ch, pt["subtitle"], pt["body"], font_sz=10.2,
                               accent_color=C_DEEP if i == 0 else C_MID)
            elif len(points) >= 4:
                cw = Inches(5.90)
                ch = (avail_h - Inches(0.16)) / 2
                for i, pt in enumerate(points[:4]):
                    c, r = i % 2, i // 2
                    cx = Inches(0.65) + c * Inches(6.13)
                    cy = top_y + r * (ch + Inches(0.16))
                    _draw_slab(slide, cx, cy, cw, ch, pt["subtitle"], pt["body"], font_sz=10.0,
                               accent_color=C_DEEP if r == 0 else C_MID)

            _draw_callout(slide, callout, s.get("repo_url"))
            _draw_footer(slide, s["id"], total)

    prs.save(out_pptx)
    print(f"PPTX 保存成功: {out_pptx} ({os.path.getsize(out_pptx):,} bytes)")


def format_html_text(txt: str) -> str:
    t = html.escape(clean_text(txt))
    t = re.sub(r"(?<![A-Za-z0-9_])&#x27;([A-Za-z][^&#\u4e00-\u9fff]{18,})&#x27;", r"<span class='en-quote'>“\1”</span>", t)
    t = t.replace("\n", "<br>")
    return t


def build_interactive_html(out_html, asset_prefix="../", embed_local_wenkai=False):
    """
    生成高斯模糊 + 哑光质感视效混用（严禁液态玻璃）、纯同色系三档渐变（深蓝雾白 / 墨绿奶绿）
    且支持浅/深双主题与键盘导航的交互式演示 HTML（同时通过 @media print 无缝导出全量高清 PDF）。
    """
    total = len(SLIDES)
    wenkai_link = ""
    if embed_local_wenkai and os.path.exists(VENDOR_WENKAI_CSS):
        wenkai_uri = "file:///" + os.path.abspath(VENDOR_WENKAI_CSS).replace("\\", "/")
        wenkai_link = f'<link rel="stylesheet" href="{wenkai_uri}">'

    # 目录抽屉索引项
    drawer_items = []
    for s in SLIDES:
        drawer_items.append(
            f'<button class="drawer-item" type="button" onclick="goSlide({s["id"] - 1})">'
            f'<span class="drawer-num">{s["id"]:02d}</span>'
            f'<span class="drawer-title">{html.escape(clean_text(s["title"]))}</span>'
            f'</button>'
        )

    slides_html = []
    for idx_s, s in enumerate(SLIDES):
        st = s.get("type", "cards")
        active_cls = " is-active" if idx_s == 0 else ""
        if st == "cover":
            meta_li = "".join([f"<li>{html.escape(clean_text(m))}</li>" for m in s.get("meta", [])])
            repo_h = ""
            if s.get("repo_url"):
                u = html.escape(s["repo_url"])
                repo_h = f"<div class='cover-repo'>GitHub Repository (Code, Report &amp; Learning Guide): <a href='{u}' target='_blank' rel='noopener'>{u}</a></div>"
            slides_html.append(f"""
<section class="slide slide-cover{active_cls}" data-slide="{idx_s}">
  <div class="cover-sec">{html.escape(s['section'])}</div>
  <h1 class="cover-title">{html.escape(clean_text(s['title']))}</h1>
  <div class="cover-sub">{html.escape(clean_text(s['subtitle']))}</div>
  <div class="cover-rule"></div>
  <ul class="cover-meta">{meta_li}</ul>
  {repo_h}
</section>""")
        elif st == "divider":
            slides_html.append(f"""
<section class="slide slide-divider{active_cls}" data-slide="{idx_s}">
  <div class="div-sec">{html.escape(s['section'])}</div>
  <div class="div-bar"></div>
  <h2 class="div-title">{html.escape(clean_text(s['title']))}</h2>
  <p class="div-sub">{html.escape(clean_text(s['subtitle']))}</p>
  <div class="div-foot">UCAS HIAS · Parallel Computing Final Project &nbsp;|&nbsp; <span class="slide-num-tab">{s['id']:02d} / {total}</span></div>
</section>""")
        else:
            body_html = ""
            if st == "toc":
                cards = []
                items = s.get("items", [])
                toc_cls = "toc-grid3" if len(items) > 6 else "toc-grid"
                for idx, it in enumerate(items):
                    ls = it.split("\n")
                    cls = "slab sec" if idx >= 6 else "slab"
                    sub_h = f"<div class='slab-b compact'>{html.escape(ls[1])}</div>" if len(ls) > 1 else ""
                    cards.append(f"<div class='{cls}'><div class='slab-t'>{html.escape(ls[0])}</div>{sub_h}</div>")
                body_html = f"<div class='{toc_cls}'>{''.join(cards)}</div>"
            elif st == "split_img":
                pts_html = []
                for i, p in enumerate(s.get("points", [])):
                    cmp_cls = " compact" if len(p["body"]) > 160 or len(s.get("points", [])) >= 3 else ""
                    s_cls = "slab" if i == 0 else "slab sec"
                    pts_html.append(f"<div class='{s_cls}'><div class='slab-t'>{html.escape(clean_text(p['subtitle']))}</div><div class='slab-b{cmp_cls}'>{format_html_text(p['body'])}</div></div>")
                body_html = f"""
<div class="split-wrap">
  <div class="cards-col">{''.join(pts_html)}</div>
  <div class="img-panel">
    <img src="{asset_prefix}{s['img']}" alt="figure"/>
    <div class="img-cap">{html.escape(clean_text(s.get('img_caption', '')))}</div>
  </div>
</div>"""
            elif st == "full_img":
                pts_html = []
                for i, p in enumerate(s.get("points", [])):
                    s_cls = "slab" if i == 0 else "slab sec"
                    pts_html.append(f"<div class='{s_cls}'><div class='slab-t'>{html.escape(clean_text(p['subtitle']))}</div><div class='slab-b compact'>{format_html_text(p['body'])}</div></div>")
                body_html = f"""
<div class="fullimg-wrap">
  <div class="fullimg-box">
    <img src="{asset_prefix}{s['img']}" alt="figure"/>
    <div class="img-cap">{html.escape(clean_text(s.get('img_caption', '')))}</div>
  </div>
  <div class="fullimg-pts">{''.join(pts_html)}</div>
</div>"""
            elif st == "table":
                ths = "".join([f"<th>{html.escape(clean_text(h))}</th>" for h in s.get("headers", [])])
                trs = []
                for r in s.get("rows", []):
                    tds = "".join([f"<td>{html.escape(clean_text(v))}</td>" for v in r])
                    trs.append(f"<tr>{tds}</tr>")
                body_html = f"<table class='tbl-book'><thead><tr>{ths}</tr></thead><tbody>{''.join(trs)}</tbody></table>"
            elif st == "code_split":
                pts_html = []
                for i, p in enumerate(s.get("points", [])):
                    s_cls = "slab" if i == 0 else "slab sec"
                    pts_html.append(f"<div class='{s_cls}'><div class='slab-t'>{html.escape(clean_text(p['subtitle']))}</div><div class='slab-b compact'>{format_html_text(p['body'])}</div></div>")
                body_html = f"""
<div class="code-wrap">
  <pre class="code-box">{html.escape(s.get('code', ''))}</pre>
  <div class="cards-col">{''.join(pts_html)}</div>
</div>"""
            else:
                pts = s.get("points", [])
                wrap_cls = "cards-grid2" if len(pts) >= 4 else "cards-col"
                pts_html = []
                for i, p in enumerate(pts[:4]):
                    cmp_cls = " compact" if len(p["body"]) > 190 or len(pts) >= 3 else ""
                    s_cls = "slab" if i < 2 else "slab sec"
                    pts_html.append(f"<div class='{s_cls}'><div class='slab-t'>{html.escape(clean_text(p['subtitle']))}</div><div class='slab-b{cmp_cls}'>{format_html_text(p['body'])}</div></div>")
                body_html = f"<div class='{wrap_cls}'>{''.join(pts_html)}</div>"

            callout_h = ""
            if s.get("callout") or s.get("repo_url"):
                c_txt = html.escape(clean_text(s.get("callout", "")))
                r_link = f"<a href='{html.escape(s['repo_url'])}' target='_blank' rel='noopener'>{html.escape(s['repo_url'])}</a>" if s.get("repo_url") else ""
                callout_h = f"<div class='callout'>{c_txt}{r_link}</div>"

            slides_html.append(f"""
<section class="slide{active_cls}" data-slide="{idx_s}">
  <div class="top-meta">
    <span class="top-left">UCAS HIAS · Parallel Computing Final Project</span>
    <span class="top-right">{html.escape(s['section'])}</span>
  </div>
  <div class="hdr-title-zone">
    <h2 class="sl-title">{html.escape(clean_text(s['title']))}</h2>
    <p class="sl-sub">{html.escape(clean_text(s['subtitle']))}</p>
  </div>
  <div class="sl-body">{body_html}</div>
  {callout_h}
  <div class="sl-foot">
    <span>ROLLER (OSDI '22) &nbsp;|&nbsp; <a href="{html.escape(REPO_URL)}" target="_blank" rel="noopener">github.com/fakerUNcode/ucas-hias-parallel-computing-final</a></span>
    <span class="slide-num-tab">{s['id']:02d} / {total}</span>
  </div>
</section>""")

    full_doc = f"""<!DOCTYPE html>
<html lang="zh-CN" data-palette="navy">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="color-scheme" content="light dark">
<title>UCAS HIAS Parallel Computing Final Project — ROLLER (OSDI '22)</title>
{wenkai_link}
<script>
(function() {{
  try {{
    var savedTheme = localStorage.getItem('roller_deck_theme');
    var savedPal = localStorage.getItem('roller_deck_palette');
    if (savedTheme === 'light' || savedTheme === 'dark') {{
      document.documentElement.setAttribute('data-theme', savedTheme);
    }}
    if (savedPal === 'navy' || savedPal === 'forest') {{
      document.documentElement.setAttribute('data-palette', savedPal);
    }}
  }} catch (e) {{}}
}})();
</script>
<style>
  @page {{ size: 16in 9in; margin: 0; }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}

  /* ===== Tone-on-Tone Option 1: Deep Navy -> Mist Blue -> Moon White (Light) ===== */
  :root {{
    color-scheme: light dark;
    --tone-deep: #1F3A5F;
    --tone-deep-dark: #142640;
    --tone-mid: #6E8CA8;
    --tone-light: #DCE6EE;

    --bg-page: #DCE6EE;
    --bg-grid-line: rgba(31, 58, 95, 0.06);
    --bg-watermark: rgba(31, 58, 95, 0.045);

    --surface-blur: rgba(244, 248, 251, 0.78);
    --surface-canvas: #FCFDFE;
    --surface-slab: #F4F7FA;
    --surface-elevated: #FFFFFF;
    --surface-recessed: rgba(110, 140, 168, 0.18);
    --border-subtle: rgba(31, 58, 95, 0.14);

    --shadow-card: 0 12px 32px -16px rgba(31, 58, 95, 0.20), 0 2px 6px rgba(31, 58, 95, 0.06);
    --shadow-float: 0 18px 40px -16px rgba(31, 58, 95, 0.24), 0 2px 8px rgba(31, 58, 95, 0.08);
    --recess-inner-shadow:
      inset 2px 3px 8px rgba(31, 58, 95, 0.12),
      inset -1px -1px 3px rgba(255, 255, 255, 0.72);

    --text-main: #182940;
    --text-sub: #4A5D73;
    --text-muted: #6E8CA8;
    --tbl-head-bg: #EBF1F6;
    --quote-bg: #E9F0F6;
    --code-bg: #F5F8FB;
    --ease-spring: cubic-bezier(0.34, 1.56, 0.64, 1);
  }}

  /* ===== Tone-on-Tone Option 2: Ink Forest -> Sage -> Milk Green (Light) ===== */
  [data-palette="forest"] {{
    --tone-deep: #2E463B;
    --tone-deep-dark: #1E3028;
    --tone-mid: #748E72;
    --tone-light: #E6EBE0;

    --bg-page: #E6EBE0;
    --bg-grid-line: rgba(46, 70, 59, 0.06);
    --bg-watermark: rgba(46, 70, 59, 0.045);

    --surface-blur: rgba(246, 249, 243, 0.80);
    --surface-canvas: #FCFDFB;
    --surface-slab: #F3F6EF;
    --surface-elevated: #FFFFFF;
    --surface-recessed: rgba(156, 175, 136, 0.22);
    --border-subtle: rgba(46, 70, 59, 0.15);

    --shadow-card: 0 12px 32px -16px rgba(46, 70, 59, 0.18), 0 2px 6px rgba(46, 70, 59, 0.06);
    --shadow-float: 0 18px 40px -16px rgba(46, 70, 59, 0.22), 0 2px 8px rgba(46, 70, 59, 0.08);
    --recess-inner-shadow:
      inset 2px 3px 8px rgba(46, 70, 59, 0.12),
      inset -1px -1px 3px rgba(255, 255, 255, 0.72);

    --text-main: #1F3028;
    --text-sub: #475E52;
    --text-muted: #6C8272;
    --tbl-head-bg: #EBF0E6;
    --quote-bg: #EBF0E6;
    --code-bg: #F4F7F0;
  }}

  /* ===== Automatic Dark Mode + Explicit [data-theme="dark"] ===== */
  @media (prefers-color-scheme: dark) {{
    :root:not([data-theme="light"]) {{
      --tone-deep: #DCE6EE;
      --tone-deep-dark: #111D2D;
      --tone-mid: #7FA0BE;
      --tone-light: #263A54;
      --bg-page: #101A28;
      --bg-grid-line: rgba(220, 230, 238, 0.05);
      --bg-watermark: rgba(220, 230, 238, 0.035);
      --surface-blur: rgba(20, 34, 52, 0.78);
      --surface-canvas: #162436;
      --surface-slab: #1D2E44;
      --surface-elevated: #22354E;
      --surface-recessed: rgba(9, 15, 24, 0.62);
      --border-subtle: rgba(220, 230, 238, 0.14);
      --shadow-card: 0 14px 34px -14px rgba(0, 0, 0, 0.54);
      --shadow-float: 0 18px 42px -16px rgba(0, 0, 0, 0.65);
      --recess-inner-shadow: inset 2px 3px 10px rgba(0, 0, 0, 0.62), inset -1px -1px 2px rgba(220, 230, 238, 0.07);
      --text-main: #EDF2F7;
      --text-sub: #B8C8D8;
      --text-muted: #8AA2BA;
      --tbl-head-bg: #233750;
      --quote-bg: #243952;
      --code-bg: #121E2D;
    }}
  }}
  [data-theme="dark"] {{
    --tone-deep: #DCE6EE;
    --tone-deep-dark: #111D2D;
    --tone-mid: #7FA0BE;
    --tone-light: #263A54;
    --bg-page: #101A28;
    --bg-grid-line: rgba(220, 230, 238, 0.05);
    --bg-watermark: rgba(220, 230, 238, 0.035);
    --surface-blur: rgba(20, 34, 52, 0.78);
    --surface-canvas: #162436;
    --surface-slab: #1D2E44;
    --surface-elevated: #22354E;
    --surface-recessed: rgba(9, 15, 24, 0.62);
    --border-subtle: rgba(220, 230, 238, 0.14);
    --shadow-card: 0 14px 34px -14px rgba(0, 0, 0, 0.54);
    --shadow-float: 0 18px 42px -16px rgba(0, 0, 0, 0.65);
    --recess-inner-shadow: inset 2px 3px 10px rgba(0, 0, 0, 0.62), inset -1px -1px 2px rgba(220, 230, 238, 0.07);
    --text-main: #EDF2F7;
    --text-sub: #B8C8D8;
    --text-muted: #8AA2BA;
    --tbl-head-bg: #233750;
    --quote-bg: #243952;
    --code-bg: #121E2D;
  }}
  [data-theme="dark"][data-palette="forest"] {{
    --tone-deep: #E6EBE0;
    --tone-deep-dark: #15221C;
    --tone-mid: #9CAF88;
    --tone-light: #2B4035;
    --bg-page: #111B16;
    --surface-blur: rgba(22, 35, 29, 0.80);
    --surface-canvas: #182720;
    --surface-slab: #20332A;
    --surface-elevated: #273E33;
    --border-subtle: rgba(230, 235, 224, 0.14);
    --text-main: #EFF3EB;
    --text-sub: #C1CEBC;
    --text-muted: #93A893;
    --tbl-head-bg: #273D32;
    --quote-bg: #284034;
    --code-bg: #13201A;
  }}

  body {{
    margin: 0; padding: 0;
    background-color: var(--bg-page);
    color: var(--text-main);
    font-family: "LXGW WenKai Screen", "LXGW WenKai", "PingFang SC", "Microsoft YaHei", sans-serif;
    min-height: 100vh;
    overflow-x: hidden;
  }}

  /* Depth Plane: 64px coordinate grid + matte SVG grain + quiet watermark (NO Liquid Glass) */
  .depth-plane {{
    position: fixed; inset: 0; z-index: 0; pointer-events: none;
    background-image:
      linear-gradient(to right, var(--bg-grid-line) 1px, transparent 1px),
      linear-gradient(to bottom, var(--bg-grid-line) 1px, transparent 1px);
    background-size: 64px 64px;
  }}
  .matte-grain-svg {{
    position: fixed; inset: 0; width: 100%; height: 100%; z-index: 0;
    pointer-events: none; opacity: 0.045;
  }}
  .depth-watermark {{
    position: fixed; right: 32px; bottom: 88px; z-index: 0; pointer-events: none;
    font-family: Consolas, monospace; font-size: 64px; font-weight: 800;
    letter-spacing: 6px; color: var(--bg-watermark); user-select: none;
  }}

  /* Presentation Stage (Screen interactive mode) */
  .deck-stage {{
    position: relative; z-index: 1;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    min-height: 100vh; padding: 28px 24px 96px 24px;
  }}
  body.overview-mode .deck-stage {{
    justify-content: flex-start; gap: 28px;
  }}

  /* Slide Surface: Tactile Matte Slab (16:9 aspect) */
  .slide {{
    width: min(94vw, 1340px);
    aspect-ratio: 16 / 9;
    background: var(--surface-canvas);
    border: 1px solid var(--border-subtle);
    border-top: 5px solid var(--tone-deep);
    box-shadow: var(--shadow-card);
    position: relative; overflow: hidden;
    display: none; flex-direction: column;
  }}
  .slide.is-active,
  body.overview-mode .slide {{
    display: flex;
  }}

  /* Cover Slide (Deep Tone-on-Tone) */
  .slide-cover {{
    background: linear-gradient(155deg, var(--tone-deep) 0%, var(--tone-deep-dark) 75%);
    color: #FFFFFF;
    padding: 5.5% 7.2%;
    justify-content: center;
    border-top: none;
    border-left: 14px solid var(--tone-mid);
  }}
  [data-theme="dark"] .slide-cover {{
    background: linear-gradient(155deg, #1F3A5F 0%, #101C2C 75%);
  }}
  [data-theme="dark"][data-palette="forest"] .slide-cover {{
    background: linear-gradient(155deg, #2E463B 0%, #15221C 75%);
  }}
  .cover-sec {{ color: #B4C7D9; font-family: "Segoe UI", sans-serif; font-size: 16px; font-weight: 600; letter-spacing: 0.6px; margin-bottom: 14px; }}
  .cover-title {{ font-family: "Microsoft YaHei", "Segoe UI", sans-serif; font-size: clamp(26px, 2.9vw, 42px); font-weight: 800; line-height: 1.2; margin: 0 0 14px 0; color: #FFFFFF; }}
  .cover-sub {{ font-size: clamp(15px, 1.45vw, 21px); color: #DCE6EE; margin-bottom: 22px; line-height: 1.45; }}
  .cover-rule {{ height: 1.5px; width: 100%; background: rgba(220, 230, 238, 0.36); margin-bottom: 18px; }}
  .cover-meta {{ list-style: none; padding: 0; margin: 0 0 22px 0; }}
  .cover-meta li {{ font-size: clamp(12.5px, 1.1vw, 15.5px); color: #CFDCE8; margin-bottom: 7px; line-height: 1.42; }}
  .cover-meta li::before {{ content: "—  "; color: #90ABC4; }}
  .cover-repo {{
    background: rgba(255, 255, 255, 0.08);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(220, 230, 238, 0.34);
    padding: 10px 16px; font-size: 14px; color: #DCE6EE;
  }}
  .cover-repo a {{ color: #FFFFFF; font-family: Consolas, monospace; font-weight: 700; text-decoration: underline; margin-left: 8px; }}

  /* Standard Editorial Slide Chrome */
  .top-meta {{
    display: flex; justify-content: space-between; align-items: center;
    padding: 12px 4.8% 7px 4.8%; border-bottom: 1px solid var(--border-subtle);
    font-size: 12.5px;
  }}
  .top-left {{ color: var(--text-muted); font-family: "Segoe UI", sans-serif; font-weight: 500; }}
  .top-right {{ color: var(--tone-deep); font-weight: 700; }}

  .hdr-title-zone {{ padding: 10px 4.8% 5px 4.8%; }}
  .sl-title {{ font-family: "Microsoft YaHei", sans-serif; font-size: clamp(18px, 1.75vw, 24px); font-weight: 800; color: var(--tone-deep); margin: 0 0 3px 0; line-height: 1.25; }}
  .sl-sub {{ font-size: clamp(12px, 1.0vw, 14.5px); color: var(--text-sub); margin: 0; }}

  .sl-body {{ flex: 1; padding: 6px 4.8%; display: flex; flex-direction: column; gap: 10px; overflow: hidden; }}
  .sl-foot {{
    height: 34px; border-top: 1px solid var(--border-subtle); margin: 0 4.8%;
    display: flex; justify-content: space-between; align-items: center;
    font-family: "Segoe UI", sans-serif; font-size: 11.5px; color: var(--text-muted);
  }}
  .sl-foot a {{ color: var(--text-muted); text-decoration: none; }}
  .slide-num-tab {{ font-variant-numeric: tabular-nums; font-weight: 700; }}

  .callout {{
    margin: 2px 4.8% 7px 4.8%; background: var(--surface-slab);
    border: 1px solid var(--border-subtle); border-left: 4px solid var(--tone-mid);
    padding: 8px 14px; font-size: 13.2px; color: var(--tone-deep); font-weight: 600;
  }}
  .callout a {{ color: var(--tone-deep); font-family: Consolas, monospace; text-decoration: underline; margin-left: 8px; }}

  /* Matte Content Slabs */
  .cards-col {{ display: flex; flex-direction: column; gap: 10px; height: 100%; }}
  .cards-grid2 {{ display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 12px; height: 100%; }}
  .slab {{
    background: var(--surface-slab); border: 1px solid var(--border-subtle); border-left: 4px solid var(--tone-deep);
    padding: 11px 16px; display: flex; flex-direction: column; justify-content: center;
    flex: 1; overflow: hidden;
  }}
  .slab.sec {{ border-left-color: var(--tone-mid); }}
  .slab-t {{ font-family: "Microsoft YaHei", sans-serif; font-size: 15px; font-weight: 700; color: var(--tone-deep); margin-bottom: 4px; }}
  .slab-b {{ font-size: 13.5px; color: var(--text-main); line-height: 1.5; }}
  .slab-b.compact {{ font-size: 12.6px; line-height: 1.44; }}
  .en-quote {{ font-style: italic; color: var(--text-sub); background: var(--quote-bg); padding: 1px 4px; }}

  .split-wrap {{ display: grid; grid-template-columns: 1.04fr 0.96fr; gap: 16px; height: 100%; align-items: stretch; }}
  .img-panel {{
    background: #FFFFFF; border: 1px solid var(--border-subtle); padding: 8px;
    display: flex; flex-direction: column; align-items: center; justify-content: center; overflow: hidden;
  }}
  .img-panel img {{ max-width: 100%; max-height: 86%; object-fit: contain; }}
  .img-cap {{ font-size: 11.5px; color: #4A5D73; margin-top: 5px; text-align: center; }}

  .fullimg-wrap {{ display: flex; flex-direction: column; gap: 9px; height: 100%; }}
  .fullimg-box {{
    background: #FFFFFF; border: 1px solid var(--border-subtle); padding: 7px; height: 64%;
    display: flex; flex-direction: column; align-items: center; justify-content: center; overflow: hidden;
  }}
  .fullimg-box img {{ max-width: 100%; max-height: 88%; object-fit: contain; }}
  .fullimg-pts {{ display: grid; grid-template-columns: 1fr 1fr; gap: 12px; flex: 1; }}

  .tbl-book {{ width: 100%; border-collapse: collapse; font-size: 13px; border-top: 2px solid var(--tone-deep); border-bottom: 2px solid var(--tone-deep); }}
  .tbl-book th {{ background: var(--tbl-head-bg); color: var(--tone-deep); font-family: "Microsoft YaHei", sans-serif; font-weight: 700; padding: 9px 10px; text-align: left; border-bottom: 1.2px solid var(--tone-deep); }}
  .tbl-book td {{ padding: 8.5px 10px; border-bottom: 0.6px solid var(--border-subtle); color: var(--text-main); line-height: 1.42; }}
  .tbl-book tr:nth-child(even) td {{ background: var(--surface-slab); }}
  .tbl-book td:first-child {{ font-weight: 700; color: var(--tone-deep); }}

  /* Section Divider Slide (Tone-on-Tone Deep Editorial) */
  .slide-divider {{
    background: linear-gradient(145deg, var(--tone-deep) 0%, var(--tone-deep-dark) 82%);
    color: #FFFFFF;
    padding: 8% 8.5%;
    justify-content: center;
    border-top: none;
    border-left: 14px solid var(--tone-mid);
  }}
  [data-theme="dark"] .slide-divider {{
    background: linear-gradient(145deg, #1F3A5F 0%, #101C2C 82%);
  }}
  [data-theme="dark"][data-palette="forest"] .slide-divider {{
    background: linear-gradient(145deg, #2E463B 0%, #15221C 82%);
  }}
  .div-sec {{ color: #B4C7D9; font-family: "Segoe UI", sans-serif; font-size: 17px; font-weight: 600; letter-spacing: 0.8px; margin-bottom: 14px; }}
  .div-bar {{ width: 112px; height: 4px; background: #90ABC4; margin-bottom: 22px; }}
  .div-title {{ font-family: "Microsoft YaHei", "Segoe UI", sans-serif; font-size: clamp(28px, 3.1vw, 44px); font-weight: 800; color: #FFFFFF; margin: 0 0 16px 0; line-height: 1.22; }}
  .div-sub {{ font-size: clamp(16px, 1.5vw, 21px); color: #DCE6EE; line-height: 1.48; margin: 0; max-width: 85%; }}
  .div-foot {{ position: absolute; bottom: 5%; left: 8.5%; font-family: "Segoe UI", sans-serif; font-size: 13px; color: #9DB4C9; }}

  .toc-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); grid-template-rows: repeat(2, 1fr); gap: 14px; height: 100%; padding: 8px 0; }}
  .toc-grid3 {{ display: grid; grid-template-columns: repeat(3, 1fr); grid-template-rows: repeat(3, 1fr); gap: 12px; height: 100%; padding: 4px 0; }}
  .code-wrap {{ display: grid; grid-template-columns: 0.88fr 1.12fr; gap: 14px; height: 100%; }}
  .code-box {{
    background: var(--code-bg); color: var(--text-main); border: 1px solid var(--border-subtle); border-top: 2.5px solid var(--tone-deep);
    padding: 12px 14px; font-family: Consolas, monospace; font-size: 12.2px; line-height: 1.46; white-space: pre-wrap; overflow: hidden; margin: 0;
  }}

  /* ===== Gaussian Blur Floating Control Dock + Recessed Milled Controls ===== */
  .control-dock {{
    position: fixed; bottom: 16px; left: 50%; transform: translateX(-50%);
    z-index: 30; display: flex; align-items: center; gap: 9px;
    padding: 7px 13px; border-radius: 15px;
    background: var(--surface-blur);
    backdrop-filter: blur(22px);
    -webkit-backdrop-filter: blur(22px);
    border: 1px solid var(--border-subtle);
    box-shadow: var(--shadow-float);
    width: max-content; max-width: 96vw; flex-wrap: nowrap; justify-content: center;
  }}
  @media (max-width: 980px) {{
    .control-dock {{ flex-wrap: wrap; width: auto; }}
  }}
  .dock-btn {{
    border: 1px solid var(--border-subtle); background: var(--surface-elevated);
    color: var(--text-main); border-radius: 9px; padding: 5px 10px;
    font-size: 12px; font-weight: 600; cursor: pointer; white-space: nowrap; flex-shrink: 0;
    transition: transform 0.16s var(--ease-spring), box-shadow 0.16s ease;
  }}
  .dock-btn:hover {{ transform: translateY(-1.5px); }}
  .dock-btn:active {{ transform: translateY(1px) scale(0.98); box-shadow: var(--recess-inner-shadow); }}
  .dock-counter {{
    font-family: Consolas, monospace; font-variant-numeric: tabular-nums;
    font-size: 12px; font-weight: 700; color: var(--tone-deep); min-width: 54px; text-align: center;
    white-space: nowrap; flex-shrink: 0;
  }}

  /* Milled Recessed Track (Negative Depth) */
  .recessed-track {{
    width: 108px; height: 9px; border-radius: 99px; flex-shrink: 0;
    background: var(--surface-recessed);
    box-shadow: var(--recess-inner-shadow);
    cursor: pointer; position: relative; overflow: hidden;
  }}
  .recessed-fill {{
    height: 100%; width: 3%; background: var(--tone-deep);
    border-radius: 99px; transition: width 0.22s ease;
  }}
  .segmented-well {{
    display: inline-flex; padding: 3px; border-radius: 11px; gap: 3px; flex-shrink: 0;
    background: var(--surface-recessed);
    box-shadow: var(--recess-inner-shadow);
  }}
  .seg-btn {{
    border: none; background: transparent; color: var(--text-sub);
    font-size: 11.8px; font-weight: 600; padding: 4px 10px; border-radius: 8px;
    white-space: nowrap; flex-shrink: 0;
    cursor: pointer; transition: background 0.16s ease, color 0.16s ease;
  }}
  .seg-btn.active {{
    background: var(--surface-elevated); color: var(--tone-deep);
    box-shadow: 0 1px 3px rgba(0, 0, 0, 0.12);
  }}

  /* Gaussian Blur Slide Directory Drawer */
  .slide-drawer {{
    position: fixed; top: 18px; right: 18px; bottom: 82px; width: 340px; max-width: 90vw;
    z-index: 40; border-radius: 16px; padding: 14px;
    background: var(--surface-blur);
    backdrop-filter: blur(24px);
    -webkit-backdrop-filter: blur(24px);
    border: 1px solid var(--border-subtle);
    box-shadow: var(--shadow-float);
    display: none; flex-direction: column; gap: 8px;
  }}
  .slide-drawer.open {{ display: flex; }}
  .drawer-head {{
    display: flex; justify-content: space-between; align-items: center;
    padding-bottom: 8px; border-bottom: 1px solid var(--border-subtle);
    font-weight: 700; font-size: 13.5px; color: var(--tone-deep);
  }}
  .drawer-list {{ overflow-y: auto; display: flex; flex-direction: column; gap: 4px; }}
  .drawer-item {{
    display: flex; align-items: center; gap: 8px; text-align: left;
    border: 1px solid transparent; background: transparent; color: var(--text-main);
    padding: 6px 8px; border-radius: 8px; cursor: pointer; font-size: 12px;
  }}
  .drawer-item:hover {{ background: var(--surface-slab); border-color: var(--border-subtle); }}
  .drawer-num {{ font-family: Consolas, monospace; font-variant-numeric: tabular-nums; font-weight: 700; color: var(--tone-mid); min-width: 22px; }}
  .drawer-title {{ white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}

  @media (prefers-reduced-motion: reduce) {{
    *, *::before, *::after {{ transition: none !important; animation: none !important; }}
  }}

  /* ===== Print / PDF Export: Exact 16in × 9in Clean Light Academic Canvas ===== */
  @media print {{
    .depth-plane, .matte-grain-svg, .depth-watermark, .control-dock, .slide-drawer {{ display: none !important; }}
    body {{ background: #FFFFFF !important; }}
    .deck-stage {{ display: block; padding: 0; min-height: auto; }}
    .slide {{
      display: flex !important;
      width: 16in !important; height: 9in !important; max-width: 16in !important; max-height: 9in !important;
      aspect-ratio: auto !important; margin: 0 !important; box-shadow: none !important;
      border-left: none; border-right: none; border-bottom: none;
      page-break-after: always;
    }}
    .slide-cover, .slide-divider {{ border-left: 16px solid var(--tone-mid) !important; }}
  }}
</style>
</head>
<body>
  <!-- Layered Depth Plane + Procedural SVG Matte Paper Grain -->
  <div class="depth-plane" aria-hidden="true"></div>
  <svg class="matte-grain-svg" viewBox="0 0 200 200" preserveAspectRatio="none" aria-hidden="true">
    <filter id="matteNoise">
      <feTurbulence type="fractalNoise" baseFrequency="0.85" numOctaves="2" stitchTiles="stitch"/>
    </filter>
    <rect width="200" height="200" filter="url(#matteNoise)"/>
  </svg>
  <div class="depth-watermark" aria-hidden="true">ROLLER · OSDI '22</div>

  <main class="deck-stage" id="deckStage">
    {''.join(slides_html)}
  </main>

  <!-- Floating Gaussian Blur Presentation Dock -->
  <nav class="control-dock" aria-label="幻灯片演示控制栏">
    <button class="dock-btn" type="button" onclick="prevSlide()">上一页</button>
    <span class="dock-counter" id="slideCounter">01 / {total}</span>
    <div class="recessed-track" id="progressTrack" onclick="jumpByTrack(event)" title="点击进度条跳转页面">
      <div class="recessed-fill" id="progressFill"></div>
    </div>
    <button class="dock-btn" type="button" onclick="nextSlide()">下一页</button>

    <div class="segmented-well" role="group" aria-label="视图模式">
      <button class="seg-btn active" id="btnModeSlide" type="button" onclick="setViewMode('slide')">演示</button>
      <button class="seg-btn" id="btnModeOverview" type="button" onclick="setViewMode('overview')">总览</button>
    </div>

    <div class="segmented-well" role="group" aria-label="同色系主题">
      <button class="seg-btn active" id="btnPalNavy" type="button" onclick="setPalette('navy')">深蓝雾白</button>
      <button class="seg-btn" id="btnPalForest" type="button" onclick="setPalette('forest')">墨绿奶绿</button>
    </div>

    <div class="segmented-well" role="group" aria-label="明暗模式">
      <button class="seg-btn active" id="btnThemeLight" type="button" onclick="setTheme('light')">浅色</button>
      <button class="seg-btn" id="btnThemeDark" type="button" onclick="setTheme('dark')">深色</button>
    </div>

    <button class="dock-btn" type="button" onclick="toggleDrawer()">目录</button>
  </nav>

  <!-- Slide Directory Drawer -->
  <aside class="slide-drawer" id="slideDrawer" aria-label="幻灯片目录">
    <div class="drawer-head">
      <span>目录索引（共 {total} 页）</span>
      <button class="dock-btn" type="button" onclick="toggleDrawer()">关闭</button>
    </div>
    <div class="drawer-list">
      {''.join(drawer_items)}
    </div>
  </aside>

<script>
var currentIdx = 0;
var totalSlides = {total};
var slidesList = document.querySelectorAll('.slide');

function pad2(n) {{
  return n < 10 ? '0' + n : String(n);
}}

function renderSlideState() {{
  for (var i = 0; i < slidesList.length; i++) {{
    if (i === currentIdx) {{
      slidesList[i].classList.add('is-active');
    }} else {{
      slidesList[i].classList.remove('is-active');
    }}
  }}
  var counterEl = document.getElementById('slideCounter');
  if (counterEl) {{
    counterEl.textContent = pad2(currentIdx + 1) + ' / ' + totalSlides;
  }}
  var fillEl = document.getElementById('progressFill');
  if (fillEl) {{
    fillEl.style.width = (((currentIdx + 1) / totalSlides) * 100).toFixed(2) + '%';
  }}
}}

function goSlide(idx) {{
  var clamped = Math.max(0, Math.min(totalSlides - 1, idx));
  currentIdx = clamped;
  renderSlideState();
  var drawer = document.getElementById('slideDrawer');
  if (drawer) drawer.classList.remove('open');
  if (document.body.classList.contains('overview-mode') && slidesList[currentIdx]) {{
    slidesList[currentIdx].scrollIntoView({{ behavior: 'smooth', block: 'center' }});
  }}
}}

function nextSlide() {{
  goSlide(currentIdx + 1);
}}

function prevSlide() {{
  goSlide(currentIdx - 1);
}}

function jumpByTrack(evt) {{
  var track = document.getElementById('progressTrack');
  if (!track) return;
  var rect = track.getBoundingClientRect();
  var ratio = Math.max(0, Math.min(1, (evt.clientX - rect.left) / Math.max(rect.width, 1)));
  goSlide(Math.floor(ratio * totalSlides));
}}

function setViewMode(mode) {{
  var btnSlide = document.getElementById('btnModeSlide');
  var btnOver = document.getElementById('btnModeOverview');
  if (mode === 'overview') {{
    document.body.classList.add('overview-mode');
    if (btnSlide) btnSlide.classList.remove('active');
    if (btnOver) btnOver.classList.add('active');
  }} else {{
    document.body.classList.remove('overview-mode');
    if (btnSlide) btnSlide.classList.add('active');
    if (btnOver) btnOver.classList.remove('active');
    window.scrollTo(0, 0);
  }}
}}

function setPalette(pal) {{
  document.documentElement.setAttribute('data-palette', pal);
  try {{ localStorage.setItem('roller_deck_palette', pal); }} catch (e) {{}}
  var bN = document.getElementById('btnPalNavy');
  var bF = document.getElementById('btnPalForest');
  if (bN) bN.classList.toggle('active', pal === 'navy');
  if (bF) bF.classList.toggle('active', pal === 'forest');
}}

function setTheme(theme) {{
  document.documentElement.setAttribute('data-theme', theme);
  try {{ localStorage.setItem('roller_deck_theme', theme); }} catch (e) {{}}
  var bL = document.getElementById('btnThemeLight');
  var bD = document.getElementById('btnThemeDark');
  if (bL) bL.classList.toggle('active', theme === 'light');
  if (bD) bD.classList.toggle('active', theme === 'dark');
}}

function toggleDrawer() {{
  var d = document.getElementById('slideDrawer');
  if (d) d.classList.toggle('open');
}}

document.addEventListener('keydown', function(e) {{
  if (e.key === 'ArrowRight' || e.key === 'PageDown' || e.key === ' ') {{
    if (!document.body.classList.contains('overview-mode')) {{
      e.preventDefault();
      nextSlide();
    }}
  }} else if (e.key === 'ArrowLeft' || e.key === 'PageUp') {{
    if (!document.body.classList.contains('overview-mode')) {{
      e.preventDefault();
      prevSlide();
    }}
  }} else if (e.key === 'Home') {{
    goSlide(0);
  }} else if (e.key === 'End') {{
    goSlide(totalSlides - 1);
  }} else if (e.key === 'Escape') {{
    var d = document.getElementById('slideDrawer');
    if (d) d.classList.remove('open');
  }}
}});

(function initThemeSync() {{
  var mq = window.matchMedia('(prefers-color-scheme: dark)');
  var currentAttr = document.documentElement.getAttribute('data-theme');
  var initialTheme = currentAttr ? currentAttr : (mq.matches ? 'dark' : 'light');
  setTheme(initialTheme);
  var initialPal = document.documentElement.getAttribute('data-palette') || 'navy';
  setPalette(initialPal);
  mq.addEventListener('change', function(ev) {{
    try {{
      if (!localStorage.getItem('roller_deck_theme')) {{
        setTheme(ev.matches ? 'dark' : 'light');
      }}
    }} catch (e) {{}}
  }});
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
    staged_pptx     = os.path.join(BUILD_DIR, "UCAS_HIAS_ROLLER_Presentation.staged.pptx")
    deliver_html    = os.path.join(DELIV_DIR, "UCAS_HIAS_ROLLER_Presentation.html")
    print_html_tmp  = os.path.join(BUILD_DIR, "UCAS_HIAS_ROLLER_Presentation_print.html")
    pdf_path        = os.path.join(DELIV_DIR, "UCAS_HIAS_ROLLER_Presentation.pdf")

    only_pptx = "--only-pptx" in sys.argv
    if not only_pptx:
        # 交付版交互 HTML（无本机绝对路径依赖，全平台离线打开即用）
        build_interactive_html(deliver_html, asset_prefix="../", embed_local_wenkai=False)
        # 本地打印用 HTML（挂载本地缓存的霞鹜文楷 WOFF2 以嵌入 PDF）
        build_interactive_html(print_html_tmp, asset_prefix="../", embed_local_wenkai=True)
        export_pdf(print_html_tmp, pdf_path)

    try:
        build_pptx(pptx_path)
        if os.path.exists(staged_pptx):
            os.remove(staged_pptx)
    except PermissionError:
        build_pptx(staged_pptx)
        print(f"[WARN] 目标文件正被其他程序占用，已暂存至: {staged_pptx}")
        raise SystemExit(2)


if __name__ == "__main__":
    build_all_presentations()
