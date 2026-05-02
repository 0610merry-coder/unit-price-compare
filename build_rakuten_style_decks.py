from __future__ import annotations

import glob
import os
import re
import zipfile
from xml.etree import ElementTree as ET

from build_legal_training_deck import A, P, PKG_REL, R, SlideBuilder


ET.register_namespace("p", P)
ET.register_namespace("a", A)
ET.register_namespace("r", R)
ET.register_namespace("", PKG_REL)


RAKUTEN_RED = "BF0000"
RAKUTEN_DARK = "000000"
WHITE = "FFFFFF"
PINK = "F7B8BE"
LIGHT_PINK = "FCE6E8"
PALE_GRAY = "F3F3F3"
MID_GRAY = "8A8A8A"
ORANGE = "F5A000"
MAGENTA = "EC008C"
GREEN = "178A4B"
BLUE = "2672B9"


def output_dir() -> str:
    candidates = [p for p in glob.glob(os.path.join(os.getcwd(), "02_*")) if os.path.isdir(p)]
    return candidates[0] if candidates else os.getcwd()


def source_legal() -> str:
    candidates = [
        p
        for p in glob.glob(r"C:/Users/user/Downloads/*20260430_1.pptx")
        if not os.path.basename(p).startswith("~$")
    ]
    if not candidates:
        raise FileNotFoundError("Legal training PPTX not found.")
    return candidates[0]


def source_regulation() -> str:
    candidates = [
        p
        for p in glob.glob(r"C:/Users/user/Downloads/*v12_20260417.pptx")
        if not os.path.basename(p).startswith("~$")
    ]
    if not candidates:
        raise FileNotFoundError("Regulation PPTX v12 not found.")
    return candidates[0]


