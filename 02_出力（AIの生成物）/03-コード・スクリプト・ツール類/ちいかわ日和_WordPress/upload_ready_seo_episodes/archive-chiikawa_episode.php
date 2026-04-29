<?php
/**
 * ちいかわ日和 - 話一覧ページテンプレート
 * ファイル名: archive-chiikawa_episode.php
 * 配置先: 使用中のテーマフォルダ直下
 */

get_header();

$archive_context = function_exists('chiikawa_episode_archive_context')
    ? chiikawa_episode_archive_context()
    : [
        'headline' => 'ちいかわ 最新話・全話一覧',
        'lead'     => 'ちいかわの最新話から過去回まで、連載順や登場キャラ、編ごとに探せる一覧ページです。',
    ];

function chiikawa_normalize_filter_slug($value, $taxonomy) {
    $value = sanitize_text_field($value);
    if ($value === '') {
        return '';
    }

    $decoded = rawurldecode(rawurldecode($value));
    $candidates = array_unique(array_filter([
        $value,
        rawurldecode($value),
        $decoded,
        sanitize_title($decoded),
    ]));

    foreach ($candidates as $candidate) {
        $term = get_term_by('slug', $candidate, $taxonomy);
        if ($term && !is_wp_error($term)) {
            return $term->slug;
        }
    }

    $term = get_term_by('name', $decoded, $taxonomy);
    if ($term && !is_wp_error($term)) {
        return $term->slug;
    }

    return sanitize_title($decoded);
}

// ===== フィルター値を取得 =====
$filter_char  = isset($_GET['character']) ? chiikawa_normalize_filter_slug($_GET['character'], 'chiikawa_character') : '';
$filter_arc   = isset($_GET['arc']) ? chiikawa_normalize_filter_slug($_GET['arc'], 'chiikawa_arc') : '';
$filter_tag   = isset($_GET['tag']) ? chiikawa_normalize_filter_slug($_GET['tag'], 'chiikawa_tag') : '';
$filter_year  = isset($_GET['year']) ? sanitize_text_field($_GET['year']) : '';
$filter_month = isset($_GET['month']) ? sanitize_text_field($_GET['month']) : '';
$sort_order   = isset($_GET['sort']) ? sanitize_text_field($_GET['sort']) : 'desc';
$paged        = max(1, get_query_var('paged'));
$per_page     = 24;
$archive_link = get_post_type_archive_link('chiikawa_episode');
$archive_name = 'まとめ読み';

// ===== クエリ構築 =====
$tax_query = ['relation' => 'AND'];
if ($filter_char) {
    $tax_query[] = ['taxonomy' => 'chiikawa_character', 'field' => 'slug', 'terms' => $filter_char];
}
if ($filter_arc) {
    $tax_query[] = ['taxonomy' => 'chiikawa_arc', 'field' => 'slug', 'terms' => $filter_arc];
}
if ($filter_tag) {
    $tax_query[] = ['taxonomy' => 'chiikawa_tag', 'field' => 'slug', 'terms' => $filter_tag];
}

$meta_key   = '_chiikawa_order_num';
$meta_order = ($sort_order === 'desc') ? 'DESC' : 'ASC';

$args = [
    'post_type'      => 'chiikawa_episode',
    'posts_per_page' => $per_page,
    'paged'          => $paged,
    'meta_key'       => $meta_key,
    'orderby'        => 'meta_value_num',
    'order'          => $meta_order,
];
if (count($tax_query) > 1) {
    $args['tax_query'] = $tax_query;
}

// ===== 年月フィルター（meta_query） =====
if ($filter_month) {
    $args['meta_query'] = [
        'relation' => 'AND',
        [
            'key'     => '_chiikawa_order_num',
            'compare' => 'EXISTS',
        ],
        [
            'key'     => '_chiikawa_posted_date',
            'value'   => $filter_month,
            'compare' => 'LIKE',
        ],
    ];
} elseif ($filter_year) {
    $args['meta_query'] = [
        'relation' => 'AND',
        [
            'key'     => '_chiikawa_order_num',
            'compare' => 'EXISTS',
        ],
        [
            'key'     => '_chiikawa_posted_date',
            'value'   => $filter_year,
            'compare' => 'LIKE',
        ],
    ];
}

$query = new WP_Query($args);

