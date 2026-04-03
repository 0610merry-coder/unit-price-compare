from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE, MSO_CONNECTOR
from pptx.enum.text import MSO_VERTICAL_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


OUT_PATH = r"02_出力（AIの生成物）\自転車_青切符と赤切符_比較図.pptx"


prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
slide = prs.slides.add_slide(prs.slide_layouts[6])


WHITE = RGBColor(255, 255, 255)
TEXT = RGBColor(51, 60, 68)
ORANGE = RGBColor(235, 138, 48)
PANEL = RGBColor(242, 242, 242)
BLUE = RGBColor(71, 155, 198)
BLUE_FILL = RGBColor(62, 143, 185)
BLUE_LIGHT = RGBColor(183, 218, 242)
RED = RGBColor(214, 91, 98)
RED_LIGHT = RGBColor(240, 201, 205)
GRAY_FILL = RGBColor(197, 197, 197)
GRAY_TEXT = RGBColor(70, 70, 70)


def add_box(shape_type, left, top, width, height, fill=None, line=None, radius=False):
    shape = slide.shapes.add_shape(
        shape_type,
        Inches(left),
        Inches(top),
        Inches(width),
        Inches(height),
    )
    if fill is None:
        shape.fill.background()
    else:
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
    if line is None:
        shape.line.fill.background()
    else:
        shape.line.color.rgb = line
        shape.line.width = Pt(1.5)
    return shape


def add_textbox(
    left,
    top,
    width,
    height,
    text,
    size=18,
    bold=False,
    color=TEXT,
    align=PP_ALIGN.LEFT,
    font_name="Meiryo",
    margin=0.06,
):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = MSO_VERTICAL_ANCHOR.MIDDLE
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin / 2)
    tf.margin_bottom = Inches(margin / 2)

    for i, line in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        run = p.add_run()
        run.text = line
        run.font.name = font_name
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return box


def add_bullets(left, top, width, height, lines, size=12.5, color=TEXT):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = MSO_VERTICAL_ANCHOR.TOP
    tf.margin_left = Inches(0.05)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.03)
    tf.margin_bottom = Inches(0.03)

    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = PP_ALIGN.LEFT
        p.space_before = Pt(0)
        p.space_after = Pt(4)
        p.level = 0
        p.bullet = True
        run = p.add_run()
        run.text = line
        run.font.name = "Meiryo"
        run.font.size = Pt(size)
        run.font.color.rgb = color
    return box


def add_round_rect(left, top, width, height, fill, line=None):
    return add_box(MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE, left, top, width, height, fill, line)


def add_arrow_line(x1, y1, x2, y2, color, weight=2.2):
    line = slide.shapes.add_connector(
        MSO_CONNECTOR.STRAIGHT,
        Inches(x1),
        Inches(y1),
        Inches(x2),
        Inches(y2),
    )
    line.line.color.rgb = color
    line.line.width = Pt(weight)
    return line


def add_down_arrow(center_x, top, height, color):
    shaft_w = 0.06
    head_w = 0.22
    shaft_h = max(0.01, height - 0.16)
    add_box(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        center_x - shaft_w / 2,
        top,
        shaft_w,
        shaft_h,
        fill=color,
        line=None,
    )
    add_box(
        MSO_AUTO_SHAPE_TYPE.ISOSCELES_TRIANGLE,
        center_x - head_w / 2,
        top + shaft_h - 0.01,
        head_w,
        0.18,
        fill=color,
        line=None,
    ).rotation = 180


# Background and page heading
add_box(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, 13.333, 7.5, WHITE, None)
add_textbox(0.22, 0.02, 4.7, 0.26, "1-1 青切符とは？赤切符との違い", size=15, color=ORANGE)
add_box(MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0.28, 13.333, 0.015, ORANGE, None)

# Main panel
add_round_rect(0.95, 0.7, 11.2, 6.2, PANEL, None)

