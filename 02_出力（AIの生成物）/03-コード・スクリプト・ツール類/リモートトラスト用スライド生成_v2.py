from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from lxml import etree

NS_A = 'http://schemas.openxmlformats.org/drawingml/2006/main'


def _set_meiryo(run):
    """日本語文字にもメイリオを適用（<a:ea> タグをXMLで直接設定）"""
    rPr = run._r.get_or_add_rPr()
    rPr.set('lang', 'ja-JP')
    ea_tag = f'{{{NS_A}}}ea'
    for ea in rPr.findall(ea_tag):
        rPr.remove(ea)
    ea = etree.SubElement(rPr, ea_tag)
    ea.set('typeface', 'Meiryo')

# ─── カラーパレット（スライドデザイン.md準拠）
C_NAVY      = RGBColor(0x1E, 0x2D, 0x5A)
C_NAVY2     = RGBColor(0x2B, 0x4A, 0x8A)
C_GOLD      = RGBColor(0xE8, 0xA0, 0x20)
C_DARK_RED  = RGBColor(0x8B, 0x1A, 0x1A)
C_TEAL      = RGBColor(0x1A, 0x7A, 0x6E)
C_NEAR_BLK  = RGBColor(0x1A, 0x1A, 0x2E)
C_WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
C_LT_NAVY   = RGBColor(0xEE, 0xF2, 0xFA)
C_LT_NAVY2  = RGBColor(0xED, 0xF1, 0xFA)
C_LT_RED    = RGBColor(0xFD, 0xF0, 0xF0)
C_LT_TEAL   = RGBColor(0xED, 0xF7, 0xF5)
C_CREAM     = RGBColor(0xFD, 0xF3, 0xDC)
C_DEEP_RED  = RGBColor(0x5C, 0x00, 0x00)
C_DEEP_TEAL = RGBColor(0x0D, 0x4D, 0x47)

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


def add_bg(slide, color):
    s = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
    s.fill.solid(); s.fill.fore_color.rgb = color; s.line.fill.background()


def add_rect(slide, l, t, w, h, fill, line_color=None, line_w=None):
    s = slide.shapes.add_shape(1, Inches(l), Inches(t), Inches(w), Inches(h))
    s.fill.solid(); s.fill.fore_color.rgb = fill
    if line_color:
        s.line.color.rgb = line_color
        if line_w: s.line.width = Pt(line_w)
    else:
        s.line.fill.background()
    return s


def add_text(slide, text, l, t, w, h, size=18, bold=False,
             color=C_NEAR_BLK, align=PP_ALIGN.LEFT, wrap=True):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame; tf.word_wrap = wrap
    p = tf.paragraphs[0]; p.alignment = align
    run = p.add_run()
    run.text = text; run.font.size = Pt(size); run.font.bold = bold
    run.font.color.rgb = color; run.font.name = "Meiryo"
    _set_meiryo(run)
    return tb


def add_header(slide, title):
    """全スライド共通ヘッダー（型F以外に必須）"""
    add_rect(slide, 0, 0, 13.33, 0.96, C_NAVY)
    add_rect(slide, 0, 0.96, 13.33, 0.093, C_GOLD)
    # タイトルをヘッダー帯の縦方向中央に配置
    tb = slide.shapes.add_textbox(Inches(0.4), Inches(0), Inches(12.5), Inches(0.96))
    tf = tb.text_frame
    tf.word_wrap = False
    tf.anchor = MSO_ANCHOR.MIDDLE  # 縦方向中央揃え
    p = tf.paragraphs[0]
    p.alignment = PP_ALIGN.LEFT
    run = p.add_run()
    run.text = title
    run.font.size = Pt(29)
    run.font.bold = True
    run.font.color.rgb = C_WHITE
    run.font.name = "Meiryo"
    _set_meiryo(run)