def footer(b: SlideBuilder, page: int) -> None:
    b.add_text(0.36, 4.96, 0.32, 0.28, "R", size=22, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
    b.add_line(0.34, 5.22, 0.73, 5.18, color=RAKUTEN_RED, width=12_000)
    b.add_text(9.02, 4.98, 0.52, 0.30, str(page), size=18, color=RAKUTEN_DARK, bold=True, align="r", margin=0)


def title_slide(title: str, subtitle: str, date: str, owner: str) -> bytes:
    b = SlideBuilder()
    b.add_shape(0, 0, 10, 4.62, fill=RAKUTEN_RED, line=None)
    b.add_shape(0, 4.62, 10, 1.01, fill=WHITE, line=None)
    b.add_text(0.92, 1.25, 7.95, 1.20, title, size=34, color=WHITE, bold=True, margin=0)
    b.add_text(0.94, 2.56, 7.7, 0.44, subtitle, size=22, color=WHITE, bold=True, margin=0)
    b.add_text(0.94, 3.48, 5.6, 0.40, date, size=22, color=WHITE, bold=True, margin=0)
    b.add_text(0.94, 3.88, 5.6, 0.34, owner, size=20, color=WHITE, bold=True, margin=0)
    b.add_text(0.42, 4.94, 1.68, 0.44, "Rakuten", size=28, color=RAKUTEN_RED, bold=True, margin=0)
    b.add_line(0.80, 5.35, 1.70, 5.25, color=RAKUTEN_RED, width=16_000)
    return b.xml()


def section_slide(page: int, num: int, title: str) -> bytes:
    b = SlideBuilder()
    b.add_shape(0, 0, 10, 5.625, fill=RAKUTEN_RED, line=None)
    b.add_text(1.18, 2.42, 0.72, 0.42, f"{num}.", size=32, color=WHITE, bold=True, margin=0)
    b.add_text(1.86, 2.38, 6.9, 0.48, title, size=34, color=WHITE, bold=True, margin=0)
    b.add_line(1.12, 2.95, 8.80, 2.95, color=WHITE, width=18_000)
    b.add_text(0.36, 4.96, 0.32, 0.28, "R", size=22, color=WHITE, bold=True, align="ctr", margin=0)
    b.add_line(0.34, 5.22, 0.73, 5.18, color=WHITE, width=12_000)
    b.add_text(9.02, 4.98, 0.52, 0.30, str(page), size=18, color=WHITE, bold=True, align="r", margin=0)
    return b.xml()


def header(b: SlideBuilder, title: str, page: int, subtitle: str | None = None) -> None:
    b.add_text(0.34, 0.34, 8.95, 0.56, title, size=30, color=RAKUTEN_DARK, bold=True, margin=0)
    if subtitle:
        b.add_text(0.36, 0.94, 8.7, 0.32, subtitle, size=18, color=RAKUTEN_DARK, bold=True, margin=0)
    footer(b, page)


def agenda_slide(title: str, rows: list[tuple[str, str, list[str]]], page: int) -> bytes:
    b = SlideBuilder()
    header(b, title, page)
    y = 1.18
    for num, label, bullets in rows:
        b.add_shape(0.55, y, 0.42, 0.42, fill=RAKUTEN_RED, line=None)
        b.add_text(0.55, y + 0.04, 0.42, 0.30, num, size=24, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
        b.add_shape(0.97, y, 8.25, 0.42, fill=PINK, line=None)
        b.add_text(1.18, y + 0.03, 7.45, 0.31, label, size=23, color=RAKUTEN_DARK, bold=True, margin=0)
        y += 0.66
        for item in bullets[:3]:
            b.add_text(1.25, y, 7.6, 0.25, f"・{item}", size=18, color=RAKUTEN_DARK, bold=True, margin=0)
            y += 0.35
        y += 0.30
    return b.xml()


def kpi_card(
    b: SlideBuilder,
    x: float,
    y: float,
    w: float,
    h: float,
    label: str,
    value: str,
    note: str,
    *,
    accent: str = RAKUTEN_RED,
) -> None:
    b.add_shape(x, y, w, h, fill=WHITE, line=accent, line_width=18_000)
    b.add_shape(x, y, 0.48, 0.48, fill=accent, line=None)
    b.add_text(x + 0.30, y + 0.42, w - 0.60, 0.46, label, size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_text(x + 0.32, y + 1.02, w - 0.64, 0.56, value, size=31, color=accent, bold=True, align="ctr", margin=0)
    b.add_text(x + 0.34, y + 1.64, w - 0.68, 0.34, note, size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)


def two_col_change(b: SlideBuilder, y: float, label: str, before: str, after: str) -> None:
    b.add_shape(0.58, y + 0.13, 0.86, 0.42, fill=RAKUTEN_RED, line=None)
    b.add_text(0.58, y + 0.19, 0.86, 0.27, label, size=18, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    b.add_shape(1.70, y, 3.10, 0.70, fill=LIGHT_PINK, line=None)
    b.add_text(1.88, y + 0.16, 2.74, 0.32, before, size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_shape(4.98, y + 0.22, 0.32, 0.26, prst="rightArrow", fill=RAKUTEN_RED, line=None)
    b.add_shape(5.55, y, 3.86, 0.70, fill=WHITE, line=RAKUTEN_RED, line_width=13_000)
    b.add_text(5.78, y + 0.16, 3.40, 0.32, after, size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)


def legal_slide_3() -> bytes:
    return section_slide(3, 1, "役割と共通目的")


def legal_slide_4() -> bytes:
    b = SlideBuilder()
    header(b, "営業と法務の役割", 4, "見ているものは違うが、目的は同じ")
    kpi_card(b, 0.62, 1.55, 2.75, 2.05, "営業", "成果と前進", "顧客満足・スピード", accent=RAKUTEN_RED)
    kpi_card(b, 6.63, 1.55, 2.75, 2.05, "法務", "安全と説明", "リスク管理・統制", accent=RAKUTEN_RED)
    b.add_shape(3.92, 1.75, 2.16, 1.66, prst="ellipse", fill=LIGHT_PINK, line=RAKUTEN_RED, line_width=18_000)
    b.add_text(4.20, 2.08, 1.60, 0.42, "共通目的", size=22, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
    b.add_text(4.05, 2.52, 1.90, 0.32, "会社を良くする", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_line(3.48, 2.56, 3.92, 2.56, color=RAKUTEN_RED, width=20_000, arrow=True)
    b.add_line(6.62, 2.56, 6.08, 2.56, color=RAKUTEN_RED, width=20_000, arrow=True)
    b.add_text(1.24, 4.10, 7.50, 0.36, "利益を生み出し、利益を守るために連携する", size=22, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    return b.xml()


def legal_slide_5() -> bytes:
    b = SlideBuilder()
    header(b, "すれ違いの感情", 5, "相手の制約が見えないと、不満として表面化する")
    kpi_card(b, 0.72, 1.42, 3.55, 2.30, "営業から見ると", "テンポ低下", "相談しづらい / 納期が迫る")
    kpi_card(b, 5.72, 1.42, 3.55, 2.30, "法務から見ると", "情報不足", "背景・リスク・判断材料が足りない")
    b.add_shape(3.92, 4.24, 2.16, 0.38, fill=RAKUTEN_RED, line=None)
    b.add_text(3.92, 4.29, 2.16, 0.25, "原因は「見えていない情報」", size=18, color=WHITE, bold=True, align="ctr", margin=0)
    return b.xml()


def legal_slide_6() -> bytes:
    b = SlideBuilder()
    header(b, "なぜ、すれ違いは起きるのか", 6, "営業情報と法務情報が分断されるため")
    b.add_shape(0.72, 1.48, 3.30, 1.70, fill=LIGHT_PINK, line=None)
    b.add_text(1.00, 1.78, 2.74, 0.38, "営業が持つ情報", size=21, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_text(1.00, 2.35, 2.74, 0.34, "顧客温度感・納期・交渉背景", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_shape(5.98, 1.48, 3.30, 1.70, fill=LIGHT_PINK, line=None)
    b.add_text(6.26, 1.78, 2.74, 0.38, "法務が持つ情報", size=21, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_text(6.26, 2.35, 2.74, 0.34, "条文リスク・説明責任・前例", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_shape(4.34, 1.76, 1.32, 1.12, fill=RAKUTEN_RED, line=None)
    b.add_text(4.48, 2.02, 1.04, 0.42, "共有", size=24, color=WHITE, bold=True, align="ctr", margin=0)
    b.add_line(4.02, 2.32, 4.34, 2.32, color=RAKUTEN_RED, width=22_000, arrow=True)
    b.add_line(5.98, 2.32, 5.66, 2.32, color=RAKUTEN_RED, width=22_000, arrow=True)
    b.add_text(1.16, 4.15, 7.7, 0.34, "情報を揃えるほど、判断は速く、精度は高くなる", size=22, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    return b.xml()


def legal_slide_7() -> bytes:
    b = SlideBuilder()
    header(b, "すれ違いが大きくなると", 7, "時間が進むほど、選択肢は減り、後戻りコストは増える")
    steps = [("1", "情報不足"), ("2", "リスク見落とし"), ("3", "契約後に表面化"), ("4", "手戻り")]
    for i, (num, label) in enumerate(steps):
        x = 0.68 + i * 2.25
        b.add_shape(x, 1.70, 1.62, 1.18, fill=WHITE, line=RAKUTEN_RED, line_width=16_000)
        b.add_text(x + 0.16, 1.90, 0.38, 0.30, num, size=22, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
        b.add_text(x + 0.25, 2.34, 1.12, 0.34, label, size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
        if i < 3:
            b.add_shape(x + 1.72, 2.14, 0.34, 0.26, prst="rightArrow", fill=RAKUTEN_RED, line=None)
    b.add_line(1.18, 4.10, 8.70, 4.10, color=RAKUTEN_RED, width=30_000, arrow=True)
    b.add_text(1.12, 3.78, 1.44, 0.26, "早期", size=18, color=GREEN, bold=True, margin=0)
    b.add_text(7.10, 3.78, 1.70, 0.26, "契約後", size=18, color=RAKUTEN_RED, bold=True, align="r", margin=0)
    b.add_text(2.60, 4.45, 4.80, 0.34, "遅れるほど、打てる手が限られる", size=22, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
    return b.xml()


def legal_slide_8() -> bytes:
    return section_slide(8, 2, "連携の型")


def legal_slide_9() -> bytes:
    b = SlideBuilder()
    header(b, "① タイミング", 9, "条件が固まり切る前の概要共有が価値になる")
    b.add_line(1.05, 4.05, 8.85, 4.05, color=RAKUTEN_DARK, width=14_000, arrow=True)
    b.add_line(1.05, 4.05, 1.05, 1.35, color=RAKUTEN_DARK, width=14_000, arrow=True)
    b.add_text(0.48, 1.35, 0.48, 0.42, "高", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_text(0.48, 3.70, 0.48, 0.42, "低", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    for p1, p2 in zip([(1.35, 1.60), (2.80, 2.05), (4.20, 2.55), (5.80, 3.10), (8.30, 3.62)], [(2.80, 2.05), (4.20, 2.55), (5.80, 3.10), (8.30, 3.62)]):
        b.add_line(*p1, *p2, color=BLUE, width=34_000)
    for p1, p2 in zip([(1.35, 3.74), (2.90, 3.45), (4.40, 3.00), (6.10, 2.22), (8.35, 1.55)], [(2.90, 3.45), (4.40, 3.00), (6.10, 2.22), (8.35, 1.55)]):
        b.add_line(*p1, *p2, color=RAKUTEN_RED, width=34_000)
    b.add_text(2.18, 1.52, 2.70, 0.44, "選択肢・交渉余地", size=20, color=BLUE, bold=True, margin=0)
    b.add_text(5.70, 1.54, 2.45, 0.44, "トラブル可能性", size=20, color=RAKUTEN_RED, bold=True, margin=0)
    b.add_text(1.00, 4.30, 1.55, 0.26, "早期相談", size=18, color=GREEN, bold=True, margin=0)
    b.add_text(7.00, 4.30, 1.95, 0.26, "相談なし / 遅い", size=18, color=RAKUTEN_RED, bold=True, align="r", margin=0)
    return b.xml()


def legal_slide_10() -> bytes:
    b = SlideBuilder()
    header(b, "補足Q&A", 10, "未確定でも、論点共有なら相談できる")
    b.add_shape(0.72, 1.38, 3.90, 2.28, fill=LIGHT_PINK, line=None)
    b.add_text(1.02, 1.68, 0.50, 0.34, "Q", size=24, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
    b.add_text(1.70, 1.66, 2.55, 0.38, "条件が未確定でも相談？", size=20, color=RAKUTEN_DARK, bold=True, margin=0)
    b.add_text(1.04, 2.38, 3.22, 0.56, "「決まってから持ってきて」と言われませんか？", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_shape(5.38, 1.38, 3.90, 2.28, fill=WHITE, line=RAKUTEN_RED, line_width=16_000)
    b.add_text(5.68, 1.68, 0.50, 0.34, "A", size=24, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
    b.add_text(6.36, 1.66, 2.44, 0.38, "概要共有だけで有効", size=20, color=RAKUTEN_DARK, bold=True, margin=0)
    b.add_text(5.70, 2.34, 3.22, 0.62, "選択肢が残るうちに、対策を一緒に考えられます", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_shape(1.14, 4.32, 7.72, 0.40, fill=RAKUTEN_RED, line=None)
    b.add_text(1.14, 4.38, 7.72, 0.28, "相談単位は「完成した契約書」ではなく「交渉中の論点」でもよい", size=18, color=WHITE, bold=True, align="ctr", margin=0)
    return b.xml()


def legal_slide_11() -> bytes:
    b = SlideBuilder()
    header(b, "② 何を伝えるか", 11, "契約書以外の周辺情報が判断材料になる")
    kpi_card(b, 0.64, 1.36, 2.62, 2.30, "誰が何を", "取引の骨格", "当事者・内容・成果物")
    kpi_card(b, 3.69, 1.36, 2.62, 2.30, "背景・文脈", "交渉の事情", "目的・力関係・譲れない点")
    kpi_card(b, 6.74, 1.36, 2.62, 2.30, "懸念・リスク", "判断材料", "納期・履歴・不利な情報")
    b.add_text(1.00, 4.18, 8.0, 0.34, "3点セットで共有すると、法務の判断スピードが上がる", size=22, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    return b.xml()


def legal_slide_12() -> bytes:
    b = SlideBuilder()
    header(b, "③ 具体的にどう伝えるか", 12, "熱意に、事実・数字・許容ラインを添える")
    two_col_change(b, 1.48, "×", "先方は信頼できます", "同種トラブル履歴なし")
    two_col_change(b, 2.42, "×", "受注できないかも", "リスク許容 1,000万円")
    two_col_change(b, 3.36, "×", "なんとか通したい", "譲れない条件を明示")
    b.add_shape(1.06, 4.46, 7.88, 0.36, fill=RAKUTEN_RED, line=None)
    b.add_text(1.06, 4.51, 7.88, 0.25, "感情ベースから、事実ベースの相談へ", size=18, color=WHITE, bold=True, align="ctr", margin=0)
    return b.xml()


def legal_slide_13() -> bytes:
    b = SlideBuilder()
    header(b, "伴走して成果が上がる", 13, "後戻りを減らし、契約をスムーズにする")
    b.add_text(0.82, 1.52, 1.20, 0.30, "後手", size=20, color=RAKUTEN_RED, bold=True, margin=0)
    b.add_shape(2.10, 1.42, 1.45, 0.48, fill=LIGHT_PINK, line=None)
    b.add_text(2.10, 1.50, 1.45, 0.28, "商談", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_shape(4.00, 1.42, 1.45, 0.48, fill=LIGHT_PINK, line=None)
    b.add_text(4.00, 1.50, 1.45, 0.28, "契約直前", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_shape(5.90, 1.42, 1.45, 0.48, fill=LIGHT_PINK, line=None)
    b.add_text(5.90, 1.50, 1.45, 0.28, "やり直し", size=18, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
    b.add_shape(7.80, 1.42, 1.10, 0.48, fill=LIGHT_PINK, line=None)
    b.add_text(7.80, 1.50, 1.10, 0.28, "遅延", size=18, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
    for x in [3.63, 5.53, 7.43]:
        b.add_shape(x, 1.53, 0.26, 0.22, prst="rightArrow", fill=RAKUTEN_RED, line=None)
    b.add_text(0.82, 3.02, 1.20, 0.30, "伴走", size=20, color=GREEN, bold=True, margin=0)
    b.add_shape(2.10, 2.92, 1.45, 0.48, fill=WHITE, line=GREEN, line_width=13_000)
    b.add_text(2.10, 3.00, 1.45, 0.28, "概要共有", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_shape(4.00, 2.92, 1.45, 0.48, fill=WHITE, line=GREEN, line_width=13_000)
    b.add_text(4.00, 3.00, 1.45, 0.28, "論点整理", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_shape(5.90, 2.92, 1.45, 0.48, fill=WHITE, line=GREEN, line_width=13_000)
    b.add_text(5.90, 3.00, 1.45, 0.28, "交渉方針", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_shape(7.80, 2.92, 1.10, 0.48, fill=WHITE, line=GREEN, line_width=13_000)
    b.add_text(7.80, 3.00, 1.10, 0.28, "契約", size=18, color=GREEN, bold=True, align="ctr", margin=0)
    for x in [3.63, 5.53, 7.43]:
        b.add_shape(x, 3.03, 0.26, 0.22, prst="rightArrow", fill=GREEN, line=None)
    b.add_text(1.30, 4.42, 7.4, 0.34, "後戻りが減る → 会社の利益につながる", size=22, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    return b.xml()


def legal_slide_14() -> bytes:
    b = SlideBuilder()
    header(b, "まとめ", 14, "法務を、案件を前に進める安全装置として活用する")
    kpi_card(b, 0.62, 1.34, 2.75, 2.16, "1", "役割理解", "目的は同じ")
    kpi_card(b, 3.62, 1.34, 2.75, 2.16, "2", "早めに共有", "正直に・事実ベース")
    kpi_card(b, 6.62, 1.34, 2.75, 2.16, "3", "法務活用", "契約をスムーズに")
    b.add_shape(1.20, 4.22, 7.60, 0.42, fill=RAKUTEN_RED, line=None)
    b.add_text(1.20, 4.28, 7.60, 0.30, "迷ったら、概要だけでも早めに相談する", size=20, color=WHITE, bold=True, align="ctr", margin=0)
    return b.xml()


def legal_slide_15() -> bytes:
    b = SlideBuilder()
    b.add_shape(0, 0, 10, 5.625, fill=RAKUTEN_RED, line=None)
    b.add_text(1.14, 2.10, 7.80, 0.62, "ご清聴ありがとうございました", size=34, color=WHITE, bold=True, align="ctr", margin=0)
    b.add_line(1.22, 2.88, 8.78, 2.88, color=WHITE, width=18_000)
    b.add_text(1.18, 3.32, 7.75, 0.36, "早めに・正直に・事実ベースで", size=23, color=WHITE, bold=True, align="ctr", margin=0)
    b.add_text(0.36, 4.96, 0.32, 0.28, "R", size=22, color=WHITE, bold=True, align="ctr", margin=0)
    b.add_line(0.34, 5.22, 0.73, 5.18, color=WHITE, width=12_000)
    b.add_text(9.02, 4.98, 0.52, 0.30, "15", size=18, color=WHITE, bold=True, align="r", margin=0)
    return b.xml()


LEGAL_SLIDES = {
    1: lambda: title_slide("法務研修", "法務の役割と、案件を前に進める連携", "2026年4月", "総務部"),
    2: lambda: agenda_slide(
        "トピックス",
        [
            ("1", "役割と共通目的", ["営業と法務の見ているもの", "目的は同じ"]),
            ("2", "すれ違いの構造", ["情報不足がリスクになる", "遅れるほど選択肢が減る"]),
            ("3", "連携の型", ["タイミング", "伝える情報", "事実ベース"]),
            ("4", "まとめ", ["早めに・正直に・事実ベースで"]),
        ],
        2,
    ),
    3: legal_slide_3,
    4: legal_slide_4,
    5: legal_slide_5,
    6: legal_slide_6,
    7: legal_slide_7,
    8: legal_slide_8,
    9: legal_slide_9,
    10: legal_slide_10,
    11: legal_slide_11,
    12: legal_slide_12,
    13: legal_slide_13,
    14: legal_slide_14,
    15: legal_slide_15,
}


def regulation_slide_15() -> bytes:
    b = SlideBuilder()
    header(b, "エグゼクティブサマリー", 2, "本日決めていただきたいこと")
    kpi_card(b, 0.62, 1.24, 2.75, 2.18, "何を", "定義再整備", "規程・要領・GL")
    kpi_card(b, 3.62, 1.24, 2.75, 2.18, "なぜ", "判断ブレ", "統制リスクを抑える")
    kpi_card(b, 6.62, 1.24, 2.75, 2.18, "どう", "案B推薦", "1〜2ヶ月・既存リソース")
    b.add_shape(1.12, 4.22, 7.76, 0.42, fill=RAKUTEN_RED, line=None)
    b.add_text(1.12, 4.28, 7.76, 0.30, "本日は、3案のうち採用案をご決定いただきたい", size=20, color=WHITE, bold=True, align="ctr", margin=0)
    return b.xml()


def regulation_slide_2() -> bytes:
    b = SlideBuilder()
    header(b, "本提案の目的と課題", 3, "重大な支障が出る前に、低コストで整備する")
    b.add_shape(0.78, 1.30, 8.44, 0.56, fill=LIGHT_PINK, line=None)
    b.add_text(0.95, 1.43, 8.06, 0.30, "目的：文書区分の定義を明確化し、可視性・運用性を向上", size=20, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    kpi_card(b, 1.12, 2.30, 3.45, 1.86, "課題 1", "定義が曖昧", "毎回、区分判断をやり直す")
    kpi_card(b, 5.42, 2.30, 3.45, 1.86, "課題 2", "属人化", "担当者ごとに判断がブレる")
    b.add_text(1.38, 4.56, 7.24, 0.28, "後から壊して直すより、今の整備が低コスト", size=20, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
    return b.xml()


def regulation_slide_16() -> bytes:
    b = SlideBuilder()
    header(b, "なぜ今やるのか", 4, "3つのコストが、判断のたびに積み上がる")
    kpi_card(b, 0.66, 1.30, 2.70, 2.06, "判断コスト", "毎回解釈", "区分を都度考える")
    kpi_card(b, 3.65, 1.30, 2.70, 2.06, "説明コスト", "毎回説明", "監査・引継ぎで根拠作成")
    kpi_card(b, 6.64, 1.30, 2.70, 2.06, "将来コスト", "全面修正", "蓄積後は工数が増える")
    b.add_line(1.12, 4.15, 8.80, 4.15, color=RAKUTEN_RED, width=30_000, arrow=True)
    b.add_text(1.05, 3.82, 1.35, 0.28, "今整備", size=18, color=GREEN, bold=True, margin=0)
    b.add_text(7.08, 3.82, 1.75, 0.28, "後回し", size=18, color=RAKUTEN_RED, bold=True, align="r", margin=0)
    b.add_text(2.22, 4.50, 5.56, 0.30, "後回しにするほど、制度変更の負荷が重くなる", size=20, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    return b.xml()


def regulation_slide_5() -> bytes:
    b = SlideBuilder()
    header(b, "3案の多軸比較", 5, "効果と実行コストで見ると、案Bが最適")
    b.add_line(1.12, 4.18, 8.82, 4.18, color=RAKUTEN_DARK, width=14_000, arrow=True)
    b.add_line(1.12, 4.18, 1.12, 1.34, color=RAKUTEN_DARK, width=14_000, arrow=True)
    b.add_text(0.48, 1.34, 0.50, 0.36, "効果\n高", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_text(0.48, 3.78, 0.50, 0.36, "効果\n低", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    points = [
        ("案A", "速いが\n曖昧さが残る", 2.15, 3.40),
        ("案B", "推薦\nバランス最良", 4.82, 2.34),
        ("案C", "理想形だが\n全社作業", 7.40, 1.54),
    ]
    for label, note, x, y in points:
        b.add_shape(x - 0.55, y - 0.30, 1.70, 0.88, fill=WHITE, line=RAKUTEN_RED, line_width=16_000)
        b.add_text(x - 0.40, y - 0.12, 0.62, 0.30, label, size=20, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
        b.add_text(x + 0.16, y - 0.18, 0.72, 0.42, note, size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_text(1.06, 4.40, 1.55, 0.28, "低コスト", size=18, color=RAKUTEN_DARK, bold=True, margin=0)
    b.add_text(7.18, 4.40, 1.65, 0.28, "高コスト", size=18, color=RAKUTEN_DARK, bold=True, align="r", margin=0)
    return b.xml()


def regulation_slide_6() -> bytes:
    b = SlideBuilder()
    header(b, "各案の整備内容", 6, "何をやるかを、実施範囲で比較")
    kpi_card(b, 0.62, 1.28, 2.74, 2.56, "案A", "個別修正", "4区分は維持")
    kpi_card(b, 3.63, 1.28, 2.74, 2.56, "案B", "体系見直し", "基準を廃止し3階層へ")
    kpi_card(b, 6.64, 1.28, 2.74, 2.56, "案C", "全面再設計", "方針レベルから再構築")
    b.add_shape(1.08, 4.40, 7.84, 0.38, fill=RAKUTEN_RED, line=None)
    b.add_text(1.08, 4.45, 7.84, 0.27, "案Bが、実行可能性と根本解決のバランスで最適", size=18, color=WHITE, bold=True, align="ctr", margin=0)
    return b.xml()


def regulation_slide_17() -> bytes:
    b = SlideBuilder()
    header(b, "案Bで定義はどう変わるのか", 7, "抽象的な定義から、分類判断に使える定義へ")
    tiers = [
        ("規程", "全構成員の義務 / 懲戒根拠", 0.94, 7.92),
        ("要領", "規程に基づく手続・フロー", 1.38, 7.04),
        ("GL", "望ましい行動指針 / 義務禁止", 1.82, 6.16),
    ]
    for i, (name, desc, x, w) in enumerate(tiers):
        y = 1.38 + i * 0.90
        b.add_shape(x, y, w, 0.62, fill=WHITE, line=RAKUTEN_RED, line_width=16_000)
        b.add_text(x + 0.28, y + 0.15, 0.86, 0.30, name, size=21, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
        b.add_text(x + 1.42, y + 0.16, w - 1.75, 0.28, desc, size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    b.add_shape(2.28, 4.15, 5.44, 0.48, fill=LIGHT_PINK, line=None)
    b.add_text(2.44, 4.24, 1.00, 0.28, "基準", size=18, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
    b.add_text(3.60, 4.24, 3.70, 0.28, "廃止し、既存2件は要領として再整備", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    return b.xml()


def regulation_slide_11() -> bytes:
    b = SlideBuilder()
    header(b, "案Bを選択した場合の変化", 8, "経営・統制・現場の3視点で整理")
    two_col_change(b, 1.30, "統制", "説明できない", "根拠を説明できる")
    two_col_change(b, 2.22, "現場", "分類に迷う", "誰でも同じ判断")
    two_col_change(b, 3.14, "将来", "土台がない", "案Cの議論に進める")
    b.add_text(1.10, 4.42, 7.80, 0.34, "判断コスト・説明コスト・将来の改定コストが下がる", size=22, color=RAKUTEN_RED, bold=True, align="ctr", margin=0)
    return b.xml()


def regulation_slide_13() -> bytes:
    b = SlideBuilder()
    header(b, "ご承認いただきたい事項", 9, "担当者として、案Bの採用をお願いしたい")
    kpi_card(b, 0.62, 1.18, 2.70, 2.06, "案A", "個別修正", "小規模 / 数日")
    kpi_card(b, 3.65, 1.18, 2.70, 2.06, "案B", "推薦", "中規模 / 1〜2ヶ月")
    kpi_card(b, 6.68, 1.18, 2.70, 2.06, "案C", "全面再設計", "大規模 / 1年以上")
    b.add_shape(1.06, 3.72, 7.88, 0.42, fill=RAKUTEN_RED, line=None)
    b.add_text(1.06, 3.78, 7.88, 0.30, "案Bは、今の困りごとを止め、将来の案Cへの土台になる", size=19, color=WHITE, bold=True, align="ctr", margin=0)
    b.add_text(1.42, 4.55, 7.16, 0.28, "折衷案・代替案についても、本日ご議論ください", size=18, color=RAKUTEN_DARK, bold=True, align="ctr", margin=0)
    return b.xml()


REGULATION_SLIDES = {
    1: lambda: title_slide("社内規程体系整備プロジェクト", "取締役ご承認申請", "2026年4月", "総務部  法務担当"),
    15: regulation_slide_15,
    2: regulation_slide_2,
    16: regulation_slide_16,
    5: regulation_slide_5,
    6: regulation_slide_6,
    17: regulation_slide_17,
    11: regulation_slide_11,
    13: regulation_slide_13,
}


def remove_notes_rel(xml_bytes: bytes) -> bytes:
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return xml_bytes
    for rel in list(root):
        if rel.attrib.get("Type", "").endswith("/notesSlide"):
            root.remove(rel)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def build_from_template(src: str, out: str, slides: dict[int, object]) -> None:
    replacements = {f"ppt/slides/slide{i}.xml": fn() for i, fn in slides.items()}
    with zipfile.ZipFile(src, "r") as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            name = info.filename
            data = zin.read(name)
            if name in replacements:
                data = replacements[name]
            elif re.match(r"ppt/slides/_rels/slide\d+\.xml\.rels$", name):
                data = remove_notes_rel(data)
            zout.writestr(info, data)


def main() -> None:
    out = output_dir()
    legal_out = os.path.join(out, "法務ビジネス研修_Rakuten風_20260501.pptx")
    regulation_out = os.path.join(out, "規程体系整備_Rakuten風_20260501.pptx")
    build_from_template(source_legal(), legal_out, LEGAL_SLIDES)
    build_from_template(source_regulation(), regulation_out, REGULATION_SLIDES)
    print(legal_out)
    print(regulation_out)


if __name__ == "__main__":
    main()
