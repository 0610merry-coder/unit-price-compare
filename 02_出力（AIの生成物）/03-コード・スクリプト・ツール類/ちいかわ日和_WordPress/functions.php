<?php
if ( !defined( 'ABSPATH' ) ) {
exit;
}

// Jetpack OGP タグを消去
add_filter( 'jetpack_enable_open_graph', '__return_false' );

//コメントからEmailとウェブサイトを削除
function my_comment_form_remove($arg) {
$arg['email'] = '';
$arg['url'] = '';
return $arg;
 }
 add_filter('comment_form_default_fields', 'my_comment_form_remove');

//コメント文言を変更
function custom_comment_form($args) {
	$args['comment_notes_before'] = '誹謗中傷等・他人を傷つけたりするようなコメントは禁止です。（コメントは承認制に変更。2025/8/22）';
	$args['comment_notes_after'] = '';
	$args['label_submit'] = '送信';
	return $args;
}
add_filter('comment_form_defaults', 'custom_comment_form');

//コメントフォームの「名前」の項目を変更
add_filter('comment_form_default_fields', 'change_comment_name_fields');
function change_comment_name_fields( $translated ) {
$translated = str_ireplace( '名前', '名前（空欄でも可）', $translated );
     return $translated;
}

//コメントの無記名を変更
function rename_comment_anonymous( $comment_data ) {
 if ( empty( trim( $comment_data['comment_author'] ) ) ) {
 $comment_data['comment_author']='匿名のモブさん';
 }
 return $comment_data;
}
add_filter( 'preprocess_comment','rename_comment_anonymous', 2, 1 );

// Twitterとinstagramのjs遅延読み込み
function my_theme_enqueue_scripts() {
    wp_enqueue_script( 'lazy-load-twinsta', get_stylesheet_directory_uri() . '/lazy-load-twinsta.js', array(), true );
}
add_action( 'wp_enqueue_scripts', 'my_theme_enqueue_scripts' );

// コメントページのcanonicalを本ページに強制
add_filter('get_canonical_url', function($canonical_url) {
    if (is_singular() && get_query_var('cpage')) {
        $canonical_url = get_permalink();
    }
    return $canonical_url;
});


/**
 * ちいかわ日和 - カスタム投稿タイプ設定
 * 追加先：functions.php の末尾
 *
 * 構成：
 *  1. カスタム投稿タイプ「chiikawa_episode」登録
 *  2. タクソノミー登録（キャラ・編・タグ）
 *  3. カスタムフィールド（メタボックス）登録
 *  4. 管理画面一覧にカスタムフィールドを列表示
 *  5. ツイートID → 埋め込みコード自動出力ヘルパー
 */


/* ============================================================
   1. カスタム投稿タイプ「chiikawa_episode」
   ============================================================ */
add_action( 'init', 'chiikawa_register_episode_post_type' );
function chiikawa_register_episode_post_type() {
    register_post_type( 'chiikawa_episode', [
        'labels' => [
            'name'               => 'ちいかわまとめ読み',
            'singular_name'      => 'ちいかわ話',
            'add_new'            => '新しい話を追加',
            'add_new_item'       => '新しい話を追加',
            'edit_item'          => '話を編集',
            'new_item'           => '新しい話',
            'view_item'          => '話を表示',
            'search_items'       => '話を検索',
            'not_found'          => '話が見つかりません',
            'not_found_in_trash' => 'ゴミ箱に話はありません',
        ],
        'public'        => true,
        'show_in_menu'  => true,
        'menu_icon'     => 'dashicons-star-filled',
        'supports'      => [ 'title', 'editor', 'thumbnail' ],
        'has_archive'   => true,
        'rewrite'       => [ 'slug' => 'episodes' ],
        'show_in_rest'  => true,
    ] );
}


/* ============================================================
   2. タクソノミー登録
   ============================================================ */
add_action( 'init', 'chiikawa_register_taxonomies' );
function chiikawa_register_taxonomies() {

    register_taxonomy( 'chiikawa_character', 'chiikawa_episode', [
        'labels' => [
            'name'          => '登場キャラ',
            'singular_name' => 'キャラ',
            'search_items'  => 'キャラを検索',
            'all_items'     => '全キャラ',
            'edit_item'     => 'キャラを編集',
            'add_new_item'  => '新しいキャラを追加',
        ],
        'hierarchical'  => false,
        'show_in_rest'  => true,
        'rewrite'       => [ 'slug' => 'character' ],
    ] );

    register_taxonomy( 'chiikawa_arc', 'chiikawa_episode', [
        'labels' => [
            'name'          => '編（ストーリー）',
            'singular_name' => '編',
            'search_items'  => '編を検索',
            'all_items'     => '全ての編',
            'edit_item'     => '編を編集',
            'add_new_item'  => '新しい編を追加',
        ],
        'hierarchical'  => true,
        'show_in_rest'  => true,
        'rewrite'       => [ 'slug' => 'arc' ],
    ] );

    register_taxonomy( 'chiikawa_tag', 'chiikawa_episode', [
        'labels' => [
            'name'          => '話タグ',
            'singular_name' => 'タグ',
            'search_items'  => 'タグを検索',
            'all_items'     => '全タグ',
            'edit_item'     => 'タグを編集',
            'add_new_item'  => '新しいタグを追加',
        ],
        'hierarchical'  => false,
        'show_in_rest'  => true,
        'rewrite'       => [ 'slug' => 'ep-tag' ],
    ] );
}

function chiikawa_character_thumb_meta_key() {
    return '_chiikawa_character_thumb_id';
}

function chiikawa_character_get_thumb_id( $term_id ) {
    return absint( get_term_meta( $term_id, chiikawa_character_thumb_meta_key(), true ) );
}

