# -*- coding: utf-8 -*-
"""
scripts/build_presentation.py
按照 tech-orator 审美规范（同色系深蓝 #1F3A5F -> 雾蓝 #6E8CA8 -> 月白 #DCE6EE、
极简学术排版、零 Emoji、零高饱和霓虹色、内置可点击 GitHub 超链接）生成：
1. deliverables/UCAS_HIAS_ROLLER_Presentation.pptx (36 页原生可编辑 PPTX)
2. build/UCAS_HIAS_ROLLER_Presentation.html        (中间渲染 HTML)
3. deliverables/UCAS_HIAS_ROLLER_Presentation.pdf  (36 页零溢出高清学术 PDF)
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

# tech-orator Tone-on-Tone 深蓝雾白调色板（克制、高对比、去 AI 模板感）
C_DEEP       = RGBColor(31, 58, 95)     # #1F3A5F 深蓝 (主标题 / 主强调线 / 封面底)
C_DEEP_DARK  = RGBColor(20, 38, 64)     # #142640 极深墨蓝 (封面暗底)
C_MID        = RGBColor(110, 140, 168)  # #6E8CA8 雾蓝 (次级强调 / 眉脚)
C_LIGHT      = RGBColor(220, 230, 238)  # #DCE6EE 月白 (分割线 / 边框)
C_PAPER      = RGBColor(245, 248, 251)  # #F5F8FB 质感哑光纸白 (内容块底色)
C_CANVAS     = RGBColor(252, 253, 254)  # #FCFDFE 宣纸白画布
C_INK        = RGBColor(24, 41, 64)     # #182940 正文深墨
C_SUB        = RGBColor(74, 93, 115)    # #4A5D73 副标题灰蓝
C_WHITE      = RGBColor(255, 255, 255)
C_CODE_BG    = RGBColor(246, 248, 250)  # 浅纸代码底（学术风，不刺眼）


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
    ratio_box = box_w / box_h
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

    # 极细顶部装饰线 (2pt 深蓝)
    top_bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, 0, 0, Inches(13.333), Inches(0.05))
    top_bar.fill.solid()
    top_bar.fill.fore_color.rgb = C_DEEP
    top_bar.line.fill.background()

    # 顶部克制学术眉标（左：课程，右：当前章节）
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

    # 眉底细线
    hl = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.65), Inches(0.49), Inches(12.03), Inches(0.012))
    hl.fill.solid()
    hl.fill.fore_color.rgb = C_LIGHT
    hl.line.fill.background()

    # 完整论断式主标题（深蓝）
    tb_t = slide.shapes.add_textbox(Inches(0.65), Inches(0.60), Inches(12.03), Inches(0.54))
    tb_t.text_frame.word_wrap = True
    p_t = tb_t.text_frame.paragraphs[0]
    p_t.text = clean_text(title)
    p_t.font.name = "Microsoft YaHei"
    p_t.font.size = Pt(18.5)
    p_t.font.bold = True
    p_t.font.color.rgb = C_DEEP

    # 副标题（雾蓝灰）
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

    # 左侧 2.5pt 竖向细线（编辑风层次，去圆角气泡感）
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
    print("正在生成 36 页同色系学术风 PPTX ...")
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
            bg.fill.fore_color.rgb = C_DEEP_DARK
            bg.line.fill.background()

            # 左侧雾蓝窄条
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

            # 可点击 GitHub 仓库入口栏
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

        elif stype == "toc":
            _draw_canvas_and_header(slide, s["section"], s["title"], s["subtitle"])
            items = s.get("items", [])
            for idx, item in enumerate(items):
                r, c = idx // 3, idx % 3
                x = Inches(0.65) + c * Inches(4.08)
                y = Inches(1.85) + r * Inches(2.25)
                ls = item.split("\n")
                _draw_slab(slide, x, y, Inches(3.86), Inches(1.95), ls[0], ls[1] if len(ls) > 1 else "", font_sz=11.0,
                           accent_color=C_DEEP if idx < 5 else C_MID)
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

            # booktabs 学术表头：浅月白底 + 深蓝粗字（克制去沉重黑块）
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


def build_html(out_html, asset_prefix="../"):
    print("正在生成 36 页同色系学术风 HTML 幻灯片 ...")
    total = len(SLIDES)
    wenkai_uri = "file:///" + os.path.abspath(VENDOR_WENKAI_CSS).replace("\\", "/")

    parts = [f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<title>UCAS HIAS Parallel Computing Final Project — ROLLER (OSDI '22)</title>
<link rel="stylesheet" href="{wenkai_uri}">
<style>
  @page {{ size: 16in 9in; margin: 0; }}
  * {{ box-sizing: border-box; -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }}
  body {{
    margin: 0; padding: 0; background: #142640;
    font-family: "LXGW WenKai Screen", "Microsoft YaHei", -apple-system, sans-serif;
    color: #182940;
  }}
  .slide {{
    width: 16in; height: 9in; max-width: 16in; max-height: 9in;
    margin: 0 auto 24px auto; background: #fcfdfe;
    position: relative; overflow: hidden; page-break-after: always;
    display: flex; flex-direction: column;
    border-top: 5px solid #1f3a5f;
  }}
  @media print {{ body {{ background: transparent; }} .slide {{ margin: 0; }} }}

  /* 封面 (深蓝雾白克制学术风) */
  .slide-cover {{
    background: linear-gradient(155deg, #1f3a5f 0%, #142640 72%);
    color: #ffffff; padding: 0.9in 1.15in; justify-content: center;
    border-top: none; border-left: 16px solid #6e8ca8;
  }}
  .cover-sec {{ color: #9db4c9; font-family: "Segoe UI", sans-serif; font-size: 18px; font-weight: 600; letter-spacing: 0.6px; margin-bottom: 16px; }}
  .cover-title {{ font-family: "Microsoft YaHei", "Segoe UI", sans-serif; font-size: 44px; font-weight: 800; line-height: 1.2; margin-bottom: 16px; color: #ffffff; }}
  .cover-sub {{ font-size: 22px; color: #dce6ee; margin-bottom: 26px; line-height: 1.45; }}
  .cover-rule {{ height: 1.5px; width: 100%; background: rgba(220, 230, 238, 0.4); margin-bottom: 22px; }}
  .cover-meta {{ list-style: none; padding: 0; margin: 0 0 26px 0; }}
  .cover-meta li {{ font-size: 16.5px; color: #cbd8e6; margin-bottom: 8px; line-height: 1.45; }}
  .cover-meta li::before {{ content: "—  "; color: #6e8ca8; }}
  .cover-repo {{
    background: rgba(255,255,255,0.06); border: 1px solid #6e8ca8;
    padding: 11px 18px; font-size: 15.5px; color: #dce6ee;
  }}
  .cover-repo a {{ color: #ffffff; font-family: Consolas, monospace; font-weight: 700; text-decoration: underline; margin-left: 8px; }}

  /* 顶部克制眉栏 + 论断主标题 */
  .top-meta {{
    display: flex; justify-content: space-between; align-items: center;
    padding: 14px 0.78in 8px 0.78in; border-bottom: 1px solid #dce6ee;
    font-size: 13.5px;
  }}
  .top-left {{ color: #6e8ca8; font-family: "Segoe UI", sans-serif; font-weight: 500; }}
  .top-right {{ color: #1f3a5f; font-weight: 700; }}

  .hdr-title-zone {{ padding: 12px 0.78in 6px 0.78in; }}
  .sl-title {{ font-family: "Microsoft YaHei", sans-serif; font-size: 25.5px; font-weight: 800; color: #1f3a5f; margin: 0 0 4px 0; line-height: 1.25; }}
  .sl-sub {{ font-size: 15px; color: #4a5d73; margin: 0; }}

  .sl-body {{ flex: 1; padding: 8px 0.78in; display: flex; flex-direction: column; gap: 12px; overflow: hidden; }}
  .sl-foot {{
    height: 36px; border-top: 1px solid #dce6ee; margin: 0 0.78in;
    display: flex; justify-content: space-between; align-items: center;
    font-family: "Segoe UI", sans-serif; font-size: 12px; color: #6e8ca8;
  }}
  .sl-foot a {{ color: #6e8ca8; text-decoration: none; }}

  /* 底部克制总结条（零 Emoji） */
  .callout {{
    margin: 2px 0.78in 8px 0.78in; background: #f5f8fb;
    border: 1px solid #dce6ee; border-left: 4px solid #6e8ca8;
    padding: 9px 16px; font-size: 14.2px; color: #1f3a5f; font-weight: 600;
  }}
  .callout a {{ color: #1f3a5f; font-family: Consolas, monospace; text-decoration: underline; margin-left: 8px; }}

  /* 编辑风哑光面板 (左细线 + 纸白底) */
  .cards-col {{ display: flex; flex-direction: column; gap: 12px; height: 100%; }}
  .cards-grid2 {{ display: grid; grid-template-columns: 1fr 1fr; grid-template-rows: 1fr 1fr; gap: 14px; height: 100%; }}
  .slab {{
    background: #f5f8fb; border: 1px solid #dce6ee; border-left: 4px solid #1f3a5f;
    padding: 13px 18px; display: flex; flex-direction: column; justify-content: center;
    flex: 1; overflow: hidden;
  }}
  .slab.sec {{ border-left-color: #6e8ca8; }}
  .slab-t {{ font-family: "Microsoft YaHei", sans-serif; font-size: 16px; font-weight: 700; color: #1f3a5f; margin-bottom: 5px; }}
  .slab-b {{ font-size: 14.5px; color: #182940; line-height: 1.52; }}
  .slab-b.compact {{ font-size: 13.6px; line-height: 1.46; }}
  .en-quote {{ font-style: italic; color: #3a506b; background: #eaf0f6; padding: 1px 4px; }}

  /* 图文分栏 */
  .split-wrap {{ display: grid; grid-template-columns: 1.04fr 0.96fr; gap: 18px; height: 100%; align-items: stretch; }}
  .img-panel {{
    background: #ffffff; border: 1px solid #dce6ee; padding: 10px;
    display: flex; flex-direction: column; align-items: center; justify-content: center; overflow: hidden;
  }}
  .img-panel img {{ max-width: 100%; max-height: 4.95in; object-fit: contain; }}
  .img-cap {{ font-size: 12.2px; color: #4a5d73; margin-top: 6px; text-align: center; }}

  /* 上大图下两栏 */
  .fullimg-wrap {{ display: flex; flex-direction: column; gap: 10px; height: 100%; }}
  .fullimg-box {{
    background: #ffffff; border: 1px solid #dce6ee; padding: 8px; height: 4.35in;
    display: flex; flex-direction: column; align-items: center; justify-content: center;
  }}
  .fullimg-box img {{ max-width: 100%; max-height: 3.85in; object-fit: contain; }}
  .fullimg-pts {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; flex: 1; }}

  /* booktabs 三线表 */
  .tbl-book {{ width: 100%; border-collapse: collapse; font-size: 13.8px; border-top: 2px solid #1f3a5f; border-bottom: 2px solid #1f3a5f; }}
  .tbl-book th {{
    background: #eef3f7; color: #1f3a5f; font-family: "Microsoft YaHei", sans-serif;
    font-weight: 700; padding: 10px 12px; text-align: left; border-bottom: 1.2px solid #1f3a5f;
  }}
  .tbl-book td {{ padding: 9.5px 12px; border-bottom: 0.6px solid #dce6ee; color: #182940; line-height: 1.44; }}
  .tbl-book tr:nth-child(even) td {{ background: #f8fafc; }}
  .tbl-book td:first-child {{ font-weight: 700; color: #1f3a5f; }}

  /* 目录 2×3 网格 */
  .toc-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); grid-template-rows: repeat(2, 1fr); gap: 18px; height: 100%; padding: 10px 0; }}

  /* 代码对比 */
  .code-wrap {{ display: grid; grid-template-columns: 0.88fr 1.12fr; gap: 16px; height: 100%; }}
  .code-box {{
    background: #f6f8fa; color: #182940; border: 1px solid #dce6ee; border-top: 2.5px solid #1f3a5f;
    padding: 14px 16px; font-family: Consolas, "Courier New", monospace;
    font-size: 13px; line-height: 1.48; white-space: pre-wrap; overflow: hidden; margin: 0;
  }}
</style>
</head>
<body>
"""]

    for s in SLIDES:
        st = s.get("type", "cards")
        if st == "cover":
            meta_li = "".join([f"<li>{html.escape(clean_text(m))}</li>" for m in s.get("meta", [])])
            repo_h = ""
            if s.get("repo_url"):
                u = html.escape(s["repo_url"])
                repo_h = f"<div class='cover-repo'>GitHub Repository (Code, Report &amp; Learning Guide): <a href='{u}'>{u}</a></div>"
            parts.append(f"""
<div class="slide slide-cover">
  <div class="cover-sec">{html.escape(s['section'])}</div>
  <div class="cover-title">{html.escape(clean_text(s['title']))}</div>
  <div class="cover-sub">{html.escape(clean_text(s['subtitle']))}</div>
  <div class="cover-rule"></div>
  <ul class="cover-meta">{meta_li}</ul>
  {repo_h}
</div>""")
        else:
            body_html = ""
            if st == "toc":
                cards = []
                for idx, it in enumerate(s.get("items", [])):
                    ls = it.split("\n")
                    cls = "slab sec" if idx == 5 else "slab"
                    sub_h = f"<div class='slab-b'>{html.escape(ls[1])}</div>" if len(ls) > 1 else ""
                    cards.append(f"<div class='{cls}'><div class='slab-t'>{html.escape(ls[0])}</div>{sub_h}</div>")
                body_html = f"<div class='toc-grid'>{''.join(cards)}</div>"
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
                r_link = f"<a href='{html.escape(s['repo_url'])}'>{html.escape(s['repo_url'])}</a>" if s.get("repo_url") else ""
                callout_h = f"<div class='callout'>{c_txt}{r_link}</div>"

            parts.append(f"""
<div class="slide">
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
    <span>ROLLER (OSDI '22) &nbsp;|&nbsp; <a href="{html.escape(REPO_URL)}">github.com/fakerUNcode/ucas-hias-parallel-computing-final</a></span>
    <span>{s['id']} / {total}</span>
  </div>
</div>""")

    parts.append("</body></html>")
    with open(out_html, "w", encoding="utf-8") as f:
        f.write("\n".join(parts))
    print(f"HTML 保存成功: {out_html} ({os.path.getsize(out_html):,} bytes)")


