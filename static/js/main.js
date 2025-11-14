// Main JavaScript for ML Trading Strategy App

// Global notification function
function showNotification(message, type = 'info') {
    const alertClass = `alert-${type}`;
    const iconClass = type === 'success' ? 'fa-check-circle' : 
                     type === 'danger' ? 'fa-exclamation-triangle' : 
                     type === 'warning' ? 'fa-exclamation-circle' : 
                     'fa-info-circle';
    
    const notification = $(`
        <div class="alert ${alertClass} alert-dismissible fade show position-fixed top-0 start-50 translate-middle-x mt-3" 
             role="alert" style="z-index: 9999; min-width: 300px; max-width: 500px;">
            <i class="fas ${iconClass}"></i> ${message}
            <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
        </div>
    `);
    
    $('body').append(notification);
    
    // Auto-dismiss after 5 seconds
    setTimeout(() => {
        notification.alert('close');
    }, 5000);
}

// Format number as currency
function formatCurrency(value) {
    return new Intl.NumberFormat('en-US', {
        style: 'currency',
        currency: 'USD'
    }).format(value);
}

// Format number with commas
function formatNumber(value) {
    return new Intl.NumberFormat('en-US').format(value);
}

// Format percentage
function formatPercentage(value, decimals = 2) {
    return (value * 100).toFixed(decimals) + '%';
}

// Check API status
function checkApiStatus() {
    $.get('/api/status')
        .done(function(response) {
            if (response.status === 'running') {
                console.log('API Status: Running');
                console.log('Data available:', response.data_available);
                console.log('Models available:', response.models_available);
            }
        })
        .fail(function() {
            console.error('API is not responding');
        });
}

// Download report
function downloadReport(reportType) {
    window.location.href = `/api/download-report/${reportType}`;
}

// Copy to clipboard
function copyToClipboard(text) {
    const temp = $('<input>');
    $('body').append(temp);
    temp.val(text).select();
    document.execCommand('copy');
    temp.remove();
    showNotification('Copied to clipboard!', 'success');
}

// Debounce function for search/filter inputs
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

// Initialize tooltips (Bootstrap 5)
function initTooltips() {
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
}

// Initialize popovers (Bootstrap 5)
function initPopovers() {
    const popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });
}

// Smooth scroll to element
function scrollToElement(elementId) {
    const element = document.getElementById(elementId);
    if (element) {
        element.scrollIntoView({ behavior: 'smooth', block: 'start' });
    }
}

// Loading overlay
function showLoading() {
    const overlay = $(`
        <div id="loadingOverlay" class="position-fixed top-0 start-0 w-100 h-100 d-flex align-items-center justify-content-center" 
             style="background-color: rgba(0,0,0,0.5); z-index: 9998;">
            <div class="spinner-border text-light" style="width: 4rem; height: 4rem;" role="status">
                <span class="visually-hidden">Loading...</span>
            </div>
        </div>
    `);
    $('body').append(overlay);
}

function hideLoading() {
    $('#loadingOverlay').remove();
}

// Confirm action dialog
function confirmAction(message, callback) {
    if (confirm(message)) {
        callback();
    }
}

