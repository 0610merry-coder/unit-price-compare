from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_AUTO_SHAPE_TYPE
from pptx.enum.text import MSO_VERTICAL_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt


OUT_PATH = r"02_出力（AIの生成物）\規程体系整備方針_再構成版.pptx"

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

NAVY = RGBColor(24, 47, 87)
BLUE = RGBColor(54, 107, 176)
TEAL = RGBColor(42, 133, 124)
ORANGE = RGBColor(230, 140, 64)
RED = RGBColor(184, 70, 70)
GOLD = RGBColor(196, 154, 47)
DARK = RGBColor(38, 46, 58)
GRAY = RGBColor(107, 116, 128)
MID = RGBColor(219, 227, 236)
LIGHT = RGBColor(244, 247, 250)
LIGHT_BLUE = RGBColor(231, 239, 249)
WHITE = RGBColor(255, 255, 255)


def add_full_bg(slide, color=WHITE):
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, prs.slide_width, prs.slide_height
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()


def add_textbox(
    slide,
    left,
    top,
    width,
    height,
    text,
    size=18,
    bold=False,
    color=DARK,
    align=PP_ALIGN.LEFT,
    font_name="Meiryo",
    fill=None,
    line=None,
    margin=0.08,
):
    box = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    if fill:
        box.fill.solid()
        box.fill.fore_color.rgb = fill
    else:
        box.fill.background()
    if line:
        box.line.color.rgb = line
    else:
        box.line.fill.background()

    tf = box.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = MSO_VERTICAL_ANCHOR.MIDDLE
    tf.margin_left = Inches(margin)
    tf.margin_right = Inches(margin)
    tf.margin_top = Inches(margin / 2)
    tf.margin_bottom = Inches(margin / 2)

    for i, line_text in enumerate(text.split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        run = p.add_run()
        run.text = line_text
        run.font.name = font_name
        run.font.size = Pt(size)
        run.font.bold = bold
        run.font.color.rgb = color
    return box


def add_header(slide, title, subtitle=None, page_no=1):
    bar = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, 0, prs.slide_width, Inches(0.82)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = NAVY
    bar.line.fill.background()
    add_textbox(slide, 0.45, 0.16, 8.4, 0.25, title, size=24, bold=True, color=WHITE)
    if subtitle:
        add_textbox(slide, 0.47, 0.48, 9.5, 0.14, subtitle, size=11.5, color=WHITE)
    footer = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE, 0, Inches(7.16), prs.slide_width, Inches(0.34)
    )
    footer.fill.solid()
    footer.fill.fore_color.rgb = NAVY
    footer.line.fill.background()
    add_textbox(slide, 0.35, 7.19, 5.8, 0.2, "規程体系整備方針（再構成版）", size=9.5, color=WHITE)
    add_textbox(slide, 12.45, 7.18, 0.35, 0.2, str(page_no), size=9.5, color=WHITE, align=PP_ALIGN.RIGHT)


def add_card(slide, left, top, width, height, title, body_lines, accent=BLUE, fill=WHITE, body_size=12):
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = accent
    shape.line.width = Pt(1.4)

    header = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.RECTANGLE,
        Inches(left), Inches(top), Inches(width), Inches(0.38)
    )
    header.fill.solid()
    header.fill.fore_color.rgb = accent
    header.line.fill.background()

    add_textbox(slide, left + 0.08, top + 0.03, width - 0.16, 0.26, title, size=14, bold=True, color=WHITE)
    body = "\n".join([f"• {line}" for line in body_lines])
    add_textbox(slide, left + 0.12, top + 0.5, width - 0.24, height - 0.6, body, size=body_size, color=DARK)


def add_decision_box(slide, left, top, width, height, text, fill, line, size=13.5):
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(left), Inches(top), Inches(width), Inches(height)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.color.rgb = line
    shape.line.width = Pt(1.6)
    add_textbox(slide, left + 0.1, top + 0.08, width - 0.2, height - 0.16, text, size=size, bold=True, color=DARK, align=PP_ALIGN.CENTER)


