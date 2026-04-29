<?php
/* ============================================================
   【一時処理】ちいかわ一覧デバッグ
   例:
   https://chiikawa-biyori.com/?chiikawa_archive_debug=1
   完了後このブロックを削除すること
   ============================================================ */
add_action( 'init', function() {
    if ( ! isset( $_GET['chiikawa_archive_debug'] ) || $_GET['chiikawa_archive_debug'] !== '1' ) {
        return;
    }
    if ( ! current_user_can( 'manage_options' ) ) {
        wp_die( '権限がありません' );
    }

    $query = new WP_Query( [
        'post_type'      => 'chiikawa_episode',
        'posts_per_page' => 15,
        'meta_key'       => '_chiikawa_order_num',
        'orderby'        => 'meta_value_num',
        'order'          => 'DESC',
    ] );

    echo '<pre>';
    echo "found_posts=" . esc_html( (string) $query->found_posts ) . "\n\n";

    if ( $query->have_posts() ) {
        while ( $query->have_posts() ) {
            $query->the_post();
            $post_id    = get_the_ID();
            $order_num  = get_post_meta( $post_id, '_chiikawa_order_num', true );
            $tweet_id   = get_post_meta( $post_id, '_chiikawa_tweet_id', true );
            $raw_title  = (string) get_post_field( 'post_title', $post_id );
            $plain      = function_exists( 'chiikawa_episode_plain_title' )
                ? chiikawa_episode_plain_title( $post_id )
                : $raw_title;

            echo 'post_id=' . esc_html( (string) $post_id ) . "\n";
            echo 'order_num=' . esc_html( (string) $order_num ) . "\n";
            echo 'tweet_id=' . esc_html( (string) $tweet_id ) . "\n";
            echo 'raw_title=' . esc_html( $raw_title ) . "\n";
            echo 'plain_title=' . esc_html( $plain ) . "\n";
            echo 'permalink=' . esc_html( get_permalink( $post_id ) ) . "\n";
            echo "-----\n";
        }
        wp_reset_postdata();
    }

    global $wpdb;
    $duplicates = $wpdb->get_results(
        "
        SELECT pm.meta_value AS order_num, COUNT(*) AS cnt
        FROM {$wpdb->postmeta} pm
        INNER JOIN {$wpdb->posts} p ON p.ID = pm.post_id
        WHERE pm.meta_key = '_chiikawa_order_num'
          AND p.post_type = 'chiikawa_episode'
          AND p.post_status = 'publish'
        GROUP BY pm.meta_value
        HAVING COUNT(*) > 1
        ORDER BY CAST(pm.meta_value AS UNSIGNED) DESC
        LIMIT 20
        "
    );

    echo "\n";
    echo "duplicate_order_nums=" . esc_html( (string) count( $duplicates ) ) . "\n";
    foreach ( $duplicates as $row ) {
        echo 'order_num=' . esc_html( (string) $row->order_num ) . ' count=' . esc_html( (string) $row->cnt ) . "\n";
    }
    echo '</pre>';
    exit;
} );