// Export table to CSV
function exportTableToCSV(tableId, filename) {
    const table = document.getElementById(tableId);
    const rows = table.querySelectorAll('tr');
    
    let csv = [];
    for (let i = 0; i < rows.length; i++) {
        const row = [];
        const cols = rows[i].querySelectorAll('td, th');
        
        for (let j = 0; j < cols.length; j++) {
            let data = cols[j].innerText.replace(/(\r\n|\n|\r)/gm, '').replace(/(\s\s)/gm, ' ');
            data = data.replace(/"/g, '""');
            row.push('"' + data + '"');
        }
        csv.push(row.join(','));
    }
    
    const csvString = csv.join('\n');
    const link = document.createElement('a');
    link.href = 'data:text/csv;charset=utf-8,' + encodeURIComponent(csvString);
    link.download = filename || 'export.csv';
    link.click();
}

// Get URL parameter
function getUrlParameter(name) {
    name = name.replace(/[\[]/, '\\[').replace(/[\]]/, '\\]');
    const regex = new RegExp('[\\?&]' + name + '=([^&#]*)');
    const results = regex.exec(location.search);
    return results === null ? '' : decodeURIComponent(results[1].replace(/\+/g, ' '));
}

// Chart color palette
const chartColors = {
    blue: 'rgba(54, 162, 235, 0.8)',
    green: 'rgba(75, 192, 192, 0.8)',
    yellow: 'rgba(255, 206, 86, 0.8)',
    red: 'rgba(255, 99, 132, 0.8)',
    purple: 'rgba(153, 102, 255, 0.8)',
    orange: 'rgba(255, 159, 64, 0.8)',
    blueLight: 'rgba(54, 162, 235, 0.2)',
    greenLight: 'rgba(75, 192, 192, 0.2)',
    yellowLight: 'rgba(255, 206, 86, 0.2)',
    redLight: 'rgba(255, 99, 132, 0.2)',
    purpleLight: 'rgba(153, 102, 255, 0.2)',
    orangeLight: 'rgba(255, 159, 64, 0.2)'
};

// Default Chart.js options
const defaultChartOptions = {
    responsive: true,
    maintainAspectRatio: false,
    plugins: {
        legend: {
            position: 'top',
        },
        tooltip: {
            mode: 'index',
            intersect: false,
        }
    },
    interaction: {
        mode: 'nearest',
        axis: 'x',
        intersect: false
    }
};

// Date formatting
function formatDate(dateString) {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
        year: 'numeric',
        month: 'short',
        day: 'numeric'
    });
}

// Time formatting
function formatTime(dateString) {
    const date = new Date(dateString);
    return date.toLocaleTimeString('en-US', {
        hour: '2-digit',
        minute: '2-digit'
    });
}

// Calculate percentage change
function calculateChange(current, previous) {
    if (previous === 0) return 0;
    return ((current - previous) / previous) * 100;
}

// Highlight best/worst in table
function highlightTableExtremes(tableId, columnIndex) {
    const table = document.getElementById(tableId);
    const rows = table.querySelectorAll('tbody tr');
    
    let values = [];
    rows.forEach(row => {
        const cell = row.cells[columnIndex];
        if (cell) {
            const value = parseFloat(cell.innerText.replace('%', '').replace('$', '').replace(',', ''));
            if (!isNaN(value)) {
                values.push({ row: row, cell: cell, value: value });
            }
        }
    });
    
    if (values.length > 0) {
        const max = Math.max(...values.map(v => v.value));
        const min = Math.min(...values.map(v => v.value));
        
        values.forEach(item => {
            if (item.value === max) {
                item.cell.classList.add('metric-best');
            } else if (item.value === min) {
                item.cell.classList.add('metric-worst');
            }
        });
    }
}

// Initialize on document ready
$(document).ready(function() {
    // Initialize Bootstrap components
    initTooltips();
    initPopovers();
    
    // Check API status
    checkApiStatus();
    
    // Add fade-in animation to cards
    $('.card').addClass('fade-in');
    
    // Handle external links
    $('a[target="_blank"]').attr('rel', 'noopener noreferrer');
    
    console.log('ML Trading Strategy App - Ready');
});

// Handle AJAX errors globally
$(document).ajaxError(function(event, jqxhr, settings, thrownError) {
    console.error('AJAX Error:', thrownError);
    hideLoading();
});

// Export functions for use in templates
window.mlTradingApp = {
    showNotification,
    formatCurrency,
    formatNumber,
    formatPercentage,
    checkApiStatus,
    downloadReport,
    copyToClipboard,
    showLoading,
    hideLoading,
    confirmAction,
    exportTableToCSV,
    chartColors,
    defaultChartOptions,
    formatDate,
    formatTime,
    highlightTableExtremes
};