def add_connector(slide, x1, y1, x2, y2, color=GRAY, weight=2.2):
    line = slide.shapes.add_connector(1, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    line.line.color.rgb = color
    line.line.width = Pt(weight)
    return line


def add_pill(slide, left, top, width, text, fill, color=WHITE):
    shape = slide.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.ROUNDED_RECTANGLE,
        Inches(left), Inches(top), Inches(width), Inches(0.42)
    )
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill
    shape.line.fill.background()
    add_textbox(slide, left + 0.05, top + 0.05, width - 0.1, 0.18, text, size=11.5, bold=True, color=color, align=PP_ALIGN.CENTER)


slide1 = prs.slides.add_slide(BLANK)
add_full_bg(slide1, LIGHT)
add_header(slide1, "当社の規程体系をどう整備するか", "規程・要領・ガイドラインの役割を整理し、運用しやすい体系へ見直す", 1)
add_textbox(slide1, 0.75, 1.35, 5.7, 0.45, "今回整理したい論点", size=19, bold=True, color=NAVY)
add_card(
    slide1, 0.75, 1.95, 3.8, 3.85, "背景",
    [
        "社内文書の名称と中身が一致していないものがある",
        "ガイドラインに義務事項が入り、ルールの置き場が曖昧になっている",
        "要領だけで運用し、上位根拠が見えにくい業務がある"
    ],
    accent=RED
)
add_card(
    slide1, 4.85, 1.95, 3.8, 3.85, "今回の狙い",
    [
        "どの内容をどの文書区分に置くかを明確にする",
        "要領の役割を絞り、運用負荷を抑える",
        "不要文書を減らし、説明しやすい体系へ再編する"
    ],
    accent=TEAL
)
add_card(
    slide1, 8.95, 1.95, 3.55, 3.85, "結論の方向性",
    [
        "義務・禁止・責任は規程へ",
        "実務手続は要領へ",
        "望ましい行動や参考情報はガイドラインへ",
        "文書化不要なものは作らない"
    ],
    accent=BLUE
)


slide2 = prs.slides.add_slide(BLANK)
add_full_bg(slide2, WHITE)
add_header(slide2, "文書区分の判断フロー", "内容に応じて、規程・要領・ガイドライン・再検討に振り分ける", 2)
add_decision_box(slide2, 4.0, 1.05, 5.25, 0.85, "その内容は義務・禁止・責任を定めるか？", LIGHT_BLUE, NAVY, 16)
add_decision_box(slide2, 1.0, 2.25, 3.0, 0.85, "YES\n規程", LIGHT_BLUE, RED, 16)
add_decision_box(slide2, 5.15, 2.25, 5.7, 0.85, "NO\nその内容は具体的な処理手順・判断基準か？", LIGHT_BLUE, BLUE, 15)
add_decision_box(slide2, 4.9, 3.55, 3.0, 0.85, "YES\n要領", LIGHT_BLUE, ORANGE, 16)
add_decision_box(slide2, 8.55, 3.55, 3.2, 0.85, "NO\n望ましい行動の指針・参考情報か？", LIGHT_BLUE, TEAL, 13.5)
add_decision_box(slide2, 7.3, 4.85, 2.75, 0.85, "YES\nガイドライン", LIGHT_BLUE, TEAL, 15)
add_decision_box(slide2, 10.35, 4.85, 2.2, 0.85, "NO\n再検討", LIGHT_BLUE, GRAY, 15)
add_connector(slide2, 6.62, 1.9, 2.5, 2.25)
add_connector(slide2, 6.62, 1.9, 8.0, 2.25)
add_connector(slide2, 8.0, 3.1, 6.4, 3.55)
add_connector(slide2, 10.0, 3.1, 10.15, 3.55)
add_connector(slide2, 10.15, 4.4, 8.7, 4.85)
add_connector(slide2, 10.15, 4.4, 11.45, 4.85)
add_pill(slide2, 1.05, 6.0, 2.9, "義務化したいなら規程へ", RED)
add_pill(slide2, 4.95, 6.0, 3.4, "要領は上位規程を指定", ORANGE)
add_pill(slide2, 8.65, 6.0, 2.95, "ガイドラインは管理対象外", TEAL)


