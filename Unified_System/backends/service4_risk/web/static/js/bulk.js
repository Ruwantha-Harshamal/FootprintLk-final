// Bulk Upload JavaScript

document.getElementById('uploadForm').addEventListener('submit', async function(e) {
    e.preventDefault();
    
    const fileInput = document.getElementById('file');
    const file = fileInput.files[0];
    
    if (!file) {
        showError('Please select a file');
        return;
    }
    
    // Validate file type
    if (!file.name.endsWith('.xlsx') && !file.name.endsWith('.xls')) {
        showError('Please upload an Excel file (.xlsx or .xls)');
        return;
    }
    
    // Show loading
    document.getElementById('loading').style.display = 'block';
    document.getElementById('results').style.display = 'none';
    hideError();
    
    // Create form data
    const formData = new FormData();
    formData.append('file', file);
    
    try {
        const response = await fetch('/api/bulk-upload', {
            method: 'POST',
            body: formData
        });
        
        const data = await response.json();
        
        if (response.ok) {
            displayResults(data);
        } else {
            showError(data.error || 'Upload failed');
            document.getElementById('loading').style.display = 'none';
        }
        
    } catch (error) {
        showError('Network error. Please try again.');
        document.getElementById('loading').style.display = 'none';
    }
});

function displayResults(data) {
    document.getElementById('loading').style.display = 'none';
    document.getElementById('results').style.display = 'block';
    
    // Update statistics
    const stats = data.statistics;
    document.getElementById('total-processed').textContent = stats.total_individuals;
    document.getElementById('total-affected').textContent = stats.individuals_with_breaches;
    document.getElementById('total-safe').textContent = stats.individuals_without_breaches;
    document.getElementById('avg-risk').textContent = stats.average_risk_score.toFixed(1);
    
    // Download button
    const resultFile = data.result_file;
    document.getElementById('result-file').textContent = resultFile;
    document.getElementById('download-btn').href = '/data/analysis/' + resultFile.split('/').pop();
    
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
