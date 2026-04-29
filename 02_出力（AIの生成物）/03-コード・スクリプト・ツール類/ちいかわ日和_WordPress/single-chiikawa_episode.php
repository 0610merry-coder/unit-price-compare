<?php
/**
 * ちいかわ日和 - 個別話ページテンプレート
 * ファイル名: single-chiikawa_episode.php
 * 配置先: 使用中のテーマフォルダ直下
 */

get_header();

while (have_posts()): the_post();
  $post_id     = get_the_ID();
  $tweet_id    = get_post_meta($post_id, '_chiikawa_tweet_id', true);
  $posted_date = get_post_meta($post_id, '_chiikawa_posted_date', true);
  $order_num   = get_post_meta($post_id, '_chiikawa_order_num', true);
  $anime_ep    = get_post_meta($post_id, '_chiikawa_anime_ep', true);
  $chars       = get_the_terms($post_id, 'chiikawa_character');
  $arcs        = get_the_terms($post_id, 'chiikawa_arc');
  $ep_tags     = get_the_terms($post_id, 'chiikawa_tag');
  $display_title = function_exists('chiikawa_episode_display_title')
    ? chiikawa_episode_display_title($post_id)
    : get_the_title();
  $posted_date_jp = function_exists('chiikawa_episode_format_date_jp')
    ? chiikawa_episode_format_date_jp($posted_date)
    : $posted_date;
  $episode_card_title = static function($episode_id) {
    if ($episode_id instanceof WP_Post) {
      $episode_id = $episode_id->ID;
    }

    $plain_title = function_exists('chiikawa_episode_plain_title')
      ? chiikawa_episode_plain_title($episode_id)
      : '';
    if ($plain_title !== '') {
      return $plain_title;
    }

    if (function_exists('chiikawa_episode_display_title')) {
      return chiikawa_episode_display_title($episode_id);
    }

    $raw_title = trim((string) get_the_title($episode_id));
    return $raw_title !== '' ? $raw_title : 'エピソード';
  };

  // ===== 前後の話を取得（連載順ベース） =====
  $prev_ep = null;
  $next_ep = null;
  if ($order_num) {
    $prev_args = [
      'post_type'      => 'chiikawa_episode',
      'posts_per_page' => 1,
      'meta_key'       => '_chiikawa_order_num',
      'orderby'        => 'meta_value_num',
      'order'          => 'DESC',
      'meta_query'     => [[
        'key'     => '_chiikawa_order_num',
        'value'   => $order_num,
        'compare' => '<',
        'type'    => 'NUMERIC',
      ]],
    ];
    $next_args = $prev_args;
    $next_args['order'] = 'ASC';
    $next_args['meta_query'][0]['compare'] = '>';

    $prev_q = new WP_Query($prev_args);
    $next_q = new WP_Query($next_args);
    if ($prev_q->have_posts()) { $prev_q->the_post(); $prev_ep = get_post(); wp_reset_postdata(); }
    if ($next_q->have_posts()) { $next_q->the_post(); $next_ep = get_post(); wp_reset_postdata(); }
  }

  // ===== 同じキャラが登場する話 =====
  $same_char_posts = [];
  if ($chars && !is_wp_error($chars)) {
    $char_slugs = array_values(array_filter(wp_list_pluck($chars, 'slug')));
    if ($char_slugs) {
      $same_char_args = [
        'post_type'      => 'chiikawa_episode',
        'posts_per_page' => 6,
        'post__not_in'   => [$post_id],
        'meta_key'       => '_chiikawa_order_num',
        'orderby'        => 'meta_value_num',
        'order'          => 'DESC',
        'tax_query'      => [[
          'taxonomy' => 'chiikawa_character',
          'field'    => 'slug',
          'terms'    => $char_slugs,
          'operator' => count($char_slugs) > 1 ? 'AND' : 'IN',
        ]],
      ];

      $same_char_q = new WP_Query($same_char_args);
      if (!$same_char_q->have_posts() && count($char_slugs) > 1) {
        $same_char_args['tax_query'][0]['operator'] = 'IN';
        $same_char_q = new WP_Query($same_char_args);
      }

      $same_char_posts = $same_char_q->posts;
      wp_reset_postdata();
    }
  }

  // ===== 同じ編の話（サイドバー用） =====
  $same_arc_posts = [];
  if ($arcs && !is_wp_error($arcs)) {
    $arc_slug = $arcs[0]->slug;
    if ($arc_slug !== '単話') {
      $same_arc_q = new WP_Query([
        'post_type'      => 'chiikawa_episode',
        'posts_per_page' => 8,
        'post__not_in'   => [$post_id],
        'meta_key'       => '_chiikawa_order_num',
        'orderby'        => 'meta_value_num',
        'order'          => 'DESC',
        'tax_query'      => [[
          'taxonomy' => 'chiikawa_arc',
          'field'    => 'slug',
          'terms'    => $arc_slug,
        ]],
      ]);
      $same_arc_posts = $same_arc_q->posts;
      wp_reset_postdata();
    }
  }