function chiikawa_character_get_thumb_url( $term_id, $size = 'medium' ) {
    $attachment_id = chiikawa_character_get_thumb_id( $term_id );
    if ( ! $attachment_id ) {
        return '';
    }

    $image = wp_get_attachment_image_url( $attachment_id, $size );
    return $image ? $image : '';
}

function chiikawa_character_render_thumb_add_field() {
    wp_nonce_field( 'chiikawa_character_thumb_save', 'chiikawa_character_thumb_nonce' );
    ?>
    <div class="form-field term-group">
        <label for="chiikawa-character-thumb-id">一覧サムネ画像</label>
        <input type="hidden" id="chiikawa-character-thumb-id" name="chiikawa_character_thumb_id" value="">
        <div class="chiikawa-character-thumb-preview" style="margin:10px 0;"></div>
        <button type="button" class="button chiikawa-thumb-select">画像を選ぶ</button>
        <button type="button" class="button-link-delete chiikawa-thumb-remove" style="display:none;margin-left:8px;">画像を外す</button>
        <p class="description">一覧カードに表示するキャラ画像です。各話では、設定済みキャラの中から1枚だけ表示します。</p>
    </div>
    <?php
}
add_action( 'chiikawa_character_add_form_fields', 'chiikawa_character_render_thumb_add_field' );

function chiikawa_character_render_thumb_edit_field( $term ) {
    $attachment_id = chiikawa_character_get_thumb_id( $term->term_id );
    $image_url     = $attachment_id ? wp_get_attachment_image_url( $attachment_id, 'thumbnail' ) : '';
    wp_nonce_field( 'chiikawa_character_thumb_save', 'chiikawa_character_thumb_nonce' );
    ?>
    <tr class="form-field term-group-wrap">
        <th scope="row"><label for="chiikawa-character-thumb-id">一覧サムネ画像</label></th>
        <td>
            <input type="hidden" id="chiikawa-character-thumb-id" name="chiikawa_character_thumb_id" value="<?php echo esc_attr( $attachment_id ); ?>">
            <div class="chiikawa-character-thumb-preview" style="margin:10px 0;">
                <?php if ( $image_url ) : ?>
                    <img src="<?php echo esc_url( $image_url ); ?>" alt="" style="width:96px;height:96px;object-fit:cover;border:1px solid #dcdcde;border-radius:6px;">
                <?php endif; ?>
            </div>
            <button type="button" class="button chiikawa-thumb-select">画像を選ぶ</button>
            <button type="button" class="button-link-delete chiikawa-thumb-remove" style="<?php echo $image_url ? '' : 'display:none;'; ?>margin-left:8px;">画像を外す</button>
            <p class="description">一覧カードに表示するキャラ画像です。各話では、設定済みキャラの中から1枚だけ表示します。</p>
        </td>
    </tr>
    <?php
}
add_action( 'chiikawa_character_edit_form_fields', 'chiikawa_character_render_thumb_edit_field' );

function chiikawa_character_save_thumb_meta( $term_id ) {
    if (
        ! isset( $_POST['chiikawa_character_thumb_nonce'] ) ||
        ! wp_verify_nonce( sanitize_text_field( wp_unslash( $_POST['chiikawa_character_thumb_nonce'] ) ), 'chiikawa_character_thumb_save' )
    ) {
        return;
    }

    if ( ! current_user_can( 'manage_categories' ) ) {
        return;
    }

    $attachment_id = isset( $_POST['chiikawa_character_thumb_id'] )
        ? absint( wp_unslash( $_POST['chiikawa_character_thumb_id'] ) )
        : 0;

    if ( $attachment_id ) {
        update_term_meta( $term_id, chiikawa_character_thumb_meta_key(), $attachment_id );
    } else {
        delete_term_meta( $term_id, chiikawa_character_thumb_meta_key() );
    }
}
add_action( 'created_chiikawa_character', 'chiikawa_character_save_thumb_meta' );
add_action( 'edited_chiikawa_character', 'chiikawa_character_save_thumb_meta' );

function chiikawa_character_enqueue_thumb_admin_assets( $hook ) {
    if ( ! in_array( $hook, [ 'edit-tags.php', 'term.php' ], true ) ) {
        return;
    }

    $taxonomy = isset( $_GET['taxonomy'] ) ? sanitize_text_field( wp_unslash( $_GET['taxonomy'] ) ) : '';
    if ( $taxonomy !== 'chiikawa_character' ) {
        return;
    }

    wp_enqueue_media();
}
add_action( 'admin_enqueue_scripts', 'chiikawa_character_enqueue_thumb_admin_assets' );

function chiikawa_character_thumb_admin_script() {
    $screen = function_exists( 'get_current_screen' ) ? get_current_screen() : null;
    if ( ! $screen || empty( $screen->taxonomy ) || $screen->taxonomy !== 'chiikawa_character' ) {
        return;
    }
    ?>
    <script>
    jQuery(function($) {
      function updateThumbBox(box, attachment) {
        var preview = box.find('.chiikawa-character-thumb-preview');
        var input = box.find('input[name="chiikawa_character_thumb_id"]');
        var remove = box.find('.chiikawa-thumb-remove');

        if (!attachment) {
          input.val('');
          preview.empty();
          remove.hide();
          return;
        }

        var url = attachment.url;
        if (attachment.sizes && attachment.sizes.thumbnail) {
          url = attachment.sizes.thumbnail.url;
        }

        input.val(attachment.id);
        preview.html('<img src="' + url + '" alt="" style="width:96px;height:96px;object-fit:cover;border:1px solid #dcdcde;border-radius:6px;">');
        remove.show();
      }

      $(document).on('click', '.chiikawa-thumb-select', function(e) {
        e.preventDefault();
        var box = $(this).closest('.form-field, td');
        var frame = wp.media({
          title: '一覧サムネ画像を選択',
          button: { text: 'この画像を使う' },
          multiple: false
        });

        frame.on('select', function() {
          var attachment = frame.state().get('selection').first().toJSON();
          updateThumbBox(box, attachment);
        });

        frame.open();
      });

      $(document).on('click', '.chiikawa-thumb-remove', function(e) {
        e.preventDefault();
        updateThumbBox($(this).closest('.form-field, td'), null);
      });
    });
    </script>
    <?php
}
add_action( 'admin_footer', 'chiikawa_character_thumb_admin_script' );


