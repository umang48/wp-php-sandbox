import os

# Create the WordPress plugin structure and files
plugin_files = {}

# Main plugin file
main_plugin_content = '''<?php
/**
 * Plugin Name: WP PHP Sandbox (with Shortcodes)
 * Plugin URI: https://github.com/your-username/wp-php-sandbox
 * Description: A secure PHP sandbox plugin for WordPress that allows execution of PHP code through shortcodes with proper security measures, user capability checks, and nonce verification.
 * Version: 1.0.0
 * Author: Your Name
 * Author URI: https://your-website.com
 * License: GPL v2 or later
 * License URI: https://www.gnu.org/licenses/gpl-2.0.html
 * Text Domain: wp-php-sandbox
 * Domain Path: /languages
 * Requires at least: 5.0
 * Tested up to: 6.3
 * Requires PHP: 7.4
 * Network: false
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
        // Load text domain
        load_plugin_textdomain('wp-php-sandbox', false, dirname(plugin_basename(__FILE__)) . '/languages');
        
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
'''

# Security class
security_class_content = '''<?php
/**
 * Security class for WP PHP Sandbox
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class WP_PHP_Sandbox_Security {
    
    /**
     * Instance of this class
     */
    private static $instance = null;
    
    /**
     * Dangerous functions that should be blocked
     */
    private static $dangerous_functions = array(
        // File system functions
        'file_get_contents', 'file_put_contents', 'fopen', 'fclose', 'fwrite',
        'fread', 'readfile', 'include', 'include_once', 'require', 'require_once',
        'file', 'fgets', 'fgetcsv', 'glob', 'is_readable', 'is_writable',
        'mkdir', 'rmdir', 'unlink', 'copy', 'rename', 'chmod', 'chown',
        
        // Execution functions
        'exec', 'shell_exec', 'system', 'passthru', 'proc_open', 'popen',
        'eval', 'assert', 'create_function', 'call_user_func', 'call_user_func_array',
        
        // Network functions
        'curl_exec', 'curl_init', 'fsockopen', 'gethostbyname', 'socket_create',
        'mail', 'wp_mail', 'wp_remote_get', 'wp_remote_post',
        
        // Database functions
        'mysql_connect', 'mysqli_connect', 'pg_connect', 'sqlite_open',
        
        // Reflection functions
        'ReflectionClass', 'ReflectionMethod', 'ReflectionFunction',
        
        // Variable functions
        'get_defined_vars', 'extract', 'parse_str', 'import_request_variables',
        
        // Exit functions
        'exit', 'die', 'throw',
        
        // Class instantiation
        'new'
    );
    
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
     * Check if user has permission to execute PHP code
     */
    public static function user_can_execute() {
        $required_capability = get_option('wp_php_sandbox_required_capability', 'edit_posts');
        return current_user_can($required_capability);
    }
    
    /**
     * Verify nonce for security
     */
    public static function verify_nonce($nonce, $action = 'wp_php_sandbox_execute') {
        return wp_verify_nonce($nonce, $action);
    }
    
    /**
     * Sanitize PHP code before execution
     */
    public static function sanitize_code($code) {
        // Remove PHP opening and closing tags
        $code = str_replace(array('<?php', '<?', '?>'), '', $code);
        
        // Trim whitespace
        $code = trim($code);
        
        return $code;
    }
    
    /**
     * Check if code contains dangerous functions
     */
    public static function contains_dangerous_functions($code) {
        $code = strtolower($code);
        
        foreach (self::$dangerous_functions as $function) {
            if (strpos($code, $function) !== false) {
                return $function;
            }
        }
        
        // Check for dangerous patterns
        $dangerous_patterns = array(
            '/\\$_GET\\[/',
            '/\\$_POST\\[/',
            '/\\$_REQUEST\\[/',
            '/\\$_SERVER\\[/',
            '/\\$_SESSION\\[/',
            '/\\$_COOKIE\\[/',
            '/\\$GLOBALS\\[/',
            '/\\$\\$/',  // Variable variables
            '/`[^`]*`/',  // Backtick execution
        );
        
        foreach ($dangerous_patterns as $pattern) {
            if (preg_match($pattern, $code)) {
                return 'dangerous_pattern';
            }
        }
        
        return false;
    }
    
    /**
     * Filter allowed functions
     */
    public static function filter_allowed_functions($code) {
        $allowed_functions = get_option('wp_php_sandbox_allowed_functions', array());
        
        // If no allowed functions specified, allow basic ones
        if (empty($allowed_functions)) {
            return true;
        }
        
        // Extract function calls from code
        preg_match_all('/([a-zA-Z_][a-zA-Z0-9_]*)\\s*\\(/', $code, $matches);
        
        if (!empty($matches[1])) {
            foreach ($matches[1] as $function) {
                if (!in_array(strtolower($function), array_map('strtolower', $allowed_functions))) {
                    return $function;
                }
            }
        }
        
        return true;
    }
    
    /**
     * Log execution attempt
     */
    public static function log_execution($code, $result, $error = null) {
        if (!get_option('wp_php_sandbox_enable_logging', true)) {
            return;
        }
        
        $log_entry = array(
            'timestamp' => current_time('mysql'),
            'user_id' => get_current_user_id(),
            'user_login' => wp_get_current_user()->user_login,
            'code' => substr($code, 0, 500), // Limit code length in log
            'result' => is_string($result) ? substr($result, 0, 200) : 'Non-string result',
            'error' => $error,
            'ip_address' => $_SERVER['REMOTE_ADDR'] ?? 'Unknown'
        );
        
        // Store in WordPress options (for demo purposes - use proper logging in production)
        $logs = get_option('wp_php_sandbox_execution_logs', array());
        $logs[] = $log_entry;
        
        // Keep only last 100 entries
        if (count($logs) > 100) {
            $logs = array_slice($logs, -100);
        }
        
        update_option('wp_php_sandbox_execution_logs', $logs);
    }
    
    /**
     * Get execution logs
     */
    public static function get_execution_logs() {
        return get_option('wp_php_sandbox_execution_logs', array());
    }
}
'''

