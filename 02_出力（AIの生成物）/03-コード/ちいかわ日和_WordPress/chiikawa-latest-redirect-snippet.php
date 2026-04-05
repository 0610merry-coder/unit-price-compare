<?php
/**
 * Chiikawa latest episode redirect snippet
 *
 * Paste into one of:
 * - child theme functions.php
 * - Code Snippets
 * - a small mu-plugin
 *
 * Expected URL:
 * - /episodes/latest/
 *
 * Behavior:
 * - 302 redirect to the latest chiikawa_episode post
 * - fallback to the archive if no post is found
 */

if (!function_exists('chiikawa_get_episode_archive_base')) {
    function chiikawa_get_episode_archive_base() {
        $post_type_object = get_post_type_object('chiikawa_episode');

        if (!$post_type_object) {
            return 'episodes';
        }

        if (!empty($post_type_object->has_archive) && is_string($post_type_object->has_archive)) {
            return trim($post_type_object->has_archive, '/');
        }

        if (!empty($post_type_object->rewrite['slug'])) {
            return trim($post_type_object->rewrite['slug'], '/');
        }

        return 'episodes';
    }
}

if (!function_exists('chiikawa_register_latest_episode_rewrite')) {
    function chiikawa_register_latest_episode_rewrite() {
        $archive_base = chiikawa_get_episode_archive_base();

        add_rewrite_rule(
            '^' . preg_quote($archive_base, '/') . '/latest/?$',
            'index.php?chiikawa_latest_episode=1',
            'top'
        );
    }
}
add_action('init', 'chiikawa_register_latest_episode_rewrite', 20);

if (!function_exists('chiikawa_register_latest_episode_query_var')) {
    function chiikawa_register_latest_episode_query_var($vars) {
        $vars[] = 'chiikawa_latest_episode';
        return $vars;
    }
}
add_filter('query_vars', 'chiikawa_register_latest_episode_query_var');

if (!function_exists('chiikawa_get_latest_episode_post')) {
    function chiikawa_get_latest_episode_post() {
        $posts = get_posts([
            'post_type'              => 'chiikawa_episode',
            'post_status'            => 'publish',
            'posts_per_page'         => 1,
            'meta_key'               => '_chiikawa_order_num',
            'orderby'                => 'meta_value_num',
            'order'                  => 'DESC',
            'ignore_sticky_posts'    => true,
            'no_found_rows'          => true,
            'update_post_meta_cache' => false,
            'update_post_term_cache' => false,
            'meta_query'             => [
                [
                    'key'     => '_chiikawa_order_num',
                    'compare' => 'EXISTS',
                ],
            ],
        ]);

        if (empty($posts)) {
            return null;
        }

        return $posts[0];
    }
}

if (!function_exists('chiikawa_redirect_latest_episode')) {
    function chiikawa_redirect_latest_episode() {
        if (is_admin() || !get_query_var('chiikawa_latest_episode')) {
            return;
        }

        $latest_post = chiikawa_get_latest_episode_post();

        if ($latest_post instanceof WP_Post) {
            wp_safe_redirect(get_permalink($latest_post->ID), 302);
            exit;
        }

        $archive_url = get_post_type_archive_link('chiikawa_episode');

        if (!$archive_url) {
            $archive_url = home_url('/' . chiikawa_get_episode_archive_base() . '/');
        }

        wp_safe_redirect($archive_url, 302);
        exit;
    }
}
add_action('template_redirect', 'chiikawa_redirect_latest_episode');

if (!function_exists('chiikawa_flush_latest_episode_rewrite')) {
    function chiikawa_flush_latest_episode_rewrite() {
        chiikawa_register_latest_episode_rewrite();
        flush_rewrite_rules();
    }
}
add_action('after_switch_theme', 'chiikawa_flush_latest_episode_rewrite');
