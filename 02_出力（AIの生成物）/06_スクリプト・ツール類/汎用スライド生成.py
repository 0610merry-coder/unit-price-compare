from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt
import copy

# ─── カラーパレット ───────────────────────────────
C_BG        = RGBColor(0x0D, 0x1B, 0x2A)   # 濃紺（背景）
C_ACCENT    = RGBColor(0x00, 0xB4, 0xD8)   # シアン（アクセント）
C_ACCENT2   = RGBColor(0xFF, 0x6B, 0x6B)   # サーモン（警告・バックアップ）
C_ACCENT3   = RGBColor(0x06, 0xD6, 0xA0)   # グリーン（解決策）
C_WHITE     = RGBColor(0xFF, 0xFF, 0xFF)
C_LGRAY     = RGBColor(0xB0, 0xC4, 0xDE)
C_BOX_BG    = RGBColor(0x1A, 0x2D, 0x42)   # ボックス背景
C_YELLOW    = RGBColor(0xFF, 0xD1, 0x66)   # 黄色（タイムライン）

prs = Presentation()
prs.slide_width  = Inches(13.33)
prs.slide_height = Inches(7.5)

BLANK = prs.slide_layouts[6]  # 完全ブランク

# ─── ヘルパー ─────────────────────────────────────
def bg(slide, color=C_BG):
    """スライド全体を塗りつぶす背景矩形"""
    shape = slide.shapes.add_shape(
        1, 0, 0, prs.slide_width, prs.slide_height)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()
    return shape

def add_rect(slide, l, t, w, h, fill_color, line_color=None, line_width=None):
    shape = slide.shapes.add_shape(1,
        Inches(l), Inches(t), Inches(w), Inches(h))
    shape.fill.solid()
    shape.fill.fore_color.rgb = fill_color
    if line_color:
        shape.line.color.rgb = line_color
        if line_width:
            shape.line.width = Pt(line_width)
    else:
        shape.line.fill.background()
    return shape