# ══════════════════════════════════════════════════
# SLIDE 1 — 表紙（型F）
# ══════════════════════════════════════════════════
s1 = prs.slides.add_slide(BLANK)
add_bg(s1, C_WHITE)

# 左端のネイビーアクセントバー（縦）
add_rect(s1, 0.8, 1.55, 0.1, 3.9, C_NAVY)

# メインタイトル
add_text(s1, "リモート/ハイブリッドワークにおける", 1.1, 1.55, 11.4, 1.0,
         size=32, bold=True, color=C_NAVY)
add_text(s1, "信頼構築", 1.1, 2.5, 11.4, 1.35,
         size=52, bold=True, color=C_NAVY)

# ゴールドアクセントライン
add_rect(s1, 1.1, 4.05, 4.8, 0.07, C_GOLD)

# サブタイトル
add_text(s1, "成果とエンゲージメントを両立するマネジメント実践論",
         1.1, 4.25, 11.4, 0.6, size=18, color=C_NEAR_BLK)

# 日付
add_text(s1, "2026年3月", 10.5, 6.8, 2.5, 0.45,
         size=18, color=C_NEAR_BLK, align=PP_ALIGN.RIGHT)


# ══════════════════════════════════════════════════
# SLIDE 2 — 課題提起（型2P：左右パネル分割）
# ══════════════════════════════════════════════════
s2 = prs.slides.add_slide(BLANK)
add_bg(s2, C_WHITE)
add_header(s2, "「見えない不信感」の正体を解剖する")

# 中央ゴールド縦仕切り線
add_rect(s2, 6.585, 1.053, 0.063, 6.0, C_GOLD)

# ── 左パネル（ダークレッド：課題・不安側）
add_rect(s2, 0.22, 1.1, 6.24, 0.42, C_DARK_RED)
add_text(s2, "現場が感じる不安・不信感", 0.37, 1.12, 6.0, 0.38,
         size=19, bold=True, color=C_WHITE)

