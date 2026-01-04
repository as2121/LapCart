// static/admin/js/adminScript.js
document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // Confirm delete actions
    const deleteButtons = document.querySelectorAll('.delete-btn, .btn-danger[onclick*="delete"]');
    deleteButtons.forEach(button => {
        button.addEventListener('click', function(e) {
            if (!confirm('Are you sure you want to delete this item?')) {
                e.preventDefault();
            }
        });
    });

    // Auto-update stats every 30 seconds
    function updateStats() {
        fetch('/admin-panel/api/stats/')
            .then(response => response.json())
            .then(data => {
                document.getElementById('pendingOrders').textContent = data.pending_orders || 0;
                document.getElementById('lowStock').textContent = data.low_stock || 0;
            })
            .catch(error => console.error('Error fetching stats:', error));
    }

    // Update stats every 30 seconds
    setInterval(updateStats, 30000);

    // Dark mode toggle (optional)
    const darkModeToggle = document.getElementById('darkModeToggle');
    if (darkModeToggle) {
        darkModeToggle.addEventListener('click', function() {
            document.body.classList.toggle('dark-mode');
            localStorage.setItem('darkMode', document.body.classList.contains('dark-mode'));
        });

        // Load dark mode preference
        if (localStorage.getItem('darkMode') === 'true') {
            document.body.classList.add('dark-mode');
        }
    }

    // Table row selection
    const tableRows = document.querySelectorAll('.table tbody tr');
    tableRows.forEach(row => {
        row.addEventListener('click', function(e) {
            if (!e.target.matches('a, button, input')) {
                this.classList.toggle('table-active');
            }
        });
    });
});