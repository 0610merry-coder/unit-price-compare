from __future__ import annotations

import glob
import os
import re
import zipfile
from xml.etree import ElementTree as ET


P = "http://schemas.openxmlformats.org/presentationml/2006/main"
A = "http://schemas.openxmlformats.org/drawingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG_REL = "http://schemas.openxmlformats.org/package/2006/relationships"

ET.register_namespace("p", P)
ET.register_namespace("a", A)
ET.register_namespace("r", R)
ET.register_namespace("", PKG_REL)

W = 9_144_000
H = 5_143_500
IN = 914_400

NAVY = "173B63"
BLUE = "1F5B8F"
TEAL = "009CA6"
LIGHT_BLUE = "EAF2F8"
LIGHT_TEAL = "E7F6F7"
PALE_YELLOW = "FFF4D8"
ORANGE = "F2A51A"
RED = "D84A3A"
LIGHT_RED = "FCEBE8"
GREEN = "2E7D62"
LIGHT_GREEN = "EAF6EF"
TEXT = "24313A"
MUTED = "6B7785"
GRAY = "EFF3F6"
WHITE = "FFFFFF"

FONT = "Yu Gothic"


def q(ns: str, name: str) -> str:
    return f"{{{ns}}}{name}"


def pt(value: float) -> str:
    return str(int(value * 100))


def inch(value: float) -> int:
    return int(value * IN)


def solid(parent: ET.Element, color: str) -> ET.Element:
    fill = ET.SubElement(parent, q(A, "solidFill"))
    ET.SubElement(fill, q(A, "srgbClr"), {"val": color})
    return fill


def no_fill(parent: ET.Element) -> ET.Element:
    return ET.SubElement(parent, q(A, "noFill"))


