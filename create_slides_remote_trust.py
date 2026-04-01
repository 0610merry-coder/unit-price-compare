from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN

# ─── カラーパレット（スライドデザイン.md準拠）
C_WHITE   = RGBColor(0xFF, 0xFF, 0xFF)  # #FFFFFF
C_BLACK   = RGBColor(0x21, 0x21, 0x21)  # #212121
C_YELLOW  = RGBColor(0xFF, 0xD7, 0x00)  # #FFD700 ※文字色に使用禁止
C_BLUE    = RGBColor(0x00, 0x7A, 0xFF)  # #007AFF
C_GRAY_BG = RGBColor(0xEA, 0xEA, 0xEA)  # #EAEAEA（補足スライド用）
C_GRAY_LN = RGBColor(0x99, 0x99, 0x99)  # 区切り線用グレー
C_DARK_TX = RGBColor(0x44, 0x44, 0x44)  # 本文サブテキスト

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]


# ─── ヘルパー関数
def add_bg(slide, color):
    s = slide.shapes.add_shape(1, 0, 0, prs.slide_width, prs.slide_height)
    s.fill.solid()
    s.fill.fore_color.rgb = color
    s.line.fill.background()


def add_rect(slide, l, t, w, h, fill, line_color=None, line_w=None):
    s = slide.shapes.add_shape(1,
        Inches(l), Inches(t), Inches(w), Inches(h))
    s.fill.solid()
    s.fill.fore_color.rgb = fill
    if line_color:
        s.line.color.rgb = line_color
        if line_w:
            s.line.width = Pt(line_w)
    else:
        s.line.fill.background()
    return s