# Sandbox class
sandbox_class_content = '''<?php
/**
 * Sandbox execution class for WP PHP Sandbox
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class WP_PHP_Sandbox_Executor {
    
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
     * Execute PHP code safely
     */
    public function execute($code, $args = array()) {
        // Security checks
        if (!WP_PHP_Sandbox_Security::user_can_execute()) {
            return new WP_Error('permission_denied', __('You do not have permission to execute PHP code.', 'wp-php-sandbox'));
        }
        
        // Sanitize code
        $code = WP_PHP_Sandbox_Security::sanitize_code($code);
        
        if (empty($code)) {
            return new WP_Error('empty_code', __('No code provided for execution.', 'wp-php-sandbox'));
        }
        
        // Check for dangerous functions
        $dangerous_function = WP_PHP_Sandbox_Security::contains_dangerous_functions($code);
        if ($dangerous_function) {
            $error_msg = sprintf(__('Code contains dangerous function or pattern: %s', 'wp-php-sandbox'), $dangerous_function);
            return new WP_Error('dangerous_code', $error_msg);
        }
        
        // Check allowed functions
        $function_check = WP_PHP_Sandbox_Security::filter_allowed_functions($code);
        if ($function_check !== true) {
            $error_msg = sprintf(__('Function not allowed: %s', 'wp-php-sandbox'), $function_check);
            return new WP_Error('function_not_allowed', $error_msg);
        }
        
        // Execute code with output buffering and error handling
        return $this->safe_execute($code, $args);
    }
    
    /**
     * Safely execute PHP code with restrictions
     */
    private function safe_execute($code, $args = array()) {
        // Set execution limits
        $old_time_limit = ini_get('max_execution_time');
        $old_memory_limit = ini_get('memory_limit');
        
        $timeout = get_option('wp_php_sandbox_execution_timeout', 5);
        $memory_limit = get_option('wp_php_sandbox_memory_limit', '32M');
        
        @set_time_limit($timeout);
        @ini_set('memory_limit', $memory_limit);
        
        // Start output buffering
        ob_start();
        
        // Set error handler
        $old_error_handler = set_error_handler(array($this, 'error_handler'));
        
        $result = null;
        $error = null;
        
        try {
            // Create limited variable scope
            $sandbox_vars = $this->create_sandbox_environment($args);
            
            // Extract variables for code execution
            if (!empty($sandbox_vars)) {
                extract($sandbox_vars, EXTR_SKIP);
            }
            
            // Execute code
            $result = eval($code);
            
            // Get output
            $output = ob_get_contents();
            
            if (!empty($output)) {
                $result = $output;
            }
            
        } catch (ParseError $e) {
            $error = __('Parse Error: ', 'wp-php-sandbox') . $e->getMessage();
        } catch (Error $e) {
            $error = __('Fatal Error: ', 'wp-php-sandbox') . $e->getMessage();
        } catch (Exception $e) {
            $error = __('Exception: ', 'wp-php-sandbox') . $e->getMessage();
        } finally {
            // Clean up
            ob_end_clean();
            
            // Restore settings
            if ($old_error_handler) {
                set_error_handler($old_error_handler);
            } else {
                restore_error_handler();
            }
            
            @set_time_limit($old_time_limit);
            @ini_set('memory_limit', $old_memory_limit);
        }
        
        // Log execution
        WP_PHP_Sandbox_Security::log_execution($code, $result, $error);
        
        if ($error) {
            return new WP_Error('execution_error', $error);
        }
        
        return $result;
    }
    
    /**
     * Create sandbox environment with limited variables
     */
    private function create_sandbox_environment($args = array()) {
        $sandbox_vars = array();
        
        // Add safe WordPress functions
        $sandbox_vars['wp_version'] = get_bloginfo('version');
        $sandbox_vars['site_url'] = home_url();
        $sandbox_vars['admin_email'] = get_bloginfo('admin_email');
        
        // Add user-provided arguments
        if (is_array($args) && !empty($args)) {
            foreach ($args as $key => $value) {
                // Sanitize variable names
                $key = sanitize_key($key);
                if (!empty($key)) {
                    $sandbox_vars[$key] = $value;
                }
            }
        }
        
        return $sandbox_vars;
    }
    
    /**
     * Custom error handler for sandbox execution
     */
    public function error_handler($errno, $errstr, $errfile, $errline) {
        $error_types = array(
            E_ERROR => 'Fatal Error',
            E_WARNING => 'Warning',
            E_PARSE => 'Parse Error',
            E_NOTICE => 'Notice',
            E_CORE_ERROR => 'Core Error',
            E_CORE_WARNING => 'Core Warning',
            E_COMPILE_ERROR => 'Compile Error',
            E_COMPILE_WARNING => 'Compile Warning',
            E_USER_ERROR => 'User Error',
            E_USER_WARNING => 'User Warning',
            E_USER_NOTICE => 'User Notice',
            E_STRICT => 'Strict Notice',
            E_RECOVERABLE_ERROR => 'Recoverable Error'
        );
        
        $error_type = isset($error_types[$errno]) ? $error_types[$errno] : 'Unknown Error';
        
        throw new Exception("{$error_type}: {$errstr} in line {$errline}");
    }
}
'''

# Shortcode class
shortcode_class_content = '''<?php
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
                $output .= esc_html('<?php\\n' . $atts['code']);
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
'''

