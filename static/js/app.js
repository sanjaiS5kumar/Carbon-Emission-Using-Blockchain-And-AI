// Blue Carbon Registry - Frontend JavaScript
const API_BASE_URL = 'http://localhost:5000';

let currentPredictionData = null;

// Check API Status on Load
document.addEventListener('DOMContentLoaded', () => {
    checkAPIStatus();
    setupEventListeners();
});

// Check if API is running
async function checkAPIStatus() {
    try {
        const response = await fetch(`${API_BASE_URL}/`);
        const data = await response.json();

        if (data.status === 'success') {
            document.getElementById('apiStatus').textContent = '✓ Online';
            document.getElementById('apiStatus').style.color = '#66bb6a';
            showToast('API Connected Successfully', 'success');
        }
    } catch (error) {
        document.getElementById('apiStatus').textContent = '✗ Offline';
        document.getElementById('apiStatus').style.color = '#ef5350';
        showToast('API Connection Failed. Please start the server.', 'error');
    }
}

// Setup Event Listeners
function setupEventListeners() {
    // Prediction Form
    document.getElementById('predictionForm').addEventListener('submit', handlePrediction);

    // Blockchain Form
    document.getElementById('blockchainForm').addEventListener('submit', handleBlockchainRegistration);

    // Balance Check Form
    document.getElementById('balanceForm').addEventListener('submit', handleBalanceCheck);

    // Action Buttons
    document.getElementById('registerBlockchainBtn').addEventListener('click', registerCurrentPrediction);
    document.getElementById('downloadReportBtn').addEventListener('click', downloadReport);

    // Smooth Scrolling
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function (e) {
            e.preventDefault();
            const target = document.querySelector(this.getAttribute('href'));
            if (target) {
                target.scrollIntoView({ behavior: 'smooth', block: 'start' });
            }
        });
    });
}

// Handle Prediction Form Submit
async function handlePrediction(e) {
    e.preventDefault();

    // Get form data
    const formData = {
        carbon_emission: parseFloat(document.getElementById('carbonEmission').value),
        company_name: document.getElementById('companyName').value,
        activity_type: document.getElementById('activityType').value,
        location: document.getElementById('location').value,
        timeframe: parseInt(document.getElementById('timeframe').value)
    };

    try {
        console.log('[DEBUG] Sending prediction request with data:', formData);

        const response = await fetch(`${API_BASE_URL}/api/predict`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(formData)
        });

        console.log('[DEBUG] Response status:', response.status);
        console.log('[DEBUG] Response OK:', response.ok);

        const data = await response.json();
        console.log('[DEBUG] Response data:', data);

        if (data.status === 'success') {
            currentPredictionData = {
                ...formData,
                ...data.data
            };
            displayResults(data.data, formData);
            showToast('Prediction completed successfully!', 'success');
        } else {
            console.error('[ERROR] API returned error:', data);
            showToast('Prediction failed. Please try again.', 'error');
        }
    } catch (error) {
        console.error('[ERROR] Prediction failed:', error);
        showToast('Failed to get prediction. Please make sure server is running.', 'error');
    }
}

// Display Results
function displayResults(data, formData) {
    try {
        // Show results section
        const resultsDiv = document.getElementById('predictionResults');
        if (resultsDiv) {
            resultsDiv.style.display = 'block';
        }

        // Update summary cards with safe fallbacks
        const resultCredits = document.getElementById('resultCredits');
        const resultEmission = document.getElementById('resultEmission');
        const resultTrend = document.getElementById('resultTrend');
        const resultRisk = document.getElementById('resultRisk');

        if (resultCredits) resultCredits.textContent = (data.carbon_credits_required || 0).toFixed(2);
        if (resultEmission) resultEmission.textContent = (data.current_emission || 0).toFixed(2) + ' kg';
        if (resultTrend) resultTrend.textContent = (data.trend_analysis?.trend || 'N/A').toUpperCase();
        if (resultRisk) resultRisk.textContent = (data.risk_assessment || 'N/A').toUpperCase();

        console.log('[DEBUG] Results displayed successfully');
    } catch (displayError) {
        console.error('[ERROR] Error displaying results:', displayError);
    }
    riskCard.className = `summary-card risk-${risk}`;
    document.getElementById('riskLevel').textContent = risk.toUpperCase();

    // Display predictions chart
    displayPredictionsChart(data.predictions);

    // Display recommendations
    displayRecommendations(data.recommendations);

    // Scroll to results
    document.getElementById('results').scrollIntoView({ behavior: 'smooth' });
}