slide3 = prs.slides.add_slide(BLANK)
add_full_bg(slide3, LIGHT)
add_header(slide3, "現状の主な課題", "今回の見直しは、文書の役割の混線を解くことが中心", 3)
add_card(
    slide3, 0.8, 1.35, 3.9, 4.2, "課題1\nガイドラインにルールを持たせている",
    [
        "義務事項が柔らかい文書に入り、統制の根拠が弱くなる",
        "違反時の説明や監査対応がしにくい",
        "ガイドラインの本来機能である指針性が薄れる"
    ],
    accent=RED
)
add_card(
    slide3, 4.75, 1.35, 3.9, 4.2, "課題2\n要領だけで運用している",
    [
        "何に基づく手続かが分かりにくい",
        "業務変更時に影響範囲を追いにくい",
        "要領単独でルール化が進みやすい"
    ],
    accent=ORANGE
)
add_card(
    slide3, 8.7, 1.35, 3.85, 4.2, "整備の軸",
    [
        "義務・禁止・権限・責任は必ず規程に置く",
        "実務手続は要領に置く",
        "考え方・望ましい行動はガイドラインに置く"
    ],
    accent=TEAL
)
add_textbox(slide3, 1.2, 6.0, 11.0, 0.45, "役割の整理だけでも、文書の説明可能性と運用のしやすさは大きく改善する。", size=17, bold=True, color=NAVY, align=PP_ALIGN.CENTER)


slide4 = prs.slides.add_slide(BLANK)
add_full_bg(slide4, WHITE)
add_header(slide4, "各文書区分に何を書くか", "中身で区分する。名称だけで判断しない", 4)
add_card(
    slide4, 0.6, 1.3, 3.9, 4.95, "規程に記載すべきもの",
    [
        "義務、禁止、責任、権限",
        "全社的に統一すべきルール",
        "法令対応上、明確化が必要な事項"
    ],
    accent=RED,
    fill=LIGHT_BLUE,
    body_size=13
)
add_card(
    slide4, 4.72, 1.3, 3.9, 4.95, "要領に記載すべきもの",
    [
        "規程に基づく基本的な申請・承認・報告フロー",
        "部門横断で統一が必要な標準手続",
        "記録保存、届出、精算等の処理方法"
    ],
    accent=ORANGE,
    fill=LIGHT_BLUE,
    body_size=13
)
add_card(
    slide4, 8.84, 1.3, 3.9, 4.95, "ガイドライン・マニュアル等に記載すべきもの",
    [
        "望ましい行動や判断の方向性",
        "現場判断の余地を残すべき内容",
        "教育・意識づけを目的とする事項",
        "システムの画面操作",
        "帳票の記載例、チェックリスト、FAQ",
        "頻繁に更新される実務ノウハウ"
    ],
    accent=TEAL,
    fill=LIGHT_BLUE,
    body_size=11.2
)


slide5 = prs.slides.add_slide(BLANK)
add_full_bg(slide5, LIGHT)
add_header(slide5, "総務部での着手順", "最初から大掛かりに作り込まず、棚卸しと是正から始める", 5)
steps = [
    ("1", "全社共通の文書区分ルールを決める", BLUE),
    ("2", "既存文書を棚卸しする", TEAL),
    ("3", "ガイドラインなのに義務化している文書を洗い出す", RED),
    ("4", "規程がないのに要領だけある業務を洗い出す", ORANGE),
    ("5", "使用されていない文書を洗い出し、廃止する", GRAY),
]
top = 1.35
for num, text, color in steps:
    circle = slide5.shapes.add_shape(
        MSO_AUTO_SHAPE_TYPE.OVAL,
        Inches(0.95), Inches(top), Inches(0.52), Inches(0.52)
    )
    circle.fill.solid()
    circle.fill.fore_color.rgb = color
    circle.line.fill.background()
    add_textbox(slide5, 1.07, top + 0.07, 0.24, 0.16, num, size=13, bold=True, color=WHITE, align=PP_ALIGN.CENTER)
    add_card(slide5, 1.75, top - 0.05, 10.4, 0.72, text, [], accent=color, fill=WHITE, body_size=1)
    top += 0.98

