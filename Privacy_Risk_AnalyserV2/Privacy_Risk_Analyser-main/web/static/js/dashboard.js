// Dashboard JavaScript - Enhanced with Smooth Animations

// Update statistics dynamically with animated counters
async function updateStatistics() {
    try {
        const response = await fetch('/api/statistics');
        const stats = await response.json();
        
        // Animate number changes
        animateValue('total-breaches', 0, stats.total_breaches, 1500);
        animateValue('total-records', 0, stats.total_breached_accounts / 1000000, 1500, 'M');
        animateValue('data-classes', 0, stats.unique_data_classes, 1500);
        animateValue('risk-score', 0, stats.average_risk, 1500);
        
    } catch (error) {
        console.error('Error updating statistics:', error);
    }
}

// Smooth number animation
function animateValue(id, start, end, duration, suffix = '') {
    const element = document.getElementById(id);
    if (!element) return;
    
    const range = end - start;
    const increment = range / (duration / 16);
    let current = start;
    
    const timer = setInterval(() => {
        current += increment;
        if ((increment > 0 && current >= end) || (increment < 0 && current <= end)) {
            current = end;
            clearInterval(timer);
        }
        
        const displayValue = suffix === 'M' 
            ? current.toFixed(1) + suffix 
            : Math.round(current).toLocaleString();
        element.textContent = displayValue;
    }, 16);
}

// Refresh stats every 30 seconds
setInterval(updateStatistics, 30000);

// Enhanced page load animations
document.addEventListener('DOMContentLoaded', function() {
    // Animate stat boxes on load
    const statBoxes = document.querySelectorAll('.stat-box');
    statBoxes.forEach((box, index) => {
        box.style.opacity = '0';
        box.style.transform = 'translateY(30px)';
        
        setTimeout(() => {
            box.style.transition = 'all 0.6s cubic-bezier(0.4, 0, 0.2, 1)';
            box.style.opacity = '1';
            box.style.transform = 'translateY(0)';
        }, index * 150);
    });
    
    // Animate cards on load
    const cards = document.querySelectorAll('.cyber-card');
    cards.forEach((card, index) => {
        card.style.opacity = '0';
        card.style.transform = 'translateY(20px)';
        
        setTimeout(() => {
            card.style.transition = 'all 0.5s cubic-bezier(0.4, 0, 0.2, 1)';
            card.style.opacity = '1';
            card.style.transform = 'translateY(0)';
        }, 100 + (index * 100));
    });
    
    // Add parallax effect to background
    let ticking = false;
    window.addEventListener('scroll', () => {
        if (!ticking) {
            window.requestAnimationFrame(() => {
                const scrolled = window.pageYOffset;
                const parallax = document.querySelector('.matrix-bg');
                if (parallax) {
                    parallax.style.transform = `translateY(${scrolled * 0.5}px)`;
                }
                ticking = false;
            });
            ticking = true;
        }
    });
    
    // Add hover effect to table rows
    const tableRows = document.querySelectorAll('.cyber-table tbody tr');
    tableRows.forEach(row => {
        row.addEventListener('mouseenter', function() {
            this.style.transition = 'all 0.3s ease';
        });
    });
    
    // Navbar scroll effect
    let lastScroll = 0;
    const navbar = document.querySelector('.navbar');
    
    window.addEventListener('scroll', () => {
        const currentScroll = window.pageYOffset;
        
        if (currentScroll > 50) {
            navbar.style.padding = '0.8rem 2rem';
            navbar.style.boxShadow = '0 12px 48px rgba(0, 217, 255, 0.15)';
        } else {
            navbar.style.padding = '1.2rem 2rem';
            navbar.style.boxShadow = '0 8px 32px rgba(0, 0, 0, 0.4)';
        }
        
        lastScroll = currentScroll;
    });
});

// Add ripple effect to buttons
document.addEventListener('click', function(e) {
    if (e.target.classList.contains('btn-cyber') || e.target.closest('.btn-cyber')) {
        const button = e.target.classList.contains('btn-cyber') ? e.target : e.target.closest('.btn-cyber');
        const ripple = document.createElement('span');
        const rect = button.getBoundingClientRect();
        const size = Math.max(rect.width, rect.height);
        const x = e.clientX - rect.left - size / 2;
        const y = e.clientY - rect.top - size / 2;
        
        ripple.style.width = ripple.style.height = size + 'px';
        ripple.style.left = x + 'px';
        ripple.style.top = y + 'px';
        ripple.classList.add('ripple-effect');
        
        button.appendChild(ripple);
        
        setTimeout(() => ripple.remove(), 600);
    }
});