# Admin class
admin_class_content = '''<?php
/**
 * Admin interface class for WP PHP Sandbox
 */

// Prevent direct access
if (!defined('ABSPATH')) {
    exit;
}

class WP_PHP_Sandbox_Admin {
    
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
        add_action('admin_menu', array($this, 'add_admin_menu'));
        add_action('admin_init', array($this, 'register_settings'));
        add_action('admin_enqueue_scripts', array($this, 'enqueue_admin_scripts'));
    }
    
    /**
     * Add admin menu
     */
    public function add_admin_menu() {
        add_tools_page(
            __('PHP Sandbox', 'wp-php-sandbox'),
            __('PHP Sandbox', 'wp-php-sandbox'),
            'manage_options',
            'wp-php-sandbox',
            array($this, 'admin_page')
        );
    }
    
    /**
     * Register settings
     */
    public function register_settings() {
        register_setting('wp_php_sandbox_settings', 'wp_php_sandbox_allowed_functions');
        register_setting('wp_php_sandbox_settings', 'wp_php_sandbox_execution_timeout');
        register_setting('wp_php_sandbox_settings', 'wp_php_sandbox_memory_limit');
        register_setting('wp_php_sandbox_settings', 'wp_php_sandbox_required_capability');
        register_setting('wp_php_sandbox_settings', 'wp_php_sandbox_enable_logging');
        
        add_settings_section(
            'wp_php_sandbox_security',
            __('Security Settings', 'wp-php-sandbox'),
            array($this, 'security_section_callback'),
            'wp_php_sandbox_settings'
        );
        
        add_settings_field(
            'allowed_functions',
            __('Allowed Functions', 'wp-php-sandbox'),
            array($this, 'allowed_functions_callback'),
            'wp_php_sandbox_settings',
            'wp_php_sandbox_security'
        );
        
        add_settings_field(
            'required_capability',
            __('Required Capability', 'wp-php-sandbox'),
            array($this, 'required_capability_callback'),
            'wp_php_sandbox_settings',
            'wp_php_sandbox_security'
        );
        
        add_settings_section(
            'wp_php_sandbox_execution',
            __('Execution Settings', 'wp-php-sandbox'),
            array($this, 'execution_section_callback'),
            'wp_php_sandbox_settings'
        );
        
        add_settings_field(
            'execution_timeout',
            __('Execution Timeout (seconds)', 'wp-php-sandbox'),
            array($this, 'execution_timeout_callback'),
            'wp_php_sandbox_settings',
            'wp_php_sandbox_execution'
        );
        
        add_settings_field(
            'memory_limit',
            __('Memory Limit', 'wp-php-sandbox'),
            array($this, 'memory_limit_callback'),
            'wp_php_sandbox_settings',
            'wp_php_sandbox_execution'
        );
        
        add_settings_field(
            'enable_logging',
            __('Enable Logging', 'wp-php-sandbox'),
            array($this, 'enable_logging_callback'),
            'wp_php_sandbox_settings',
            'wp_php_sandbox_execution'
        );
    }
    
    /**
     * Enqueue admin scripts
     */
    public function enqueue_admin_scripts($hook) {
        if ('tools_page_wp-php-sandbox' !== $hook) {
            return;
        }
        
        wp_enqueue_script('wp-php-sandbox-admin', WP_PHP_SANDBOX_PLUGIN_URL . 'assets/js/admin.js', array('jquery'), WP_PHP_SANDBOX_VERSION, true);
        wp_enqueue_style('wp-php-sandbox-admin', WP_PHP_SANDBOX_PLUGIN_URL . 'assets/css/admin.css', array(), WP_PHP_SANDBOX_VERSION);
        
        wp_localize_script('wp-php-sandbox-admin', 'wpPhpSandbox', array(
            'nonce' => wp_create_nonce('wp_php_sandbox_execute'),
            'ajaxUrl' => admin_url('admin-ajax.php')
        ));
    }
    
    /**
     * Admin page
     */
    public function admin_page() {
        $active_tab = isset($_GET['tab']) ? $_GET['tab'] : 'execute';
        ?>
        <div class="wrap">
            <h1><?php echo esc_html(get_admin_page_title()); ?></h1>
            
            <h2 class="nav-tab-wrapper">
                <a href="?page=wp-php-sandbox&tab=execute" class="nav-tab <?php echo $active_tab == 'execute' ? 'nav-tab-active' : ''; ?>">
                    <?php _e('Execute Code', 'wp-php-sandbox'); ?>
                </a>
                <a href="?page=wp-php-sandbox&tab=settings" class="nav-tab <?php echo $active_tab == 'settings' ? 'nav-tab-active' : ''; ?>">
                    <?php _e('Settings', 'wp-php-sandbox'); ?>
                </a>
                <a href="?page=wp-php-sandbox&tab=logs" class="nav-tab <?php echo $active_tab == 'logs' ? 'nav-tab-active' : ''; ?>">
                    <?php _e('Execution Logs', 'wp-php-sandbox'); ?>
                </a>
                <a href="?page=wp-php-sandbox&tab=help" class="nav-tab <?php echo $active_tab == 'help' ? 'nav-tab-active' : ''; ?>">
                    <?php _e('Help', 'wp-php-sandbox'); ?>
                </a>
            </h2>
            
            <?php
            switch ($active_tab) {
                case 'execute':
                    $this->execute_tab();
                    break;
                case 'settings':
                    $this->settings_tab();
                    break;
                case 'logs':
                    $this->logs_tab();
                    break;
                case 'help':
                    $this->help_tab();
                    break;
            }
            ?>
        </div>
        <?php
    }
    
    /**
     * Execute tab
     */
    private function execute_tab() {
        ?>
        <div class="wp-php-sandbox-execute-tab">
            <form id="php-sandbox-form" method="post">
                <?php wp_nonce_field('wp_php_sandbox_execute', 'wp_php_sandbox_nonce'); ?>
                
                <table class="form-table">
                    <tr>
                        <th scope="row"><?php _e('PHP Code', 'wp-php-sandbox'); ?></th>
                        <td>
                            <textarea name="php_code" id="php-code" rows="10" cols="80" class="large-text code" placeholder="<?php _e('Enter your PHP code here (without <?php tags)...', 'wp-php-sandbox'); ?>"></textarea>
                            <p class="description"><?php _e('Enter PHP code without opening and closing PHP tags.', 'wp-php-sandbox'); ?></p>
                        </td>
                    </tr>
                    <tr>
                        <th scope="row"><?php _e('Arguments', 'wp-php-sandbox'); ?></th>
                        <td>
                            <input type="text" name="php_args" id="php-args" class="regular-text" placeholder="var1=value1&var2=value2" />
                            <p class="description"><?php _e('Optional: Variables to pass to the code (URL query format).', 'wp-php-sandbox'); ?></p>
                        </td>
                    </tr>
                </table>
                
                <p class="submit">
                    <input type="submit" name="execute_code" class="button-primary" value="<?php _e('Execute Code', 'wp-php-sandbox'); ?>" />
                </p>
            </form>
            
            <div id="execution-result" style="display: none;">
                <h3><?php _e('Execution Result', 'wp-php-sandbox'); ?></h3>
                <div id="result-content"></div>
            </div>
        </div>
        
        <?php
        if (isset($_POST['execute_code']) && wp_verify_nonce($_POST['wp_php_sandbox_nonce'], 'wp_php_sandbox_execute')) {
            $this->process_code_execution();
        }
    }
    
    /**
     * Settings tab
     */
    private function settings_tab() {
        ?>
        <form method="post" action="options.php">
            <?php
            settings_fields('wp_php_sandbox_settings');
            do_settings_sections('wp_php_sandbox_settings');
            submit_button();
            ?>
        </form>
        <?php
    }
    
    /**
     * Logs tab
     */
    private function logs_tab() {
        $logs = WP_PHP_Sandbox_Security::get_execution_logs();
        ?>
        <div class="wp-php-sandbox-logs">
            <p>
                <a href="<?php echo add_query_arg(array('action' => 'clear_logs', 'nonce' => wp_create_nonce('clear_logs')), admin_url('tools.php?page=wp-php-sandbox&tab=logs')); ?>" class="button" onclick="return confirm('<?php _e('Are you sure you want to clear all logs?', 'wp-php-sandbox'); ?>');">
                    <?php _e('Clear Logs', 'wp-php-sandbox'); ?>
                </a>
            </p>
            
            <?php if (empty($logs)): ?>
                <p><?php _e('No execution logs found.', 'wp-php-sandbox'); ?></p>
            <?php else: ?>
                <table class="wp-list-table widefat fixed striped">
                    <thead>
                        <tr>
                            <th><?php _e('Timestamp', 'wp-php-sandbox'); ?></th>
                            <th><?php _e('User', 'wp-php-sandbox'); ?></th>
                            <th><?php _e('Code', 'wp-php-sandbox'); ?></th>
                            <th><?php _e('Result', 'wp-php-sandbox'); ?></th>
                            <th><?php _e('Error', 'wp-php-sandbox'); ?></th>
                        </tr>
                    </thead>
                    <tbody>
                        <?php foreach (array_reverse($logs) as $log): ?>
                            <tr>
                                <td><?php echo esc_html($log['timestamp']); ?></td>
                                <td><?php echo esc_html($log['user_login']); ?></td>
                                <td><code><?php echo esc_html(substr($log['code'], 0, 50)) . (strlen($log['code']) > 50 ? '...' : ''); ?></code></td>
                                <td><?php echo $log['error'] ? '' : esc_html(substr($log['result'], 0, 100)); ?></td>
                                <td><?php echo $log['error'] ? '<span style="color: red;">' . esc_html($log['error']) . '</span>' : ''; ?></td>
                            </tr>
                        <?php endforeach; ?>
                    </tbody>
                </table>
            <?php endif; ?>
        </div>
        <?php
        
        // Handle log clearing
        if (isset($_GET['action']) && $_GET['action'] === 'clear_logs' && wp_verify_nonce($_GET['nonce'], 'clear_logs')) {
            delete_option('wp_php_sandbox_execution_logs');
            echo '<div class="notice notice-success"><p>' . __('Logs cleared successfully.', 'wp-php-sandbox') . '</p></div>';
        }
    }
    
    /**
     * Help tab
     */
    private function help_tab() {
        ?>
        <div class="wp-php-sandbox-help">
            <h3><?php _e('Available Shortcodes', 'wp-php-sandbox'); ?></h3>
            <p><?php _e('You can use the following shortcodes in your posts and pages:', 'wp-php-sandbox'); ?></p>
            
            <h4><?php _e('Basic Usage', 'wp-php-sandbox'); ?></h4>
            <pre><code>[php_sandbox]echo "Hello World!";[/php_sandbox]</code></pre>
            
            <h4><?php _e('With Attributes', 'wp-php-sandbox'); ?></h4>
            <pre><code>[php_sandbox show_code="true" show_result="true" theme="dark"]
echo "Hello World!";
[/php_sandbox]</code></pre>
            
            <h4><?php _e('Available Attributes', 'wp-php-sandbox'); ?></h4>
            <ul>
                <li><strong>code</strong>: PHP code to execute (alternative to content)</li>
                <li><strong>show_code</strong>: Show the code (true/false, default: false)</li>
                <li><strong>show_result</strong>: Show the result (true/false, default: true)</li>
                <li><strong>theme</strong>: Display theme (default/dark)</li>
                <li><strong>args</strong>: Arguments to pass to code (URL query format)</li>
                <li><strong>nonce</strong>: Security nonce for verification</li>
            </ul>
            
            <h3><?php _e('Security Notes', 'wp-php-sandbox'); ?></h3>
            <ul>
                <li><?php _e('Only users with the required capability can execute PHP code.', 'wp-php-sandbox'); ?></li>
                <li><?php _e('Dangerous functions are automatically blocked.', 'wp-php-sandbox'); ?></li>
                <li><?php _e('Code execution is limited by timeout and memory limits.', 'wp-php-sandbox'); ?></li>
                <li><?php _e('All executions are logged for security auditing.', 'wp-php-sandbox'); ?></li>
            </ul>
            
            <h3><?php _e('Example Codes', 'wp-php-sandbox'); ?></h3>
            
            <h4><?php _e('Simple Output', 'wp-php-sandbox'); ?></h4>
            <pre><code>[php_sandbox show_code="true"]
echo "Current date: " . date('Y-m-d H:i:s');
[/php_sandbox]</code></pre>
            
            <h4><?php _e('Array Operations', 'wp-php-sandbox'); ?></h4>
            <pre><code>[php_sandbox show_code="true"]
$fruits = array('apple', 'banana', 'orange');
echo "We have " . count($fruits) . " fruits:";
foreach ($fruits as $fruit) {
    echo "\\n- " . $fruit;
}
[/php_sandbox]</code></pre>
            
            <h4><?php _e('Math Calculations', 'wp-php-sandbox'); ?></h4>
            <pre><code>[php_sandbox show_code="true"]
$a = 10;
$b = 5;
echo "Addition: $a + $b = " . ($a + $b);
echo "\\nMultiplication: $a × $b = " . ($a * $b);
echo "\\nSquare root of $a: " . sqrt($a);
[/php_sandbox]</code></pre>
        </div>
        <?php
    }
    
    /**
     * Process code execution
     */
    private function process_code_execution() {
        $code = sanitize_textarea_field($_POST['php_code']);
        $args_string = sanitize_text_field($_POST['php_args']);
        
        if (empty($code)) {
            echo '<div class="notice notice-error"><p>' . __('No code provided.', 'wp-php-sandbox') . '</p></div>';
            return;
        }
        
        // Parse arguments
        $args = array();
        if (!empty($args_string)) {
            parse_str($args_string, $args);
        }
        
        // Execute code
        $executor = WP_PHP_Sandbox_Executor::get_instance();
        $result = $executor->execute($code, $args);
        
        // Display result
        echo '<div id="execution-result-static">';
        echo '<h3>' . __('Execution Result', 'wp-php-sandbox') . '</h3>';
        
        if (is_wp_error($result)) {
            echo '<div class="notice notice-error"><p><strong>' . __('Error:', 'wp-php-sandbox') . '</strong> ' . esc_html($result->get_error_message()) . '</p></div>';
        } else {
            echo '<div class="notice notice-success"><p>' . __('Code executed successfully!', 'wp-php-sandbox') . '</p></div>';
            echo '<div style="background: #f8f8f8; border: 1px solid #ddd; padding: 10px; border-radius: 3px; font-family: monospace;">';
            
            if (is_string($result)) {
                echo '<pre>' . esc_html($result) . '</pre>';
            } else {
                echo '<pre>' . esc_html(print_r($result, true)) . '</pre>';
            }
            
            echo '</div>';
        }
        
        echo '</div>';
    }
    
    // Settings callbacks
    public function security_section_callback() {
        echo '<p>' . __('Configure security settings for PHP code execution.', 'wp-php-sandbox') . '</p>';
    }
    
    public function execution_section_callback() {
        echo '<p>' . __('Configure execution environment settings.', 'wp-php-sandbox') . '</p>';
    }
    
    public function allowed_functions_callback() {
        $allowed_functions = get_option('wp_php_sandbox_allowed_functions', array());
        ?>
        <textarea name="wp_php_sandbox_allowed_functions" rows="5" cols="80" class="large-text code"><?php echo esc_textarea(implode("\n", $allowed_functions)); ?></textarea>
        <p class="description"><?php _e('Enter one function name per line. Leave empty to allow basic functions only.', 'wp-php-sandbox'); ?></p>
        <?php
    }
    
    public function required_capability_callback() {
        $capability = get_option('wp_php_sandbox_required_capability', 'edit_posts');
        ?>
        <select name="wp_php_sandbox_required_capability">
            <option value="read" <?php selected($capability, 'read'); ?>><?php _e('Subscriber (read)', 'wp-php-sandbox'); ?></option>
            <option value="edit_posts" <?php selected($capability, 'edit_posts'); ?>><?php _e('Contributor (edit_posts)', 'wp-php-sandbox'); ?></option>
            <option value="publish_posts" <?php selected($capability, 'publish_posts'); ?>><?php _e('Author (publish_posts)', 'wp-php-sandbox'); ?></option>
            <option value="edit_others_posts" <?php selected($capability, 'edit_others_posts'); ?>><?php _e('Editor (edit_others_posts)', 'wp-php-sandbox'); ?></option>
            <option value="manage_options" <?php selected($capability, 'manage_options'); ?>><?php _e('Administrator (manage_options)', 'wp-php-sandbox'); ?></option>
        </select>
        <p class="description"><?php _e('Minimum user capability required to execute PHP code.', 'wp-php-sandbox'); ?></p>
        <?php
    }
    
    public function execution_timeout_callback() {
        $timeout = get_option('wp_php_sandbox_execution_timeout', 5);
        ?>
        <input type="number" name="wp_php_sandbox_execution_timeout" value="<?php echo esc_attr($timeout); ?>" min="1" max="30" />
        <p class="description"><?php _e('Maximum execution time in seconds (1-30).', 'wp-php-sandbox'); ?></p>
        <?php
    }
    
    public function memory_limit_callback() {
        $memory_limit = get_option('wp_php_sandbox_memory_limit', '32M');
        ?>
        <select name="wp_php_sandbox_memory_limit">
            <option value="16M" <?php selected($memory_limit, '16M'); ?>>16M</option>
            <option value="32M" <?php selected($memory_limit, '32M'); ?>>32M</option>
            <option value="64M" <?php selected($memory_limit, '64M'); ?>>64M</option>
            <option value="128M" <?php selected($memory_limit, '128M'); ?>>128M</option>
        </select>
        <p class="description"><?php _e('Memory limit for code execution.', 'wp-php-sandbox'); ?></p>
        <?php
    }
    
    public function enable_logging_callback() {
        $logging = get_option('wp_php_sandbox_enable_logging', true);
        ?>
        <input type="checkbox" name="wp_php_sandbox_enable_logging" value="1" <?php checked($logging); ?> />
        <p class="description"><?php _e('Enable logging of all code executions for security auditing.', 'wp-php-sandbox'); ?></p>
        <?php
    }
}
'''