?>

<div class="chiikawa-episode-wrap">

  <!-- パンくずリスト -->
  <nav class="ep-breadcrumb">
    <a href="<?php echo esc_url(home_url()); ?>">HOME</a>
    <span>›</span>
    <a href="<?php echo esc_url(get_post_type_archive_link('chiikawa_episode')); ?>">まとめ読み</a>
    <span>›</span>
  </nav>

  <div class="ep-layout">

    <!-- ===== メインカラム ===== -->
    <main class="ep-main">

      <!-- 話ヘッダー -->
      <div class="ep-header">
        <div class="ep-header-meta">
          <?php if ($order_num): ?>
            <span class="ep-num">第<?php echo esc_html($order_num); ?>話</span>
          <?php endif; ?>
          <?php if ($posted_date): ?>
            <span class="ep-date"><?php echo esc_html($posted_date); ?>投稿</span>
          <?php endif; ?>
        </div>
        <h1 class="ep-title st-css-no"><?php echo esc_html($display_title); ?></h1>
        <div class="ep-tag-row">
          <?php if ($arcs && !is_wp_error($arcs)): ?>
            <?php foreach ($arcs as $arc): ?>
              <a href="<?php echo esc_url(get_term_link($arc)); ?>" class="tag-pill tag-arc">
                <?php echo esc_html($arc->name); ?>
              </a>
            <?php endforeach; ?>
          <?php endif; ?>
          <?php if ($chars && !is_wp_error($chars)): ?>
            <?php foreach ($chars as $char): ?>
              <a href="<?php echo esc_url(chiikawa_filter_url(['character' => $char->slug])); ?>" class="tag-pill tag-char">
                <?php echo esc_html($char->name); ?>
              </a>
            <?php endforeach; ?>
          <?php endif; ?>
          <?php if ($ep_tags && !is_wp_error($ep_tags)): ?>
            <?php foreach ($ep_tags as $ep_tag): ?>
              <a href="<?php echo esc_url(chiikawa_filter_url(['tag' => $ep_tag->slug])); ?>" class="tag-pill tag-mood">
                <?php echo esc_html($ep_tag->name); ?>
              </a>
            <?php endforeach; ?>
          <?php endif; ?>
        </div>
      </div>

      <!-- 自動説明ブロック -->
      <div class="ep-content ep-auto-summary">
        <h2>この話の基本情報</h2>
        <p>
          このページでは、<?php echo esc_html($display_title); ?>の投稿日、登場キャラ、元ポスト、前後のエピソードをまとめています。
        </p>
        <ul>
          <?php if ($order_num): ?>
            <li>連載順：第<?php echo esc_html($order_num); ?>話</li>
          <?php endif; ?>
          <?php if ($posted_date_jp): ?>
            <li>投稿日：<?php echo esc_html($posted_date_jp); ?></li>
          <?php endif; ?>
          <?php if ($chars && !is_wp_error($chars)): ?>
            <li>登場キャラ：<?php echo esc_html(implode('、', wp_list_pluck($chars, 'name'))); ?></li>
          <?php endif; ?>
          <?php if ($arcs && !is_wp_error($arcs)): ?>
            <li>関連する編：<?php echo esc_html(implode('、', wp_list_pluck($arcs, 'name'))); ?></li>
          <?php endif; ?>
        </ul>
      </div>

      <!-- ツイート埋め込み -->
      <?php if ($tweet_id): ?>
        <div class="ep-tweet-area">
          <?php echo chiikawa_tweet_embed($post_id); ?>
          <p class="ep-tweet-note">
            ※漫画の全コマは
            <a href="https://x.com/ngnchiikawa/status/<?php echo esc_attr($tweet_id); ?>"
               target="_blank" rel="noopener">X（Twitter）で読む →</a>
          </p>
        </div>
      <?php endif; ?>

      <!-- 本文（管理人コメント等） -->
      <?php if (get_the_content()): ?>
        <div class="ep-content">
          <?php the_content(); ?>
        </div>
      <?php endif; ?>

      <?php if (!empty($same_char_posts) || !empty($same_arc_posts)): ?>
        <div class="ep-content ep-related-content">
          <?php if (!empty($same_char_posts)): ?>
            <h2>
              <?php
              $char_names = ($chars && !is_wp_error($chars)) ? wp_list_pluck($chars, 'name') : [];
              echo esc_html(implode('・', $char_names));
              ?>が登場する他の話
            </h2>
            <div class="related-list">
              <?php foreach ($same_char_posts as $related):
                $r_num = get_post_meta($related->ID, '_chiikawa_order_num', true);
                $r_title = $episode_card_title($related->ID);
              ?>
                <a href="<?php echo esc_url(get_permalink($related)); ?>" class="related-item">
                  <?php if ($r_num): ?>
                    <span class="related-num">#<?php echo esc_html($r_num); ?></span>
                  <?php endif; ?>
                  <span class="related-title"><?php echo esc_html($r_title); ?></span>
                </a>
              <?php endforeach; ?>
            </div>
          <?php endif; ?>

          <?php if (!empty($same_arc_posts)): ?>
            <h2>同じ編のエピソード</h2>
            <div class="related-list">
              <?php foreach ($same_arc_posts as $related):
                $r_num = get_post_meta($related->ID, '_chiikawa_order_num', true);
                $r_title = $episode_card_title($related->ID);
              ?>
                <a href="<?php echo esc_url(get_permalink($related)); ?>" class="related-item">
                  <?php if ($r_num): ?>
                    <span class="related-num">#<?php echo esc_html($r_num); ?></span>
                  <?php endif; ?>
                  <span class="related-title"><?php echo esc_html($r_title); ?></span>
                </a>
              <?php endforeach; ?>
            </div>
          <?php endif; ?>
        </div>
      <?php endif; ?>

      <!-- 前後ナビ -->
      <nav class="ep-nav">
        <div class="ep-nav-inner">
          <?php if ($prev_ep): ?>
            <?php $prev_title = $episode_card_title($prev_ep->ID); ?>
            <a href="<?php echo esc_url(get_permalink($prev_ep)); ?>" class="ep-nav-btn prev">
              <span class="ep-nav-direction">← 前の話</span>
              <span class="ep-nav-title"><?php echo esc_html($prev_title); ?></span>
            </a>
          <?php else: ?>
            <div class="ep-nav-btn prev disabled">最初の話です</div>
          <?php endif; ?>

          <a href="<?php echo esc_url(get_post_type_archive_link('chiikawa_episode')); ?>" class="ep-nav-list">
            📋 一覧へ
          </a>

          <?php if ($next_ep): ?>
            <?php $next_title = $episode_card_title($next_ep->ID); ?>
            <a href="<?php echo esc_url(get_permalink($next_ep)); ?>" class="ep-nav-btn next">
              <span class="ep-nav-direction">次の話 →</span>
              <span class="ep-nav-title"><?php echo esc_html($next_title); ?></span>
            </a>
          <?php else: ?>
            <div class="ep-nav-btn next disabled">最新の話です</div>
          <?php endif; ?>
        </div>
      </nav>

    </main>

    <!-- ===== サイドバー ===== -->
    <aside class="ep-sidebar">

      <!-- 話の情報 -->
      <div class="sidebar-card">
        <div class="sidebar-card-title">📋 話の情報</div>
        <div class="sidebar-card-body">
          <?php if ($order_num): ?>
            <div class="info-row">
              <span class="info-key">連載順</span>
              <span class="info-val">第<?php echo esc_html($order_num); ?>話</span>
            </div>
          <?php endif; ?>
          <?php if ($posted_date): ?>
            <div class="info-row">
              <span class="info-key">投稿日</span>
              <span class="info-val"><?php echo esc_html($posted_date); ?></span>
            </div>
          <?php endif; ?>
          <?php if ($arcs && !is_wp_error($arcs)): ?>
            <div class="info-row">
              <span class="info-key">所属編</span>
              <span class="info-val"><?php echo esc_html($arcs[0]->name); ?></span>
            </div>
          <?php endif; ?>
          <?php if ($anime_ep): ?>
            <div class="info-row">
              <span class="info-key">アニメ</span>
              <span class="info-val">第<?php echo esc_html($anime_ep); ?>話</span>
            </div>
          <?php endif; ?>
          <?php if ($tweet_id): ?>
            <div class="info-row">
              <span class="info-key">元ポスト</span>
              <span class="info-val">
                <a href="https://x.com/ngnchiikawa/status/<?php echo esc_attr($tweet_id); ?>"
                   target="_blank" rel="noopener">Xで見る →</a>
              </span>
            </div>
          <?php endif; ?>
        </div>
      </div>

      <!-- 登場キャラ -->
      <?php if ($chars && !is_wp_error($chars)): ?>
        <div class="sidebar-card">
          <div class="sidebar-card-title">🐾 登場キャラ</div>
          <div class="sidebar-card-body">
            <div class="char-chips">
              <?php foreach ($chars as $char): ?>
                <a href="<?php echo esc_url(chiikawa_filter_url(['character' => $char->slug])); ?>"
                   class="char-chip">
                  <?php echo esc_html($char->name); ?>
                </a>
              <?php endforeach; ?>
            </div>
          </div>
        </div>
      <?php endif; ?>

      <!-- 同じキャラの話 -->
      <?php if (!empty($same_char_posts)): ?>
        <div class="sidebar-card">
          <div class="sidebar-card-title">🐾 同じキャラの話</div>
          <div class="sidebar-card-body">
            <div class="related-list">
              <?php foreach ($same_char_posts as $related):
                $r_num = get_post_meta($related->ID, '_chiikawa_order_num', true);
                $r_title = $episode_card_title($related->ID);
              ?>
                <a href="<?php echo esc_url(get_permalink($related)); ?>" class="related-item">
                  <?php if ($r_num): ?>
                    <span class="related-num">#<?php echo esc_html($r_num); ?></span>
                  <?php endif; ?>
                  <span class="related-title"><?php echo esc_html($r_title); ?></span>
                </a>
              <?php endforeach; ?>
            </div>
          </div>
        </div>
      <?php endif; ?>

      <!-- 同じ編の話 -->
      <?php if (!empty($same_arc_posts)): ?>
        <div class="sidebar-card">
          <div class="sidebar-card-title">📖 同じ編の話</div>
          <div class="sidebar-card-body">
            <div class="related-list">
              <?php foreach ($same_arc_posts as $related):
                $r_num = get_post_meta($related->ID, '_chiikawa_order_num', true);
                $r_title = $episode_card_title($related->ID);
              ?>
                <a href="<?php echo esc_url(get_permalink($related)); ?>" class="related-item">
                  <?php if ($r_num): ?>
                    <span class="related-num">#<?php echo esc_html($r_num); ?></span>
                  <?php endif; ?>
                  <span class="related-title"><?php echo esc_html($r_title); ?></span>
                </a>
              <?php endforeach; ?>
            </div>
          </div>
        </div>
      <?php endif; ?>

    </aside>
  </div>

</div><!-- /.chiikawa-episode-wrap -->

<?php endwhile; ?>
<?php get_footer(); ?>