# Main title
add_textbox(3.05, 0.92, 7.2, 0.52, "―  自転車交通違反の取締り  ―", size=22, bold=True, align=PP_ALIGN.CENTER)
add_textbox(3.55, 1.33, 6.2, 0.42, "青切符と赤切符の対象行為", size=17, align=PP_ALIGN.CENTER)

# Left and right description cards
add_round_rect(1.63, 1.95, 4.55, 1.95, WHITE, None)
add_round_rect(7.15, 1.95, 4.25, 1.95, WHITE, None)

add_round_rect(2.32, 1.78, 1.92, 0.34, WHITE, BLUE)
add_textbox(2.38, 1.79, 1.8, 0.24, "主な反則行為", size=13, bold=True, color=BLUE, align=PP_ALIGN.CENTER)

add_round_rect(7.66, 1.78, 2.08, 0.34, WHITE, RED)
add_textbox(7.73, 1.79, 1.94, 0.24, "主な非反則行為", size=13, bold=True, color=RED, align=PP_ALIGN.CENTER)

left_bullets = [
    "信号無視",
    "通行区分違反",
    "歩道における通行方法違反",
    "公安委員会遵守事項違反（傘差し等）",
    "携帯電話使用（ながら運転）",
    "など",
]
right_bullets = [
    "酒酔い運転",
    "酒気帯び運転",
    "妨害運転",
    "携帯電話使用\n（危険を生じさせた場合）",
    "など",
]
add_bullets(1.92, 2.25, 3.85, 1.35, left_bullets, size=12.3)
add_bullets(7.5, 2.25, 3.48, 1.35, right_bullets, size=12.3)

# Flow area
add_down_arrow(3.95, 3.92, 0.5, BLUE_FILL)
add_round_rect(1.63, 4.43, 4.45, 0.52, BLUE_FILL, None)
add_textbox(1.8, 4.5, 4.1, 0.3, "交通反則切符（青切符）交付", size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

add_round_rect(6.95, 4.43, 4.5, 0.52, RED, None)
add_textbox(7.12, 4.5, 4.16, 0.3, "交通切符（赤切符）交付", size=16, bold=True, color=WHITE, align=PP_ALIGN.CENTER)

add_down_arrow(9.2, 4.96, 1.25, RED)
add_round_rect(6.95, 6.3, 4.52, 0.48, RED_LIGHT, None)
add_textbox(7.1, 6.36, 4.23, 0.28, "検察に送致（前科がつく可能性）", size=15, bold=True, color=RED, align=PP_ALIGN.CENTER)

add_down_arrow(2.63, 4.96, 0.42, BLUE_FILL)
add_down_arrow(5.0, 4.96, 0.42, BLUE_FILL)

add_round_rect(1.63, 5.33, 1.85, 0.52, GRAY_FILL, None)
add_textbox(1.8, 5.4, 1.5, 0.28, "反則金納付", size=14, bold=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

add_round_rect(3.7, 5.33, 2.05, 0.52, BLUE_LIGHT, None)
add_textbox(3.88, 5.4, 1.7, 0.28, "反則金納付せず", size=14, bold=True, color=BLUE_FILL, align=PP_ALIGN.CENTER)

add_down_arrow(2.55, 5.86, 0.42, GRAY_FILL)
add_round_rect(1.63, 6.3, 1.85, 0.52, GRAY_FILL, None)
add_textbox(1.84, 6.36, 1.42, 0.28, "手続き終了", size=14, bold=True, color=GRAY_TEXT, align=PP_ALIGN.CENTER)

# Blue route to prosecution
add_arrow_line(4.72, 5.85, 4.72, 6.55, BLUE_FILL, 2.6)
add_arrow_line(4.72, 6.55, 6.9, 6.55, BLUE_FILL, 2.6)
add_box(MSO_AUTO_SHAPE_TYPE.ISOSCELES_TRIANGLE, 6.84, 6.46, 0.18, 0.18, BLUE_FILL, None).rotation = 90


prs.save(OUT_PATH)
print(OUT_PATH)