def add_text(slide, text, l, t, w, h,
             font_size=14, bold=False, color=C_WHITE,
             align=PP_ALIGN.LEFT, wrap=True):
    txBox = slide.shapes.add_textbox(
        Inches(l), Inches(t), Inches(w), Inches(h))
    tf = txBox.text_frame
    tf.word_wrap = wrap
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = Pt(font_size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = "Meiryo UI"
    return txBox

def add_label_box(slide, text, l, t, w, h,
                  bg_color=C_BOX_BG, text_color=C_WHITE,
                  font_size=11, bold=False, border_color=None):
    add_rect(slide, l, t, w, h, bg_color,
             line_color=border_color, line_width=1.5 if border_color else None)
    add_text(slide, text, l+0.08, t+0.05, w-0.16, h-0.1,
             font_size=font_size, bold=bold,
             color=text_color, align=PP_ALIGN.CENTER, wrap=True)

def accent_bar(slide, l=0, t=0, w=None, h=0.06, color=C_ACCENT):
    w = w or (prs.slide_width.inches)
    add_rect(slide, l, t, w, h, color)

def slide_number(slide, n):
    add_text(slide, str(n), 12.9, 7.1, 0.4, 0.35,
             font_size=10, color=C_LGRAY, align=PP_ALIGN.CENTER)

# ══════════════════════════════════════════════════
#  SLIDE 1 ── タイトル
# ══════════════════════════════════════════════════
s1 = prs.slides.add_slide(BLANK)
bg(s1)
accent_bar(s1, t=0,   h=0.08, color=C_ACCENT)
accent_bar(s1, t=7.42, h=0.08, color=C_ACCENT)

add_text(s1, "リモートワーク下における", 1.2, 1.6, 10.9, 1.0,
         font_size=28, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
add_text(s1, "チームの生産性向上策", 1.2, 2.5, 10.9, 1.0,
         font_size=36, bold=True, color=C_ACCENT, align=PP_ALIGN.CENTER)

add_rect(s1, 3.5, 3.6, 6.3, 0.04, C_ACCENT)

add_text(s1, "問題解決フロー ／ ボトルネック分析 ／ ツール導入 ／ タイムライン ／ バックアッププラン",
         1.0, 3.8, 11.3, 0.6,
         font_size=12, color=C_LGRAY, align=PP_ALIGN.CENTER)

add_text(s1, "2026年3月", 1.0, 6.6, 11.3, 0.5,
         font_size=11, color=C_LGRAY, align=PP_ALIGN.CENTER)
slide_number(s1, 1)

# ══════════════════════════════════════════════════
#  SLIDE 2 ── 現在のボトルネック
# ══════════════════════════════════════════════════
s2 = prs.slides.add_slide(BLANK)
bg(s2)
accent_bar(s2, t=0, h=0.07, color=C_ACCENT)

add_text(s2, "現在のボトルネック", 0.4, 0.15, 8.0, 0.6,
         font_size=20, bold=True, color=C_WHITE)
add_text(s2, "SLIDE 02", 11.5, 0.15, 1.7, 0.45,
         font_size=10, color=C_ACCENT, align=PP_ALIGN.RIGHT)

# 3列ボックス
bottles = [
    ("💬 コミュニケーション不足",
     "・非対面による温度感の欠如\n・認識齟齬が増加\n・情報の非対称性が拡大"),
    ("⏰ 非同期作業の非効率",
     "・返答待ちによる作業停滞\n・会議の多発（同期コスト増）\n・進捗が見えにくい"),
    ("🧠 メンタル・エンゲージメント低下",
     "・孤立感・燃え尽きリスク\n・チーム帰属意識の希薄化\n・1on1の形骸化"),
]
for i, (title, body) in enumerate(bottles):
    x = 0.4 + i * 4.25
    add_rect(s2, x, 0.95, 4.0, 2.6, C_BOX_BG,
             line_color=C_ACCENT, line_width=1.5)
    add_rect(s2, x, 0.95, 4.0, 0.45, C_ACCENT)
    add_text(s2, title, x+0.1, 0.97, 3.8, 0.42,
             font_size=12, bold=True, color=C_BG, align=PP_ALIGN.CENTER)
    add_text(s2, body, x+0.15, 1.45, 3.7, 2.0,
             font_size=11, color=C_LGRAY)

# 影響度バー
add_text(s2, "影響度スコア（チーム調査より）", 0.4, 3.75, 5.0, 0.4,
         font_size=12, bold=True, color=C_ACCENT)

metrics = [
    ("コミュニケーション品質の低下", 0.82, C_ACCENT2),
    ("タスク完了率の低下",           0.68, C_YELLOW),
    ("週次エンゲージメントスコア",   0.54, C_ACCENT3),
]
for i, (label, ratio, color) in enumerate(metrics):
    y = 4.25 + i * 0.72
    add_text(s2, label, 0.4, y, 3.8, 0.35, font_size=11, color=C_LGRAY)
    add_rect(s2, 4.3, y+0.04, 8.5, 0.28, RGBColor(0x25,0x3a,0x52))
    add_rect(s2, 4.3, y+0.04, 8.5*ratio, 0.28, color)
    add_text(s2, f"{int(ratio*100)}%", 4.3+8.5*ratio+0.1, y, 0.8, 0.35,
             font_size=11, bold=True, color=color)

accent_bar(s2, t=7.42, h=0.08, color=C_ACCENT)
slide_number(s2, 2)

# ══════════════════════════════════════════════════
#  SLIDE 3 ── 問題解決フロー（5ステップ）
# ══════════════════════════════════════════════════
s3 = prs.slides.add_slide(BLANK)
bg(s3)
accent_bar(s3, t=0, h=0.07, color=C_ACCENT3)

add_text(s3, "問題解決フロー", 0.4, 0.15, 8.0, 0.6,
         font_size=20, bold=True, color=C_WHITE)
add_text(s3, "SLIDE 03", 11.5, 0.15, 1.7, 0.45,
         font_size=10, color=C_ACCENT3, align=PP_ALIGN.RIGHT)
add_text(s3, "抽象的な課題をアクション可能なステップへ分解する", 0.4, 0.7, 12.0, 0.4,
         font_size=12, color=C_LGRAY)

steps = [
    ("STEP 1", "現状把握",      "アンケート・KPI収集\n問題の可視化",    C_ACCENT),
    ("STEP 2", "原因特定",      "ルート原因分析\n（5 Why / 魚の骨）",   C_YELLOW),
    ("STEP 3", "施策立案",      "ツール選定・ルール設計\nパイロット計画", C_ACCENT3),
    ("STEP 4", "実行・展開",    "段階的ロールアウト\nチームトレーニング", C_ACCENT),
    ("STEP 5", "効果測定・改善", "KPIレビュー\n次サイクルへ反映",       C_YELLOW),
]

box_w = 2.1
for i, (step, title, body, color) in enumerate(steps):
    x = 0.35 + i * 2.55
    # 矢印（最後以外）
    if i < 4:
        arr = slide.shapes if False else s3.shapes
        arr_x = x + box_w + 0.05
        add_rect(s3, arr_x, 2.42, 0.38, 0.18, color)
        # 三角形を文字で代替
        add_text(s3, "▶", arr_x+0.05, 2.32, 0.3, 0.38,
                 font_size=16, bold=True, color=color, align=PP_ALIGN.CENTER)

    # ステップ番号タグ
    add_rect(s3, x, 1.1, box_w, 0.38, color)
    add_text(s3, step, x, 1.1, box_w, 0.38,
             font_size=11, bold=True, color=C_BG, align=PP_ALIGN.CENTER)

    # タイトルボックス
    add_rect(s3, x, 1.48, box_w, 0.55, C_BOX_BG,
             line_color=color, line_width=1.5)
    add_text(s3, title, x+0.05, 1.5, box_w-0.1, 0.5,
             font_size=13, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)

    # 説明ボックス
    add_rect(s3, x, 2.03, box_w, 1.3, RGBColor(0x14,0x24,0x38),
             line_color=color, line_width=1.0)
    add_text(s3, body, x+0.1, 2.08, box_w-0.2, 1.2,
             font_size=10.5, color=C_LGRAY, align=PP_ALIGN.CENTER)

# PDCAサイクル注記
add_rect(s3, 0.35, 3.55, 12.6, 0.55, RGBColor(0x06,0x1a,0x2c),
         line_color=C_ACCENT3, line_width=1.0)
add_text(s3, "✅  上記5ステップはPDCAサイクルとして継続的に繰り返し、チーム状態に応じて都度チューニングする",
         0.5, 3.57, 12.3, 0.5, font_size=11, color=C_ACCENT3)

# キーポイント3つ
kps = [
    ("📊 データドリブン", "感覚ではなくKPI・アンケートで判断"),
    ("🔄 反復改善",       "1スプリント2週間でPDCAを回す"),
    ("👥 現場主導",       "マネージャー任せにせず全員参加型"),
]
for i, (k, v) in enumerate(kps):
    x = 0.35 + i * 4.3
    add_rect(s3, x, 4.3, 4.0, 0.9, C_BOX_BG, line_color=C_ACCENT3, line_width=1.0)
    add_text(s3, k, x+0.15, 4.33, 3.7, 0.38, font_size=12, bold=True, color=C_ACCENT3)
    add_text(s3, v, x+0.15, 4.68, 3.7, 0.45, font_size=10.5, color=C_LGRAY)

accent_bar(s3, t=7.42, h=0.08, color=C_ACCENT3)
slide_number(s3, 3)

# ══════════════════════════════════════════════════
#  SLIDE 4 ── 導入すべきツール・ルール
# ══════════════════════════════════════════════════
s4 = prs.slides.add_slide(BLANK)
bg(s4)
accent_bar(s4, t=0, h=0.07, color=C_YELLOW)

add_text(s4, "導入すべきツール・ルール", 0.4, 0.15, 9.0, 0.6,
         font_size=20, bold=True, color=C_WHITE)
add_text(s4, "SLIDE 04", 11.5, 0.15, 1.7, 0.45,
         font_size=10, color=C_YELLOW, align=PP_ALIGN.RIGHT)

# 左カラム：ツール
add_rect(s4, 0.3, 0.85, 6.0, 0.42, C_YELLOW)
add_text(s4, "🛠  推奨ツール一覧", 0.45, 0.87, 5.7, 0.38,
         font_size=13, bold=True, color=C_BG)

tools = [
    ("Slack / Teams",      "非同期チャット・チャンネル整理",          "#チャンネル命名規則を統一"),
    ("Notion / Confluence","ナレッジベース・議事録一元管理",           "テンプレート化で属人性排除"),
    ("Asana / Linear",     "タスク・進捗の可視化",                    "ステータスを毎朝更新ルール"),
    ("Loom",               "非同期動画レポート",                       "朝会の代替・5分以内"),
    ("Miro",               "オンラインホワイトボード",                  "ブレスト・設計に活用"),
    ("Donut (Slack連携)",  "ランダム1on1のマッチング自動化",           "隔週で孤立感を軽減"),
]
for i, (tool, desc, rule) in enumerate(tools):
    y = 1.38 + i * 0.83
    add_rect(s4, 0.3, y, 6.0, 0.75, C_BOX_BG,
             line_color=C_YELLOW, line_width=0.8)
    add_text(s4, tool, 0.45, y+0.05, 2.0, 0.35,
             font_size=11, bold=True, color=C_YELLOW)
    add_text(s4, desc, 2.45, y+0.05, 3.7, 0.35,
             font_size=10.5, color=C_WHITE)
    add_text(s4, f"→ {rule}", 0.45, y+0.38, 5.7, 0.3,
             font_size=10, color=C_LGRAY)

# 右カラム：ルール
add_rect(s4, 6.7, 0.85, 6.3, 0.42, C_ACCENT3)
add_text(s4, "📋  チームルール設計", 6.85, 0.87, 6.0, 0.38,
         font_size=13, bold=True, color=C_BG)

rules = [
    ("コアタイム設定",      "10:00〜15:00 は全員オンライン\n柔軟性を確保しつつ同期ポイント確保"),
    ("デイリースタンドアップ", "Slack テキストで朝9時までに投稿\n「昨日・今日・ブロッカー」の3点"),
    ("応答SLA",            "Slack メッセージは4時間以内に返信\n緊急は🚨マークで優先度明示"),
    ("ドキュメントファースト", "口頭決定事項は即Notionに記録\n「言った言わない」をゼロに"),
    ("週次チームレトロ",    "金曜15時・30分・KPT形式\nチームの自律改善サイクルを作る"),
    ("カメラオン推奨デー",  "週2回（火・木）はビデオON\n表情・温度感の共有で関係構築"),
]
for i, (title, body) in enumerate(rules):
    y = 1.38 + i * 0.83
    add_rect(s4, 6.7, y, 6.3, 0.75, C_BOX_BG,
             line_color=C_ACCENT3, line_width=0.8)
    add_text(s4, f"✔ {title}", 6.85, y+0.04, 6.0, 0.35,
             font_size=11, bold=True, color=C_ACCENT3)
    add_text(s4, body, 6.85, y+0.38, 6.0, 0.35,
             font_size=10, color=C_LGRAY)

accent_bar(s4, t=7.42, h=0.08, color=C_YELLOW)
slide_number(s4, 4)

# ══════════════════════════════════════════════════
#  SLIDE 5 ── 期待されるタイムライン
# ══════════════════════════════════════════════════
s5 = prs.slides.add_slide(BLANK)
bg(s5)
accent_bar(s5, t=0, h=0.07, color=C_ACCENT)

add_text(s5, "期待されるタイムライン", 0.4, 0.15, 9.0, 0.6,
         font_size=20, bold=True, color=C_WHITE)
add_text(s5, "SLIDE 05", 11.5, 0.15, 1.7, 0.45,
         font_size=10, color=C_ACCENT, align=PP_ALIGN.RIGHT)

# 中央タイムラインライン
add_rect(s5, 0.3, 3.8, 12.7, 0.08, RGBColor(0x30,0x4a,0x62))

phases = [
    ("Phase 1\n〜4週目",  "現状把握・\nキックオフ",
     "・KPI定義\n・ツール選定\n・全員説明会", C_ACCENT, 0.5),
    ("Phase 2\n5〜8週目", "パイロット\n導入",
     "・小チームで試験\n・Slack整備\n・ルール暫定適用", C_YELLOW, 3.0),
    ("Phase 3\n9〜12週目","全体展開",
     "・全チームへ展開\n・Notion整備\n・週次レトロ開始", C_ACCENT3, 5.5),
    ("Phase 4\n13〜16週目","最適化",
     "・KPI中間レビュー\n・ルール改訂\n・成功事例共有", C_ACCENT, 8.0),
    ("Phase 5\n17週目〜", "定着・改善\nサイクル",
     "・継続PDCAへ\n・新メンバー研修\n・四半期レビュー", C_ACCENT3, 10.5),
]

for step_num, (period, title, tasks, color, x) in enumerate(phases):
    # 丸マーカー
    circ = s5.shapes.add_shape(9,  # oval
        Inches(x+0.6), Inches(3.55), Inches(0.5), Inches(0.5))
    circ.fill.solid()
    circ.fill.fore_color.rgb = color
    circ.line.fill.background()

    # 番号
    add_text(s5, str(step_num+1), x+0.67, 3.58, 0.36, 0.42,
             font_size=13, bold=True, color=C_BG, align=PP_ALIGN.CENTER)

    # 上段ボックス（期間）
    add_rect(s5, x+0.15, 1.0, 2.2, 0.55, color)
    add_text(s5, period, x+0.15, 1.0, 2.2, 0.55,
             font_size=10.5, bold=True, color=C_BG, align=PP_ALIGN.CENTER)

    # タイトル
    add_text(s5, title, x+0.15, 1.6, 2.2, 0.6,
             font_size=12, bold=True, color=color, align=PP_ALIGN.CENTER)

    # タスクリスト（下段）
    add_rect(s5, x+0.15, 4.35, 2.2, 1.4, C_BOX_BG,
             line_color=color, line_width=1.0)
    add_text(s5, tasks, x+0.25, 4.4, 2.0, 1.3,
             font_size=9.5, color=C_LGRAY)

# 成果指標
add_rect(s5, 0.3, 6.0, 12.7, 0.95, RGBColor(0x06,0x1a,0x2c),
         line_color=C_ACCENT, line_width=1.0)
add_text(s5, "📈  期待成果指標", 0.5, 6.02, 3.0, 0.38,
         font_size=12, bold=True, color=C_ACCENT)
kpis = ["タスク完了率 ＋20%", "会議時間 −30%", "エンゲージメント ＋25%", "情報共有速度 ＋40%"]
for i, kpi in enumerate(kpis):
    add_rect(s5, 0.4+i*3.15, 6.45, 2.9, 0.38, C_BOX_BG,
             line_color=C_ACCENT3, line_width=0.8)
    add_text(s5, kpi, 0.5+i*3.15, 6.47, 2.7, 0.35,
             font_size=11, bold=True, color=C_ACCENT3, align=PP_ALIGN.CENTER)

accent_bar(s5, t=7.42, h=0.08, color=C_ACCENT)
slide_number(s5, 5)

# ══════════════════════════════════════════════════
#  SLIDE 6 ── バックアッププラン（メンタルヘルス悪化シナリオ）
# ══════════════════════════════════════════════════
s6 = prs.slides.add_slide(BLANK)
bg(s6)
accent_bar(s6, t=0, h=0.07, color=C_ACCENT2)

add_text(s6, "バックアッププラン", 0.4, 0.15, 8.5, 0.6,
         font_size=20, bold=True, color=C_WHITE)
add_text(s6, "SLIDE 06", 11.5, 0.15, 1.7, 0.45,
         font_size=10, color=C_ACCENT2, align=PP_ALIGN.RIGHT)

# シナリオバナー
add_rect(s6, 0.3, 0.82, 12.7, 0.52, RGBColor(0x4a,0x10,0x10),
         line_color=C_ACCENT2, line_width=1.5)
add_text(s6,
    "⚠  シナリオ：非対面コミュニケーション不足が深刻化し、メンタルヘルス悪化が表面化した場合",
    0.5, 0.84, 12.3, 0.46, font_size=12, bold=True, color=C_ACCENT2)

# トリガー
add_text(s6, "発動トリガー（検知指標）", 0.3, 1.5, 5.0, 0.4,
         font_size=13, bold=True, color=C_ACCENT2)
triggers = [
    "週次パルスサーベイ スコア 3.0 / 5.0 を2週連続で下回る",
    "欠勤・遅刻率が前月比 +15% 以上",
    "1on1 で「しんどい」「孤独」等のキーワードが複数報告",
    "Slack 返信率・発言数が著しく低下",
]
for i, t in enumerate(triggers):
    add_rect(s6, 0.3, 1.95+i*0.52, 6.1, 0.45,
             RGBColor(0x2a,0x10,0x10), line_color=C_ACCENT2, line_width=0.7)
    add_text(s6, f"🔴  {t}", 0.45, 1.97+i*0.52, 5.9, 0.4,
             font_size=10.5, color=C_WHITE)

# 対応アクション
add_text(s6, "即時対応アクション（72時間以内）", 6.7, 1.5, 6.3, 0.4,
         font_size=13, bold=True, color=C_ACCENT3)
actions = [
    ("緊急1on1の実施",     "全メンバーと30分の個別面談\n心理的安全性を確認"),
    ("EAPサービス案内",    "外部カウンセリングへの\nアクセス情報を全員共有"),
    ("業務負荷の一時軽減",  "直近2週間のタスクを\n50%に削減・再アサイン"),
    ("対面・ハイブリッド",  "月1回のオフライン集合を\n緊急設置（費用会社負担）"),
]
for i, (title, body) in enumerate(actions):
    x = 6.7 + (i%2)*3.2
    y = 1.95 + (i//2)*1.15
    add_rect(s6, x, y, 3.0, 1.05, C_BOX_BG,
             line_color=C_ACCENT3, line_width=1.0)
    add_rect(s6, x, y, 3.0, 0.36, C_ACCENT3)
    add_text(s6, title, x+0.1, y+0.02, 2.8, 0.33,
             font_size=11, bold=True, color=C_BG, align=PP_ALIGN.CENTER)
    add_text(s6, body, x+0.1, y+0.4, 2.8, 0.6,
             font_size=10, color=C_LGRAY)

# 中期対応
add_text(s6, "中期対応（〜8週間）", 0.3, 4.25, 5.0, 0.4,
         font_size=13, bold=True, color=C_YELLOW)
mid_actions = [
    "🏠 ハイブリッドワーク制度の正式化（週1〜2日出社選択制）",
    "🎯 チームビルディング予算の確保（四半期1回オフサイト）",
    "📊 メンタルヘルスKPIをダッシュボードに追加・定期モニタリング",
    "👩‍⚕️ 産業医・社内EAP担当との連携体制を構築",
    "🔄 コミュニケーションルールをチーム全体で再設計・合意形成",
]
for i, act in enumerate(mid_actions):
    add_rect(s6, 0.3, 4.7+i*0.46, 12.7, 0.4,
             RGBColor(0x12,0x22,0x35) if i%2==0 else C_BOX_BG,
             line_color=None)
    add_text(s6, act, 0.45, 4.72+i*0.46, 12.4, 0.38,
             font_size=10.5, color=C_WHITE)

accent_bar(s6, t=7.42, h=0.08, color=C_ACCENT2)
slide_number(s6, 6)

# ══════════════════════════════════════════════════
#  保存
# ══════════════════════════════════════════════════
out = r"C:\Users\user\Desktop\AI作業用フォルダ\リモートワーク生産性向上策.pptx"
prs.save(out)
print(f"Saved: {out}")
