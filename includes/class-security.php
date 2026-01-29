<?php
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
            '/\$_GET\[/',
            '/\$_POST\[/',
            '/\$_REQUEST\[/',
            '/\$_SERVER\[/',
            '/\$_SESSION\[/',
            '/\$_COOKIE\[/',
            '/\$GLOBALS\[/',
            '/\$\$/',  // Variable variables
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
        preg_match_all('/([a-zA-Z_][a-zA-Z0-9_]*)\s*\(/', $code, $matches);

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