def export_pdf(html_path, pdf_path):
    print(f"正在导出 36 页学术风 PDF 幻灯片: {pdf_path} ...")
    abs_html = os.path.abspath(html_path).replace("\\", "/")
    abs_pdf = os.path.abspath(pdf_path)
    cmd = [
        r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
        "--headless",
        "--disable-gpu",
        "--allow-file-access-from-files",
        "--virtual-time-budget=4000",
        "--no-pdf-header-footer",
        f"--print-to-pdf={abs_pdf}",
        f"file:///{abs_html}"
    ]
    res = subprocess.run(cmd, capture_output=True)
    if not os.path.exists(abs_pdf) or os.path.getsize(abs_pdf) == 0:
        raise RuntimeError(f"Edge export failed: {res.stderr.decode('utf-8', errors='ignore')}")
    print(f"PDF 导出成功: {abs_pdf} ({os.path.getsize(abs_pdf):,} bytes)")


def build_all_presentations():
    pptx_path = os.path.join(DELIV_DIR, "UCAS_HIAS_ROLLER_Presentation.pptx")
    html_path = os.path.join(BUILD_DIR, "UCAS_HIAS_ROLLER_Presentation.html")
    pdf_path  = os.path.join(DELIV_DIR, "UCAS_HIAS_ROLLER_Presentation.pdf")

    build_pptx(pptx_path)
    build_html(html_path, asset_prefix="../")
    export_pdf(html_path, pdf_path)


if __name__ == "__main__":
    build_all_presentations()
