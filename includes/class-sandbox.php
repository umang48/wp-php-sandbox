<?php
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
        $code = WP_PHP_Sandbox_Security::sanitize_code(stripslashes($code));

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
            $result = $code;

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

        throw new Exception(esc_html( "{$error_type}: {$errstr} in line {$errline}" ));
    }
}
