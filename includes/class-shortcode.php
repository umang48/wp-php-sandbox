<?php
/**
 * Shortcode handler class for WP PHP Sandbox
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class WP_PHP_Sandbox_Shortcode {

    /**
     * Instance of this class
     */
    private static $instance = null;

    /**
     * Get instance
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
        add_action('init', array($this, 'register_shortcodes'));
    }

    /**
     * Register shortcodes
     */
    public function register_shortcodes() {
        add_shortcode('php_sandbox', array($this, 'handle_php_sandbox'));
        add_shortcode('php_code', array($this, 'handle_php_code'));
        add_shortcode('php_execute', array($this, 'handle_php_execute'));
    }

    /**
     * Handle [php_sandbox] shortcode
     */
    public function handle_php_sandbox($atts, $content = '') {
        return $this->process_shortcode($atts, $content, 'php_sandbox');
    }

    /**
     * Handle [php_code] shortcode
     */
    public function handle_php_code($atts, $content = '') {
        return $this->process_shortcode($atts, $content, 'php_code');
    }

    /**
     * Handle [php_execute] shortcode
     */
    public function handle_php_execute($atts, $content = '') {
        return $this->process_shortcode($atts, $content, 'php_execute');
    }

    /**
     * Process shortcode
     */
    private function process_shortcode($atts, $content, $shortcode_name) {
        // Parse attributes
        $atts = shortcode_atts(array(
            'code' => '',
            'show_code' => 'false',
            'show_result' => 'true',
            'nonce' => '',
            'args' => '',
            'theme' => 'default',
            'highlight' => 'true'
        ), $atts, $shortcode_name);

        // Get code from content if not in attributes
        if (empty($atts['code']) && !empty($content)) {
            $atts['code'] = $content;
        }

        if (empty($atts['code'])) {
            return '<div class="wp-php-sandbox-error">' . __('No PHP code provided.', 'wp-php-sandbox') . '</div>';
        }

        // Check permissions
        if (!WP_PHP_Sandbox_Security::user_can_execute()) {
            return '<div class="wp-php-sandbox-error">' . __('You do not have permission to execute PHP code.', 'wp-php-sandbox') . '</div>';
        }

        // Verify nonce if provided
        if (!empty($atts['nonce']) && !WP_PHP_Sandbox_Security::verify_nonce($atts['nonce'])) {
            return '<div class="wp-php-sandbox-error">' . __('Security verification failed.', 'wp-php-sandbox') . '</div>';
        }

        // Parse arguments
        $args = array();
        if (!empty($atts['args'])) {
            parse_str($atts['args'], $args);
        }

        // Execute code
        $executor = WP_PHP_Sandbox_Executor::get_instance();
        $result = $executor->execute($atts['code'], $args);

        // Generate output
        return $this->generate_output($atts, $result);
    }

    /**
     * Generate shortcode output
     */
    private function generate_output($atts, $result) {
        $output = '';
        $show_code = filter_var($atts['show_code'], FILTER_VALIDATE_BOOLEAN);
        $show_result = filter_var($atts['show_result'], FILTER_VALIDATE_BOOLEAN);
        $highlight = filter_var($atts['highlight'], FILTER_VALIDATE_BOOLEAN);
        $theme = sanitize_text_field($atts['theme']);

        $output .= '<div class="wp-php-sandbox-container theme-' . esc_attr($theme) . '">';

        // Show code if requested
        if ($show_code) {
            $output .= '<div class="wp-php-sandbox-code">';
            $output .= '<h4>' . __('PHP Code:', 'wp-php-sandbox') . '</h4>';

            if ($highlight) {
                $output .= '<pre class="wp-php-sandbox-highlight"><code class="language-php">';
                $output .= esc_html('<?php\n' . $atts['code']);
                $output .= '</code></pre>';
            } else {
                $output .= '<pre><code>' . esc_html($atts['code']) . '</code></pre>';
            }

            $output .= '</div>';
        }

        // Show result if requested
        if ($show_result) {
            $output .= '<div class="wp-php-sandbox-result">';
            $output .= '<h4>' . __('Result:', 'wp-php-sandbox') . '</h4>';

            if (is_wp_error($result)) {
                $output .= '<div class="wp-php-sandbox-error">';
                $output .= '<strong>' . __('Error:', 'wp-php-sandbox') . '</strong> ';
                $output .= esc_html($result->get_error_message());
                $output .= '</div>';
            } else {
                $output .= '<div class="wp-php-sandbox-success">';

                if (is_string($result)) {
                    $output .= '<pre>' . esc_html($result) . '</pre>';
                } else {
                    $output .= '<pre>' . esc_html(print_r($result, true)) . '</pre>';
                }

                $output .= '</div>';
            }

            $output .= '</div>';
        }

        $output .= '</div>';

        // Add CSS if not already added
        $this->enqueue_styles();

        return $output;
    }

    /**
     * Enqueue styles
     */
    private function enqueue_styles() {
        static $styles_enqueued = false;

        if (!$styles_enqueued) {
            wp_add_inline_style('wp-admin', $this->get_inline_css());
            $styles_enqueued = true;
        }
    }

    /**
     * Get inline CSS
     */
    private function get_inline_css() {
        return '
            .wp-php-sandbox-container {
                border: 1px solid #ddd;
                border-radius: 4px;
                margin: 20px 0;
                background: #f9f9f9;
            }

            .wp-php-sandbox-code, .wp-php-sandbox-result {
                padding: 15px;
            }

            .wp-php-sandbox-code {
                border-bottom: 1px solid #ddd;
                background: #fff;
            }

            .wp-php-sandbox-code h4, .wp-php-sandbox-result h4 {
                margin: 0 0 10px 0;
                color: #333;
            }

            .wp-php-sandbox-code pre, .wp-php-sandbox-result pre {
                background: #f8f8f8;
                border: 1px solid #e1e1e1;
                border-radius: 3px;
                padding: 10px;
                overflow-x: auto;
                margin: 0;
                font-family: monospace;
                font-size: 13px;
                line-height: 1.4;
            }

            .wp-php-sandbox-error {
                background: #ffeaea;
                border: 1px solid #ff6b6b;
                color: #d63638;
                padding: 10px;
                border-radius: 3px;
                margin: 10px 0;
            }

            .wp-php-sandbox-success {
                background: #f0f8f0;
                border: 1px solid #4caf50;
                padding: 10px;
                border-radius: 3px;
            }

            .wp-php-sandbox-container.theme-dark {
                background: #2d2d2d;
                border-color: #444;
                color: #fff;
            }

            .wp-php-sandbox-container.theme-dark .wp-php-sandbox-code {
                background: #1e1e1e;
                border-color: #444;
            }

            .wp-php-sandbox-container.theme-dark pre {
                background: #1e1e1e;
                border-color: #444;
                color: #fff;
            }
        ';
    }
}
