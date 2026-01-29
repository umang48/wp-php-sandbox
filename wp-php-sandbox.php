<?php
/**
 * Plugin Name: PHP Sandbox (with Shortcodes)
 * Plugin URI: https://phptutorialpoints.in/
 * Description: A secure PHP sandbox plugin for WordPress that allows execution of PHP code through shortcodes with proper security measures, user capability checks, and nonce verification.
 * Version: 1.0.0
 * Author: Umang Prajapati
 * License: GPL v2 or later
 * License URI: https://www.gnu.org/licenses/gpl-2.0.html
 * Text Domain: php-sandbox-with-shortcodes
 * Domain Path: /languages
 * Requires at least: 5.0
 * Tested up to: 6.3
 * Requires PHP: 7.4
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

// Define plugin constants
define('WP_PHP_SANDBOX_VERSION', '1.0.0');
define('WP_PHP_SANDBOX_PLUGIN_DIR', plugin_dir_path(__FILE__));
define('WP_PHP_SANDBOX_PLUGIN_URL', plugin_dir_url(__FILE__));
define('WP_PHP_SANDBOX_PLUGIN_FILE', __FILE__);

// Main plugin class
class WP_PHP_Sandbox {

    /**
     * Instance of this class
     */
    private static $instance = null;

    /**
     * Get instance of this class
     */
    public static function get_instance() {
        if (null === self::$instance) {
            self::$instance = new self();
        }
        return self::$instance;
    }

    /**
     * Constructor
     */
    private function __construct() {
        add_action('plugins_loaded', array($this, 'init'));
    }

    /**
     * Initialize plugin
     */
    public function init() {

        // Include required files
        $this->includes();

        // Initialize components
        $this->init_components();

        // Register activation/deactivation hooks
        register_activation_hook(__FILE__, array($this, 'activate'));
        register_deactivation_hook(__FILE__, array($this, 'deactivate'));
    }

    /**
     * Include required files
     */
    private function includes() {
        require_once WP_PHP_SANDBOX_PLUGIN_DIR . 'includes/class-security.php';
        require_once WP_PHP_SANDBOX_PLUGIN_DIR . 'includes/class-sandbox.php';
        require_once WP_PHP_SANDBOX_PLUGIN_DIR . 'includes/class-shortcode.php';
        require_once WP_PHP_SANDBOX_PLUGIN_DIR . 'includes/class-admin.php';
    }

    /**
     * Initialize components
     */
    private function init_components() {
        // Initialize admin interface
        if (is_admin()) {
            WP_PHP_Sandbox_Admin::get_instance();
        }

        // Initialize shortcode handler
        WP_PHP_Sandbox_Shortcode::get_instance();
    }

    /**
     * Plugin activation
     */
    public function activate() {
        // Create default options
        add_option('wp_php_sandbox_allowed_functions', array(
            'echo', 'print', 'var_dump', 'print_r', 'strlen', 'substr',
            'str_replace', 'array_merge', 'count', 'in_array', 'date',
            'time', 'rand', 'mt_rand', 'abs', 'round', 'ceil', 'floor'
        ));
        add_option('wp_php_sandbox_execution_timeout', 5);
        add_option('wp_php_sandbox_memory_limit', '32M');
        add_option('wp_php_sandbox_required_capability', 'edit_posts');
        add_option('wp_php_sandbox_enable_logging', true);
    }

    /**
     * Plugin deactivation
     */
    public function deactivate() {
        // Clean up if needed
    }
}

// Initialize the plugin
WP_PHP_Sandbox::get_instance();
