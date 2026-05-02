from __future__ import annotations

import glob
import os
import re
import zipfile
from xml.etree import ElementTree as ET

from build_legal_training_deck import (
    A,
    H,
    P,
    PKG_REL,
    R,
    SlideBuilder,
    TEXT,
    WHITE,
    q,
)


ET.register_namespace("p", P)
ET.register_namespace("a", A)
ET.register_namespace("r", R)
ET.register_namespace("", PKG_REL)

NAVY = "173B63"
BLUE = "1F5B8F"
TEAL = "009CA6"
GREEN = "2E7D62"
ORANGE = "F2A51A"
RED = "D84A3A"
MUTED = "6B7785"
GRAY = "EFF3F6"
LINE = "D8E0E7"
LIGHT_BLUE = "EAF2F8"
LIGHT_TEAL = "E7F6F7"
LIGHT_GREEN = "EAF6EF"
LIGHT_RED = "FCEBE8"
PALE_YELLOW = "FFF4D8"


def header(b: SlideBuilder, num: int, title: str, subtitle: str | None = None) -> None:
    b.add_shape(0, 0, 10, 0.15, fill=NAVY)
    b.add_shape(0, 0.15, 10, 0.04, fill=TEAL)
    b.add_text(0.45, 0.31, 7.6, 0.38, title, size=22, color=NAVY, bold=True, margin=0)
    if subtitle:
        b.add_text(0.46, 0.73, 8.1, 0.26, subtitle, size=9.8, color=MUTED, margin=0)
    b.add_shape(8.98, 0.28, 0.48, 0.30, fill=NAVY)
    b.add_text(8.98, 0.285, 0.48, 0.27, f"{num:02d}", size=9.5, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    b.add_line(0.45, 5.18, 9.55, 5.18, color=GRAY, width=8_000)
    b.add_text(0.45, 5.22, 4.2, 0.20, "社内規程体系整備プロジェクト | 取締役ご承認申請", size=6.5, color=MUTED, margin=0)


def pill(b: SlideBuilder, x: float, y: float, cx: float, text: str, fill: str, color: str = NAVY) -> None:
    b.add_shape(x, y, cx, 0.33, prst="roundRect", fill=fill, line=None)
    b.add_text(x, y + 0.04, cx, 0.22, text, size=9.4, color=color, bold=True, align="ctr", anchor="mid", margin=0)


def metric_card(
    b: SlideBuilder,
    x: float,
    y: float,
    cx: float,
    title: str,
    body: str,
    fill: str,
    label: str,
    label_fill: str = NAVY,
) -> None:
    b.card(x, y, cx, 1.08, fill=fill, line=LINE)
    b.add_shape(x + 0.18, y + 0.18, 0.44, 0.34, fill=label_fill, line=None)
    b.add_text(x + 0.18, y + 0.22, 0.44, 0.23, label, size=9.2, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    b.add_text(x + 0.74, y + 0.17, cx - 0.95, 0.28, title, size=12.2, color=NAVY, bold=True, margin=0)
    b.add_text(x + 0.74, y + 0.55, cx - 0.95, 0.32, body, size=8.7, color=TEXT, margin=0)


def slide_1() -> bytes:
    b = SlideBuilder()
    b.add_shape(0, 0, 0.42, 5.625, fill=NAVY)
    b.add_shape(0.42, 0, 9.58, 0.18, fill=TEAL)
    b.add_shape(0.42, 5.10, 9.58, 0.12, fill=ORANGE)
    b.add_text(0.86, 1.16, 7.9, 0.62, "社内規程体系整備プロジェクト", size=31, color=NAVY, bold=True, margin=0)
    b.add_text(0.88, 1.92, 7.4, 0.44, "取締役ご承認申請", size=20, color=TEXT, bold=True, margin=0)
    b.add_text(0.9, 2.60, 7.2, 0.36, "規程・要領・GLの区分を明確化し、判断と説明のコストを下げる", size=13, color=MUTED, margin=0)
    steps = [("目的", "定義の明確化"), ("推薦", "案B: 体系の見直し"), ("射程", "個別改訂はフェーズ2")]
    for i, (t, d) in enumerate(steps):
        x = 0.92 + i * 2.78
        b.card(x, 3.38, 2.34, 0.82, fill=[LIGHT_BLUE, LIGHT_GREEN, PALE_YELLOW][i], line=LINE)
        b.add_text(x + 0.16, 3.49, 0.75, 0.24, t, size=9.5, color=NAVY, bold=True, margin=0)
        b.add_text(x + 0.16, 3.78, 1.88, 0.24, d, size=10.4, color=TEXT, bold=True, margin=0)
    b.add_text(0.9, 4.72, 3.2, 0.24, "総務部  法務担当", size=10.5, color=MUTED, margin=0)
    return b.xml()


def slide_15() -> bytes:
    b = SlideBuilder()
    header(b, 1, "エグゼクティブサマリー", "本日決めていただきたいことと、担当者推薦の要点")
    summary = [
        ("何を", "規程・要領・GLの区分定義を再整備する", LIGHT_BLUE),
        ("なぜ", "区分が曖昧で、判断・説明・将来改定のコストが積み上がる", LIGHT_TEAL),
        ("どう", "3案のうち案Bを推薦。1〜2ヶ月、既存リソースで実行可能", LIGHT_GREEN),
        ("承認", "本日は採用案をご決定いただきたい", PALE_YELLOW),
    ]
    for i, (label, body, fill) in enumerate(summary):
        y = 1.12 + i * 0.82
        b.card(0.78, y, 8.45, 0.60, fill=fill, line=LINE)
        b.add_shape(1.02, y + 0.14, 0.74, 0.30, fill=NAVY if i < 3 else ORANGE, line=None)
        b.add_text(1.02, y + 0.18, 0.74, 0.21, label, size=9.5, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
        b.add_text(1.98, y + 0.17, 6.85, 0.24, body, size=11.4, color=TEXT, bold=True if i in (2, 3) else False, margin=0)
    b.add_shape(1.05, 4.62, 7.90, 0.40, fill=NAVY, line=None)
    b.add_text(1.05, 4.66, 7.90, 0.29, "本件の射程: 体系・定義の承認のみ。個別規程の改訂はフェーズ2以降", size=11.2, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_2() -> bytes:
    b = SlideBuilder()
    header(b, 2, "本提案の目的と現状の課題", "重大な支障が顕在化する前に、低コストで整備する")
    b.add_shape(0.72, 1.08, 8.56, 0.50, fill=LIGHT_TEAL, line=None)
    b.add_text(0.78, 1.17, 8.44, 0.26, "目的: 各文書区分の定義を明確化し、規程体系の可視性・運用性を向上させる", size=12.3, color=NAVY, bold=True, align="ctr", anchor="mid", margin=0)
    metric_card(b, 0.76, 1.92, 3.95, "定義の曖昧さ", "制定・改定・引継ぎのたびに、区分判断を一から考え直す", LIGHT_BLUE, "1")
    metric_card(b, 5.28, 1.92, 3.95, "分類判断の属人化", "担当者交代や監査のたびに判断がブレ、説明コストが積み上がる", LIGHT_RED, "2", RED)
    b.add_shape(1.32, 3.60, 7.36, 0.44, fill=PALE_YELLOW, line=None)
    b.add_text(1.32, 3.64, 7.36, 0.31, "放置すると、同じ問いが繰り返され、組織知として残らない", size=12, color=NAVY, bold=True, align="ctr", anchor="mid", margin=0)
    b.add_line(2.15, 4.34, 7.85, 4.34, color=ORANGE, width=30_000, arrow=True)
    b.add_text(1.48, 4.18, 1.10, 0.25, "今整備", size=10, color=GREEN, bold=True, margin=0)
    b.add_text(7.18, 4.18, 1.65, 0.25, "後から修正", size=10, color=RED, bold=True, align="r", margin=0)
    b.add_text(2.78, 4.62, 4.45, 0.24, "問題が深刻化する前に整備する方が低コスト", size=11.2, color=TEXT, bold=True, align="ctr", margin=0)
    return b.xml()


def slide_16() -> bytes:
    b = SlideBuilder()
    header(b, 3, "なぜ今やるのか", "見えにくいコストが、判断のたびに積み上がる")
    costs = [
        ("判断コスト", "規程か、要領か、GLかを\n担当者が毎回解釈し直す", LIGHT_BLUE, BLUE),
        ("説明コスト", "監査・引継ぎ・部門調整で\n根拠を毎回組み立てる", LIGHT_TEAL, TEAL),
        ("将来の改定コスト", "曖昧さが蓄積した後の\n全面見直しは重くなる", PALE_YELLOW, ORANGE),
    ]
    for i, (title, body, fill, color) in enumerate(costs):
        x = 0.62 + i * 3.02
        b.card(x, 1.18, 2.68, 1.28, fill=fill, line=LINE)
        b.add_text(x + 0.18, 1.40, 2.24, 0.28, title, size=13, color=color, bold=True, align="ctr", margin=0)
        b.add_text(x + 0.28, 1.86, 2.04, 0.42, body, size=9.3, color=TEXT, align="ctr", margin=0)
    b.add_line(1.08, 4.18, 8.85, 4.18, color=TEXT, width=14_000, arrow=True)
    b.add_line(1.08, 4.18, 1.08, 2.80, color=TEXT, width=14_000, arrow=True)
    points = [(1.30, 4.00), (2.80, 3.78), (4.35, 3.42), (5.95, 2.92), (8.45, 2.35)]
    for p1, p2 in zip(points, points[1:]):
        b.add_line(*p1, *p2, color=RED, width=36_000)
    b.add_text(1.00, 4.36, 1.2, 0.22, "現在", size=9.5, color=MUTED, margin=0)
    b.add_text(7.35, 4.36, 1.45, 0.22, "後回し", size=9.5, color=RED, bold=True, align="r", margin=0)
    b.add_text(5.20, 2.48, 2.58, 0.30, "放置するほど\n手戻りが大きくなる", size=11.5, color=RED, bold=True, align="ctr", margin=0)
    b.add_shape(1.12, 4.78, 7.76, 0.32, fill=NAVY, line=None)
    b.add_text(1.12, 4.81, 7.76, 0.24, "今整備すれば低コスト。後回しにするほど、制度変更の負荷が重くなる", size=10.8, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_5() -> bytes:
    b = SlideBuilder()
    header(b, 4, "3案の多軸比較", "効果は案Cが最大。ただし実行コストを踏まえると案Bが最適")
    # Quadrant
    b.add_line(1.28, 4.20, 8.75, 4.20, color=TEXT, width=14_000, arrow=True)
    b.add_line(1.28, 4.20, 1.28, 1.15, color=TEXT, width=14_000, arrow=True)
    b.add_text(0.72, 1.05, 0.46, 0.42, "効果\n高", size=8.6, color=MUTED, align="ctr", margin=0)
    b.add_text(0.72, 3.83, 0.46, 0.42, "効果\n低", size=8.6, color=MUTED, align="ctr", margin=0)
    b.add_text(1.06, 4.40, 1.25, 0.24, "低コスト", size=9.5, color=MUTED, margin=0)
    b.add_text(7.50, 4.40, 1.28, 0.24, "高コスト", size=9.5, color=MUTED, align="r", margin=0)
    options = [
        ("案A", "個別修正", 2.30, 3.42, LIGHT_BLUE, BLUE, "速いが、曖昧さが残る"),
        ("案B", "体系の見直し", 4.90, 2.30, LIGHT_GREEN, GREEN, "効果と実行可能性のバランスが最良"),
        ("案C", "全面再設計", 7.35, 1.50, PALE_YELLOW, ORANGE, "理想形だが、1年以上・全社作業"),
    ]
    for code, title, x, y, fill, color, note in options:
        b.add_shape(x - 0.42, y - 0.28, 1.55, 0.82, prst="roundRect", fill=fill, line=color, line_width=16_000)
        b.add_text(x - 0.28, y - 0.16, 0.48, 0.26, code, size=12, color=color, bold=True, align="ctr", margin=0)
        b.add_text(x + 0.20, y - 0.15, 0.72, 0.24, title, size=8.8, color=TEXT, bold=True, align="ctr", margin=0)
        b.add_text(x - 0.68, y + 0.66, 2.05, 0.28, note, size=7.8, color=MUTED, align="ctr", margin=0)
    b.add_shape(4.00, 3.28, 2.50, 0.36, fill=NAVY, line=None)
    b.add_text(4.00, 3.32, 2.50, 0.25, "推薦: 案B", size=11.2, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    b.add_text(1.12, 4.84, 7.76, 0.24, "案Bは、判断基準を統一しつつ、既存リソース・1〜2ヶ月で実行できる", size=10.8, color=NAVY, bold=True, align="ctr", margin=0)
    return b.xml()


def slide_6() -> bytes:
    b = SlideBuilder()
    header(b, 5, "各案の整備内容", "3案が何をやるかを、実施範囲と成果物で比較する")
    plans = [
        ("案A", "現行文言の個別修正", ["定義文言を平易化", "4区分は維持", "明らかな不整合のみ修正"], LIGHT_BLUE, BLUE),
        ("案B", "体系・定義の見直し", ["3区分の定義を刷新", "「基準」を廃止し要領へ統合", "記載内容基準を設定"], LIGHT_GREEN, GREEN),
        ("案C", "方針レベルから全面再設計", ["経営理念の再定義", "規程体系の全面刷新", "内部統制フレーム再構築"], PALE_YELLOW, ORANGE),
    ]
    for i, (code, title, bullets, fill, color) in enumerate(plans):
        x = 0.62 + i * 3.04
        b.card(x, 1.22, 2.70, 3.12, fill=fill, line=color if code == "案B" else LINE)
        b.add_text(x + 0.18, 1.42, 0.70, 0.34, code, size=15, color=WHITE, bold=True, align="ctr", anchor="mid", fill=color, margin=0)
        if code == "案B":
            pill(b, x + 1.60, 1.43, 0.78, "推薦", GREEN, WHITE)
        b.add_text(x + 0.22, 1.94, 2.22, 0.42, title, size=12.5, color=NAVY, bold=True, align="ctr", margin=0.01)
        for j, item in enumerate(bullets):
            yy = 2.55 + j * 0.48
            b.add_shape(x + 0.30, yy, 0.26, 0.26, prst="ellipse", fill=color, line=None)
            b.add_text(x + 0.30, yy + 0.03, 0.26, 0.18, str(j + 1), size=7.5, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
            b.add_text(x + 0.66, yy - 0.02, 1.75, 0.28, item, size=8.9, color=TEXT, margin=0)
    b.add_shape(1.05, 4.62, 7.90, 0.36, fill=NAVY, line=None)
    b.add_text(1.05, 4.66, 7.90, 0.25, "案Bが「実行可能性」と「根本解決」のバランスで最適", size=11.2, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_17() -> bytes:
    b = SlideBuilder()
    header(b, 6, "案Bで定義はどう変わるのか", "抽象的な定義から、分類判断に使える定義へ")
    # Hierarchy diagram
    hierarchy = [
        ("規程", "全構成員が遵守すべき義務\n違反は懲戒の根拠", NAVY, LIGHT_BLUE, 7.6),
        ("要領", "規程を根拠とする手続・フロー\n上位規程を明示", BLUE, LIGHT_TEAL, 6.4),
        ("GL", "望ましい行動の方向性\n義務内容の記載は禁止", TEAL, LIGHT_GREEN, 5.2),
    ]
    for i, (name, desc, color, fill, width) in enumerate(hierarchy):
        x = 5.0 - width / 2
        y = 1.16 + i * 0.86
        b.add_shape(x, y, width, 0.62, prst="roundRect", fill=fill, line=color, line_width=15_000)
        b.add_text(x + 0.18, y + 0.15, 0.86, 0.28, name, size=13.5, color=color, bold=True, align="ctr", margin=0)
        b.add_text(x + 1.18, y + 0.12, width - 1.42, 0.30, desc, size=9.1, color=TEXT, bold=True if i == 0 else False, align="ctr", margin=0)
    b.add_shape(2.15, 3.92, 5.70, 0.56, fill=LIGHT_RED, line=RED)
    b.add_text(2.30, 4.04, 1.00, 0.26, "基準", size=12.5, color=RED, bold=True, align="ctr", margin=0)
    b.add_text(3.42, 4.00, 3.85, 0.28, "区分を廃止。既存2件は要領として再整備（フェーズ2）", size=9.8, color=TEXT, bold=True, align="ctr", margin=0)
    b.add_shape(1.05, 4.78, 7.90, 0.34, fill=NAVY, line=None)
    b.add_text(1.05, 4.81, 7.90, 0.24, "改訂後の定義は「誰が・いつ読んでも同じ判断ができる」水準を目指す", size=10.8, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_11() -> bytes:
    b = SlideBuilder()
    header(b, 7, "案Bを選択した場合、何が変わるか", "経営・統制・現場の3視点で、Before/Afterを整理する")
    lanes = [
        ("統制", "体系の説明ができない\n懲戒根拠が不明確", "区分の根拠を説明可能\n規律の実効性が上がる", LIGHT_BLUE),
        ("現場", "新ルールの区分判断に迷う\n担当者交代で運用が変わる", "誰でも同じ判断ができる\n一貫した運用が続く", LIGHT_TEAL),
        ("将来", "経営理念との整合確認の土台がない", "案Cへの議論を始められる", PALE_YELLOW),
    ]
    for i, (lens, before, after, fill) in enumerate(lanes):
        y = 1.18 + i * 1.04
        b.add_shape(0.72, y + 0.17, 0.78, 0.42, fill=NAVY, line=None)
        b.add_text(0.72, y + 0.24, 0.78, 0.25, lens, size=9.8, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
        b.card(1.72, y, 2.90, 0.80, fill=LIGHT_RED, line=LINE)
        b.add_text(1.92, y + 0.12, 2.48, 0.40, before, size=8.9, color=TEXT, align="ctr", margin=0)
        b.add_shape(4.82, y + 0.25, 0.34, 0.26, prst="rightArrow", fill=MUTED, line=None)
        b.card(5.36, y, 3.85, 0.80, fill=fill, line=LINE)
        b.add_text(5.56, y + 0.12, 3.45, 0.40, after, size=8.9, color=TEXT, bold=True, align="ctr", margin=0)
    b.add_shape(1.00, 4.55, 8.00, 0.36, fill=NAVY, line=None)
    b.add_text(1.00, 4.59, 8.00, 0.25, "会社への利益: 判断コスト・説明コスト・将来の改定コストが下がる", size=11.2, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_13() -> bytes:
    b = SlideBuilder()
    header(b, 8, "ご承認いただきたい事項", "3案のうち、いずれを採用するか本日ご決定いただきたい")
    options = [
        ("案A", "個別修正", "小規模", "数日", LIGHT_BLUE, BLUE),
        ("案B", "体系の見直し", "中規模", "1〜2ヶ月", LIGHT_GREEN, GREEN),
        ("案C", "全面再設計", "大規模", "1年以上", PALE_YELLOW, ORANGE),
    ]
    for i, (code, title, scale, period, fill, color) in enumerate(options):
        x = 0.70 + i * 3.00
        b.card(x, 1.16, 2.62, 1.40, fill=fill, line=color if code == "案B" else LINE)
        b.add_text(x + 0.22, 1.36, 0.72, 0.34, code, size=15, color=WHITE, bold=True, align="ctr", anchor="mid", fill=color, margin=0)
        if code == "案B":
            pill(b, x + 1.56, 1.38, 0.78, "推薦", GREEN, WHITE)
        b.add_text(x + 0.22, 1.88, 2.10, 0.24, title, size=12.2, color=NAVY, bold=True, align="ctr", margin=0)
        b.add_text(x + 0.38, 2.22, 1.78, 0.20, f"規模 {scale} / 期間 {period}", size=8.2, color=MUTED, align="ctr", margin=0)
    reasons = [
        ("今の定義では案Cもできない", "区分が曖昧なままでは、理念を見直しても配置基準が残らない"),
        ("まず現場の困りごとを止める", "案Bなら1〜2ヶ月で判断のブレと統制リスクを止められる"),
        ("案Bが案Cの準備になる", "体系を整えることで、経営理念とのズレを次に議論できる"),
    ]
    for i, (title, body) in enumerate(reasons):
        y = 3.05 + i * 0.56
        b.add_shape(1.10, y, 0.36, 0.30, fill=NAVY, line=None)
        b.add_text(1.10, y + 0.04, 0.36, 0.21, str(i + 1), size=8.6, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
        b.add_text(1.58, y - 0.01, 2.45, 0.24, title, size=10.2, color=NAVY, bold=True, margin=0)
        b.add_text(4.10, y - 0.01, 4.78, 0.24, body, size=8.8, color=TEXT, margin=0)
    b.add_shape(1.06, 4.78, 7.88, 0.34, fill=GREEN, line=None)
    b.add_text(1.06, 4.81, 7.88, 0.24, "担当者として、案Bの採用をご承認いただきたい", size=11.2, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


SLIDES = {
    1: slide_1,
    15: slide_15,
    2: slide_2,
    16: slide_16,
    5: slide_5,
    6: slide_6,
    17: slide_17,
    11: slide_11,
    13: slide_13,
}


def source_pptx() -> str:
    candidates = [
        p
        for p in glob.glob(r"C:/Users/user/Downloads/*v12_20260417.pptx")
        if not os.path.basename(p).startswith("~$")
    ]
    if not candidates:
        raise FileNotFoundError("Source PPTX v12 not found in Downloads.")
    return candidates[0]


def output_path() -> str:
    out_dirs = [p for p in glob.glob(os.path.join(os.getcwd(), "02_*")) if os.path.isdir(p)]
    out_dir = out_dirs[0] if out_dirs else os.getcwd()
    return os.path.join(out_dir, "規程体系整備_改善版_20260501.pptx")


def remove_notes_rel(xml_bytes: bytes) -> bytes:
    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError:
        return xml_bytes
    for rel in list(root):
        if rel.attrib.get("Type", "").endswith("/notesSlide"):
            root.remove(rel)
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def build() -> str:
    src = source_pptx()
    out = output_path()
    replacements = {f"ppt/slides/slide{i}.xml": fn() for i, fn in SLIDES.items()}
    with zipfile.ZipFile(src, "r") as zin, zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as zout:
        for info in zin.infolist():
            name = info.filename
            data = zin.read(name)
            if name in replacements:
                data = replacements[name]
            elif re.match(r"ppt/slides/_rels/slide\d+\.xml\.rels$", name):
                data = remove_notes_rel(data)
            zout.writestr(info, data)
    return out


if __name__ == "__main__":
    print(build())