class SlideBuilder:
    def __init__(self) -> None:
        self.root = ET.Element(q(P, "sld"))
        c_sld = ET.SubElement(self.root, q(P, "cSld"))

        bg = ET.SubElement(c_sld, q(P, "bg"))
        bg_pr = ET.SubElement(bg, q(P, "bgPr"))
        solid(bg_pr, WHITE)
        ET.SubElement(bg_pr, q(A, "effectLst"))

        self.sp_tree = ET.SubElement(c_sld, q(P, "spTree"))
        nv_grp = ET.SubElement(self.sp_tree, q(P, "nvGrpSpPr"))
        ET.SubElement(nv_grp, q(P, "cNvPr"), {"id": "1", "name": ""})
        ET.SubElement(nv_grp, q(P, "cNvGrpSpPr"))
        ET.SubElement(nv_grp, q(P, "nvPr"))
        grp_sp_pr = ET.SubElement(self.sp_tree, q(P, "grpSpPr"))
        xfrm = ET.SubElement(grp_sp_pr, q(A, "xfrm"))
        ET.SubElement(xfrm, q(A, "off"), {"x": "0", "y": "0"})
        ET.SubElement(xfrm, q(A, "ext"), {"cx": "0", "cy": "0"})
        ET.SubElement(xfrm, q(A, "chOff"), {"x": "0", "y": "0"})
        ET.SubElement(xfrm, q(A, "chExt"), {"cx": "0", "cy": "0"})

        self.next_id = 2

    def xml(self) -> bytes:
        clr_map = ET.SubElement(self.root, q(P, "clrMapOvr"))
        ET.SubElement(clr_map, q(A, "masterClrMapping"))
        data = ET.tostring(self.root, encoding="utf-8", xml_declaration=True)
        return data

    def _id(self) -> str:
        value = str(self.next_id)
        self.next_id += 1
        return value

    def add_shape(
        self,
        x: float,
        y: float,
        cx: float,
        cy: float,
        *,
        prst: str = "rect",
        fill: str | None = WHITE,
        line: str | None = None,
        line_width: int = 12_700,
        name: str = "Shape",
    ) -> ET.Element:
        sp = ET.SubElement(self.sp_tree, q(P, "sp"))
        nv = ET.SubElement(sp, q(P, "nvSpPr"))
        ET.SubElement(nv, q(P, "cNvPr"), {"id": self._id(), "name": name})
        ET.SubElement(nv, q(P, "cNvSpPr"))
        ET.SubElement(nv, q(P, "nvPr"))

        sp_pr = ET.SubElement(sp, q(P, "spPr"))
        xfrm = ET.SubElement(sp_pr, q(A, "xfrm"))
        ET.SubElement(xfrm, q(A, "off"), {"x": str(inch(x)), "y": str(inch(y))})
        ET.SubElement(xfrm, q(A, "ext"), {"cx": str(inch(cx)), "cy": str(inch(cy))})
        geom = ET.SubElement(sp_pr, q(A, "prstGeom"), {"prst": prst})
        ET.SubElement(geom, q(A, "avLst"))
        if fill is None:
            no_fill(sp_pr)
        else:
            solid(sp_pr, fill)
        ln = ET.SubElement(sp_pr, q(A, "ln"), {"w": str(line_width)})
        if line is None:
            no_fill(ln)
        else:
            solid(ln, line)
        return sp

    def add_line(
        self,
        x1: float,
        y1: float,
        x2: float,
        y2: float,
        *,
        color: str = NAVY,
        width: int = 22_225,
        arrow: bool = False,
    ) -> None:
        x = min(x1, x2)
        y = min(y1, y2)
        cx = max(abs(x2 - x1), 0.001)
        cy = max(abs(y2 - y1), 0.001)
        cxn = ET.SubElement(self.sp_tree, q(P, "cxnSp"))
        nv = ET.SubElement(cxn, q(P, "nvCxnSpPr"))
        ET.SubElement(nv, q(P, "cNvPr"), {"id": self._id(), "name": "Connector"})
        ET.SubElement(nv, q(P, "cNvCxnSpPr"))
        ET.SubElement(nv, q(P, "nvPr"))
        sp_pr = ET.SubElement(cxn, q(P, "spPr"))
        attrs = {}
        if x2 < x1:
            attrs["flipH"] = "1"
        if y2 < y1:
            attrs["flipV"] = "1"
        xfrm = ET.SubElement(sp_pr, q(A, "xfrm"), attrs)
        ET.SubElement(xfrm, q(A, "off"), {"x": str(inch(x)), "y": str(inch(y))})
        ET.SubElement(xfrm, q(A, "ext"), {"cx": str(inch(cx)), "cy": str(inch(cy))})
        geom = ET.SubElement(sp_pr, q(A, "prstGeom"), {"prst": "line"})
        ET.SubElement(geom, q(A, "avLst"))
        ln = ET.SubElement(sp_pr, q(A, "ln"), {"w": str(width), "cap": "rnd"})
        solid(ln, color)
        if arrow:
            ET.SubElement(ln, q(A, "tailEnd"), {"type": "triangle"})

    def add_text(
        self,
        x: float,
        y: float,
        cx: float,
        cy: float,
        text: str | list[str] | list[dict[str, object]],
        *,
        size: float = 16,
        color: str = TEXT,
        bold: bool = False,
        align: str = "l",
        anchor: str = "t",
        fill: str | None = None,
        line: str | None = None,
        margin: float = 0.07,
    ) -> ET.Element:
        sp = self.add_shape(x, y, cx, cy, fill=fill, line=line, name="TextBox")
        tx = ET.SubElement(sp, q(P, "txBody"))
        body_pr = ET.SubElement(
            tx,
            q(A, "bodyPr"),
            {
                "wrap": "square",
                "anchor": anchor,
                "lIns": str(inch(margin)),
                "rIns": str(inch(margin)),
                "tIns": str(inch(margin)),
                "bIns": str(inch(margin)),
            },
        )
        ET.SubElement(body_pr, q(A, "spAutoFit"))
        ET.SubElement(tx, q(A, "lstStyle"))

        if isinstance(text, str):
            lines: list[str | dict[str, object]] = text.split("\n")
        else:
            lines = text

        for item in lines:
            if isinstance(item, dict):
                value = str(item.get("text", ""))
                f_size = float(item.get("size", size))
                f_color = str(item.get("color", color))
                f_bold = bool(item.get("bold", bold))
                f_align = str(item.get("align", align))
            else:
                value = str(item)
                f_size = size
                f_color = color
                f_bold = bold
                f_align = align

            p = ET.SubElement(tx, q(A, "p"))
            ET.SubElement(p, q(A, "pPr"), {"algn": f_align})
            r = ET.SubElement(p, q(A, "r"))
            rpr_attrs = {"lang": "ja-JP", "sz": pt(f_size)}
            if f_bold:
                rpr_attrs["b"] = "1"
            rpr = ET.SubElement(r, q(A, "rPr"), rpr_attrs)
            solid(rpr, f_color)
            ET.SubElement(rpr, q(A, "latin"), {"typeface": FONT})
            ET.SubElement(rpr, q(A, "ea"), {"typeface": FONT})
            ET.SubElement(rpr, q(A, "cs"), {"typeface": FONT})
            ET.SubElement(r, q(A, "t")).text = value
            ET.SubElement(p, q(A, "endParaRPr"), {"lang": "ja-JP", "sz": pt(f_size)})
        return sp

    def header(self, num: int, title: str) -> None:
        self.add_shape(0, 0, 10, 0.16, fill=NAVY)
        self.add_shape(0, 0.16, 10, 0.035, fill=TEAL)
        self.add_text(0.45, 0.31, 7.9, 0.42, title, size=23, color=NAVY, bold=True, margin=0.01)
        self.add_shape(8.98, 0.28, 0.48, 0.30, fill=NAVY)
        self.add_text(8.98, 0.28, 0.48, 0.30, f"{num:02d}", size=10, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0.01)
        self.add_line(0.45, 5.18, 9.55, 5.18, color=GRAY, width=8_000)
        self.add_text(0.45, 5.22, 4.2, 0.20, "法務ビジネス研修 | 2026.04", size=6.5, color=MUTED, margin=0)

    def card(self, x: float, y: float, cx: float, cy: float, *, fill: str = WHITE, line: str = GRAY) -> None:
        self.add_shape(x, y, cx, cy, fill=fill, line=line, line_width=10_000)