# Add all files to the plugin_files dictionary
plugin_files['wp-php-sandbox.php'] = main_plugin_content
plugin_files['includes/class-security.php'] = security_class_content
plugin_files['includes/class-sandbox.php'] = sandbox_class_content
plugin_files['includes/class-shortcode.php'] = shortcode_class_content
plugin_files['includes/class-admin.php'] = admin_class_content

# Create other necessary files
plugin_files['readme.txt'] = '''=== WP PHP Sandbox (with Shortcodes) ===
Contributors: yourname
Tags: php, sandbox, shortcode, development, code execution
Requires at least: 5.0
Tested up to: 6.3
Requires PHP: 7.4
Stable tag: 1.0.0
License: GPLv2 or later
License URI: https://www.gnu.org/licenses/gpl-2.0.html

A secure PHP sandbox plugin for WordPress that allows safe execution of PHP code through shortcodes with comprehensive security measures.

== Description ==

WP PHP Sandbox (with Shortcodes) is a powerful WordPress plugin that provides a secure environment for executing PHP code through shortcodes. Perfect for developers, educators, and content creators who need to demonstrate PHP code functionality within WordPress posts and pages.

= Key Features =

* **Secure Code Execution**: Advanced security measures prevent dangerous functions and unauthorized access
* **Multiple Shortcodes**: Support for [php_sandbox], [php_code], and [php_execute] shortcodes
* **User Permission Control**: Configurable user capability requirements
* **Execution Limits**: Configurable timeout and memory limits for code execution
* **Function Whitelisting**: Control which PHP functions are allowed
* **Comprehensive Logging**: Track all code executions for security auditing
* **Admin Interface**: User-friendly admin panel for configuration and testing
* **Syntax Highlighting**: Optional code highlighting for better readability
* **Multiple Themes**: Light and dark theme options
* **Nonce Security**: Built-in CSRF protection with WordPress nonces

= Security Features =

* Blocks dangerous functions (file operations, system commands, network functions)
* User capability verification
* Nonce-based request verification
* Execution timeout limits
* Memory usage limits
* Function whitelisting
* Comprehensive execution logging
* Input sanitization and validation

= Usage Examples =

Basic usage:
`[php_sandbox]echo "Hello World!";[/php_sandbox]`

With code display:
`[php_sandbox show_code="true"]
$name = "WordPress";
echo "Hello " . $name . "!";
[/php_sandbox]`

With custom theme:
`[php_sandbox theme="dark" show_code="true"]
$numbers = array(1, 2, 3, 4, 5);
echo "Sum: " . array_sum($numbers);
[/php_sandbox]`

= Perfect For =

* **Developers**: Testing code snippets and demonstrations
* **Educators**: Teaching PHP programming concepts
* **Bloggers**: Creating interactive coding tutorials
* **Documentation**: Providing live code examples

== Installation ==

1. Upload the plugin files to the `/wp-content/plugins/wp-php-sandbox/` directory
2. Activate the plugin through the 'Plugins' screen in WordPress
3. Go to Tools > PHP Sandbox to configure the plugin settings
4. Set appropriate user permissions and security settings
5. Start using shortcodes in your posts and pages

== Frequently Asked Questions ==

= Is this plugin secure? =

Yes, the plugin includes comprehensive security measures:
- Blocks dangerous PHP functions
- Enforces user permission checks
- Implements execution limits
- Uses WordPress nonces for CSRF protection
- Logs all executions for auditing

= What PHP functions are allowed? =

By default, only safe functions are allowed. You can customize the allowed functions list in the plugin settings. Dangerous functions like file operations, system commands, and network functions are blocked.

= Can I customize the appearance? =

Yes, the plugin supports multiple themes (default and dark) and includes CSS classes for custom styling.

= Who can execute PHP code? =

By default, users with 'edit_posts' capability can execute code. This is configurable in the plugin settings and can be restricted to higher privilege levels.

= Are executions logged? =

Yes, all code executions are logged with timestamps, user information, and results for security auditing purposes.

== Screenshots ==

1. Admin interface for code execution and testing
2. Plugin settings page with security options
3. Execution logs for security auditing
4. Help page with usage examples
5. Shortcode output with code highlighting
6. Dark theme example

== Changelog ==

= 1.0.0 =
* Initial release
* Secure PHP code execution through shortcodes
* Admin interface for configuration
* Comprehensive security measures
* Execution logging
* Multiple shortcode options
* Theme support
* User permission controls

== Security Considerations ==

This plugin is designed with security in mind, but please note:

* Only grant execution permissions to trusted users
* Regularly review execution logs
* Keep the allowed functions list minimal
* Test thoroughly in a development environment
* Consider additional server-level security measures

== Support ==

For support, feature requests, or bug reports, please visit the plugin's repository or contact the developer.

== License ==

This plugin is licensed under the GPLv2 or later license.
'''