// Display Predictions Chart
function displayPredictionsChart(predictions) {
    const chartContainer = document.getElementById('predictionsChart');

    // Get first 12 predictions for display
    const displayPredictions = predictions.slice(0, 12);

    // Find max value for scaling
    const maxValue = Math.max(...displayPredictions.map(p => p.predicted_emission));

    // Create chart HTML
    let chartHTML = '<div class="chart-bar">';

    displayPredictions.forEach(pred => {
        const height = (pred.predicted_emission / maxValue) * 100;
        chartHTML += `
            <div class="chart-bar-item" style="height: ${height}%">
                <span class="chart-bar-value">${pred.predicted_emission.toFixed(0)}</span>
                <span class="chart-bar-label">M${pred.month}</span>
            </div>
        `;
    });

    chartHTML += '</div>';
    chartHTML += '<p style="text-align: center; margin-top: 2rem; color: #666;">Monthly Emission Forecast (kg CO₂)</p>';

    chartContainer.innerHTML = chartHTML;
}

// Display Recommendations
function displayRecommendations(recommendations) {
    const container = document.getElementById('recommendations');

    let html = '';

    recommendations.forEach(rec => {
        html += `
            <div class="recommendation-item priority-${rec.priority}">
                <div class="recommendation-header">
                    <span class="recommendation-title">${rec.title}</span>
                    <span class="recommendation-badge ${rec.priority}">${rec.priority.toUpperCase()}</span>
                </div>
                <div class="recommendation-category">
                    <strong>Category:</strong> ${rec.category}
                </div>
                <div class="recommendation-description">
                    ${rec.description}
                </div>
                ${rec.actions && rec.actions.length > 0 ? `
                    <div>
                        <strong>Recommended Actions:</strong>
                        <ul class="recommendation-actions">
                            ${rec.actions.map(action => `<li>${action}</li>`).join('')}
                        </ul>
                    </div>
                ` : ''}
            </div>
        `;
    });

    container.innerHTML = html;
}

// Register Current Prediction on Blockchain
async function registerCurrentPrediction() {
    if (!currentPredictionData) {
        showToast('No prediction data available. Please run a prediction first.', 'error');
        return;
    }

    const data = {
        company_name: currentPredictionData.company_name,
        carbon_emission: currentPredictionData.current_emission,
        carbon_credits: currentPredictionData.carbon_credits_required,
        wallet_address: '0x0000000000000000000000000000000000000000'
    };

    try {
        const response = await fetch(`${API_BASE_URL}/api/register-emission`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        if (result.status === 'success') {
            showToast('Successfully registered on blockchain!', 'success');

            // Show transaction hash
            const modal = `
                <div style="background: #e8f5e9; padding: 1.5rem; border-radius: 8px; margin-top: 1rem; border-left: 4px solid #66bb6a;">
                    <h4 style="margin-bottom: 0.5rem;">✓ Blockchain Registration Successful</h4>
                    <p><strong>Transaction Hash:</strong></p>
                    <div class="tx-hash">${result.transaction_hash}</div>
                    <p style="margin-top: 1rem; color: #666;">Your emission data has been permanently recorded on the blockchain.</p>
                </div>
            `;

            const resultsDiv = document.getElementById('results');
            resultsDiv.insertAdjacentHTML('beforeend', modal);
        } else {
            throw new Error(result.message || 'Registration failed');
        }
    } catch (error) {
        showToast(`Error: ${error.message}`, 'error');
    }
}

// Download PDF Report
async function downloadReport() {
    if (!currentPredictionData) {
        showToast('No prediction data available. Please run a prediction first.', 'error');
        return;
    }

    showToast('Generating PDF report...', 'success');

    try {
        const response = await fetch(`${API_BASE_URL}/api/download-report`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(currentPredictionData)
        });

        if (response.ok) {
            const blob = await response.blob();
            const url = window.URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `${currentPredictionData.company_name}_Carbon_Report.pdf`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            window.URL.revokeObjectURL(url);

            showToast('Report downloaded successfully!', 'success');
        } else {
            throw new Error('Failed to generate report');
        }
    } catch (error) {
        showToast(`Error: ${error.message}`, 'error');
    }
}