def add_labeled_card(
    b: SlideBuilder,
    x: float,
    y: float,
    cx: float,
    cy: float,
    label: str,
    body: str,
    *,
    label_color: str = NAVY,
    fill: str = WHITE,
) -> None:
    b.card(x, y, cx, cy, fill=fill)
    b.add_text(x + 0.18, y + 0.14, cx - 0.36, 0.34, label, size=14, color=label_color, bold=True, margin=0)
    b.add_text(x + 0.18, y + 0.54, cx - 0.36, cy - 0.68, body, size=10.5, color=TEXT, margin=0.02)


def slide_1() -> bytes:
    b = SlideBuilder()
    b.add_shape(0, 0, 0.42, 5.625, fill=NAVY)
    b.add_shape(0.42, 0, 9.58, 0.20, fill=TEAL)
    b.add_shape(0.42, 5.14, 9.58, 0.12, fill=ORANGE)
    b.add_text(0.86, 1.15, 7.9, 0.82, "法務研修", size=36, color=NAVY, bold=True, margin=0)
    b.add_text(0.88, 1.92, 7.4, 0.55, "法務の役割と、案件を前に進める連携", size=20, color=TEXT, bold=True, margin=0)
    b.add_text(0.9, 2.64, 7.0, 0.46, "早めに・正直に・事実ベースで相談するための共通言語をつくる", size=13.5, color=MUTED, margin=0)
    for i, (title, desc, color) in enumerate(
        [
            ("役割を知る", "営業と法務の見ているものを揃える", LIGHT_BLUE),
            ("すれ違いを減らす", "情報不足がリスクになる流れを押さえる", LIGHT_TEAL),
            ("使い方を決める", "相談タイミングと伝える情報を具体化する", PALE_YELLOW),
        ]
    ):
        x = 0.9 + i * 2.9
        b.card(x, 3.45, 2.55, 0.92, fill=color)
        b.add_text(x + 0.16, 3.56, 2.2, 0.26, title, size=12.5, color=NAVY, bold=True, margin=0)
        b.add_text(x + 0.16, 3.86, 2.18, 0.38, desc, size=8.8, color=TEXT, margin=0)
    b.add_text(0.9, 4.85, 3.8, 0.28, "2026年4月 | 総務部", size=10, color=MUTED, margin=0)
    return b.xml()