add_textbox(slide5, 2.05, 4.38, 9.7, 1.5,
            "重点対応:\n• ガイドラインの義務事項は、必要に応じて規程または要領へ移す\n• 要領のみで運用しているものは、上位規程との紐づけを明確化する",
            size=14, color=DARK, fill=LIGHT_BLUE, line=BLUE, margin=0.12)


slide6 = prs.slides.add_slide(BLANK)
add_full_bg(slide6, WHITE)
add_header(slide6, "進め方のイメージ", "棚卸し結果を、是正・紐づけ・廃止の3方向に振り分ける", 6)
add_decision_box(slide6, 0.8, 1.45, 3.25, 0.92, "既存文書を棚卸し", LIGHT_BLUE, NAVY, 17)
add_decision_box(slide6, 4.35, 1.45, 3.25, 0.92, "文書区分を仮判定", LIGHT_BLUE, BLUE, 17)
add_decision_box(slide6, 8.0, 0.95, 4.2, 0.92, "義務事項がガイドラインにある\n→ 是正", LIGHT_BLUE, RED, 15)
add_decision_box(slide6, 8.0, 2.2, 4.2, 0.92, "要領に上位規程がない\n→ 紐づけ明確化", LIGHT_BLUE, ORANGE, 15)
add_decision_box(slide6, 8.0, 3.45, 4.2, 0.92, "使われていない\n→ 廃止", LIGHT_BLUE, GRAY, 16)
add_connector(slide6, 4.05, 1.9, 4.35, 1.9)
add_connector(slide6, 7.6, 1.9, 8.0, 1.4)
add_connector(slide6, 7.6, 1.9, 8.0, 2.65)
add_connector(slide6, 7.6, 1.9, 8.0, 3.9)
add_textbox(slide6, 0.95, 5.05, 11.8, 0.95,
            "この順序で進めれば、まず文書区分の混線を解消し、その後に不足文書の整備へ進める。", size=18, bold=True, color=NAVY, align=PP_ALIGN.CENTER)


slide7 = prs.slides.add_slide(BLANK)
add_full_bg(slide7, LIGHT)
add_header(slide7, "まとめ", "当社の規程体系整備は、役割の整理と棚卸しから始めるのが実務的", 7)
add_card(
    slide7, 0.95, 1.55, 3.75, 3.85, "整理の原則",
    [
        "義務・禁止・責任は規程",
        "実務手続は要領",
        "望ましい行動や参考情報はガイドライン"
    ],
    accent=BLUE
)
add_card(
    slide7, 4.8, 1.55, 3.75, 3.85, "最初にやること",
    [
        "文書区分ルールを決める",
        "既存文書を棚卸しする",
        "是正・紐づけ・廃止の対象を出す"
    ],
    accent=TEAL
)
add_card(
    slide7, 8.65, 1.55, 3.75, 3.85, "期待される効果",
    [
        "監査や社内説明がしやすくなる",
        "要領運用の根拠が明確になる",
        "不要文書が減り、運用負荷が下がる"
    ],
    accent=ORANGE
)
add_textbox(slide7, 1.2, 6.0, 11.0, 0.42, "まずは『分類ルールを決める』『既存文書を棚卸しする』の2点から着手するのが現実的。", size=17, bold=True, color=NAVY, align=PP_ALIGN.CENTER)


prs.save(OUT_PATH)
print(OUT_PATH)