/* ============================================================
   3. カスタムフィールド（メタボックス）
   ============================================================ */
add_action( 'add_meta_boxes', 'chiikawa_add_meta_boxes' );
function chiikawa_add_meta_boxes() {
    add_meta_box(
        'chiikawa_episode_meta',
        '話の詳細情報',
        'chiikawa_render_meta_box',
        'chiikawa_episode',
        'normal',
        'high'
    );
}

function chiikawa_render_meta_box( $post ) {
    wp_nonce_field( 'chiikawa_save_meta', 'chiikawa_meta_nonce' );
    $tweet_id    = get_post_meta( $post->ID, '_chiikawa_tweet_id',    true );
    $posted_date = get_post_meta( $post->ID, '_chiikawa_posted_date', true );
    $order_num   = get_post_meta( $post->ID, '_chiikawa_order_num',   true );
    $anime_ep    = get_post_meta( $post->ID, '_chiikawa_anime_ep',    true );
    $summary     = get_post_meta( $post->ID, '_chiikawa_summary',     true );
    ?>
    <table class="form-table" style="width:100%">
        <tr>
            <th style="width:160px"><label for="chiikawa_tweet_id">ツイートID <span style="color:red">*</span></label></th>
            <td>
                <input type="text" id="chiikawa_tweet_id" name="chiikawa_tweet_id"
                       value="<?php echo esc_attr( $tweet_id ); ?>"
                       style="width:320px" placeholder="例：1219541971363979264">
                <p class="description">XのツイートURL末尾の数字。埋め込みコードが自動生成されます。</p>
            </td>
        </tr>
        <tr>
            <th><label for="chiikawa_posted_date">X投稿日 <span style="color:red">*</span></label></th>
            <td>
                <input type="date" id="chiikawa_posted_date" name="chiikawa_posted_date"
                       value="<?php echo esc_attr( $posted_date ); ?>">
                <p class="description">時系列ソートに使用します。</p>
            </td>
        </tr>
        <tr>
            <th><label for="chiikawa_order_num">連載順（通し番号）</label></th>
            <td>
                <input type="number" id="chiikawa_order_num" name="chiikawa_order_num"
                       value="<?php echo esc_attr( $order_num ); ?>"
                       style="width:100px" placeholder="例：142">
                <p class="description">前の話・次の話ナビに使用します。</p>
            </td>
        </tr>
        <tr>
            <th><label for="chiikawa_anime_ep">アニメ話数</label></th>
            <td>
                <input type="number" id="chiikawa_anime_ep" name="chiikawa_anime_ep"
                       value="<?php echo esc_attr( $anime_ep ); ?>"
                       style="width:100px" placeholder="例：12">
                <p class="description">アニメ化されている場合のみ入力。単話の場合は空欄でOKです。</p>
            </td>
        </tr>
        <tr>
            <th><label for="chiikawa_summary">話の概要（一言）</label></th>
            <td>
                <textarea id="chiikawa_summary" name="chiikawa_summary"
                          rows="3" style="width:100%"
                          placeholder="例：ちいかわが草むしり検定を受ける話。初めての挑戦に緊張気味。"><?php echo esc_textarea( $summary ); ?></textarea>
                <p class="description">一覧ページのカード説明文に使用します。</p>
            </td>
        </tr>
    </table>
    <?php
}

add_action( 'save_post_chiikawa_episode', 'chiikawa_save_meta' );
function chiikawa_save_meta( $post_id ) {
    if ( ! isset( $_POST['chiikawa_meta_nonce'] ) ||
         ! wp_verify_nonce( $_POST['chiikawa_meta_nonce'], 'chiikawa_save_meta' ) ) {
        return;
    }
    if ( defined( 'DOING_AUTOSAVE' ) && DOING_AUTOSAVE ) return;
    if ( ! current_user_can( 'edit_post', $post_id ) ) return;

    $fields = [
        '_chiikawa_tweet_id'    => 'chiikawa_tweet_id',
        '_chiikawa_posted_date' => 'chiikawa_posted_date',
        '_chiikawa_order_num'   => 'chiikawa_order_num',
        '_chiikawa_anime_ep'    => 'chiikawa_anime_ep',
        '_chiikawa_summary'     => 'chiikawa_summary',
    ];
    foreach ( $fields as $meta_key => $post_key ) {
        if ( isset( $_POST[ $post_key ] ) ) {
            update_post_meta( $post_id, $meta_key, sanitize_text_field( $_POST[ $post_key ] ) );
        }
    }
}

function chiikawa_episode_resequence_candidates() {
    $posts = get_posts( [
        'post_type'      => 'chiikawa_episode',
        'post_status'    => 'publish',
        'posts_per_page' => -1,
        'orderby'        => 'date',
        'order'          => 'ASC',
        'fields'         => 'ids',
    ] );

    $items = [];
    foreach ( $posts as $post_id ) {
        $stored_order = (int) get_post_meta( $post_id, '_chiikawa_order_num', true );
        $posted_date  = (string) get_post_meta( $post_id, '_chiikawa_posted_date', true );
        $sort_date    = $posted_date !== '' ? $posted_date : get_post_field( 'post_date', $post_id );

        $items[] = [
            'post_id'      => (int) $post_id,
            'stored_order' => $stored_order > 0 ? $stored_order : PHP_INT_MAX,
            'sort_date'    => $sort_date,
        ];
    }

    usort( $items, static function( $left, $right ) {
        if ( $left['stored_order'] !== $right['stored_order'] ) {
            return $left['stored_order'] <=> $right['stored_order'];
        }

        if ( $left['sort_date'] !== $right['sort_date'] ) {
            return strcmp( $left['sort_date'], $right['sort_date'] );
        }

        return $left['post_id'] <=> $right['post_id'];
    } );

    return $items;
}

