// Search JavaScript

document.getElementById('searchForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const email = document.getElementById('email').value.trim();
    const username = document.getElementById('username').value.trim();
    const phone = document.getElementById('phone').value.trim();
    
    // Validation
    if (!email && !username && !phone) {
        showError('Please provide at least one identifier (email, username, or phone)');
        return;
    }
    
    // Show loading
    document.getElementById('loading').style.display = 'block';
    document.getElementById('results').style.display = 'none';
    hideError();
    
    try {
        const response = await fetch('/api/search', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ email, username, phone })
        });
        
        console.log('Response status:', response.status);
        
        const data = await response.json();
        console.log('Response data:', data);
        
        if (response.ok) {
            displayResults(data);
        } else {
            showError(data.error || 'Search failed');
            document.getElementById('loading').style.display = 'none';
        }
        
    } catch (error) {
        console.error('Search error:', error);
        showError(`Network error: ${error.message}. Please make sure the server is running.`);
        document.getElementById('loading').style.display = 'none';
    }
});

function displayResults(data) {
    document.getElementById('loading').style.display = 'none';
    document.getElementById('results').style.display = 'block';
    
    // Update summary
    document.getElementById('breaches-found').textContent = data.summary.total_breaches;
    document.getElementById('total-exposed').textContent = data.summary.unique_data_types;
    document.getElementById('overall-risk').textContent = data.summary.overall_risk_score;
    
    // Risk level badge
    const riskLevel = data.summary.risk_level;
    const badgeElement = document.getElementById('risk-level-badge');
    let badgeClass = 'risk-low';
    
    if (riskLevel === 'CRITICAL') badgeClass = 'risk-critical';
    else if (riskLevel === 'HIGH') badgeClass = 'risk-high';
    else if (riskLevel === 'MEDIUM') badgeClass = 'risk-medium';
    
    badgeElement.innerHTML = `<span class="risk-badge ${badgeClass}">${riskLevel}</span>`;
    
    // Timeline
    const timelineBody = document.getElementById('breach-timeline');
    timelineBody.innerHTML = '';
    
    data.timeline.forEach(breach => {
        const row = document.createElement('tr');
        
        const riskClass = breach.risk_score >= 80 ? 'risk-critical' :
                         breach.risk_score >= 60 ? 'risk-high' :
                         breach.risk_score >= 40 ? 'risk-medium' : 'risk-low';
        
        const riskLabel = breach.risk_score >= 80 ? 'CRITICAL' :
                         breach.risk_score >= 60 ? 'HIGH' :
                         breach.risk_score >= 40 ? 'MEDIUM' : 'LOW';
        
        row.innerHTML = `
            <td><strong>${breach.name}</strong></td>
            <td>${breach.breach_date || 'Unknown'}</td>
            <td><span class="risk-badge ${riskClass}">${riskLabel}</span></td>
            <td>${breach.data_classes.join(', ')}</td>
            <td>${breach.description || 'No description available'}</td>
        `;
        
        timelineBody.appendChild(row);
    });
    
    // Recommendations
    const recsContainer = document.getElementById('recommendations');
    recsContainer.innerHTML = '';
    
    if (data.recommendations && data.recommendations.length > 0) {
        const list = document.createElement('ul');
        list.style.lineHeight = '2';
        
        data.recommendations.forEach(rec => {
            const li = document.createElement('li');
            li.innerHTML = `<i class="fas fa-shield-alt" style="color: var(--neon-green);"></i> ${rec}`;
            list.appendChild(li);
        });
        
        recsContainer.appendChild(list);
    } else {
        recsContainer.innerHTML = '<p class="text-secondary">No breaches found. Your data appears safe!</p>';
    }
    
    // Scroll to results
    document.getElementById('results').scrollIntoView({ behavior: 'smooth' });
}

function showError(message) {
    const alert = document.getElementById('error-alert');
    alert.textContent = message;
    alert.style.display = 'block';
}

function hideError() {
    document.getElementById('error-alert').style.display = 'none';
}
