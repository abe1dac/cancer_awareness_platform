$(document).ready(function() {
    // Initialize tooltips
    $('[data-bs-toggle="tooltip"]').tooltip();

    // Initialize popovers
    $('[data-bs-toggle="popover"]').popover();

    // AJAX Reaction Handling
    $('.reaction-form').on('submit', function(e) {
        e.preventDefault();
        const form = $(this);
        const url = form.attr('action');
        const method = form.attr('method');
        const data = form.serialize();

        $.ajax({
            url: url,
            method: method,
            data: data,
            headers: {
                'X-Requested-With': 'XMLHttpRequest'
            },
            success: function(response) {
                if (response.success) {
                    // Update reaction counts
                    Object.entries(response.counts).forEach(([type, count]) => {
                        $(`.reaction-count[data-type="${type}"]`).text(count);
                    });

                    // Update user's active reaction
                    $('.reaction-btn').removeClass('active');
                    if (response.user_reaction) {
                        $(`.reaction-btn[data-type="${response.user_reaction}"]`).addClass('active');
                    }
                }
            },
            error: function() {
                showToast('Error updating reaction. Please try again.', 'danger');
            }
        });
    });

    // AJAX Comment Handling
    $('.comment-form').on('submit', function(e) {
        e.preventDefault();
        const form = $(this);
        const submitBtn = form.find('button[type="submit"]');
        const originalText = submitBtn.html();

        // Show loading state
        submitBtn.prop('disabled', true);
        submitBtn.html('<span class="loading-spinner"></span> Posting...');

        $.ajax({
            url: form.attr('action'),
            method: form.attr('method'),
            data: form.serialize(),
            success: function(response) {
                // Reset form
                form[0].reset();
                showToast('Comment posted successfully!', 'success');

                // Reload comments section
                if (response.html) {
                    $('#comments-section').html(response.html);
                } else {
                    location.reload();
                }
            },
            error: function() {
                showToast('Error posting comment. Please try again.', 'danger');
            },
            complete: function() {
                // Reset button
                submitBtn.prop('disabled', false);
                submitBtn.html(originalText);
            }
        });
    });

    // Save Article Toggle
    $('.save-article-btn').on('click', function(e) {
        e.preventDefault();
        const btn = $(this);
        const url = btn.attr('href');

        $.ajax({
            url: url,
            method: 'POST',
            headers: {
                'X-CSRFToken': getCookie('csrftoken'),
                'X-Requested-With': 'XMLHttpRequest'
            },
            success: function(response) {
                if (response.saved) {
                    btn.html('<i class="fas fa-bookmark"></i> Saved');
                    btn.removeClass('btn-outline-primary').addClass('btn-primary');
                    showToast('Article saved to your library!', 'success');
                } else {
                    btn.html('<i class="far fa-bookmark"></i> Save');
                    btn.removeClass('btn-primary').addClass('btn-outline-primary');
                    showToast('Article removed from saved list.', 'info');
                }
            },
            error: function() {
                showToast('Error saving article. Please try again.', 'danger');
            }
        });
    });

    // Search Autocomplete
    $('#search-input').on('input', debounce(function() {
        const query = $(this).val();
        if (query.length > 2) {
            $.ajax({
                url: '/api/search/suggest/',
                data: { q: query },
                success: function(suggestions) {
                    showSearchSuggestions(suggestions);
                }
            });
        }
    }, 300));

    // Accessibility - Font Size Adjustment
    $('.font-size-btn').on('click', function() {
        const size = $(this).data('size');
        $('body').removeClass('font-small font-medium font-large');
        $('body').addClass(`font-${size}`);
        localStorage.setItem('fontSize', size);
    });

    // Accessibility - High Contrast Toggle
    $('#high-contrast-toggle').on('change', function() {
        if ($(this).is(':checked')) {
            $('body').addClass('high-contrast');
            localStorage.setItem('highContrast', 'true');
        } else {
            $('body').removeClass('high-contrast');
            localStorage.setItem('highContrast', 'false');
        }
    });

    // Load saved preferences
    const savedFontSize = localStorage.getItem('fontSize') || 'medium';
    $('body').addClass(`font-${savedFontSize}`);

    const savedHighContrast = localStorage.getItem('highContrast') === 'true';
    if (savedHighContrast) {
        $('body').addClass('high-contrast');
        $('#high-contrast-toggle').prop('checked', true);
    }

    // Notification Mark as Read
    $('.notification-item').on('click', function() {
        const notificationId = $(this).data('id');
        if (!$(this).hasClass('read')) {
            $.ajax({
                url: `/notifications/${notificationId}/mark-read/`,
                method: 'POST',
                headers: {
                    'X-CSRFToken': getCookie('csrftoken')
                },
                success: function() {
                    $(`.notification-item[data-id="${notificationId}"]`).addClass('read');
                    updateNotificationCount();
                }
            });
        }
    });
});