function chiikawa_resequence_episode_order_numbers() {
    static $running = false;

    if ( $running ) {
        return;
    }

    $running = true;

    $items = chiikawa_episode_resequence_candidates();
    $number = 1;

    foreach ( $items as $item ) {
        $current = (int) get_post_meta( $item['post_id'], '_chiikawa_order_num', true );
        if ( $current !== $number ) {
            update_post_meta( $item['post_id'], '_chiikawa_order_num', $number );
        }

        $raw_title = (string) get_post_field( 'post_title', $item['post_id'] );
        $clean_title = function_exists( 'chiikawa_episode_strip_number_from_title' )
            ? chiikawa_episode_strip_number_from_title( $raw_title )
            : $raw_title;

        if ( $clean_title !== '' && $clean_title !== $raw_title ) {
            wp_update_post( [
                'ID'         => $item['post_id'],
                'post_title' => $clean_title,
            ] );
        }

        $number++;
    }

    $running = false;
}

function chiikawa_maybe_resequence_episode_order_numbers( $post_id, $post = null ) {
    if ( wp_is_post_revision( $post_id ) ) {
        return;
    }

    if ( $post && $post->post_type !== 'chiikawa_episode' ) {
        return;
    }

    if ( ! $post ) {
        $post = get_post( $post_id );
        if ( ! $post || $post->post_type !== 'chiikawa_episode' ) {
            return;
        }
    }

    chiikawa_resequence_episode_order_numbers();
}

add_action( 'save_post_chiikawa_episode', 'chiikawa_maybe_resequence_episode_order_numbers', 20, 2 );
add_action( 'trashed_post', 'chiikawa_maybe_resequence_episode_order_numbers', 20, 1 );
add_action( 'untrashed_post', 'chiikawa_maybe_resequence_episode_order_numbers', 20, 1 );
add_action( 'deleted_post', 'chiikawa_maybe_resequence_episode_order_numbers', 20, 2 );


/* ============================================================
   4. 管理画面一覧にカスタム列を追加
   ============================================================ */
add_filter( 'manage_chiikawa_episode_posts_columns', 'chiikawa_add_admin_columns' );
function chiikawa_add_admin_columns( $columns ) {
    $new = [];
    foreach ( $columns as $key => $value ) {
        $new[ $key ] = $value;
        if ( $key === 'title' ) {
            $new['tweet_id']    = 'ツイートID';
            $new['posted_date'] = 'X投稿日';
            $new['order_num']   = '連載順';
            $new['anime_ep']    = 'アニメ';
            $new['arc']         = '編';
        }
    }
    return $new;
}

add_action( 'manage_chiikawa_episode_posts_custom_column', 'chiikawa_render_admin_columns', 10, 2 );
function chiikawa_render_admin_columns( $column, $post_id ) {
    switch ( $column ) {
        case 'tweet_id':
            $id = get_post_meta( $post_id, '_chiikawa_tweet_id', true );
            if ( $id ) {
                echo '<a href="https://x.com/ngnchiikawa/status/' . esc_attr( $id ) . '" target="_blank">' . esc_html( $id ) . '</a>';
            }
            break;
        case 'posted_date':
            echo esc_html( get_post_meta( $post_id, '_chiikawa_posted_date', true ) );
            break;
        case 'order_num':
            echo esc_html( get_post_meta( $post_id, '_chiikawa_order_num', true ) );
            break;
        case 'anime_ep':
            $ep = get_post_meta( $post_id, '_chiikawa_anime_ep', true );
            echo $ep ? esc_html( "第{$ep}話" ) : '<span style="color:#ccc">—</span>';
            break;
        case 'arc':
            $terms = get_the_terms( $post_id, 'chiikawa_arc' );
            if ( $terms && ! is_wp_error( $terms ) ) {
                echo esc_html( implode( ', ', wp_list_pluck( $terms, 'name' ) ) );
            }
            break;
    }
}

add_filter( 'manage_edit-chiikawa_episode_sortable_columns', 'chiikawa_sortable_columns' );
function chiikawa_sortable_columns( $columns ) {
    $columns['posted_date'] = 'posted_date';
    $columns['order_num']   = 'order_num';
    return $columns;
}


/* ============================================================
   5. ツイートID → 埋め込みコード出力ヘルパー
   ============================================================ */
function chiikawa_tweet_embed( $post_id = null ) {
    if ( ! $post_id ) $post_id = get_the_ID();
    $tweet_id = get_post_meta( $post_id, '_chiikawa_tweet_id', true );
    if ( ! $tweet_id ) return '';

    $url = 'https://twitter.com/ngnchiikawa/status/' . esc_attr( $tweet_id );
    ob_start();
    ?>
    <div class="chiikawa-tweet-wrap">
        <blockquote class="twitter-tweet"
                    data-lang="ja"
                    data-cards="visible"
                    data-conversation="none"
        >
            <a href="<?php echo esc_url( $url ); ?>"></a>
        </blockquote>
    </div>
    <?php
    return ob_get_clean();
}

add_action( 'wp_footer', 'chiikawa_enqueue_twitter_widgets' );
function chiikawa_enqueue_twitter_widgets() {
    if ( is_post_type_archive( 'chiikawa_episode' ) || is_singular( 'chiikawa_episode' ) || is_page('episodes-stats') ) {
        echo '<script async src="https://platform.twitter.com/widgets.js" charset="utf-8"></script>';
    }
}