// Handle Blockchain Registration Form
async function handleBlockchainRegistration(e) {
    e.preventDefault();

    const data = {
        company_name: document.getElementById('bcCompanyName').value,
        carbon_emission: parseFloat(document.getElementById('bcEmission').value),
        carbon_credits: parseFloat(document.getElementById('bcCredits').value),
        wallet_address: document.getElementById('walletAddress').value || '0x0000000000000000000000000000000000000000'
    };

    try {
        const response = await fetch(`${API_BASE_URL}/api/register-emission`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(data)
        });

        const result = await response.json();

        const resultDiv = document.getElementById('blockchainResult');

        if (result.status === 'success') {
            resultDiv.className = 'blockchain-result success';
            resultDiv.innerHTML = `
                <h4>✓ Registration Successful</h4>
                <p><strong>Company:</strong> ${data.company_name}</p>
                <p><strong>Emission:</strong> ${data.carbon_emission} kg CO₂</p>
                <p><strong>Credits:</strong> ${data.carbon_credits}</p>
                <p><strong>Transaction Hash:</strong></p>
                <div class="tx-hash">${result.transaction_hash}</div>
            `;
            resultDiv.style.display = 'block';

            showToast('Emission registered on blockchain!', 'success');

            // Reset form
            e.target.reset();
        } else {
            throw new Error(result.message || 'Registration failed');
        }
    } catch (error) {
        const resultDiv = document.getElementById('blockchainResult');
        resultDiv.className = 'blockchain-result error';
        resultDiv.innerHTML = `
            <h4>✗ Registration Failed</h4>
            <p>${error.message}</p>
        `;
        resultDiv.style.display = 'block';

        showToast(`Error: ${error.message}`, 'error');
    }
}

// Handle Balance Check
async function handleBalanceCheck(e) {
    e.preventDefault();

    const walletAddress = document.getElementById('checkWalletAddress').value;

    try {
        const response = await fetch(`${API_BASE_URL}/api/carbon-credits/${walletAddress}`);
        const result = await response.json();

        const resultDiv = document.getElementById('balanceResult');

        if (result.status === 'success') {
            resultDiv.className = 'balance-result';
            resultDiv.innerHTML = `
                <h4><i class="fas fa-wallet"></i> Carbon Credit Balance</h4>
                <p><strong>Wallet Address:</strong></p>
                <div class="tx-hash">${result.wallet_address}</div>
                <p style="margin-top: 1rem;">
                    <strong>Balance:</strong> 
                    <span style="font-size: 1.5rem; color: #1e88e5;">${result.carbon_credits} Credits</span>
                </p>
            `;
            resultDiv.style.display = 'block';

            showToast('Balance retrieved successfully!', 'success');
        } else {
            throw new Error(result.message || 'Failed to get balance');
        }
    } catch (error) {
        showToast(`Error: ${error.message}`, 'error');
    }
}

// Show Toast Notification
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;

    setTimeout(() => {
        toast.className = 'toast';
    }, 3000);
}

// Auto-fill blockchain form from prediction
function autofillBlockchainForm() {
    if (currentPredictionData) {
        document.getElementById('bcCompanyName').value = currentPredictionData.company_name;
        document.getElementById('bcEmission').value = currentPredictionData.current_emission;
        document.getElementById('bcCredits').value = currentPredictionData.carbon_credits_required;
    }
}