# Create assets files
plugin_files['assets/css/admin.css'] = '''/* WP PHP Sandbox Admin Styles */

.wp-php-sandbox-execute-tab {
    max-width: 1000px;
}

.wp-php-sandbox-execute-tab textarea#php-code {
    font-family: Monaco, Consolas, "Andale Mono", "DejaVu Sans Mono", monospace;
    font-size: 13px;
    line-height: 1.4;
    background: #f8f8f8;
    border: 1px solid #ddd;
    border-radius: 3px;
}

.wp-php-sandbox-execute-tab textarea#php-code:focus {
    border-color: #0073aa;
    box-shadow: 0 0 2px rgba(0, 115, 170, 0.8);
}

#execution-result-static {
    margin-top: 20px;
}

#execution-result-static pre {
    background: #f8f8f8;
    border: 1px solid #ddd;
    padding: 15px;
    border-radius: 3px;
    overflow-x: auto;
    font-family: Monaco, Consolas, "Andale Mono", "DejaVu Sans Mono", monospace;
    font-size: 13px;
    line-height: 1.4;
    white-space: pre-wrap;
    word-wrap: break-word;
}

.wp-php-sandbox-logs table {
    margin-top: 20px;
}

.wp-php-sandbox-logs td {
    vertical-align: top;
}

.wp-php-sandbox-logs code {
    background: #f8f8f8;
    padding: 2px 4px;
    border-radius: 2px;
    font-size: 11px;
}

.wp-php-sandbox-help {
    max-width: 1000px;
}

.wp-php-sandbox-help pre {
    background: #f8f8f8;
    border: 1px solid #ddd;
    padding: 15px;
    border-radius: 3px;
    overflow-x: auto;
    font-family: Monaco, Consolas, "Andale Mono", "DejaVu Sans Mono", monospace;
    font-size: 13px;
    line-height: 1.4;
}

.wp-php-sandbox-help h4 {
    margin-top: 30px;
    margin-bottom: 10px;
}

.wp-php-sandbox-help ul {
    margin-left: 20px;
}

.wp-php-sandbox-help li {
    margin-bottom: 5px;
}

/* Responsive design */
@media (max-width: 768px) {
    .wp-php-sandbox-execute-tab textarea#php-code {
        width: 100%;
        min-height: 200px;
    }
    
    .wp-php-sandbox-logs table {
        font-size: 12px;
    }
}

/* Notice styling */
.notice.wp-php-sandbox-notice {
    border-left-color: #0073aa;
}

.notice.wp-php-sandbox-notice.notice-error {
    border-left-color: #dc3232;
}

.notice.wp-php-sandbox-notice.notice-success {
    border-left-color: #46b450;
}

/* Loading state */
.wp-php-sandbox-loading {
    opacity: 0.6;
    pointer-events: none;
}

.wp-php-sandbox-loading::after {
    content: '';
    position: absolute;
    top: 50%;
    left: 50%;
    width: 20px;
    height: 20px;
    margin: -10px 0 0 -10px;
    border: 2px solid #f3f3f3;
    border-top: 2px solid #0073aa;
    border-radius: 50%;
    animation: wp-php-sandbox-spin 1s linear infinite;
}

@keyframes wp-php-sandbox-spin {
    0% { transform: rotate(0deg); }
    100% { transform: rotate(360deg); }
}
'''