def add_text(slide, text, l, t, w, h, size=14, bold=False,
             color=C_BLACK, align=PP_ALIGN.LEFT, wrap=True):
    tb = slide.shapes.add_textbox(
        Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = "Meiryo"
    return tb


def add_bottom_bar(slide, text):
    """まとめ帯: Blue背景・White文字・スライド下部"""
    add_rect(slide, 0.7, 6.88, 11.93, 0.45, C_BLUE)
    add_text(slide, text, 0.7, 6.90, 11.93, 0.41,
             size=12, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)


def add_slide_title(slide, title, bg_is_gray=False):
    color = C_BLACK
    add_text(slide, title, 0.5, 0.3, 12.33, 0.62,
             size=26, bold=True, color=color)


# ══════════════════════════════════════════════════
# SLIDE 1 — 表紙（型F）Yellow background
# ══════════════════════════════════════════════════
s1 = prs.slides.add_slide(BLANK)
add_bg(s1, C_YELLOW)

# タイトル（44〜52pt Bold, 左揃え）
add_text(s1, "リモート/ハイブリッドワークにおける", 0.8, 1.6, 11.7, 0.9,
         size=36, bold=True, color=C_BLACK, align=PP_ALIGN.LEFT)
add_text(s1, "信頼構築", 0.8, 2.5, 11.7, 1.3,
         size=52, bold=True, color=C_BLACK, align=PP_ALIGN.LEFT)

# サブタイトル（16〜20pt Regular）
add_text(s1, "成果とエンゲージメントを両立するマネジメント実践論", 0.8, 4.1, 11.7, 0.6,
         size=18, bold=False, color=C_BLACK, align=PP_ALIGN.LEFT)


# ══════════════════════════════════════════════════
# SLIDE 2 — 課題提起（型B 対比）White background
# ══════════════════════════════════════════════════
s2 = prs.slides.add_slide(BLANK)
add_bg(s2, C_WHITE)
add_slide_title(s2, "「見えない不信感」の正体を解剖する")

# 中央仕切り線
add_rect(s2, 6.55, 1.05, 0.05, 5.65, RGBColor(0xDD, 0xDD, 0xDD))

# 左パネル — グレーアクセントバー（ネガティブ・課題側）
add_rect(s2, 0.5, 1.05, 0.08, 5.65, C_GRAY_LN)

add_text(s2, "😟", 0.75, 1.1, 0.8, 0.75, size=34, color=C_BLACK)
add_text(s2, "現場が感じる不安・不信感", 1.5, 1.2, 4.85, 0.52,
         size=18, bold=True, color=C_BLACK)

left_items = [
    "「ちゃんとやっているか見えない」という上司の疑念",
    "「評価されているのか分からない」という部下の不安",
    "雑談が消え、相手の空気感が読めなくなった",
    "誰が何をしているか把握できない",
]
for i, item in enumerate(left_items):
    add_text(s2, f"・  {item}", 0.75, 2.0 + i * 0.78, 5.6, 0.65,
             size=14, color=C_BLACK)

# 右パネル — ブルーアクセントバー（原因・構造側）
add_rect(s2, 6.77, 1.05, 0.08, 5.65, C_BLUE)

add_text(s2, "🔍", 7.05, 1.1, 0.8, 0.75, size=34, color=C_BLACK)
add_text(s2, "その構造的な原因", 7.8, 1.2, 5.3, 0.52,
         size=18, bold=True, color=C_BLACK)

right_items = [
    "プロセスの不可視性（仕事ぶりが物理的に見えない）",
    "非同期コミュニケーションの情報ロスと温度感の欠如",
    "偶発的な接触ゼロ（廊下・休憩室・ランチがない）",
    "テキストだけでは意図・感情が正確に伝わらない",
]
for i, item in enumerate(right_items):
    add_text(s2, f"・  {item}", 7.05, 2.0 + i * 0.78, 5.8, 0.65,
             size=14, color=C_BLACK)

add_bottom_bar(s2, "リモートの「不信感」は悪意ではなく、情報の非対称性と接触機会の欠如という構造問題から生まれる")


# ══════════════════════════════════════════════════
# SLIDE 3 — 同期 vs 非同期（型B 対比）White background
# ══════════════════════════════════════════════════
s3 = prs.slides.add_slide(BLANK)
add_bg(s3, C_WHITE)
add_slide_title(s3, "同期 vs 非同期：最適化の分岐点")

# 中央「vs」区切り
add_rect(s3, 6.55, 1.05, 0.05, 5.65, RGBColor(0xDD, 0xDD, 0xDD))
add_text(s3, "vs", 6.3, 3.4, 0.9, 0.55,
         size=15, bold=True, color=C_GRAY_LN, align=PP_ALIGN.CENTER)

# 左パネル — イエローアクセント（同期・会議）
add_rect(s3, 0.5, 1.05, 0.08, 5.65, C_YELLOW)

add_text(s3, "🤝", 0.75, 1.1, 0.8, 0.75, size=32, color=C_BLACK)
add_text(s3, "同期（会議）が必要な場面", 1.5, 1.2, 4.85, 0.52,
         size=18, bold=True, color=C_BLACK)

sync_items = [
    "意思決定（重要な判断・方向転換）",
    "感情の絡む話（評価・難しいフィードバック）",
    "創造的なアイデア出し（ブレインストーミング）",
    "チームの結束・関係構築を目的とした場",
    "緊急・複雑な問題のリアルタイム解決",
]
for i, item in enumerate(sync_items):
    add_text(s3, f"✓  {item}", 0.75, 2.02 + i * 0.7, 5.6, 0.6,
             size=13, color=C_BLACK)

# 右パネル — ブルーアクセント（非同期）
add_rect(s3, 6.77, 1.05, 0.08, 5.65, C_BLUE)

add_text(s3, "📄", 7.05, 1.1, 0.8, 0.75, size=32, color=C_BLACK)
add_text(s3, "非同期で完結できる場面", 7.8, 1.2, 5.3, 0.52,
         size=18, bold=True, color=C_BLACK)

async_items = [
    "進捗報告・日次スタンドアップ（テキスト）",
    "情報共有・ドキュメントレビュー・承認フロー",
    "単純なQ&A・仕様確認・タスク依頼",
    "定例的な報告・議事録・振り返りの共有",
    "アイデアの初期検討（叩き台の提示）",
]
for i, item in enumerate(async_items):
    add_text(s3, f"✓  {item}", 7.05, 2.02 + i * 0.7, 5.8, 0.6,
             size=13, color=C_BLACK)

add_bottom_bar(s3, "「これは会議が必要か？」をチームで判断できる基準を共有することが、リモート生産性向上の第一歩")


# ══════════════════════════════════════════════════
# SLIDE 4 — KPI明確化（型A 3カラム）White background
# ══════════════════════════════════════════════════
s4 = prs.slides.add_slide(BLANK)
add_bg(s4, C_WHITE)
add_slide_title(s4, "プロセス評価から結果評価へ：3つの移行条件")

cols = [
    (
        "📝",
        "評価対象の\n言語化",
        "「何をもって成果とするか」を\nチーム全員で言語化する。\n\n曖昧な期待値こそが、\n不信感と評価不満の温床になる。",
    ),
    (
        "📅",
        "測定サイクルの\n設計",
        "週次・月次の定期KPIレビューを\n制度として組み込む。\n\n「いつ・何を・誰が確認するか」\nを明示することで透明性が生まれる。",
    ),
    (
        "💬",
        "フィードバック\nループの整備",
        "数値KPIだけでなく、\n定性フィードバックを補完する。\n\n1on1を「成果の対話」として\n設計的に活用することが鍵。",
    ),
]

col_w = 3.6
col_gap = 0.42
col_start = 0.72

# コンテンツ縦中央配置: title_bottom≈1.0, bar_top≈6.88, range=5.88
# content_h ≈ 4.4, start_y = 1.0 + (5.88 - 4.4)/2 = 1.74
content_start_y = 1.7

for i, (icon, title, desc) in enumerate(cols):
    x = col_start + i * (col_w + col_gap)

    # アイコン（上部、アテンションとして機能）
    add_text(s4, icon, x + col_w / 2 - 0.35, content_start_y, 0.7, 0.75,
             size=34, color=C_BLACK, align=PP_ALIGN.CENTER)

    # カラムタイトル
    add_text(s4, title, x, content_start_y + 0.85, col_w, 0.75,
             size=18, bold=True, color=C_BLACK, align=PP_ALIGN.CENTER)

    # イエローアクセントライン
    add_rect(s4, x + col_w / 2 - 0.55, content_start_y + 1.67, 1.1, 0.055, C_YELLOW)

    # 説明文
    add_text(s4, desc, x, content_start_y + 1.82, col_w, 3.0,
             size=13, color=C_DARK_TX, align=PP_ALIGN.LEFT)

add_bottom_bar(s4, "「何をもって成果とするか」をチーム全員が言語化できたとき、初めて自律型チームが生まれる")


# ══════════════════════════════════════════════════
# SLIDE 5 — 心理的安全性（型D 4グリッド）White background
# ══════════════════════════════════════════════════
s5 = prs.slides.add_slide(BLANK)
add_bg(s5, C_WHITE)
add_slide_title(s5, "心理的安全性の確保：デジタル時代のチームケア")

cards = [
    (
        "💬",
        "雑談のデジタル化",
        "Slackの雑談チャンネル設置・Donutによるランダム1on1マッチングで、"
        "対面ならば偶発していた繋がりを意図的に設計する。",
    ),
    (
        "🔄",
        "フィードバック文化の醸成",
        "週次KPT・ポジティブフィードバックの習慣化。"
        "「言いにくい」を「言いやすい」に変える仕組みと、心理的安全を守るファシリテーターが必要。",
    ),
    (
        "🎯",
        "1on1の再設計",
        "業務進捗報告の場にしない。感情・キャリア・ブロッカーを話す場として再定義し、"
        "週1回30分の時間を確保する。",
    ),
    (
        "🖥️",
        "バーチャル共同作業",
        "MiroやFigmaでのリアルタイム共同作業を積極活用。"
        "「一緒に作る」体験が、分断されたチームの一体感を回復させる。",
    ),
]

card_w = 5.85
card_h = 2.2
card_gap_x = 0.33
card_gap_y = 0.28
start_x = 0.65

# 縦中央配置: title_bottom≈1.0, bar_top≈6.88
# content: 2*2.2 + 0.28 = 4.68, start_y = 1.0 + (5.88 - 4.68)/2 = 1.60
start_y = 1.55

for i, (icon, title, desc) in enumerate(cards):
    row = i // 2
    col = i % 2
    x = start_x + col * (card_w + card_gap_x)
    y = start_y + row * (card_h + card_gap_y)

    # カード背景（非常に薄いグレー）
    add_rect(s5, x, y, card_w, card_h,
             RGBColor(0xF8, 0xF8, 0xF8),
             line_color=RGBColor(0xDD, 0xDD, 0xDD), line_w=1.0)

    # 左アクセントバー（ブルー）
    add_rect(s5, x, y, 0.07, card_h, C_BLUE)

    # アイコン
    add_text(s5, icon, x + 0.2, y + 0.1, 0.65, 0.6, size=26, color=C_BLACK)

    # カードタイトル
    add_text(s5, title, x + 0.9, y + 0.12, card_w - 1.1, 0.52,
             size=16, bold=True, color=C_BLACK)

    # 説明文
    add_text(s5, desc, x + 0.2, y + 0.72, card_w - 0.4, 1.38,
             size=12, color=C_DARK_TX)

add_bottom_bar(s5, "心理的安全性はリモートでは自然に育たない。意図的に設計し、仕組みとして継続運用することで初めて機能する")


# ══════════════════════════════════════════════════
# SLIDE 6 — まとめ（型E 強調）Gray background
# ══════════════════════════════════════════════════
s6 = prs.slides.add_slide(BLANK)
add_bg(s6, C_GRAY_BG)
add_slide_title(s6, "場所を問わない「強いチーム」の定義")

# 中央メッセージ（大きく・中央揃え）
add_text(s6, "信頼は偶然には生まれない。", 0.8, 1.85, 11.73, 0.9,
         size=32, bold=True, color=C_BLACK, align=PP_ALIGN.CENTER)
add_text(s6, "設計し、運用し、継続することで育てるものだ。", 0.8, 2.72, 11.73, 0.9,
         size=32, bold=True, color=C_BLACK, align=PP_ALIGN.CENTER)

# ブルーアクセントライン（中央）
add_rect(s6, 4.55, 3.77, 4.23, 0.07, C_BLUE)

# 3つのキーポイント（型Eの補助要素）
takeaways = [
    ("🏆", "成果指標の透明性", "KPIを全員で言語化し\n評価の公平感を確保する"),
    ("🔗", "接触機会の設計", "偶発的だった繋がりを\n意図的な仕組みで代替する"),
    ("🛡️", "心理的安全の維持", "フィードバック文化と1on1で\n声が届く環境を守り続ける"),
]

t_w = 3.5
t_gap = 0.42
t_start = 0.8

# 縦中央: 3.84〜6.85（まとめ帯なし）
# content_h ≈ 2.2, start_y ≈ 3.84 + (3.01 - 2.2)/2 = 4.24
t_y = 4.1

for i, (icon, title, desc) in enumerate(takeaways):
    x = t_start + i * (t_w + t_gap)

    # アイコン
    add_text(s6, icon, x + t_w / 2 - 0.25, t_y, 0.55, 0.62,
             size=28, color=C_BLACK, align=PP_ALIGN.CENTER)

    # ポイントタイトル
    add_text(s6, title, x, t_y + 0.7, t_w, 0.48,
             size=15, bold=True, color=C_BLACK, align=PP_ALIGN.CENTER)

    # 説明
    add_text(s6, desc, x, t_y + 1.23, t_w, 0.82,
             size=12, color=C_DARK_TX, align=PP_ALIGN.CENTER)


# ─── 保存
out = r"C:\Users\user\Desktop\AI作業用フォルダ\02_出力（AIの生成物）\01-資料・レポート\リモートハイブリッドワーク信頼構築.pptx"
prs.save(out)
print(f"Saved: {out}")