// Utility Functions
function showToast(message, type = 'info') {
    const toast = $(`
        <div class="toast align-items-center text-bg-${type} border-0" role="alert">
            <div class="d-flex">
                <div class="toast-body">${message}</div>
                <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast"></button>
            </div>
        </div>
    `);

    $('#toast-container').append(toast);
    const bsToast = new bootstrap.Toast(toast);
    bsToast.show();

    // Remove toast after it's hidden
    toast.on('hidden.bs.toast', function() {
        $(this).remove();
    });
}

function getCookie(name) {
    let cookieValue = null;
    if (document.cookie && document.cookie !== '') {
        const cookies = document.cookie.split(';');
        for (let i = 0; i < cookies.length; i++) {
            const cookie = cookies[i].trim();
            if (cookie.substring(0, name.length + 1) === (name + '=')) {
                cookieValue = decodeURIComponent(cookie.substring(name.length + 1));
                break;
            }
        }
    }
    return cookieValue;
}

function debounce(func, wait) {
    let timeout;
    return function executedFunction(...args) {
        const later = () => {
            clearTimeout(timeout);
            func(...args);
        };
        clearTimeout(timeout);
        timeout = setTimeout(later, wait);
    };
}

function showSearchSuggestions(suggestions) {
    const container = $('#search-suggestions');
    container.empty();

    if (suggestions.length > 0) {
        suggestions.forEach(suggestion => {
            container.append(`
                <a href="${suggestion.url}" class="list-group-item list-group-item-action">
                    <div class="d-flex w-100 justify-content-between">
                        <h6 class="mb-1">${suggestion.title}</h6>
                        <small class="text-muted">${suggestion.type}</small>
                    </div>
                    <p class="mb-1">${suggestion.description}</p>
                </a>
            `);
        });
        container.show();
    } else {
        container.hide();
    }
}

function updateNotificationCount() {
    $.ajax({
        url: '/api/notifications/unread-count/',
        success: function(count) {
            const badge = $('#notification-badge');
            if (count > 0) {
                badge.text(count);
                badge.show();
            } else {
                badge.hide();
            }
        }
    });
}

// Text-to-Speech Functionality
function speakText(text) {
    if ('speechSynthesis' in window) {
        const speech = new SpeechSynthesisUtterance();
        speech.text = text;
        speech.volume = 1;
        speech.rate = 1;
        speech.pitch = 1;
        window.speechSynthesis.speak(speech);
    } else {
        showToast('Text-to-speech is not supported in your browser.', 'warning');
    }
}

// Initialize on page load
window.addEventListener('load', function() {
    // Check for service worker support
    if ('serviceWorker' in navigator) {
        navigator.serviceWorker.register('/sw.js')
            .then(registration => {
                console.log('Service Worker registered with scope:', registration.scope);
            })
            .catch(error => {
                console.log('Service Worker registration failed:', error);
            });
    }

    // Initialize charts if any
    if (typeof initializeCharts === 'function') {
        initializeCharts();
    }
});