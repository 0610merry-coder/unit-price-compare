<?php
/* ============================================================
   【一時処理】ちいかわ話 一括更新
   実行URL: https://chiikawa-biyori.com/?chiikawa_update=1&offset=0
   完了後このブロックを削除すること
   ============================================================ */
add_action( 'init', function() {
    if ( ! isset( $_GET['chiikawa_update'] ) || $_GET['chiikawa_update'] !== '1' ) {
        return;
    }
    if ( ! current_user_can( 'manage_options' ) ) {
        wp_die( '権限がありません' );
    }

    $csv = get_stylesheet_directory() . '/chiikawa_update.csv';
    if ( ! file_exists( $csv ) ) {
        wp_die( 'CSVファイルが見つかりません: ' . $csv );
    }

    $offset = isset( $_GET['offset'] ) ? intval( $_GET['offset'] ) : 0;
    $limit  = 20; // 504対策で20件
    $handle = fopen( $csv, 'r' );
    $header = fgetcsv( $handle );

    $current = 0;
    while ( $current < $offset && fgetcsv( $handle ) !== false ) {
        $current++;
    }

    $updated = 0;
    $not_found = 0;
    $processed = 0;

    while ( $processed < $limit && ( $row = fgetcsv( $handle ) ) !== false ) {
        list( $tweet_id, $title, $arc, $chars, $tags, $anime_ep ) = $row;
        $processed++;
        if ( empty( $tweet_id ) ) {
            continue;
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
            $not_found++;
            continue;
        }

        $post_id = $posts[0]->ID;

        // タイトル更新は wp_update_post() の副作用回避のため直接DB更新。
        if ( ! empty( $title ) ) {
            global $wpdb;
            $wpdb->update(
                $wpdb->posts,
                [ 'post_title' => $title ],
                [ 'ID' => $post_id ],
                [ '%s' ],
                [ '%d' ]
            );
        }

        if ( ! empty( $anime_ep ) ) {
            update_post_meta( $post_id, '_chiikawa_anime_ep', intval( $anime_ep ) );
        }

        if ( ! empty( $arc ) ) {
            $term = get_term_by( 'name', trim( $arc ), 'chiikawa_arc' );
            if ( $term ) {
                wp_set_object_terms( $post_id, intval( $term->term_id ), 'chiikawa_arc' );
            }
        }

        if ( ! empty( $chars ) ) {
            $ids = [];
            foreach ( array_map( 'trim', explode( ',', $chars ) ) as $name ) {
                $term = get_term_by( 'name', $name, 'chiikawa_character' );
                if ( $term ) {
                    $ids[] = intval( $term->term_id );
                }
            }
            if ( $ids ) {
                wp_set_object_terms( $post_id, $ids, 'chiikawa_character' );
            }
        }

        if ( ! empty( $tags ) ) {
            $ids = [];
            foreach ( array_map( 'trim', explode( ',', $tags ) ) as $name ) {
                $term = get_term_by( 'name', $name, 'chiikawa_tag' );
                if ( $term ) {
                    $ids[] = intval( $term->term_id );
                }
            }
            if ( $ids ) {
                wp_set_object_terms( $post_id, $ids, 'chiikawa_tag' );
            }
        }

        // 直接DB更新した post_title を一覧側へ確実に反映させる。
        clean_post_cache( $post_id );
        $updated++;
    }

    $next_offset = $offset + $processed;
    $has_next    = ( fgetcsv( $handle ) !== false );
    fclose( $handle );

    $next_url = home_url( "/?chiikawa_update=1&offset={$next_offset}" );

    echo "offset={$offset}～{$next_offset}: 更新={$updated}件 / 未マッチ={$not_found}件<br>";
    if ( $has_next ) {
        echo "<a href='{$next_url}'>次の{$limit}件 →</a>";
        echo "<script>setTimeout(function(){ location.href='{$next_url}'; }, 1500);</script>";
    } else {
        echo '<strong>✅ 完了！</strong>';
    }
    exit;
} );
