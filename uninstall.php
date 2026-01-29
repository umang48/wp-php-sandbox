<?php
/**
 * Uninstall script for WP PHP Sandbox
 */

// If uninstall not called from WordPress, then exit
if (!defined('WP_UNINSTALL_PLUGIN')) {
    exit;
}

// Remove plugin options
delete_option('wp_php_sandbox_allowed_functions');
delete_option('wp_php_sandbox_execution_timeout');
delete_option('wp_php_sandbox_memory_limit');
delete_option('wp_php_sandbox_required_capability');
delete_option('wp_php_sandbox_enable_logging');
delete_option('wp_php_sandbox_execution_logs');

// Remove any transients
delete_transient('wp_php_sandbox_cache');

// For multisite installations
if (is_multisite()) {
    $blog_ids = get_sites(array('fields' => 'ids'));

    foreach ($blog_ids as $blog_id) {
        switch_to_blog($blog_id);

        delete_option('wp_php_sandbox_allowed_functions');
        delete_option('wp_php_sandbox_execution_timeout');
        delete_option('wp_php_sandbox_memory_limit');
        delete_option('wp_php_sandbox_required_capability');
        delete_option('wp_php_sandbox_enable_logging');
        delete_option('wp_php_sandbox_execution_logs');
        delete_transient('wp_php_sandbox_cache');

        restore_current_blog();
    }
}