left_items = [
    ("上司側の不安",
     "「ちゃんとやっているか見えない」\n成果物が見えないと疑念が生まれやすい"),
    ("部下側の不安",
     "「評価されているのか分からない」\n頑張りが伝わらない焦りと孤立感"),
    ("チーム全体",
     "雑談が消え、空気感が読めなくなった\n誰が何をしているかが見えない"),
]
for i, (label, desc) in enumerate(left_items):
    y = 1.65 + i * 1.52
    add_rect(s2, 0.22, y, 1.72, 1.3, C_DARK_RED)
    add_text(s2, label, 0.27, y + 0.35, 1.62, 0.6,
             size=18, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    add_rect(s2, 2.02, y, 4.44, 1.3, C_LT_RED, line_color=C_DARK_RED, line_w=1.2)
    add_text(s2, desc, 2.18, y + 0.18, 4.15, 1.0,
             size=18, color=C_DEEP_RED)

# ── 右パネル（ティール：構造的原因）
add_rect(s2, 6.88, 1.1, 6.23, 0.42, C_TEAL)
add_text(s2, "その構造的原因", 7.03, 1.12, 6.0, 0.38,
         size=19, bold=True, color=C_WHITE)

right_items = [
    ("プロセスの不可視性",
     "仕事ぶりが物理的に見えない\n対面の「見ている安心感」が消える"),
    ("情報の非対称性",
     "非同期コミュニケーションでの\n温度感・文脈の欠落と情報ロス"),
    ("偶発接触ゼロ",
     "廊下・休憩室・ランチがない\n意図しない関係構築の機会が消えた"),
]
for i, (label, desc) in enumerate(right_items):
    y = 1.65 + i * 1.52
    add_rect(s2, 6.88, y, 1.72, 1.3, C_TEAL)
    add_text(s2, label, 6.93, y + 0.35, 1.62, 0.6,
             size=18, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    add_rect(s2, 8.68, y, 4.43, 1.3, C_LT_TEAL, line_color=C_TEAL, line_w=1.2)
    add_text(s2, desc, 8.84, y + 0.18, 4.15, 1.0,
             size=18, color=C_DEEP_TEAL)

# 注記ボックス
add_rect(s2, 0.22, 6.25, 12.89, 0.9, C_CREAM, line_color=C_GOLD, line_w=1.5)
add_text(s2,
         "注：不信感の根本は「悪意」ではなく、情報の非対称性と接触機会の欠如という構造問題。"
         "ツール・制度の設計によって解決できる。",
         0.42, 6.35, 12.5, 0.7, size=18, color=C_NEAR_BLK)


# ══════════════════════════════════════════════════
# SLIDE 3 — 同期 vs 非同期（型2C：2カラム比較カード）
# ══════════════════════════════════════════════════
s3 = prs.slides.add_slide(BLANK)
add_bg(s3, C_WHITE)
add_header(s3, "同期 vs 非同期：最適化の分岐点")

CARD_W = 5.8
GAP    = 0.93
SX     = 0.4

# ── 左カード（ネイビー：同期が必要な場面）
add_rect(s3, SX, 1.15, CARD_W, 0.72, C_NAVY)
add_text(s3, "同期（会議）が必要な場面",
         SX + 0.18, 1.15, CARD_W - 0.36, 0.72,
         size=21, bold=True, color=C_WHITE)
add_rect(s3, SX, 1.87, CARD_W, 5.08, C_WHITE, line_color=C_NAVY, line_w=1.5)

sync_items = [
    ("意思決定",  "重要な判断・方針転換・対立の調整"),
    ("感情的な対話", "評価・難しいFB・繊細な相談"),
    ("創造的思考", "ブレインストーミング・アイデア発散"),
    ("関係構築",  "チームの結束・信頼醸成・歓迎"),
    ("緊急対応",  "複雑な問題のリアルタイム解決"),
]
for i, (label, desc) in enumerate(sync_items):
    y = 2.05 + i * 0.87
    add_rect(s3, SX + 0.18, y, 1.48, 0.62, C_LT_NAVY, line_color=C_NAVY, line_w=0.8)
    add_text(s3, label, SX + 0.2, y + 0.1, 1.44, 0.42,
             size=18, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
    add_text(s3, desc, SX + 1.8, y + 0.1, CARD_W - 2.05, 0.55,
             size=18, color=C_NEAR_BLK)

# ── 右カード（ティール：非同期で完結できる場面）
RX = SX + CARD_W + GAP
add_rect(s3, RX, 1.15, CARD_W, 0.72, C_TEAL)
add_text(s3, "非同期で完結できる場面",
         RX + 0.18, 1.15, CARD_W - 0.36, 0.72,
         size=21, bold=True, color=C_WHITE)
add_rect(s3, RX, 1.87, CARD_W, 5.08, C_WHITE, line_color=C_TEAL, line_w=1.5)

async_items = [
    ("進捗報告",  "日次スタンドアップ・週次報告（テキスト）"),
    ("情報共有",  "ドキュメントレビュー・議事録・仕様確認"),
    ("単純なQ&A", "承認フロー・タスク依頼・質問回答"),
    ("定例報告",  "振り返り・KPIレポートの配布・共有"),
    ("初期検討",  "アイデアの叩き台提示・フィードバック依頼"),
]
for i, (label, desc) in enumerate(async_items):
    y = 2.05 + i * 0.87
    add_rect(s3, RX + 0.18, y, 1.48, 0.62, C_LT_TEAL, line_color=C_TEAL, line_w=0.8)
    add_text(s3, label, RX + 0.2, y + 0.1, 1.44, 0.42,
             size=18, bold=True, color=C_TEAL, align=PP_ALIGN.CENTER)
    add_text(s3, desc, RX + 1.8, y + 0.1, CARD_W - 2.05, 0.55,
             size=18, color=C_NEAR_BLK)


# ══════════════════════════════════════════════════
# SLIDE 4 — KPI明確化（型3C：3カラム縦カード）
# ══════════════════════════════════════════════════
s4 = prs.slides.add_slide(BLANK)
add_bg(s4, C_WHITE)
add_header(s4, "プロセス評価から結果評価へ：3つの移行条件")

C3_W   = 3.8
C3_GAP = 0.375
C3_SX  = 0.5
ICON_W = 0.84

cols3 = [
    (C_NAVY, C_LT_NAVY2, C_DEEP_TEAL, "01", "評価対象の言語化",
     "「何をもって成果とするか」\nをチーム全員で定義する。\n\n"
     "曖昧な期待値こそが\n不信感と評価不満の温床。\n\n"
     "KPIは上司だけが知るのではなく\nチーム全員が言える状態にする。"),
    (C_DARK_RED, C_LT_RED, C_DEEP_RED, "02", "測定サイクルの設計",
     "週次・月次の定期KPIレビューを\n制度として組み込む。\n\n"
     "「いつ・何を・誰が確認するか」\nを明示することで\n評価の透明性が生まれる。\n\n"
     "評価は結果の一点測定でなく\nプロセスの積み重ね。"),
    (C_TEAL, C_LT_TEAL, C_DEEP_TEAL, "03", "フィードバックループの整備",
     "数値KPIだけでなく\n定性FBを補完する。\n\n"
     "1on1を「成果の対話」として\n設計的に活用することが鍵。\n\n"
     "ポジティブFBも明示的に行い\n頑張りが伝わる文化を作る。"),
]

for i, (cat, tint, deep, num, title, desc) in enumerate(cols3):
    x = C3_SX + i * (C3_W + C3_GAP)
    ix = x + C3_W / 2 - ICON_W / 2

    # 番号アイコン（カード上端から飛び出す）
    add_rect(s4, ix, 1.1, ICON_W, ICON_W, cat)
    add_text(s4, num, ix, 1.1, ICON_W, ICON_W,
             size=20, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

    # カード本体
    add_rect(s4, x, 1.72, C3_W, 5.05, tint, line_color=cat, line_w=1.8)

    # カードタイトル
    add_text(s4, title, x + 0.15, 1.82, C3_W - 0.3, 0.72,
             size=20, bold=True, color=cat)

    # タイトル下横罫線
    add_rect(s4, x + 0.15, 2.6, C3_W - 0.3, 0.055, cat)

    # 本文
    add_text(s4, desc, x + 0.15, 2.72, C3_W - 0.3, 3.9,
             size=18, color=C_NEAR_BLK)


# ══════════════════════════════════════════════════
# SLIDE 5 — 心理的安全性（型D：4グリッド）
# ══════════════════════════════════════════════════
s5 = prs.slides.add_slide(BLANK)
add_bg(s5, C_WHITE)
add_header(s5, "心理的安全性の確保：デジタル時代のチームケア")

cards4 = [
    (C_NAVY, C_LT_NAVY2,
     "雑談のデジタル化",
     "Slackの雑談チャンネル・Donutによるランダム1on1マッチングで、"
     "対面なら偶発していた繋がりを意図的に設計する。\n\n"
     "施策例：#times-個人チャンネル、週1回ランダムペアリング"),
    (C_DARK_RED, C_LT_RED,
     "フィードバック文化の醸成",
     "週次KPT・ポジティブFBの習慣化で「言いにくい」を「言いやすい」に変える。\n\n"
     "施策例：Slack #kudosチャンネル、四半期360度FB"),
    (C_TEAL, C_LT_TEAL,
     "1on1の再設計",
     "業務進捗報告の場にしない。感情・キャリア・ブロッカーを話す場として再定義する。\n\n"
     "施策例：週1回30分、最初の10分は雑談専用"),
    (C_NAVY2, C_LT_NAVY,
     "バーチャル共同作業",
     "MiroやFigmaでのリアルタイム共同編集を活用。「一緒に作る」体験が一体感を回復する。\n\n"
     "施策例：月1回オンラインワークショップ"),
]

C4_W   = 5.9
C4_H   = 2.52
C4_GX  = 0.73
C4_GY  = 0.32
C4_SX  = 0.4
C4_SY  = 1.25

for i, (cat, tint, title, desc) in enumerate(cards4):
    row = i // 2
    col = i % 2
    x = C4_SX + col * (C4_W + C4_GX)
    y = C4_SY + row * (C4_H + C4_GY)

    # ヘッダー帯
    add_rect(s5, x, y, C4_W, 0.55, cat)
    add_text(s5, title, x + 0.15, y + 0.07, C4_W - 0.3, 0.44,
             size=19, bold=True, color=C_WHITE)

    # カード本体
    add_rect(s5, x, y + 0.55, C4_W, C4_H - 0.55, tint,
             line_color=cat, line_w=1.5)
    add_text(s5, desc, x + 0.18, y + 0.65, C4_W - 0.36, C4_H - 0.72,
             size=18, color=C_NEAR_BLK)


# ══════════════════════════════════════════════════
# SLIDE 6 — まとめ（型E：メッセージ強調）
# ══════════════════════════════════════════════════
s6 = prs.slides.add_slide(BLANK)
add_bg(s6, C_WHITE)
add_header(s6, "場所を問わない「強いチーム」の定義")

# 中央メッセージ
add_text(s6, "信頼は偶然には生まれない。", 0.8, 1.8, 11.73, 0.9,
         size=32, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)
add_text(s6, "設計し、運用し、継続することで育てるものだ。", 0.8, 2.68, 11.73, 0.9,
         size=32, bold=True, color=C_NAVY, align=PP_ALIGN.CENTER)

# ゴールドアクセントライン
add_rect(s6, 4.55, 3.73, 4.23, 0.07, C_GOLD)

# 3つのキーポイント
takeaways = [
    (C_NAVY,     C_LT_NAVY2, "01", "成果指標の透明性",
     "KPIを全員で言語化し\n評価の公平感を確保する"),
    (C_DARK_RED, C_LT_RED,   "02", "接触機会の設計",
     "偶発的だった繋がりを\n意図的な仕組みで代替する"),
    (C_TEAL,     C_LT_TEAL,  "03", "心理的安全の維持",
     "FBと1on1で\n声が届く環境を守り続ける"),
]

T_W    = 3.5
T_GAP  = 0.4
T_SX   = 0.82
T_Y    = 4.05
ICON_S = 0.62

for i, (cat, tint, num, title, desc) in enumerate(takeaways):
    x = T_SX + i * (T_W + T_GAP)
    ix = x + T_W / 2 - ICON_S / 2

    # 番号アイコン
    add_rect(s6, ix, T_Y, ICON_S, ICON_S, cat)
    add_text(s6, num, ix, T_Y, ICON_S, ICON_S,
             size=18, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

    # カード
    add_rect(s6, x, T_Y + 0.68, T_W, 2.1, tint, line_color=cat, line_w=1.5)

    # カードタイトル
    add_text(s6, title, x + 0.15, T_Y + 0.76, T_W - 0.3, 0.5,
             size=18, bold=True, color=cat)

    # 横罫線
    add_rect(s6, x + 0.15, T_Y + 1.32, T_W - 0.3, 0.05, cat)

    # 説明
    add_text(s6, desc, x + 0.15, T_Y + 1.45, T_W - 0.3, 1.25,
             size=18, color=C_NEAR_BLK)


# ─── 保存
out = (r"C:\Users\user\Desktop\AI作業用フォルダ"
       r"\02_出力（AIの生成物）\01-資料・レポート"
       r"\リモートハイブリッドワーク信頼構築_v6.pptx")
prs.save(out)
print(f"Saved: {out}")