/* ============================================================
   初期データ：タクソノミー登録ヘルパー
   ============================================================ */
/*
add_action( 'init', 'chiikawa_insert_initial_terms', 99 );
function chiikawa_insert_initial_terms() {

    $characters = [
        'ちいかわ', 'ハチワレ', 'うさぎ',
        'くりまんじゅう', 'ラッコ', 'モモンガ',
        'シーサー', 'でかつよ', 'あのこ',
        '古本屋', 'オデ', '鎧さん（労働）',
        '鎧さん（ポシェット）', '鎧さん（ラーメン）',
    ];
    foreach ( $characters as $name ) {
        if ( ! term_exists( $name, 'chiikawa_character' ) ) {
            wp_insert_term( $name, 'chiikawa_character' );
        }
    }

    $arcs = [
        '単話', '草むしり検定編', 'なんとかバニア編',
        'ほめられリボン編', '黒い流れ星編', '呪いの旅館編',
        '島（セイレーン）編', '下剋上編', '監獄ゴブリン編',
        '飢饉編', '5級検定編', '心霊写真編',
    ];
    foreach ( $arcs as $name ) {
        if ( ! term_exists( $name, 'chiikawa_arc' ) ) {
            wp_insert_term( $name, 'chiikawa_arc' );
        }
    }

    $tags = [
        '怖い回', '感動回', 'ほのぼの', '日常',
        'バトル', '検定', '討伐', 'コラボ', '季節もの',
        '笑える', '泣ける', '伏線', 'キャラ深掘り',
    ];
    foreach ( $tags as $name ) {
        if ( ! term_exists( $name, 'chiikawa_tag' ) ) {
            wp_insert_term( $name, 'chiikawa_tag' );
        }
    }
}
*/

/**
 * ちいかわ日和 - functions.php 追記コード
 * ※ テーマ: AFFINGER対応版
 */


/* ============================================================
   CSS / JS 読み込み
   ============================================================ */