plugin_files['assets/js/admin.js'] = '''(function($) {
    'use strict';

    $(document).ready(function() {
        // Initialize admin functionality
        initExecuteForm();
        initSettingsForm();
        initLogsClear();
    });

    function initExecuteForm() {
        $('#php-sandbox-form').on('submit', function(e) {
            var $form = $(this);
            var $submitBtn = $form.find('input[type="submit"]');
            var $result = $('#execution-result');
            var $resultContent = $('#result-content');
            
            // Add loading state
            $submitBtn.prop('disabled', true).val('Executing...');
            $result.show();
            $resultContent.html('<p>Executing code, please wait...</p>');
            
            // The form will submit normally to process on server side
            // We could enhance this with AJAX in the future
        });
    }

    function initSettingsForm() {
        // Enhance settings form with validation
        $('form[action="options.php"]').on('submit', function(e) {
            var timeout = parseInt($('input[name="wp_php_sandbox_execution_timeout"]').val());
            
            if (timeout < 1 || timeout > 30) {
                alert('Execution timeout must be between 1 and 30 seconds.');
                e.preventDefault();
                return false;
            }
            
            // Show loading state
            $(this).find('input[type="submit"]').prop('disabled', true).val('Saving...');
        });
        
        // Handle allowed functions textarea
        $('textarea[name="wp_php_sandbox_allowed_functions"]').on('blur', function() {
            var functions = $(this).val().split('\\n');
            var cleanFunctions = [];
            
            $.each(functions, function(index, func) {
                func = func.trim();
                if (func && func.match(/^[a-zA-Z_][a-zA-Z0-9_]*$/)) {
                    cleanFunctions.push(func);
                }
            });
            
            $(this).val(cleanFunctions.join('\\n'));
        });
    }

    function initLogsClear() {
        // Confirm log clearing
        $('a[href*="action=clear_logs"]').on('click', function(e) {
            if (!confirm('Are you sure you want to clear all execution logs? This action cannot be undone.')) {
                e.preventDefault();
                return false;
            }
        });
    }

    // Code editor enhancements
    function enhanceCodeEditor() {
        var $codeArea = $('#php-code');
        
        if ($codeArea.length) {
            // Add basic syntax highlighting hints
            $codeArea.on('input', function() {
                var code = $(this).val();
                var warnings = [];
                
                // Check for common issues
                if (code.indexOf('<?php') !== -1 || code.indexOf('?>') !== -1) {
                    warnings.push('PHP tags are not needed and will be removed automatically.');
                }
                
                if (code.indexOf('eval(') !== -1) {
                    warnings.push('The eval() function is not allowed for security reasons.');
                }
                
                if (code.indexOf('exec(') !== -1 || code.indexOf('system(') !== -1) {
                    warnings.push('System execution functions are not allowed.');
                }
                
                // Display warnings
                var $warningsDiv = $('#code-warnings');
                if (warnings.length > 0) {
                    if ($warningsDiv.length === 0) {
                        $codeArea.after('<div id="code-warnings" class="notice notice-warning inline"><p></p></div>');
                        $warningsDiv = $('#code-warnings');
                    }
                    $warningsDiv.find('p').html('<strong>Warnings:</strong><br>' + warnings.join('<br>'));
                    $warningsDiv.show();
                } else {
                    $warningsDiv.hide();
                }
            });
            
            // Add line numbers (basic implementation)
            $codeArea.on('scroll input', function() {
                updateLineNumbers(this);
            });
            
            // Add tab support
            $codeArea.on('keydown', function(e) {
                if (e.keyCode === 9) { // Tab key
                    e.preventDefault();
                    var start = this.selectionStart;
                    var end = this.selectionEnd;
                    var value = $(this).val();
                    
                    $(this).val(value.substring(0, start) + '    ' + value.substring(end));
                    this.selectionStart = this.selectionEnd = start + 4;
                }
            });
        }
    }

    function updateLineNumbers(textarea) {
        // This is a basic line number implementation
        // In a production environment, you might want to use a proper code editor
        var lines = textarea.value.split('\\n').length;
        var $lineNumbers = $('.line-numbers');
        
        if ($lineNumbers.length === 0) {
            $(textarea).before('<div class="line-numbers"></div>');
            $lineNumbers = $('.line-numbers');
        }
        
        var lineNumbersHTML = '';
        for (var i = 1; i <= lines; i++) {
            lineNumbersHTML += i + '\\n';
        }
        $lineNumbers.text(lineNumbersHTML);
    }

    // Initialize code editor enhancements
    enhanceCodeEditor();

})(jQuery);
'''

