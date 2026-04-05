<?php
/**
 * Template Name: ちいかわ投稿分析
 * ちいかわ日和 - 投稿データ分析ページ
 * 配置先: affinger-child/ 直下
 * 使い方: 固定ページを新規作成 → テンプレートで「ちいかわ投稿分析」を選択
 *         スラッグを episodes-stats に設定
 */

get_header();

$post_id        = get_queried_object_id();
$show_post_info = false;

// ===== データ取得 =====
global $wpdb;

// 投稿日一覧を取得
$dates = $wpdb->get_col("
    SELECT meta_value
    FROM {$wpdb->postmeta}
    WHERE meta_key = '_chiikawa_posted_date'
      AND meta_value != ''
      AND meta_value IS NOT NULL
    ORDER BY meta_value ASC
");

// ===== 集計処理 =====
$weekday_count = [0, 0, 0, 0, 0, 0, 0]; // 日〜土
$month_count   = [];
$year_count    = [];
$total         = 0;
$first_date    = null;
$last_date     = null;

foreach ($dates as $date) {
    if (!preg_match('/^\d{4}-\d{2}-\d{2}/', $date)) {
        continue;
    }
    $d = substr($date, 0, 10);
    $ts = strtotime($d);
    if (!$ts) {
        continue;
    }

    $total++;
    $wd = (int) date('w', $ts); // 0=日, 6=土
    $ym = date('Y-m', $ts);
    $y  = date('Y', $ts);

    $weekday_count[$wd]++;
    $month_count[$ym] = ($month_count[$ym] ?? 0) + 1;
    $year_count[$y]   = ($year_count[$y] ?? 0) + 1;

    if (!$first_date || $d < $first_date) {
        $first_date = $d;
    }
    if (!$last_date || $d > $last_date) {
        $last_date = $d;
    }
}

ksort($month_count);
ksort($year_count);

// 投稿ペース計算
$weeks_elapsed = 1;
if ($first_date && $last_date) {
    $days = (strtotime($last_date) - strtotime($first_date)) / 86400;
    $weeks_elapsed = max(1, $days / 7);
}
$avg_per_week  = round($total / $weeks_elapsed, 1);
$avg_per_month = round($total / max(1, count($month_count)), 1);

// 曜日ラベル
$weekday_labels = ['日', '月', '火', '水', '木', '金', '土'];
$weekday_max    = max($weekday_count);

// 月別データ（JSON用）
$month_labels = array_keys($month_count);
$month_values = array_values($month_count);

// 年別データ
$year_values = array_values($year_count);
$year_max    = max($year_values);

// 最多投稿曜日
$max_wd_idx   = array_search(max($weekday_count), $weekday_count, true);
$max_wd_label = $weekday_labels[$max_wd_idx];
?>

<div id="content" class="clearfix">
  <div id="contentInner">
    <main>
      <article>
        <div id="st-page" <?php post_class('post'); ?>>

          <!--ぱんくず -->
          <div id="breadcrumb"<?php if ($show_post_info): ?> class="st-post-data-breadcrumb"<?php endif; ?>>
            <ol itemscope itemtype="http://schema.org/BreadcrumbList">
              <li itemprop="itemListElement" itemscope itemtype="http://schema.org/ListItem">
                <a href="<?php echo esc_url(home_url()); ?>" itemprop="item">
                  <span itemprop="name"><?php echo esc_html($GLOBALS['stdata141']); ?></span>
                </a>
                &gt;
                <meta itemprop="position" content="1"/>
              </li>
              <li itemprop="itemListElement" itemscope itemtype="http://schema.org/ListItem">
                <a href="<?php echo esc_url(get_post_type_archive_link('chiikawa_episode')); ?>" itemprop="item">
                  <span itemprop="name">まとめ読み</span>
                </a>
                &gt;
                <meta itemprop="position" content="2"/>
              </li>
            </ol>
          </div>
          <!--/ ぱんくず -->

          <div class="chiikawa-db-wrap stats-wrap">

            <div class="db-page-header">
              <h1 class="db-page-title st-css-no">📊 ちいかわ投稿データ分析</h1>
              <p class="db-page-desc">
                <?php echo number_format($total); ?>話のデータを集計 ·
                <?php echo esc_html($first_date); ?> 〜 <?php echo esc_html($last_date); ?>
              </p>
            </div>

            <div class="stats-summary">
              <div class="stat-card">
                <span class="stat-label">総話数</span>
                <span class="stat-value"><?php echo number_format($total); ?></span>
                <span class="stat-unit">話</span>
              </div>
              <div class="stat-card">
                <span class="stat-label">週平均投稿数</span>
                <span class="stat-value"><?php echo esc_html($avg_per_week); ?></span>
                <span class="stat-unit">話/週</span>
              </div>
              <div class="stat-card">
                <span class="stat-label">月平均投稿数</span>
                <span class="stat-value"><?php echo esc_html($avg_per_month); ?></span>
                <span class="stat-unit">話/月</span>
              </div>
              <div class="stat-card">
                <span class="stat-label">最多投稿曜日</span>
                <span class="stat-value"><?php echo esc_html($max_wd_label); ?></span>
                <span class="stat-unit">曜日</span>
              </div>
            </div>

            <div class="stats-section stats-hall">
              <h2 class="stats-section-title">🏆 殿堂入り</h2>
              <p class="stats-note">いいね数・リツイート数の歴代最多話</p>
              <div class="hall-card">
                <div class="hall-badges">
                  <span class="hall-badge badge-like">❤️ いいね最多</span>
                  <span class="hall-badge badge-rt">🔁 RT最多</span>
                </div>
                <div class="hall-stats">
                  <div class="hall-stat">
                    <span class="hall-stat-value">74万</span>
                    <span class="hall-stat-label">いいね</span>
                  </div>
                  <div class="hall-stat">
                    <span class="hall-stat-value">20万</span>
                    <span class="hall-stat-label">リツイート</span>
                  </div>
                </div>
                <div class="hall-embed">
                  <blockquote class="twitter-tweet" data-lang="ja">
                    <a href="https://x.com/ngnchiikawa/status/1940716347337633974"></a>
                  </blockquote>
                  <script async src="https://platform.twitter.com/widgets.js"></script>
                </div>
                <a class="hall-link" href="<?php echo esc_url(get_permalink(get_page_by_path('episode-1001', OBJECT, 'chiikawa_episode'))); ?>">この話の詳細ページへ →</a>
              </div>
            </div>

            <div class="stats-section">
              <h2 class="stats-section-title">📅 投稿曜日の分布</h2>
              <p class="stats-note">どの曜日に投稿が多いか</p>
              <div class="bar-chart">
                <?php foreach ($weekday_count as $wd => $count): ?>
                  <?php $pct = $weekday_max > 0 ? round($count / $weekday_max * 100) : 0; ?>
                  <div class="bar-item <?php echo $wd === $max_wd_idx ? 'bar-item--highlight' : ''; ?>">
                    <div class="bar-label"><?php echo esc_html($weekday_labels[$wd]); ?></div>
                    <div class="bar-track">
                      <div class="bar-fill" style="width:<?php echo esc_attr($pct); ?>%"></div>
                    </div>
                    <div class="bar-value"><?php echo number_format($count); ?>話</div>
                  </div>
                <?php endforeach; ?>
              </div>
            </div>

            <div class="stats-section">
              <h2 class="stats-section-title">📆 年別投稿数</h2>
              <p class="stats-note">年ごとの投稿ペース変化</p>
              <div class="bar-chart">
                <?php foreach ($year_count as $year => $count): ?>
                  <?php $pct = $year_max > 0 ? round($count / $year_max * 100) : 0; ?>
                  <div class="bar-item <?php echo $count === $year_max ? 'bar-item--highlight' : ''; ?>">
                    <div class="bar-label"><?php echo esc_html($year); ?></div>
                    <div class="bar-track">
                      <div class="bar-fill" style="width:<?php echo esc_attr($pct); ?>%"></div>
                    </div>
                    <div class="bar-value"><?php echo number_format($count); ?>話</div>
                  </div>
                <?php endforeach; ?>
              </div>
            </div>

            <div class="stats-section">
              <h2 class="stats-section-title">📈 月別投稿数の推移</h2>
              <p class="stats-note">月ごとの投稿数の変化</p>
              <div class="chart-container">
                <canvas id="monthChart"></canvas>
              </div>
            </div>

            <div class="stats-back">
              <a href="<?php echo esc_url(get_post_type_archive_link('chiikawa_episode')); ?>">← 話一覧へ戻る</a>
            </div>

          </div>

        </div>
      </article>
    </main>
  </div>
  <?php get_sidebar(); ?>
</div>

<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.0/chart.umd.min.js"></script>
<script>
const monthLabels = <?php echo wp_json_encode($month_labels); ?>;
const monthValues = <?php echo wp_json_encode($month_values); ?>;

const ctx = document.getElementById('monthChart').getContext('2d');
new Chart(ctx, {
  type: 'line',
  data: {
    labels: monthLabels,
    datasets: [{
      label: '投稿数',
      data: monthValues,
      borderColor: '#1D9E75',
      backgroundColor: 'rgba(29,158,117,0.08)',
      borderWidth: 2,
      pointRadius: 2,
      pointHoverRadius: 5,
      fill: true,
      tension: 0.3,
    }]
  },
  options: {
    responsive: true,
    plugins: {
      legend: { display: false },
      tooltip: {
        callbacks: {
          label: (ctx) => ctx.parsed.y + '話'
        }
      }
    },
    scales: {
      x: {
        ticks: {
          maxTicksLimit: 20,
          maxRotation: 45,
          font: { size: 11 }
        },
        grid: { display: false }
      },
      y: {
        beginAtZero: true,
        ticks: {
          stepSize: 5,
          font: { size: 11 }
        }
      }
    }
  }
});
</script>

<?php get_footer(); ?>
