(function($) {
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
            var functions = $(this).val().split('\n');
            var cleanFunctions = [];

            $.each(functions, function(index, func) {
                func = func.trim();
                if (func && func.match(/^[a-zA-Z_][a-zA-Z0-9_]*$/)) {
                    cleanFunctions.push(func);
                }
            });

            $(this).val(cleanFunctions.join('\n'));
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
        var lines = textarea.value.split('\n').length;
        var $lineNumbers = $('.line-numbers');

        if ($lineNumbers.length === 0) {
            $(textarea).before('<div class="line-numbers"></div>');
            $lineNumbers = $('.line-numbers');
        }

        var lineNumbersHTML = '';
        for (var i = 1; i <= lines; i++) {
            lineNumbersHTML += i + '\n';
        }
        $lineNumbers.text(lineNumbersHTML);
    }

    // Initialize code editor enhancements
    enhanceCodeEditor();

})(jQuery);