add_action( 'wp_enqueue_scripts', 'chiikawa_enqueue_db_assets' );
function chiikawa_enqueue_db_assets() {
    if ( is_post_type_archive( 'chiikawa_episode' ) || is_singular( 'chiikawa_episode' ) || is_page('episodes-stats') ) {
        wp_enqueue_style(
            'chiikawa-db',
            get_stylesheet_directory_uri() . '/css/chiikawa-db.css',
            [ ],
            '1.0.8'
        );

        $inline_css = '
        .episode-card-thumb{aspect-ratio:16/9;overflow:hidden;background:#f7f1e8;border-bottom:1px solid #eadfce}
        .episode-card-thumb img{display:block;width:100%;height:100%;object-fit:cover}
        .episode-card-thumb.thumb-character{display:flex;align-items:center;justify-content:center;padding:10px}
        .episode-card-thumb.thumb-character img{object-fit:contain}
        .episode-card.has-thumb .card-body{padding-top:14px}
        ';
        wp_add_inline_style( 'chiikawa-db', $inline_css );
    }
    if ( is_post_type_archive( 'chiikawa_episode' ) || is_page('episodes-stats') ) {
        add_filter( 'affinger_is_sidebar', '__return_false' );
    }
}

function chiikawa_episode_archive_thumb_data( $post_id, $size = 'medium_large' ) {
    $characters = get_the_terms( $post_id, 'chiikawa_character' );
    if ( $characters && ! is_wp_error( $characters ) ) {
        foreach ( $characters as $character ) {
            $image_url = chiikawa_character_get_thumb_url( $character->term_id, $size );
            if ( $image_url ) {
                return [
                    'url'   => $image_url,
                    'alt'   => $character->name . 'のサムネイル',
                    'label' => $character->name,
                    'type'  => 'character',
                ];
            }
        }
    }

    $featured_image = get_the_post_thumbnail_url( $post_id, $size );
    if ( $featured_image ) {
        return [
            'url'   => $featured_image,
            'alt'   => get_the_title( $post_id ),
            'label' => '',
            'type'  => 'featured',
        ];
    }

    return [];
}

/* ============================================================
   フィルターURL生成ヘルパー
   ============================================================ */
function chiikawa_filter_url( $overrides = [] ) {
    $base = get_post_type_archive_link( 'chiikawa_episode' );
    $params = array_merge( [
        'character' => isset( $_GET['character'] ) ? sanitize_text_field( $_GET['character'] ) : '',
        'arc'       => isset( $_GET['arc'] ) ? sanitize_text_field( $_GET['arc'] ) : '',
        'tag'       => isset( $_GET['tag'] ) ? sanitize_text_field( $_GET['tag'] ) : '',
        'year'      => isset( $_GET['year'] ) ? sanitize_text_field( $_GET['year'] ) : '',
        'month'     => isset( $_GET['month'] ) ? sanitize_text_field( $_GET['month'] ) : '',
        'sort'      => isset( $_GET['sort'] ) ? sanitize_text_field( $_GET['sort'] ) : '',
    ], $overrides );
    $params = array_filter( $params );
    foreach ( [ 'character', 'arc', 'tag' ] as $term_param ) {
        if ( ! empty( $params[ $term_param ] ) ) {
            $params[ $term_param ] = rawurldecode( $params[ $term_param ] );
        }
    }
    return $params ? $base . '?' . http_build_query( $params ) : $base;
}

/* ============================================================
   ページネーション用クエリ変数
   ============================================================ */
add_filter( 'query_vars', function( $vars ) {
    $vars[] = 'character';
    $vars[] = 'arc';
    $vars[] = 'tag';
    $vars[] = 'sort';
    $vars[] = 'year';
    $vars[] = 'month';
    return $vars;
} );

function chiikawa_episode_archive_term_name( $taxonomy, $slug ) {
    if ( ! $slug ) {
        return '';
    }

    $term = get_term_by( 'slug', $slug, $taxonomy );
    if ( ! $term || is_wp_error( $term ) ) {
        return '';
    }

    return $term->name;
}

function chiikawa_episode_archive_arc_label( $arc_name ) {
    $arc_name = trim( (string) $arc_name );
    if ( $arc_name === '' ) {
        return '';
    }

    if ( preg_match( '/編/u', $arc_name ) || preg_match( '/(話|回)$/u', $arc_name ) ) {
        return $arc_name;
    }

    return $arc_name . '編';
}

function chiikawa_episode_archive_current_url( $params = [] ) {
    $base = get_post_type_archive_link( 'chiikawa_episode' );
    if ( ! $base ) {
        return '';
    }

    $params = array_filter( $params, static function( $value ) {
        return $value !== '' && $value !== null;
    } );

    return $params ? $base . '?' . http_build_query( $params ) : $base;
}

function chiikawa_episode_archive_context() {
    $char  = isset( $_GET['character'] ) ? sanitize_text_field( wp_unslash( $_GET['character'] ) ) : '';
    $arc   = isset( $_GET['arc'] ) ? sanitize_text_field( wp_unslash( $_GET['arc'] ) ) : '';
    $tag   = isset( $_GET['tag'] ) ? sanitize_text_field( wp_unslash( $_GET['tag'] ) ) : '';
    $year  = isset( $_GET['year'] ) ? sanitize_text_field( wp_unslash( $_GET['year'] ) ) : '';
    $month = isset( $_GET['month'] ) ? sanitize_text_field( wp_unslash( $_GET['month'] ) ) : '';
    $sort  = isset( $_GET['sort'] ) ? sanitize_text_field( wp_unslash( $_GET['sort'] ) ) : '';
    $paged = max( 1, (int) get_query_var( 'paged' ) );

    $char_slug = rawurldecode( $char );
    $arc_slug  = rawurldecode( $arc );
    $tag_slug  = rawurldecode( $tag );

    $char_name  = chiikawa_episode_archive_term_name( 'chiikawa_character', $char_slug );
    $arc_name   = chiikawa_episode_archive_term_name( 'chiikawa_arc', $arc_slug );
    $arc_label  = chiikawa_episode_archive_arc_label( $arc_name );
    $tag_name   = chiikawa_episode_archive_term_name( 'chiikawa_tag', $tag_slug );

    $has_primary_filter = ( $char_name && ! $arc_name ) || ( $arc_name && ! $char_name );
    $has_extra_filter   = (bool) ( $tag || $year || $month || $paged > 1 || ( $sort && $sort !== 'desc' ) || ( $char_name && $arc_name ) );
    $indexable_filter   = $has_primary_filter && ! $has_extra_filter;

    $title       = 'ちいかわ 最新話・全話一覧';
    $description = 'ちいかわの最新話をすぐ読める全話まとめページです。最新話から過去回まで一覧で探せます。';
    $headline    = $title;
    $lead        = 'ちいかわの最新話から過去回まで、連載順や登場キャラ、編ごとに探せる一覧ページです。気になる話をまとめて追いたいときに使えます。';
    $canonical   = chiikawa_episode_archive_current_url();
    $noindex     = false;

    if ( $char_name && ! $arc_name && ! $has_extra_filter ) {
        $title       = 'ちいかわ ' . $char_name . '登場回一覧';
        $description = $char_name . 'が登場するちいかわの話を一覧でまとめています。最新話から過去回まで、登場順に確認できます。';
        $headline    = $char_name . 'の登場回一覧';
        $lead        = $char_name . 'が登場する話をまとめて読める一覧です。登場回を見返したいときや、関連エピソードを続けて追いたいときに使えます。';
        $canonical   = chiikawa_episode_archive_current_url( [ 'character' => $char_slug ] );
    } elseif ( $arc_name && ! $char_name && ! $has_extra_filter ) {
        $title       = 'ちいかわ ' . $arc_label . '一覧';
        $description = 'ちいかわの' . $arc_label . 'を一覧でまとめています。関連する話を順番に追いやすいように整理しています。';
        $headline    = $arc_label . 'の話一覧';
        $lead        = $arc_label . 'にまとまるエピソードを一覧で追えるページです。前後の流れをまとめて確認したいときに役立ちます。';
        $canonical   = chiikawa_episode_archive_current_url( [ 'arc' => $arc_slug ] );
    } elseif ( $char_name || $arc_name || $tag_name || $year || $month || $paged > 1 || ( $sort && $sort !== 'desc' ) ) {
        $noindex   = true;
        $canonical = chiikawa_episode_archive_current_url();

        if ( $char_name ) {
            $headline = $char_name . 'で絞り込んだ話一覧';
            $lead     = $char_name . 'に関連する話を絞り込んだ一覧です。';
        } elseif ( $arc_name ) {
            $headline = $arc_name . 'で絞り込んだ話一覧';
            $lead     = $arc_name . 'に関連する話を絞り込んだ一覧です。';
        } elseif ( $tag_name ) {
            $headline = $tag_name . 'タグの話一覧';
            $lead     = $tag_name . 'の話を絞り込んだ一覧です。';
        }
    }

    return [
        'title'            => $title,
        'description'      => $description,
        'headline'         => $headline,
        'lead'             => $lead,
        'canonical'        => $canonical,
        'noindex'          => $noindex,
        'indexable_filter' => $indexable_filter,
        'character_name'   => $char_name,
        'arc_name'         => $arc_name,
        'tag_name'         => $tag_name,
    ];
}


/* ============================================================
   AFFINGER：タイトルタグ調整
   ============================================================ */
add_filter('wp_title_parts', function ($parts) {
    if (is_post_type_archive('chiikawa_episode')) {
        $context = chiikawa_episode_archive_context();
        return [ $context['title'] ];
    }

    if (is_singular('chiikawa_episode') && function_exists('chiikawa_episode_seo_title')) {
        return [chiikawa_episode_seo_title(), get_bloginfo('name')];
    }

    return $parts;
}, 20);

/* ============================================================
   ちいかわ話：個別ページSEOヘルパー
   ============================================================ */
function chiikawa_episode_get_terms( $post_id, $taxonomy ) {
    $terms = get_the_terms( $post_id, $taxonomy );
    if ( ! $terms || is_wp_error( $terms ) ) {
        return [];
    }
    return $terms;
}

function chiikawa_episode_term_names( $post_id, $taxonomy, $limit = 0 ) {
    $terms = chiikawa_episode_get_terms( $post_id, $taxonomy );
    if ( $limit > 0 ) {
        $terms = array_slice( $terms, 0, $limit );
    }
    return wp_list_pluck( $terms, 'name' );
}

function chiikawa_episode_format_date_jp( $date ) {
    if ( ! $date ) {
        return '';
    }

    $timestamp = strtotime( $date );
    if ( ! $timestamp ) {
        return $date;
    }

    return date_i18n( 'Y年n月j日', $timestamp );
}

function chiikawa_episode_plain_title( $post_id = null ) {
    if ( ! $post_id ) {
        $post_id = get_the_ID();
    }

    $title = trim( (string) get_the_title( $post_id ) );
    return chiikawa_episode_strip_number_from_title( $title );
}

function chiikawa_episode_strip_number_from_title( $title ) {
    $title = trim( (string) $title );
    if ( $title === '' ) {
        return '';
    }

    $patterns = [
        '/^\s*ちいかわ第[0-9０-９]+話[「『](.+)[」』]\s*$/u',
        '/^\s*第[0-9０-９]+話[「『](.+)[」』]\s*$/u',
        '/^\s*【\s*第[0-9０-９]+話\s*】\s*(.+)\s*$/u',
    ];

    foreach ( $patterns as $pattern ) {
        if ( preg_match( $pattern, $title, $matches ) ) {
            $title = trim( $matches[1] );
            break;
        }
    }

    $title = preg_replace( '/^\s*ちいかわ第[0-9０-９]+話\s*/u', '', $title );
    $title = preg_replace( '/^\s*第[0-9０-９]+話\s*/u', '', $title );

    $title = trim( $title );
    $title = preg_replace( '/\A(?:["\']|「|『)+/u', '', $title );
    $title = preg_replace( '/(?:["\']|」|』)+\z/u', '', $title );

    return trim( $title );
}

function chiikawa_episode_display_title( $post_id = null ) {
    if ( ! $post_id ) {
        $post_id = get_the_ID();
    }

    $title     = chiikawa_episode_plain_title( $post_id );
    $order_num = get_post_meta( $post_id, '_chiikawa_order_num', true );

    if ( $order_num && $title ) {
        return sprintf( 'ちいかわ第%s話「%s」', $order_num, $title );
    }

    if ( $order_num ) {
        return sprintf( 'ちいかわ第%s話', $order_num );
    }

    return $title ? sprintf( 'ちいかわ「%s」', $title ) : 'ちいかわエピソード';
}

function chiikawa_episode_seo_title( $post_id = null ) {
    if ( ! $post_id ) {
        $post_id = get_the_ID();
    }

    $chars = chiikawa_episode_term_names( $post_id, 'chiikawa_character', 2 );
    $suffix = '登場キャラ・元ポスト・前後話まとめ';

    if ( $chars ) {
        $suffix = implode( '・', $chars ) . '登場回まとめ';
    }

    return chiikawa_episode_display_title( $post_id ) . '｜' . $suffix;
}

function chiikawa_episode_meta_description( $post_id = null ) {
    if ( ! $post_id ) {
        $post_id = get_the_ID();
    }

    $display_title = chiikawa_episode_display_title( $post_id );
    $posted_date   = chiikawa_episode_format_date_jp( get_post_meta( $post_id, '_chiikawa_posted_date', true ) );
    $chars         = chiikawa_episode_term_names( $post_id, 'chiikawa_character', 4 );
    $arcs          = chiikawa_episode_term_names( $post_id, 'chiikawa_arc', 1 );

    $parts = [ $display_title . 'の情報まとめ。' ];

    if ( $posted_date ) {
        $parts[] = '投稿日は' . $posted_date . '。';
    }

    if ( $chars ) {
        $parts[] = '登場キャラは' . implode( '、', $chars ) . '。';
    }

    if ( $arcs ) {
        $parts[] = '関連する編は' . $arcs[0] . '。';
    }

    $parts[] = '元ポスト、前後のエピソード、関連する登場回を確認できます。';

    return wp_trim_words( implode( '', $parts ), 80, '' );
}

add_filter( 'pre_get_document_title', function ( $title ) {
    if ( is_post_type_archive( 'chiikawa_episode' ) ) {
        $context = chiikawa_episode_archive_context();
        return $context['title'] . ' - ' . get_bloginfo( 'name' );
    }

    if ( is_singular( 'chiikawa_episode' ) ) {
        return chiikawa_episode_seo_title() . ' - ' . get_bloginfo( 'name' );
    }

    return $title;
}, 20 );

add_filter( 'wp_title', function ( $title, $sep = '-' ) {
    if ( is_post_type_archive( 'chiikawa_episode' ) ) {
        $context = chiikawa_episode_archive_context();
        return $context['title'] . ' ' . $sep . ' ' . get_bloginfo( 'name' );
    }

    if ( is_singular( 'chiikawa_episode' ) ) {
        return chiikawa_episode_seo_title() . ' ' . $sep . ' ' . get_bloginfo( 'name' );
    }

    return $title;
}, 20, 2 );

add_filter( 'get_the_excerpt', function ( $excerpt, $post = null ) {
    $post_id = $post instanceof WP_Post ? $post->ID : get_the_ID();
    if ( get_post_type( $post_id ) === 'chiikawa_episode' && is_singular( 'chiikawa_episode' ) ) {
        return chiikawa_episode_meta_description( $post_id );
    }

    return $excerpt;
}, 20, 2 );

add_action( 'wp_head', function () {
    if ( ! is_singular( 'chiikawa_episode' ) ) {
        return;
    }

    $post_id     = get_the_ID();
    $title       = chiikawa_episode_seo_title( $post_id );
    $description = chiikawa_episode_meta_description( $post_id );
    $image       = get_the_post_thumbnail_url( $post_id, 'large' );

    if ( ! $image ) {
        $image = get_template_directory_uri() . '/images/no-img.png';
    }

    echo '<meta name="description" content="' . esc_attr( $description ) . '">' . "\n";
    echo '<meta property="og:title" content="' . esc_attr( $title ) . '">' . "\n";
    echo '<meta property="og:description" content="' . esc_attr( $description ) . '">' . "\n";
    echo '<meta property="og:url" content="' . esc_url( get_permalink( $post_id ) ) . '">' . "\n";
    echo '<meta name="twitter:title" content="' . esc_attr( $title ) . '">' . "\n";
    echo '<meta name="twitter:description" content="' . esc_attr( $description ) . '">' . "\n";
    echo '<meta name="twitter:image" content="' . esc_url( $image ) . '">' . "\n";
}, 1 );

add_action( 'wp_head', function() {
    if ( ! is_singular( 'chiikawa_episode' ) ) {
        return;
    }

    $post_id      = get_the_ID();
    $title        = chiikawa_episode_seo_title( $post_id );
    $description  = chiikawa_episode_meta_description( $post_id );
    $posted_date  = get_post_meta( $post_id, '_chiikawa_posted_date', true );
    $published    = $posted_date ? gmdate( 'c', strtotime( $posted_date ) ) : get_post_time( 'c', true, $post_id );
    $modified     = get_post_modified_time( 'c', true, $post_id );
    $characters   = chiikawa_episode_term_names( $post_id, 'chiikawa_character', 10 );
    $image        = get_the_post_thumbnail_url( $post_id, 'large' );
    $display_name = chiikawa_episode_display_title( $post_id );

    if ( ! $image ) {
        $image = get_template_directory_uri() . '/images/no-img.png';
    }

    $schema = [
        '@context' => 'https://schema.org',
        '@type' => 'Article',
        'headline' => $title,
        'name' => $display_name,
        'description' => $description,
        'url' => get_permalink( $post_id ),
        'datePublished' => $published,
        'dateModified' => $modified,
        'mainEntityOfPage' => get_permalink( $post_id ),
        'image' => [ $image ],
        'author' => [
            '@type' => 'Organization',
            'name' => get_bloginfo( 'name' ),
        ],
        'publisher' => [
            '@type' => 'Organization',
            'name' => get_bloginfo( 'name' ),
        ],
        'about' => $characters,
        'isPartOf' => [
            '@type' => 'CollectionPage',
            'name' => 'ちいかわ まとめ読み',
            'url' => get_post_type_archive_link( 'chiikawa_episode' ),
        ],
    ];

    echo '<script type="application/ld+json">' . wp_json_encode( $schema, JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES ) . '</script>' . "\n";
}, 5 );

add_action('wp_head', function () {
    if (!is_post_type_archive('chiikawa_episode')) {
        return;
    }

    $context = chiikawa_episode_archive_context();
    $description = $context['description'];
    $canonical = $context['canonical'];

    if ($canonical) {
        echo '<link rel="canonical" href="' . esc_url($canonical) . '">' . "\n";
    }

    echo '<meta property="og:title" content="' . esc_attr($context['title']) . '">' . "\n";
    echo '<meta name="description" content="' . esc_attr($description) . '">' . "\n";
    echo '<meta property="og:description" content="' . esc_attr($description) . '">' . "\n";
    echo '<meta property="og:url" content="' . esc_url($canonical) . '">' . "\n";
    echo '<meta property="og:type" content="website">' . "\n";
    echo '<meta name="twitter:title" content="' . esc_attr($context['title']) . '">' . "\n";
    echo '<meta name="twitter:description" content="' . esc_attr($description) . '">' . "\n";

    if ( $context['noindex'] ) {
        echo '<meta name="robots" content="noindex,follow">' . "\n";
    }
}, 1);

add_filter( 'wp_robots', function( $robots ) {
    if ( is_post_type_archive( 'chiikawa_episode' ) ) {
        $context = chiikawa_episode_archive_context();
        if ( $context['noindex'] ) {
            $robots['noindex'] = true;
            $robots['follow'] = true;
            unset( $robots['index'] );
        }
    }

    return $robots;
}, 20 );

add_filter( 'dynamic_sidebar_params', function( $params ) {
    $params[0]['before_title'] = '<h2 class="widgettitle">';
    $params[0]['after_title']  = '</h2>';
    return $params;
} );

add_action( 'after_setup_theme', function() {
    remove_action( 'wp_head', 'st_stmeta_robots_add_stmeta_robots_tag' );
}, 99 );
add_filter('wp_robots', 'chiikawa_biyori_comment_page_robots');
function chiikawa_biyori_comment_page_robots($robots) {
	if (is_admin()) {
		return $robots;
	}

	if (is_singular() && get_query_var('cpage')) {
		$robots['noindex'] = true;
		$robots['follow'] = true;
		$robots['max-image-preview'] = 'large';
		unset($robots['index']);
	}

	return $robots;
}