// ===== タクソノミー一覧（フィルター用） =====
$all_chars = get_terms(['taxonomy' => 'chiikawa_character', 'hide_empty' => true, 'orderby' => 'name']);
$all_arcs  = get_terms(['taxonomy' => 'chiikawa_arc', 'hide_empty' => true, 'orderby' => 'name']);
$all_tags  = get_terms(['taxonomy' => 'chiikawa_tag', 'hide_empty' => true, 'orderby' => 'name']);

// ===== 年月一覧を _chiikawa_posted_date から生成 =====
global $wpdb;
$date_rows = $wpdb->get_col("
    SELECT DISTINCT LEFT(meta_value, 7)
    FROM {$wpdb->postmeta}
    WHERE meta_key = '_chiikawa_posted_date'
      AND meta_value != ''
      AND meta_value IS NOT NULL
    ORDER BY meta_value ASC
");
$years_months = [];
foreach ($date_rows as $ym) {
    if (preg_match('/^(\d{4})-(\d{2})$/', $ym, $m)) {
        $years_months[$m[1]][] = $m[2];
    }
}

// ===== 総件数（フィルター前） =====
$total_count = wp_count_posts('chiikawa_episode')->publish;
?>

<div id="content" class="clearfix">
  <div id="contentInner">
    <main>
      <article>

        <!--ぱんくず -->
        <div id="breadcrumb">
          <ol itemscope itemtype="http://schema.org/BreadcrumbList">
            <li itemprop="itemListElement" itemscope itemtype="http://schema.org/ListItem">
              <a href="<?php echo esc_url(home_url()); ?>" itemprop="item">
                <span itemprop="name"><?php echo esc_html($GLOBALS['stdata141']); ?></span>
              </a>
              &gt;
              <meta itemprop="position" content="1"/>
            </li>
            <li itemprop="itemListElement" itemscope itemtype="http://schema.org/ListItem">
              <a href="<?php echo esc_url($archive_link); ?>" itemprop="item">
                <span itemprop="name"><?php echo esc_html($archive_name); ?></span>
              </a>
              &gt;
              <meta itemprop="position" content="2"/>
            </li>
          </ol>
        </div>
        <!--/ ぱんくず -->

        <div class="chiikawa-db-wrap">

          <div class="db-page-header">
            <h1 class="db-page-title st-css-no"><?php echo esc_html($archive_context['headline']); ?></h1>
            <p class="db-page-desc">
              <?php echo esc_html($archive_context['lead']); ?>
              全<strong><?php echo number_format($total_count); ?></strong>話の中から探せます。
            </p>
            <p class="db-page-note">※記事タイトルは一部、便宜的に付けている場合があります。</p>
          </div>

          <div class="db-filter-bar">
            <form method="GET" action="<?php echo esc_url($archive_link); ?>" id="filter-form">

              <div class="filter-row">
                <span class="filter-label">🐾 キャラ</span>
                <div class="filter-chips">
                  <a href="<?php echo esc_url(chiikawa_filter_url(['character' => ''])); ?>"
                     class="chip <?php echo !$filter_char ? 'active' : ''; ?>">すべて</a>
                  <?php foreach ($all_chars as $term): ?>
                    <a href="<?php echo esc_url(chiikawa_filter_url(['character' => $term->slug])); ?>"
                       class="chip <?php echo $filter_char === $term->slug ? 'active' : ''; ?>">
                      <?php echo esc_html($term->name); ?>
                      <span class="chip-count"><?php echo esc_html($term->count); ?></span>
                    </a>
                  <?php endforeach; ?>
                </div>
              </div>

              <div class="filter-row">
                <span class="filter-label">📖 編</span>
                <div class="filter-chips">
                  <a href="<?php echo esc_url(chiikawa_filter_url(['arc' => ''])); ?>"
                     class="chip <?php echo !$filter_arc ? 'active' : ''; ?>">すべて</a>
                  <?php foreach ($all_arcs as $term): ?>
                    <a href="<?php echo esc_url(chiikawa_filter_url(['arc' => $term->slug])); ?>"
                       class="chip chip-arc <?php echo $filter_arc === $term->slug ? 'active' : ''; ?>">
                      <?php echo esc_html($term->name); ?>
                      <span class="chip-count"><?php echo esc_html($term->count); ?></span>
                    </a>
                  <?php endforeach; ?>
                </div>
              </div>

              <div class="filter-row">
                <span class="filter-label">🏷 タグ</span>
                <div class="filter-chips">
                  <a href="<?php echo esc_url(chiikawa_filter_url(['tag' => ''])); ?>"
                     class="chip <?php echo !$filter_tag ? 'active' : ''; ?>">すべて</a>
                  <?php foreach ($all_tags as $term): ?>
                    <a href="<?php echo esc_url(chiikawa_filter_url(['tag' => $term->slug])); ?>"
                       class="chip chip-tag <?php echo $filter_tag === $term->slug ? 'active' : ''; ?>">
                      <?php echo esc_html($term->name); ?>
                    </a>
                  <?php endforeach; ?>
                </div>
              </div>

              <div class="filter-row">
                <span class="filter-label">📅 年月</span>
                <div class="filter-chips">
                  <a href="<?php echo esc_url(chiikawa_filter_url(['year' => '', 'month' => ''])); ?>"
                     class="chip <?php echo !$filter_year && !$filter_month ? 'active' : ''; ?>">すべて</a>
                  <?php foreach ($years_months as $year => $months): ?>
                    <a href="<?php echo esc_url(chiikawa_filter_url(['year' => $year, 'month' => ''])); ?>"
                       class="chip chip-year <?php echo $filter_year === (string) $year && !$filter_month ? 'active' : ''; ?>"
                       data-year="<?php echo esc_attr($year); ?>">
                      <?php echo esc_html($year); ?>
                    </a>
                  <?php endforeach; ?>
                </div>

                <?php foreach ($years_months as $year => $months): ?>
                  <div class="filter-months"
                       id="months-<?php echo esc_attr($year); ?>"
                       style="<?php echo $filter_year === (string) $year ? '' : 'display:none;'; ?>">
                    <a href="<?php echo esc_url(chiikawa_filter_url(['year' => $year, 'month' => ''])); ?>"
                       class="chip chip-month <?php echo $filter_year === (string) $year && !$filter_month ? 'active' : ''; ?>">
                      <?php echo esc_html($year); ?>年すべて
                    </a>
                    <?php foreach ($months as $month): ?>
                      <?php $ym = $year . '-' . $month; ?>
                      <a href="<?php echo esc_url(chiikawa_filter_url(['year' => $year, 'month' => $ym])); ?>"
                         class="chip chip-month <?php echo $filter_month === $ym ? 'active' : ''; ?>">
                        <?php echo esc_html($month); ?>月
                      </a>
                    <?php endforeach; ?>
                  </div>
                <?php endforeach; ?>
              </div>

            </form>
          </div>

          <a class="stats-link-banner" href="<?php echo esc_url(home_url('/episodes-stats/')); ?>">
            <div class="stats-link-left">
              <span class="stats-link-icon">📊</span>
              <div class="stats-link-text">
                <strong>ちいかわ投稿データ分析</strong>
                <span>曜日分布・月別推移・殿堂入りなど</span>
              </div>
            </div>
            <span class="stats-link-arrow">→</span>
          </a>

          <div class="db-sort-bar">
            <span class="result-count">
              <?php echo number_format($query->found_posts); ?>件
              <?php if ($filter_char || $filter_arc || $filter_tag || $filter_year || $filter_month): ?>
                <a href="<?php echo esc_url($archive_link); ?>" class="reset-link">× 絞り込みを解除</a>
              <?php endif; ?>
            </span>
            <div class="sort-btns">
              <span class="sort-label">並び替え：</span>
              <a href="<?php echo esc_url(chiikawa_filter_url(['sort' => 'asc'])); ?>"
                 class="sort-btn <?php echo $sort_order !== 'desc' ? 'active' : ''; ?>">連載順 ↑</a>
              <a href="<?php echo esc_url(chiikawa_filter_url(['sort' => 'desc'])); ?>"
                 class="sort-btn <?php echo $sort_order === 'desc' ? 'active' : ''; ?>">最新話順</a>
            </div>
          </div>

          <?php if ($query->have_posts()): ?>
            <div class="episode-grid">
              <?php while ($query->have_posts()): $query->the_post(); ?>
                <?php
                $post_id     = get_the_ID();
                $order_num   = get_post_meta($post_id, '_chiikawa_order_num', true);
                $posted_date = get_post_meta($post_id, '_chiikawa_posted_date', true);
                $chars       = get_the_terms($post_id, 'chiikawa_character');
                $arcs        = get_the_terms($post_id, 'chiikawa_arc');
                $ep_tags     = get_the_terms($post_id, 'chiikawa_tag');
                $card_thumb  = function_exists('chiikawa_episode_archive_thumb_data')
                    ? chiikawa_episode_archive_thumb_data($post_id, 'medium_large')
                    : [];
                ?>
                <a href="<?php the_permalink(); ?>" class="episode-card<?php echo !empty($card_thumb['url']) ? ' has-thumb' : ''; ?>">
                  <?php if (!empty($card_thumb['url'])): ?>
                    <div class="episode-card-thumb<?php echo (!empty($card_thumb['type']) && $card_thumb['type'] === 'character') ? ' thumb-character' : ''; ?>">
                      <img src="<?php echo esc_url($card_thumb['url']); ?>"
                           alt="<?php echo esc_attr($card_thumb['alt']); ?>"
                           loading="lazy">
                    </div>
                  <?php endif; ?>
                  <div class="card-body">
                    <div class="card-meta">
                      <?php if ($order_num): ?>
                        <span class="card-num">#<?php echo esc_html($order_num); ?></span>
                      <?php endif; ?>
                      <?php if ($posted_date): ?>
                        <span class="card-date"><?php echo esc_html(substr($posted_date, 0, 7)); ?></span>
                      <?php endif; ?>
                    </div>
                    <h2 class="card-title st-css-no">
                      <?php echo esc_html(function_exists('chiikawa_episode_plain_title') ? chiikawa_episode_plain_title($post_id) : get_the_title()); ?>
                    </h2>
                    <div class="card-tags">
                      <?php if ($arcs && !is_wp_error($arcs)): ?>
                        <?php foreach ($arcs as $arc): ?>
                          <span class="tag-pill tag-arc"><?php echo esc_html($arc->name); ?></span>
                        <?php endforeach; ?>
                      <?php endif; ?>
                      <?php if ($chars && !is_wp_error($chars)): ?>
                        <?php foreach (array_slice($chars, 0, 3) as $char): ?>
                          <span class="tag-pill tag-char"><?php echo esc_html($char->name); ?></span>
                        <?php endforeach; ?>
                      <?php endif; ?>
                      <?php if ($ep_tags && !is_wp_error($ep_tags)): ?>
                        <?php foreach (array_slice($ep_tags, 0, 2) as $ep_tag): ?>
                          <span class="tag-pill tag-mood"><?php echo esc_html($ep_tag->name); ?></span>
                        <?php endforeach; ?>
                      <?php endif; ?>
                    </div>
                  </div>
                </a>
              <?php endwhile; ?>
              <?php wp_reset_postdata(); ?>
            </div>

            <div class="db-pagination">
              <?php
              echo paginate_links([
                  'total'   => $query->max_num_pages,
                  'current' => $paged,
                  'format'  => '?paged=%#%',
                  'add_args' => array_filter([
                      'character' => $filter_char,
                      'arc'       => $filter_arc,
                      'tag'       => $filter_tag,
                      'year'      => $filter_year,
                      'month'     => $filter_month,
                      'sort'      => $sort_order !== 'desc' ? $sort_order : '',
                  ]),
                  'prev_text' => '← 前へ',
                  'next_text' => '次へ →',
              ]);
              ?>
            </div>

          <?php else: ?>
            <div class="no-results">
              <p>該当する話が見つかりませんでした。</p>
              <a href="<?php echo esc_url($archive_link); ?>">← 一覧に戻る</a>
            </div>
          <?php endif; ?>

        </div>

      </article>
    </main>
  </div>
  <?php get_sidebar(); ?>
</div>

<script>
document.querySelectorAll('.chip-year').forEach(function(btn) {
  btn.addEventListener('click', function(e) {
    var year = this.dataset.year;
    var area = document.getElementById('months-' + year);
    if (area && area.style.display === 'none') {
      document.querySelectorAll('.filter-months').forEach(function(a) {
        a.style.display = 'none';
      });
      area.style.display = 'flex';
      area.style.flexWrap = 'wrap';
      area.style.gap = '6px';
      area.style.marginTop = '6px';
      e.preventDefault();
    }
  });
});
</script>

<?php get_footer(); ?>