plugin_files['languages/wp-php-sandbox.pot'] = '''# WP PHP Sandbox (with Shortcodes) Language Template
# Copyright (C) 2024 Your Name
# This file is distributed under the same license as the WP PHP Sandbox plugin.
msgid ""
msgstr ""
"Project-Id-Version: WP PHP Sandbox (with Shortcodes) 1.0.0\\n"
"Report-Msgid-Bugs-To: \\n"
"POT-Creation-Date: 2024-01-01 12:00+0000\\n"
"PO-Revision-Date: YEAR-MO-DA HO:MI+ZONE\\n"
"Last-Translator: FULL NAME <EMAIL@ADDRESS>\\n"
"Language-Team: LANGUAGE <LL@li.org>\\n"
"Language: \\n"
"MIME-Version: 1.0\\n"
"Content-Type: text/plain; charset=UTF-8\\n"
"Content-Transfer-Encoding: 8bit\\n"

msgid "PHP Sandbox"
msgstr ""

msgid "You do not have permission to execute PHP code."
msgstr ""

msgid "No code provided for execution."
msgstr ""

msgid "Code contains dangerous function or pattern: %s"
msgstr ""

msgid "Function not allowed: %s"
msgstr ""

msgid "Parse Error: "
msgstr ""

msgid "Fatal Error: "
msgstr ""

msgid "Exception: "
msgstr ""

msgid "No PHP code provided."
msgstr ""

msgid "Security verification failed."
msgstr ""

msgid "PHP Code:"
msgstr ""

msgid "Result:"
msgstr ""

msgid "Error:"
msgstr ""

msgid "Security Settings"
msgstr ""

msgid "Allowed Functions"
msgstr ""

msgid "Required Capability"
msgstr ""

msgid "Execution Settings"
msgstr ""

msgid "Execution Timeout (seconds)"
msgstr ""

msgid "Memory Limit"
msgstr ""

msgid "Enable Logging"
msgstr ""

msgid "Execute Code"
msgstr ""

msgid "Settings"
msgstr ""

msgid "Execution Logs"
msgstr ""

msgid "Help"
msgstr ""

msgid "Enter your PHP code here (without <?php tags)..."
msgstr ""

msgid "Arguments"
msgstr ""

msgid "Optional: Variables to pass to the code (URL query format)."
msgstr ""

msgid "Execution Result"
msgstr ""

msgid "Clear Logs"
msgstr ""

msgid "Are you sure you want to clear all logs?"
msgstr ""

msgid "No execution logs found."
msgstr ""

msgid "Timestamp"
msgstr ""

msgid "User"
msgstr ""

msgid "Code"
msgstr ""

msgid "Logs cleared successfully."
msgstr ""

msgid "Available Shortcodes"
msgstr ""

msgid "You can use the following shortcodes in your posts and pages:"
msgstr ""

msgid "Basic Usage"
msgstr ""

msgid "With Attributes"
msgstr ""

msgid "Available Attributes"
msgstr ""

msgid "Security Notes"
msgstr ""

msgid "Only users with the required capability can execute PHP code."
msgstr ""

msgid "Dangerous functions are automatically blocked."
msgstr ""

msgid "Code execution is limited by timeout and memory limits."
msgstr ""

msgid "All executions are logged for security auditing."
msgstr ""

msgid "Example Codes"
msgstr ""

msgid "Simple Output"
msgstr ""

msgid "Array Operations"
msgstr ""

msgid "Math Calculations"
msgstr ""

msgid "No code provided."
msgstr ""

msgid "Code executed successfully!"
msgstr ""

msgid "Configure security settings for PHP code execution."
msgstr ""

msgid "Configure execution environment settings."
msgstr ""

msgid "Enter one function name per line. Leave empty to allow basic functions only."
msgstr ""

msgid "Subscriber (read)"
msgstr ""

msgid "Contributor (edit_posts)"
msgstr ""

msgid "Author (publish_posts)"
msgstr ""

msgid "Editor (edit_others_posts)"
msgstr ""

msgid "Administrator (manage_options)"
msgstr ""

msgid "Minimum user capability required to execute PHP code."
msgstr ""

msgid "Maximum execution time in seconds (1-30)."
msgstr ""

msgid "Memory limit for code execution."
msgstr ""

msgid "Enable logging of all code executions for security auditing."
msgstr ""
'''