def slide_2() -> bytes:
    b = SlideBuilder()
    b.header(1, "本日の目的")
    b.add_text(0.68, 1.08, 8.2, 0.32, "法務を「止める部門」ではなく、案件を安全に前へ進めるパートナーとして使える状態を目指します。", size=12.5, color=TEXT, margin=0)
    for i, (num, title, body, color) in enumerate(
        [
            ("01", "法務の役割を知る", "法務部門がどんな視点で案件を見ているかを理解する。", LIGHT_BLUE),
            ("02", "連携のやり方を学ぶ", "営業と法務が同じ情報を見て、早く判断できる相談の型を学ぶ。", LIGHT_TEAL),
        ]
    ):
        x = 0.78 + i * 4.35
        b.card(x, 1.72, 3.95, 2.18, fill=color)
        b.add_text(x + 0.22, 1.92, 0.72, 0.38, num, size=15, color=WHITE, bold=True, align="ctr", anchor="mid", fill=NAVY, margin=0.01)
        b.add_text(x + 1.05, 1.90, 2.55, 0.34, title, size=15, color=NAVY, bold=True, margin=0)
        b.add_text(x + 1.05, 2.42, 2.55, 0.78, body, size=11.5, color=TEXT, margin=0.01)
    b.add_shape(1.0, 4.35, 8.0, 0.42, fill=PALE_YELLOW, line=None)
    b.add_text(1.0, 4.37, 8.0, 0.36, "今日の到達点: 相談するタイミングと、法務に渡す情報が具体的に言える", size=13, color=NAVY, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_3() -> bytes:
    b = SlideBuilder()
    b.header(2, "営業と法務の役割")
    b.card(0.62, 1.25, 3.25, 2.55, fill=LIGHT_BLUE)
    b.add_text(0.85, 1.45, 2.8, 0.36, "営業", size=18, color=NAVY, bold=True, align="ctr", margin=0)
    b.add_text(0.95, 2.00, 2.45, 1.15, "・成果とスピードを重視\n・顧客満足の最大化\n・案件を前に進める", size=12, color=TEXT, margin=0.01)
    b.card(6.13, 1.25, 3.25, 2.55, fill=LIGHT_TEAL)
    b.add_text(6.36, 1.45, 2.8, 0.36, "法務", size=18, color=NAVY, bold=True, align="ctr", margin=0)
    b.add_text(6.46, 2.00, 2.45, 1.15, "・リスク管理と安全性\n・コンプライアンス遵守\n・企業ブランド保護", size=12, color=TEXT, margin=0.01)
    b.add_shape(4.07, 1.55, 1.86, 1.86, prst="ellipse", fill=WHITE, line=TEAL, line_width=26_000)
    b.add_text(4.25, 1.95, 1.50, 0.82, "共通目的\n会社を良くする", size=13.5, color=NAVY, bold=True, align="ctr", anchor="mid", margin=0)
    b.add_line(3.75, 2.48, 4.06, 2.48, color=TEAL, arrow=True)
    b.add_line(6.15, 2.48, 5.86, 2.48, color=TEAL, arrow=True)
    b.add_shape(1.15, 4.25, 7.7, 0.48, fill=NAVY, line=None)
    b.add_text(1.15, 4.30, 7.7, 0.36, "アプローチは違っても、利益を生み出し、利益を守る目的は同じ", size=13, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_4() -> bytes:
    b = SlideBuilder()
    b.header(3, "すれ違いの感情")
    b.add_text(0.74, 1.03, 8.3, 0.32, "不満の多くは、相手の制約や判断材料が見えていないところから生まれます。", size=12.2, color=TEXT, margin=0)
    b.card(0.65, 1.55, 3.72, 2.75, fill=LIGHT_BLUE)
    b.add_text(0.9, 1.76, 3.2, 0.32, "営業から見ると", size=15, color=NAVY, bold=True, margin=0)
    b.add_text(0.94, 2.26, 3.0, 1.35, "・対応に時間がかかり、商談のテンポが落ちる\n・法律の話はとっつきにくい\n・納期まで時間がなく、余裕がない", size=11.2, color=TEXT, margin=0.01)
    b.card(5.63, 1.55, 3.72, 2.75, fill=LIGHT_TEAL)
    b.add_text(5.88, 1.76, 3.2, 0.32, "法務から見ると", size=15, color=NAVY, bold=True, margin=0)
    b.add_text(5.92, 2.26, 3.0, 1.35, "・背景情報が少なく、十分な審査が難しい\n・リスクの所在が見えない\n・説明責任を果たす材料が足りない", size=11.2, color=TEXT, margin=0.01)
    b.add_shape(4.62, 1.50, 0.76, 2.86, fill=GRAY, line=None)
    b.add_text(4.69, 2.12, 0.62, 1.28, "見えて\nいない\n情報", size=12, color=NAVY, bold=True, align="ctr", anchor="mid", margin=0)
    b.add_shape(1.08, 4.55, 7.85, 0.40, fill=PALE_YELLOW, line=None)
    b.add_text(1.08, 4.58, 7.85, 0.31, "だから、相談の目的は「正解をもらう」だけでなく「見えていない情報を揃える」こと", size=12, color=NAVY, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_5() -> bytes:
    b = SlideBuilder()
    b.header(4, "データ: 法務への相談体験は共通課題")
    b.add_text(0.7, 1.02, 8.5, 0.34, "法務以外の社員1,000人への調査では、スピード感と相談しやすさのどちらも過半には届いていません。", size=12, color=TEXT, margin=0)
    metrics = [("40%", "対応スピードが速いと感じる", 0.40), ("45%", "相談しやすいと感じる", 0.45)]
    for i, (pct, label, ratio) in enumerate(metrics):
        x = 0.9 + i * 4.35
        b.card(x, 1.62, 3.85, 2.42, fill=WHITE)
        b.add_text(x + 0.25, 1.86, 1.45, 0.58, pct, size=34, color=NAVY, bold=True, margin=0)
        b.add_text(x + 1.75, 2.03, 1.75, 0.42, label, size=12.2, color=TEXT, bold=True, margin=0)
        b.add_shape(x + 0.32, 2.95, 3.12, 0.22, fill=GRAY, line=None)
        b.add_shape(x + 0.32, 2.95, 3.12 * ratio, 0.22, fill=TEAL if i else BLUE, line=None)
        b.add_text(x + 0.32, 3.28, 3.1, 0.26, "法務以外の社員へのアンケート結果", size=8.3, color=MUTED, margin=0)
    b.add_shape(1.05, 4.38, 7.9, 0.42, fill=LIGHT_TEAL, line=None)
    b.add_text(1.05, 4.41, 7.9, 0.32, "課題は個人差ではなく、相談プロセスを設計すれば改善できるもの", size=12.3, color=NAVY, bold=True, align="ctr", anchor="mid", margin=0)
    b.add_text(0.46, 4.92, 8.6, 0.22, "出典: Legal Ops Lab「法務以外のみなさんに聞きました！②」 Hubble社, 2022年9月", size=6.8, color=MUTED, margin=0)
    return b.xml()


def slide_6() -> bytes:
    b = SlideBuilder()
    b.header(5, "なぜ、不満やすれ違いは起きるのか？")
    b.add_shape(4.0, 1.55, 2.0, 1.25, fill=NAVY, line=None)
    b.add_text(4.18, 1.81, 1.64, 0.62, "お互いの\n事情が見えない", size=15, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    add_labeled_card(b, 0.72, 1.20, 3.05, 1.28, "営業側で見えているもの", "納期、顧客の温度感、受注確度、競合状況", label_color=BLUE, fill=LIGHT_BLUE)
    add_labeled_card(b, 6.22, 1.20, 3.05, 1.28, "法務側で見えているもの", "条文リスク、説明責任、社内ルール、前例との整合", label_color=TEAL, fill=LIGHT_TEAL)
    add_labeled_card(b, 0.72, 3.02, 3.05, 1.18, "営業から見えにくいもの", "法務が何を確認しているか、どの情報が判断に効くか", label_color=NAVY, fill=WHITE)
    add_labeled_card(b, 6.22, 3.02, 3.05, 1.18, "法務から見えにくいもの", "交渉背景、譲れない条件、許容できるリスク水準", label_color=NAVY, fill=WHITE)
    b.add_line(3.78, 1.84, 4.0, 1.98, color=TEAL, arrow=True)
    b.add_line(6.22, 1.84, 6.0, 1.98, color=TEAL, arrow=True)
    b.add_line(3.78, 3.43, 4.0, 2.55, color=ORANGE, arrow=True)
    b.add_line(6.22, 3.43, 6.0, 2.55, color=ORANGE, arrow=True)
    b.add_text(1.4, 4.58, 7.2, 0.32, "すれ違いを減らす第一歩は、見えていない情報を先に共有すること", size=12.5, color=NAVY, bold=True, align="ctr", margin=0)
    return b.xml()


def slide_7() -> bytes:
    b = SlideBuilder()
    b.header(6, "「すれ違い」が大きくなると")
    steps = [
        ("1", "情報不足のまま\n法務が動く", LIGHT_BLUE),
        ("2", "リスクを\n見落としやすくなる", LIGHT_TEAL),
        ("3", "問題が表面化するのは\n契約後・納品後", PALE_YELLOW),
        ("4", "その時点では\n打てる手が限られる", LIGHT_RED),
    ]
    for i, (num, label, fill) in enumerate(steps):
        x = 0.55 + i * 2.35
        b.card(x, 1.62, 1.88, 1.34, fill=fill)
        b.add_text(x + 0.12, 1.78, 0.34, 0.32, num, size=12.5, color=WHITE, bold=True, align="ctr", anchor="mid", fill=NAVY if i < 3 else RED, margin=0)
        b.add_text(x + 0.55, 1.82, 1.16, 0.72, label, size=10.5, color=TEXT, bold=True, align="ctr", anchor="mid", margin=0.01)
        if i < 3:
            b.add_shape(x + 1.98, 2.04, 0.28, 0.26, prst="rightArrow", fill=MUTED, line=None)
    b.add_line(1.0, 3.78, 8.9, 3.78, color=RED, width=30_000, arrow=True)
    b.add_text(1.05, 3.42, 2.5, 0.25, "早い段階", size=10, color=MUTED, margin=0)
    b.add_text(6.85, 3.42, 2.15, 0.25, "契約後・納品後", size=10, color=RED, bold=True, align="r", margin=0)
    b.add_text(1.2, 4.08, 7.6, 0.36, "時間が進むほど、選択肢は減り、後戻りコストは増える", size=14, color=RED, bold=True, align="ctr", margin=0)
    return b.xml()


def slide_8() -> bytes:
    b = SlideBuilder()
    b.header(7, "どうすればいいか？ ① タイミング")
    b.add_text(0.72, 1.0, 8.3, 0.30, "条件が固まり切る前に共有すると、交渉上の選択肢とリスク対応の余地が残ります。", size=12, color=TEXT, margin=0)
    # Axes
    b.add_line(1.25, 4.02, 8.7, 4.02, color=TEXT, width=15_000, arrow=True)
    b.add_line(1.25, 4.02, 1.25, 1.28, color=TEXT, width=15_000, arrow=True)
    b.add_text(0.62, 1.18, 0.52, 0.38, "多い\n高い", size=8.5, color=MUTED, align="ctr", margin=0)
    b.add_text(0.62, 3.62, 0.52, 0.38, "少ない\n低い", size=8.5, color=MUTED, align="ctr", margin=0)
    b.add_text(1.1, 4.20, 1.5, 0.28, "早期相談", size=10, color=NAVY, bold=True, margin=0)
    b.add_text(7.05, 4.20, 1.95, 0.28, "相談なし / 遅い", size=10, color=RED, bold=True, align="r", margin=0)
    blue_points = [(1.45, 1.42), (2.35, 1.82), (3.30, 2.35), (4.40, 2.78), (5.75, 3.12), (8.15, 3.45)]
    red_points = [(1.45, 3.75), (2.35, 3.55), (3.30, 3.30), (4.55, 2.92), (6.10, 2.20), (8.30, 1.25)]
    for p1, p2 in zip(blue_points, blue_points[1:]):
        b.add_line(*p1, *p2, color=BLUE, width=36_000)
    for p1, p2 in zip(red_points, red_points[1:]):
        b.add_line(*p1, *p2, color=RED, width=36_000)
    b.add_text(2.45, 1.42, 2.1, 0.55, "検討時間\n選択肢\n交渉上の優位性", size=10.5, color=BLUE, bold=True, margin=0)
    b.add_text(5.45, 1.70, 2.2, 0.55, "トラブル発生可能性\n対応コスト・損害", size=10.5, color=RED, bold=True, margin=0)
    b.add_shape(1.35, 4.62, 7.3, 0.38, fill=LIGHT_TEAL, line=None)
    b.add_text(1.35, 4.65, 7.3, 0.29, "まずは「今こういう交渉中です」という概要共有だけでも価値がある", size=12, color=NAVY, bold=True, align="ctr", anchor="mid", margin=0)
    b.add_text(0.46, 4.92, 8.6, 0.22, "参考: BUSINESS LAWYERS「契約書レビューの回答日数と急ぎの依頼への対処法」", size=6.8, color=MUTED, margin=0)
    return b.xml()


def slide_9() -> bytes:
    b = SlideBuilder()
    b.header(8, "補足Q&A: 条件が決まる前に相談してよいか？")
    b.card(0.72, 1.28, 4.15, 2.62, fill=LIGHT_BLUE)
    b.add_text(0.98, 1.52, 0.46, 0.42, "Q", size=19, color=WHITE, bold=True, align="ctr", anchor="mid", fill=NAVY, margin=0)
    b.add_text(1.55, 1.56, 2.7, 0.32, "よくある疑問", size=14, color=NAVY, bold=True, margin=0)
    b.add_text(1.0, 2.15, 3.45, 1.00, "まだ条件が決まっていない段階で相談しても、「決まってから持ってきて」と言われませんか？", size=12.2, color=TEXT, margin=0)
    b.card(5.13, 1.28, 4.15, 2.62, fill=LIGHT_TEAL)
    b.add_text(5.39, 1.52, 0.46, 0.42, "A", size=19, color=WHITE, bold=True, align="ctr", anchor="mid", fill=TEAL, margin=0)
    b.add_text(5.96, 1.56, 2.7, 0.32, "法務の回答", size=14, color=NAVY, bold=True, margin=0)
    b.add_text(5.42, 2.10, 3.45, 1.10, "条件が決まってからだと、取れる選択肢が限られる可能性があります。概要の共有だけでも、事前に対策を練れます。", size=11.8, color=TEXT, margin=0)
    b.add_shape(1.1, 4.35, 7.8, 0.44, fill=PALE_YELLOW, line=None)
    b.add_text(1.1, 4.39, 7.8, 0.32, "相談の単位は「完成した契約書」ではなく「交渉中の論点」でもよい", size=12.5, color=NAVY, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_10() -> bytes:
    b = SlideBuilder()
    b.header(9, "どうすればいいか？ ② 何を伝えるか")
    b.add_text(0.72, 1.00, 8.3, 0.30, "法務が見たいのは契約書だけではありません。判断に必要な周辺情報を3点で揃えます。", size=12, color=TEXT, margin=0)
    cards = [
        ("1", "誰が何を", "・登場人物（甲・乙）\n・取引内容\n・目的・成果物", LIGHT_BLUE),
        ("2", "背景・文脈", "・なぜ必要か\n・相手との力関係\n・先方が譲れない点", LIGHT_TEAL),
        ("3", "懸念・リスク", "・納期・特殊事情\n・過去トラブル履歴\n・不利な情報も早めに共有", PALE_YELLOW),
    ]
    for i, (num, title, body, fill) in enumerate(cards):
        x = 0.62 + i * 3.05
        b.card(x, 1.55, 2.72, 2.72, fill=fill)
        b.add_shape(x + 0.20, 1.78, 0.42, 0.42, prst="ellipse", fill=NAVY if i < 2 else ORANGE, line=None)
        b.add_text(x + 0.20, 1.82, 0.42, 0.28, num, size=12, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
        b.add_text(x + 0.72, 1.80, 1.65, 0.34, title, size=15, color=NAVY, bold=True, margin=0)
        b.add_text(x + 0.30, 2.45, 2.12, 1.22, body, size=10.8, color=TEXT, margin=0.01)
    b.add_shape(1.08, 4.57, 7.84, 0.38, fill=NAVY, line=None)
    b.add_text(1.08, 4.60, 7.84, 0.29, "契約書以外の、皆さんからの情報が重要になります", size=12, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_11() -> bytes:
    b = SlideBuilder()
    b.header(10, "どうすればいいか？ ③ 具体的にどう伝えるか")
    b.card(0.66, 1.25, 4.1, 2.72, fill=LIGHT_RED)
    b.add_text(0.94, 1.50, 0.54, 0.38, "×", size=18, color=WHITE, bold=True, align="ctr", anchor="mid", fill=RED, margin=0)
    b.add_text(1.58, 1.55, 2.75, 0.34, "感情ベースの相談", size=15, color=RED, bold=True, margin=0)
    b.add_text(0.98, 2.18, 3.30, 0.92, "「先方は信頼できる会社です。無理を言うと受注できないかもしれません。なんとかこのまま通したいです」", size=11.2, color=TEXT, margin=0)
    b.add_text(1.0, 3.38, 3.15, 0.32, "判断材料が少なく、法務側でリスクを測れない", size=10.5, color=RED, bold=True, align="ctr", margin=0)
    b.card(5.18, 1.25, 4.1, 2.72, fill=LIGHT_GREEN)
    b.add_text(5.46, 1.50, 0.54, 0.38, "◎", size=16, color=WHITE, bold=True, align="ctr", anchor="mid", fill=GREEN, margin=0)
    b.add_text(6.10, 1.55, 2.75, 0.34, "事実ベースの相談", size=15, color=GREEN, bold=True, margin=0)
    b.add_text(5.50, 2.18, 3.30, 0.92, "「同種トラブル履歴はありません。本案件は部門として1,000万円までならリスク許容できます」", size=11.2, color=TEXT, margin=0)
    b.add_text(5.52, 3.38, 3.15, 0.32, "数字・事実・許容ラインがあるため判断しやすい", size=10.5, color=GREEN, bold=True, align="ctr", margin=0)
    for i, word in enumerate(["事実", "数字", "許容ライン"]):
        b.add_shape(2.70 + i * 1.55, 4.36, 1.18, 0.36, fill=NAVY, line=None)
        b.add_text(2.70 + i * 1.55, 4.40, 1.18, 0.26, word, size=10.5, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    b.add_text(1.1, 4.82, 7.8, 0.26, "熱意に、判断材料となる事実情報を添えると、適切な判断につながる", size=11.2, color=NAVY, bold=True, align="ctr", margin=0)
    return b.xml()


def slide_12() -> bytes:
    b = SlideBuilder()
    b.header(11, "結果的に、伴走して成果が上がることが大切")
    b.add_text(0.72, 1.00, 8.3, 0.30, "早めに法務が入る目的は、止めることではなく、後戻りを減らして契約を前に進めることです。", size=12, color=TEXT, margin=0)
    b.add_text(0.82, 1.58, 1.25, 0.28, "後手の相談", size=11.5, color=RED, bold=True, margin=0)
    b.add_shape(2.05, 1.50, 1.4, 0.48, fill=LIGHT_RED, line=RED)
    b.add_text(2.05, 1.58, 1.4, 0.28, "商談", size=10.5, color=TEXT, bold=True, align="ctr", margin=0)
    b.add_shape(3.72, 1.50, 1.4, 0.48, fill=LIGHT_RED, line=RED)
    b.add_text(3.72, 1.58, 1.4, 0.28, "契約直前", size=10.5, color=TEXT, bold=True, align="ctr", margin=0)
    b.add_shape(5.39, 1.50, 1.4, 0.48, fill=LIGHT_RED, line=RED)
    b.add_text(5.39, 1.58, 1.4, 0.28, "やり直し", size=10.5, color=RED, bold=True, align="ctr", margin=0)
    b.add_shape(7.06, 1.50, 1.4, 0.48, fill=LIGHT_RED, line=RED)
    b.add_text(7.06, 1.58, 1.4, 0.28, "遅延", size=10.5, color=RED, bold=True, align="ctr", margin=0)
    for x in [3.45, 5.12, 6.79]:
        b.add_shape(x, 1.60, 0.22, 0.22, prst="rightArrow", fill=RED, line=None)
    b.add_text(0.82, 3.02, 1.25, 0.28, "早期伴走", size=11.5, color=GREEN, bold=True, margin=0)
    b.add_shape(2.05, 2.94, 1.4, 0.48, fill=LIGHT_GREEN, line=GREEN)
    b.add_text(2.05, 3.02, 1.4, 0.28, "概要共有", size=10.5, color=TEXT, bold=True, align="ctr", margin=0)
    b.add_shape(3.72, 2.94, 1.4, 0.48, fill=LIGHT_GREEN, line=GREEN)
    b.add_text(3.72, 3.02, 1.4, 0.28, "論点整理", size=10.5, color=TEXT, bold=True, align="ctr", margin=0)
    b.add_shape(5.39, 2.94, 1.4, 0.48, fill=LIGHT_GREEN, line=GREEN)
    b.add_text(5.39, 3.02, 1.4, 0.28, "交渉方針", size=10.5, color=TEXT, bold=True, align="ctr", margin=0)
    b.add_shape(7.06, 2.94, 1.4, 0.48, fill=LIGHT_GREEN, line=GREEN)
    b.add_text(7.06, 3.02, 1.4, 0.28, "スムーズ契約", size=10.5, color=GREEN, bold=True, align="ctr", margin=0)
    for x in [3.45, 5.12, 6.79]:
        b.add_shape(x, 3.04, 0.22, 0.22, prst="rightArrow", fill=GREEN, line=None)
    b.add_shape(1.0, 4.25, 8.0, 0.45, fill=NAVY, line=None)
    b.add_text(1.0, 4.30, 8.0, 0.32, "後戻りが減る → 契約がスムーズになる → 会社の利益につながる", size=12.5, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_13() -> bytes:
    b = SlideBuilder()
    b.header(12, "法務も常に成長が必要です")
    b.add_text(0.72, 1.02, 8.3, 0.30, "連携は営業だけが合わせるものではありません。法務側も、ビジネス理解と伝え方を磨き続けます。", size=12, color=TEXT, margin=0)
    b.card(0.92, 1.62, 3.85, 2.26, fill=LIGHT_BLUE)
    b.add_text(1.18, 1.86, 0.48, 0.40, "1", size=16, color=WHITE, bold=True, align="ctr", anchor="mid", fill=NAVY, margin=0)
    b.add_text(1.84, 1.91, 2.45, 0.32, "営業への理解を深める", size=14.5, color=NAVY, bold=True, margin=0)
    b.add_text(1.18, 2.55, 3.1, 0.70, "営業プロセス・顧客ニーズ・交渉上の制約を理解する。", size=11.3, color=TEXT, margin=0.01)
    b.card(5.23, 1.62, 3.85, 2.26, fill=LIGHT_TEAL)
    b.add_text(5.49, 1.86, 0.48, 0.40, "2", size=16, color=WHITE, bold=True, align="ctr", anchor="mid", fill=TEAL, margin=0)
    b.add_text(6.15, 1.91, 2.45, 0.32, "コミュニケーションを高める", size=14.5, color=NAVY, bold=True, margin=0)
    b.add_text(5.49, 2.55, 3.1, 0.78, "否定だけでなく改善提案を示す。難解な専門用語を減らす。", size=11.3, color=TEXT, margin=0.01)
    b.add_shape(1.1, 4.35, 7.8, 0.42, fill=PALE_YELLOW, line=None)
    b.add_text(1.1, 4.39, 7.8, 0.31, "双方が相手の見えない部分を補うほど、判断は速く、精度は高くなる", size=12, color=NAVY, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_14() -> bytes:
    b = SlideBuilder()
    b.header(13, "まとめ")
    items = [
        ("1", "法務の役割を理解する", "目的は同じ。会社を守り、利益を生み出す。", LIGHT_BLUE),
        ("2", "速やかに・正直に・事実ベースで", "相談は早めに。不利な情報も隠さず、事実を伝える。", LIGHT_TEAL),
        ("3", "法務を活用して契約をスムーズに", "後戻りが減り、会社全体の利益につながる。", PALE_YELLOW),
    ]
    for i, (num, title, body, fill) in enumerate(items):
        x = 0.68 + i * 3.04
        b.card(x, 1.48, 2.68, 2.72, fill=fill)
        b.add_text(x + 0.18, 1.73, 0.52, 0.46, num, size=17, color=WHITE, bold=True, align="ctr", anchor="mid", fill=NAVY if i < 2 else ORANGE, margin=0)
        b.add_text(x + 0.30, 2.36, 2.08, 0.54, title, size=13.5, color=NAVY, bold=True, align="ctr", anchor="mid", margin=0.01)
        b.add_text(x + 0.30, 3.20, 2.08, 0.58, body, size=10.5, color=TEXT, align="ctr", margin=0.01)
    b.add_shape(1.02, 4.58, 7.96, 0.40, fill=NAVY, line=None)
    b.add_text(1.02, 4.62, 7.96, 0.29, "法務は、案件を止めるためではなく、前に進めるための安全装置", size=12, color=WHITE, bold=True, align="ctr", anchor="mid", margin=0)
    return b.xml()


def slide_15() -> bytes:
    b = SlideBuilder()
    b.add_shape(0, 0, 10, 0.18, fill=NAVY)
    b.add_shape(0, 0.18, 10, 0.05, fill=TEAL)
    b.add_shape(0, 5.05, 10, 0.15, fill=ORANGE)
    b.add_text(1.12, 1.45, 7.76, 0.62, "ご清聴ありがとうございました", size=29, color=NAVY, bold=True, align="ctr", margin=0)
    b.add_text(1.3, 2.42, 7.4, 0.46, "迷ったら、早めに・正直に・事実ベースで概要を共有してください。", size=15, color=TEXT, bold=True, align="ctr", margin=0)
    for i, word in enumerate(["早めに", "正直に", "事実ベースで"]):
        b.add_shape(2.05 + i * 2.05, 3.35, 1.46, 0.42, fill=LIGHT_TEAL if i != 1 else PALE_YELLOW, line=None)
        b.add_text(2.05 + i * 2.05, 3.39, 1.46, 0.31, word, size=12.5, color=NAVY, bold=True, align="ctr", anchor="mid", margin=0)
    b.add_text(3.35, 4.56, 3.3, 0.25, "総務部", size=10.5, color=MUTED, align="ctr", margin=0)
    return b.xml()


SLIDES = {
    1: slide_1,
    2: slide_2,
    3: slide_3,
    4: slide_4,
    5: slide_5,
    6: slide_6,
    7: slide_7,
    8: slide_8,
    9: slide_9,
    10: slide_10,
    11: slide_11,
    12: slide_12,
    13: slide_13,
    14: slide_14,
    15: slide_15,
}


def source_pptx() -> str:
    candidates = [
        p
        for p in glob.glob(r"C:/Users/user/Downloads/*20260430_1.pptx")
        if not os.path.basename(p).startswith("~$")
    ]
    if not candidates:
        raise FileNotFoundError("Source PPTX not found in Downloads.")
    return candidates[0]


def output_path() -> str:
    out_dirs = [p for p in glob.glob(os.path.join(os.getcwd(), "02_*")) if os.path.isdir(p)]
    out_dir = out_dirs[0] if out_dirs else os.getcwd()
    return os.path.join(out_dir, "法務ビジネス研修_改善版_20260501.pptx")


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
