<?php
/* ============================================================
   【一時処理】ちいかわ話タイトル 単体更新＆確認
   例:
   https://chiikawa-biyori.com/?chiikawa_fix_title=1&tweet_id=2034976930823647446&title=%E3%81%9F%E3%81%93
   完了後このブロックを削除すること
   ============================================================ */
add_action( 'init', function() {
    if ( ! isset( $_GET['chiikawa_fix_title'] ) || $_GET['chiikawa_fix_title'] !== '1' ) {
        return;
    }
    if ( ! current_user_can( 'manage_options' ) ) {
        wp_die( '権限がありません' );
    }

    $tweet_id = isset( $_GET['tweet_id'] ) ? sanitize_text_field( wp_unslash( $_GET['tweet_id'] ) ) : '';
    $title    = isset( $_GET['title'] ) ? sanitize_text_field( wp_unslash( $_GET['title'] ) ) : '';

    if ( $tweet_id === '' ) {
        wp_die( 'tweet_id を指定してください' );
    }
    if ( $title === '' ) {
        wp_die( 'title を指定してください' );
    }

    $posts = get_posts( [
        'post_type'      => 'chiikawa_episode',
        'posts_per_page' => 1,
        'meta_query'     => [
            [
                'key'   => '_chiikawa_tweet_id',
                'value' => $tweet_id,
            ],
        ],
    ] );

    if ( empty( $posts ) ) {
        wp_die( '該当投稿が見つかりませんでした' );
    }

    global $wpdb;

    $post_id = (int) $posts[0]->ID;
    $before  = (string) get_post_field( 'post_title', $post_id );

    $result = $wpdb->update(
        $wpdb->posts,
        [ 'post_title' => $title ],
        [ 'ID' => $post_id ],
        [ '%s' ],
        [ '%d' ]
    );

    clean_post_cache( $post_id );
    wp_cache_flush();

    $after = (string) get_post_field( 'post_title', $post_id );

    echo '<pre>';
    echo 'post_id=' . esc_html( (string) $post_id ) . "\n";
    echo 'tweet_id=' . esc_html( $tweet_id ) . "\n";
    echo 'before=' . esc_html( $before ) . "\n";
    echo 'after=' . esc_html( $after ) . "\n";
    echo 'wpdb_result=' . esc_html( var_export( $result, true ) ) . "\n";
    echo 'wpdb_error=' . esc_html( (string) $wpdb->last_error ) . "\n";
    echo '</pre>';
    exit;
} );
