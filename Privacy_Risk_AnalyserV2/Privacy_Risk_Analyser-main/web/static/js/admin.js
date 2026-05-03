// Admin JavaScript

let statusCheckInterval = null;

async function runCrawler() {
    const runBtn = document.getElementById('runCrawlerBtn');
    const stopBtn = document.getElementById('stopCrawlerBtn');
    const progressDiv = document.getElementById('crawler-progress');
    const resultsDiv = document.getElementById('crawler-results');
    
    // Disable button
    runBtn.disabled = true;
    runBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> STARTING...';
    
    // Show progress
    progressDiv.style.display = 'block';
    resultsDiv.style.display = 'none';
    
    try {
        const response = await fetch('/api/run-crawler', {
            method: 'POST'
        });
        
        const data = await response.json();
        
        if (response.ok) {
            // Start monitoring status
            statusCheckInterval = setInterval(checkCrawlerStatus, 2000);
            stopBtn.style.display = 'inline-block';
        } else {
            showError(data.error || 'Failed to start crawler');
            resetUI();
        }
        
    } catch (error) {
        showError('Network error. Please try again.');
        resetUI();
    }
}

async function checkCrawlerStatus() {
    try {
        const response = await fetch('/api/crawler-status');
        const status = await response.json();
        
        // Update progress bar
        const progressBar = document.getElementById('progress-bar');
        progressBar.style.width = status.progress + '%';
        progressBar.textContent = status.progress + '%';
        
        // Update status message
        document.getElementById('crawler-status').textContent = status.status_message;
        
        // Update last run
        if (status.last_run) {
            document.getElementById('last-run').textContent = new Date(status.last_run).toLocaleString();
        }
        
        // Update items collected
        if (status.breaches_collected) {
            document.getElementById('items-collected').textContent = status.breaches_collected.toLocaleString();
        }
        
        // Check if complete
        if (!status.running && status.progress === 100) {
            clearInterval(statusCheckInterval);
            
            // Show results
            const resultsDiv = document.getElementById('crawler-results');
            const resultText = document.getElementById('crawler-result-text');
            resultText.textContent = status.status_message;
            resultsDiv.style.display = 'block';
            
            // Reset UI
            setTimeout(() => {
                resetUI();
                // Reload page to update stats
                location.reload();
            }, 3000);
        }
        
        // Check if error
        if (!status.running && status.progress === 0 && status.status_message.includes('Error')) {
            clearInterval(statusCheckInterval);
            showError(status.status_message);
            resetUI();
        }
        
    } catch (error) {
        console.error('Error checking crawler status:', error);
    }
}

function resetUI() {
    const runBtn = document.getElementById('runCrawlerBtn');
    const stopBtn = document.getElementById('stopCrawlerBtn');
    
    runBtn.disabled = false;
    runBtn.innerHTML = '<i class="fas fa-play"></i> RUN CRAWLER';
    stopBtn.style.display = 'none';
}

function showError(message) {
    const resultsDiv = document.getElementById('crawler-results');
    const resultText = document.getElementById('crawler-result-text');
    
    resultsDiv.className = 'alert alert-danger alert-cyber mt-3';
    resultText.textContent = message;
    resultsDiv.style.display = 'block';
}

// Auto-refresh stats
setInterval(async () => {
    try {
        const response = await fetch('/api/statistics');
        const stats = await response.json();
        
        // Update all stat numbers
        const breachesEl = document.querySelector('.stat-number');
        if (breachesEl) {
            breachesEl.textContent = stats.total_breaches.toLocaleString();
        }
        
    } catch (error) {
        console.error('Error updating stats:', error);
    }
}, 10000); // Every 10 seconds