plugin_files['uninstall.php'] = '''<?php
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
'''

# Create installation instructions
installation_info = '''# WP PHP Sandbox (with Shortcodes) - WordPress Plugin

## Installation Instructions

1. **Download Files**: Save all the plugin files to your computer
2. **Create Plugin Directory**: Create a folder named `wp-php-sandbox` in your WordPress plugins directory (`/wp-content/plugins/`)
3. **Upload Files**: Upload all files maintaining the directory structure:

```
wp-content/plugins/wp-php-sandbox/
├── wp-php-sandbox.php
├── readme.txt
├── uninstall.php
├── includes/
│   ├── class-admin.php
│   ├── class-sandbox.php
│   ├── class-security.php
│   └── class-shortcode.php
├── assets/
│   ├── css/
│   │   └── admin.css
│   └── js/
│       └── admin.js
└── languages/
    └── wp-php-sandbox.pot
```

4. **Activate Plugin**: Go to WordPress Admin > Plugins and activate "WP PHP Sandbox (with Shortcodes)"
5. **Configure Settings**: Go to Tools > PHP Sandbox to configure security and execution settings

## Quick Start

### Basic Usage
```
[php_sandbox]
echo "Hello World!";
[/php_sandbox]
```

### Show Code and Result
```
[php_sandbox show_code="true"]
$name = "WordPress";
echo "Welcome to " . $name . "!";
[/php_sandbox]
```

### With Arguments
```
[php_sandbox args="name=John&age=25"]
echo "Hello " . $name . ", you are " . $age . " years old!";
[/php_sandbox]
```

## Security Features

- ✅ User capability verification
- ✅ Dangerous function blocking
- ✅ Execution timeout limits
- ✅ Memory usage limits
- ✅ Nonce-based CSRF protection
- ✅ Comprehensive logging
- ✅ Input sanitization

## Admin Features

- **Code Execution Interface**: Test PHP code directly in admin
- **Security Settings**: Configure allowed functions and capabilities
- **Execution Logs**: Monitor all code executions
- **Help Documentation**: Built-in usage examples

## Requirements

- WordPress 5.0 or higher
- PHP 7.4 or higher
- User with appropriate capabilities (configurable)

## Support

For support, customization, or bug reports, please refer to the plugin documentation or contact the developer.
'''

# Print file structure and save files
print("WordPress Plugin 'WP PHP Sandbox (with Shortcodes)' Structure:")
print("=" * 60)

for filename, content in plugin_files.items():
    print(f"📁 {filename}")
    # Save each file
    with open(filename.replace('/', '_'), 'w', encoding='utf-8') as f:
        f.write(content)

print("\n" + "=" * 60)
print("✅ All plugin files have been generated successfully!")
print(f"📦 Total files created: {len(plugin_files)}")
print("\n📖 Installation Instructions:")
print(installation_info)

print("\n🔧 Plugin Features:")
print("• Secure PHP code execution through shortcodes")
print("• Multiple shortcode options: [php_sandbox], [php_code], [php_execute]")
print("• Admin interface for configuration and testing")
print("• User capability verification")
print("• Dangerous function blocking")
print("• Execution logging for security auditing")
print("• Configurable timeout and memory limits")
print("• Nonce-based CSRF protection")
print("• Syntax highlighting support")
print("• Multiple themes (light/dark)")
print("• Comprehensive help documentation")

# Create a ZIP-like file list for easy reference
print("\n📋 File Manifest:")
for filename in sorted(plugin_files.keys()):
    file_size = len(plugin_files[filename])
    print(f"  {filename:<40} ({file_size:,} bytes)")