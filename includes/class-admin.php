<?php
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
        add_options_page(
            esc_html('PHP Sandbox', 'wp-php-sandbox'),
            esc_html('PHP Sandbox', 'wp-php-sandbox'),
            'manage_options',
            'wp-php-sandbox',
            array($this, 'admin_page')
        );
    }

    /**
     * Register settings
     */
    public function register_settings() {
        register_setting('wp_php_sandbox_settings', 'wp_php_sandbox_allowed_functions', 'sanitize_text_field');
        register_setting('wp_php_sandbox_settings', 'wp_php_sandbox_execution_timeout', 'sanitize_text_field');
        register_setting('wp_php_sandbox_settings', 'wp_php_sandbox_memory_limit', 'sanitize_text_field');
        register_setting('wp_php_sandbox_settings', 'wp_php_sandbox_required_capability', 'sanitize_text_field');
        register_setting('wp_php_sandbox_settings', 'wp_php_sandbox_enable_logging', 'sanitize_text_field');

        add_settings_section(
            'wp_php_sandbox_security',
            esc_html('Security Settings', 'wp-php-sandbox'),
            array($this, 'security_section_callback'),
            'wp_php_sandbox_settings'
        );

        add_settings_field(
            'allowed_functions',
            esc_html('Allowed Functions', 'wp-php-sandbox'),
            array($this, 'allowed_functions_callback'),
            'wp_php_sandbox_settings',
            'wp_php_sandbox_security'
        );

        add_settings_field(
            'required_capability',
            esc_html('Required Capability', 'wp-php-sandbox'),
            array($this, 'required_capability_callback'),
            'wp_php_sandbox_settings',
            'wp_php_sandbox_security'
        );

        add_settings_section(
            'wp_php_sandbox_execution',
            esc_html('Execution Settings', 'wp-php-sandbox'),
            array($this, 'execution_section_callback'),
            'wp_php_sandbox_settings'
        );

        add_settings_field(
            'execution_timeout',
            esc_html('Execution Timeout (seconds)', 'wp-php-sandbox'),
            array($this, 'execution_timeout_callback'),
            'wp_php_sandbox_settings',
            'wp_php_sandbox_execution'
        );

        add_settings_field(
            'memory_limit',
            esc_html('Memory Limit', 'wp-php-sandbox'),
            array($this, 'memory_limit_callback'),
            'wp_php_sandbox_settings',
            'wp_php_sandbox_execution'
        );

        add_settings_field(
            'enable_logging',
            esc_html('Enable Logging', 'wp-php-sandbox'),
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
                    <?php esc_attr_e('Execute Code', 'wp-php-sandbox'); ?>
                </a>
                <a href="?page=wp-php-sandbox&tab=settings" class="nav-tab <?php echo $active_tab == 'settings' ? 'nav-tab-active' : ''; ?>">
                    <?php esc_attr_e('Settings', 'wp-php-sandbox'); ?>
                </a>
                <a href="?page=wp-php-sandbox&tab=logs" class="nav-tab <?php echo $active_tab == 'logs' ? 'nav-tab-active' : ''; ?>">
                    <?php esc_attr_e('Execution Logs', 'wp-php-sandbox'); ?>
                </a>
                <a href="?page=wp-php-sandbox&tab=help" class="nav-tab <?php echo $active_tab == 'help' ? 'nav-tab-active' : ''; ?>">
                    <?php esc_attr_e('Help', 'wp-php-sandbox'); ?>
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
                        <th scope="row"><?php esc_attr_e('PHP Code', 'wp-php-sandbox'); ?></th>
                        <td>
                            <textarea name="php_code" id="php-code" rows="10" cols="80" class="large-text code" placeholder="<?php esc_html_e('Enter your PHP code here (without <?php tags)...', 'wp-php-sandbox'); ?>"></textarea>
                            <p class="description"><?php esc_html_e('Enter PHP code without opening and closing PHP tags.', 'wp-php-sandbox'); ?></p>
                        </td>
                    </tr>
                    <tr>
                        <th scope="row"><?php esc_attr_e('Arguments', 'wp-php-sandbox'); ?></th>
                        <td>
                            <input type="text" name="php_args" id="php-args" class="regular-text" placeholder="var1=value1&var2=value2" />
                            <p class="description"><?php esc_attr_e('Optional: Variables to pass to the code (URL query format).', 'wp-php-sandbox'); ?></p>
                        </td>
                    </tr>
                </table>

                <p class="submit">
                    <input type="submit" name="execute_code" class="button-primary" value="<?php esc_attr_e('Execute Code', 'wp-php-sandbox'); ?>" />
                </p>
            </form>

            <div id="execution-result" style="display: none;">
                <h3><?php esc_html_e('Execution Result', 'wp-php-sandbox'); ?></h3>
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
                <a href="<?php echo esc_url( add_query_arg(
    array(
        'action' => 'clear_logs',
        'nonce'  => wp_create_nonce( 'clear_logs' ),
    ),
    admin_url( 'tools.php?page=wp-php-sandbox&tab=logs' )
) ); ?>" class="button" onclick="return confirm('<?php esc_attr_e('Are you sure you want to clear all logs?', 'wp-php-sandbox'); ?>');">
                    <?php esc_attr_e('Clear Logs', 'wp-php-sandbox'); ?>
                </a>
            </p>

            <?php if (empty($logs)): ?>
                <p><?php esc_html_e('No execution logs found.', 'wp-php-sandbox'); ?></p>
            <?php else: ?>
                <table class="wp-list-table widefat fixed striped">
                    <thead>
                        <tr>
                            <th><?php esc_attr_e('Timestamp', 'wp-php-sandbox'); ?></th>
                            <th><?php esc_attr_e('User', 'wp-php-sandbox'); ?></th>
                            <th><?php esc_attr_e('Code', 'wp-php-sandbox'); ?></th>
                            <th><?php esc_attr_e('Result', 'wp-php-sandbox'); ?></th>
                            <th><?php esc_attr_e('Error', 'wp-php-sandbox'); ?></th>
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
            echo '<div class="notice notice-success"><p>' . esc_html('Logs cleared successfully.', 'wp-php-sandbox') . '</p></div>';
        }
    }

    /**
     * Help tab
     */
    private function help_tab() {
        ?>
        <div class="wp-php-sandbox-help">
            <h3><?php esc_attr_e('Available Shortcodes', 'wp-php-sandbox'); ?></h3>
            <p><?php esc_attr_e('You can use the following shortcodes in your posts and pages:', 'wp-php-sandbox'); ?></p>

            <h4><?php esc_attr_e('Basic Usage', 'wp-php-sandbox'); ?></h4>
            <pre><code>[php_sandbox]echo "Hello World!";[/php_sandbox]</code></pre>

            <h4><?php esc_attr_e('With Attributes', 'wp-php-sandbox'); ?></h4>
            <pre><code>[php_sandbox show_code="true" show_result="true" theme="dark"]
echo "Hello World!";
[/php_sandbox]</code></pre>

            <h4><?php esc_attr_e('Available Attributes', 'wp-php-sandbox'); ?></h4>
            <ul>
                <li><strong>code</strong>: PHP code to execute (alternative to content)</li>
                <li><strong>show_code</strong>: Show the code (true/false, default: false)</li>
                <li><strong>show_result</strong>: Show the result (true/false, default: true)</li>
                <li><strong>theme</strong>: Display theme (default/dark)</li>
                <li><strong>args</strong>: Arguments to pass to code (URL query format)</li>
                <li><strong>nonce</strong>: Security nonce for verification</li>
            </ul>

            <h3><?php esc_html_e( 'Security Notes', 'wp-php-sandbox' ); ?></h3>
            <ul>
                <li><?php esc_html_e( 'Only users with the required capability can execute PHP code.', 'wp-php-sandbox' ); ?></li>
                <li><?php esc_html_e( 'Dangerous functions are automatically blocked.', 'wp-php-sandbox' ); ?></li>
                <li><?php esc_html_e( 'Code execution is limited by timeout and memory limits.', 'wp-php-sandbox' ); ?></li>
                <li><?php esc_html_e( 'All executions are logged for security auditing.', 'wp-php-sandbox' ); ?></li>
            </ul>

            <h3><?php esc_html_e('Example Codes', 'wp-php-sandbox'); ?></h3>

            <h4><?php esc_html_e('Simple Output', 'wp-php-sandbox'); ?></h4>
            <pre><code>[php_sandbox show_code="true"]
echo "Current date: " . date('Y-m-d H:i:s');
[/php_sandbox]</code></pre>

            <h4><?php esc_html_e('Array Operations', 'wp-php-sandbox'); ?></h4>
            <pre><code>[php_sandbox show_code="true"]
$fruits = array('apple', 'banana', 'orange');
echo "We have " . count($fruits) . " fruits:";
foreach ($fruits as $fruit) {
    echo "\n- " . $fruit;
}
[/php_sandbox]</code></pre>

            <h4><?php esc_html_e('Math Calculations', 'wp-php-sandbox'); ?></h4>
            <pre><code>[php_sandbox show_code="true"]
$a = 10;
$b = 5;
echo "Addition: $a + $b = " . ($a + $b);
echo "\nMultiplication: $a × $b = " . ($a * $b);
echo "\nSquare root of $a: " . sqrt($a);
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
            echo '<div class="notice notice-error"><p>' . esc_html('No code provided.', 'wp-php-sandbox') . '</p></div>';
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
        echo '<h3>' . esc_html('Execution Result', 'wp-php-sandbox') . '</h3>';

        if (is_wp_error($result)) {
            echo '<div class="notice notice-error"><p><strong>' . esc_html('Error:', 'wp-php-sandbox') . '</strong> ' . esc_html($result->get_error_message()) . '</p></div>';
        } else {
            echo '<div class="notice notice-success"><p>' . esc_html('Code executed successfully!', 'wp-php-sandbox') . '</p></div>';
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
        echo '<p>' . esc_html('Configure security settings for PHP code execution.', 'wp-php-sandbox') . '</p>';
    }

    public function execution_section_callback() {
        echo '<p>' . esc_html('Configure execution environment settings.', 'wp-php-sandbox') . '</p>';
    }

    public function allowed_functions_callback() {
        $allowed_functions = get_option('wp_php_sandbox_allowed_functions', array());
        ?>
        <textarea name="wp_php_sandbox_allowed_functions" rows="5" cols="80" class="large-text code"><?php echo esc_textarea(implode("
", $allowed_functions)); ?></textarea>
        <p class="description"><?php esc_html_e('Enter one function name per line. Leave empty to allow basic functions only.', 'wp-php-sandbox'); ?></p>
        <?php
    }

    public function required_capability_callback() {
        $capability = get_option('wp_php_sandbox_required_capability', 'edit_posts');
        ?>
        <select name="wp_php_sandbox_required_capability">
            <option value="read" <?php selected($capability, 'read'); ?>><?php esc_html_e('Subscriber (read)', 'wp-php-sandbox'); ?></option>
            <option value="edit_posts" <?php selected($capability, 'edit_posts'); ?>><?php esc_html_e('Contributor (edit_posts)', 'wp-php-sandbox'); ?></option>
            <option value="publish_posts" <?php selected($capability, 'publish_posts'); ?>><?php esc_html_e('Author (publish_posts)', 'wp-php-sandbox'); ?></option>
            <option value="edit_others_posts" <?php selected($capability, 'edit_others_posts'); ?>><?php esc_html_e('Editor (edit_others_posts)', 'wp-php-sandbox'); ?></option>
            <option value="manage_options" <?php selected($capability, 'manage_options'); ?>><?php esc_html_e('Administrator (manage_options)', 'wp-php-sandbox'); ?></option>
        </select>
        <p class="description"><?php esc_html_e('Minimum user capability required to execute PHP code.', 'wp-php-sandbox'); ?></p>
        <?php
    }

    public function execution_timeout_callback() {
        $timeout = get_option('wp_php_sandbox_execution_timeout', 5);
        ?>
        <input type="number" name="wp_php_sandbox_execution_timeout" value="<?php echo esc_attr($timeout); ?>" min="1" max="30" />
        <p class="description"><?php esc_html_e('Maximum execution time in seconds (1-30).', 'wp-php-sandbox'); ?></p>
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
        <p class="description"><?php esc_html_e('Memory limit for code execution.', 'wp-php-sandbox'); ?></p>
        <?php
    }

    public function enable_logging_callback() {
        $logging = get_option('wp_php_sandbox_enable_logging', true);
        ?>
        <input type="checkbox" name="wp_php_sandbox_enable_logging" value="1" <?php checked($logging); ?> />
        <p class="description"><?php esc_html_e('Enable logging of all code executions for security auditing.', 'wp-php-sandbox'); ?></p>
        <?php
    }
}
