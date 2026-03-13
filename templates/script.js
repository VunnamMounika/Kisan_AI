/* ============================================
   KisanAI Dashboard - Language Detection
   ============================================ */

let currentLanguage = 'en';
let userLanguagePreference = 'en';

// ============================================
// Detect and Initialize Language
// ============================================

function initializeLanguage() {
    // Fetch user's saved language preference from backend
    fetch('/api/user')
        .then(res => res.json())
        .then(data => {
            if (data.preferred_language) {
                currentLanguage = data.preferred_language;
                userLanguagePreference = data.preferred_language;
                
                // Update sidebar language selector
                document.getElementById('language-select').value = currentLanguage;
                
                // Update all modal language selectors to match user preference
                document.getElementById('chat-lang').value = currentLanguage;
                document.getElementById('diagnose-lang').value = currentLanguage;
                document.getElementById('market-lang').value = currentLanguage;
                document.getElementById('scheme-lang').value = currentLanguage;
                
                console.log('User language preference detected:', currentLanguage);
            }
        })
        .catch(err => console.error('Error fetching user language:', err));
}

// ============================================
// Modal Functions
// ============================================

function openModal(modalId) {
    document.getElementById(modalId).style.display = 'block';
}

function closeModal(modalId) {
    document.getElementById(modalId).style.display = 'none';
}

window.onclick = function(event) {
    if (event.target.classList.contains('modal')) {
        event.target.style.display = 'none';
    }
}

// ============================================
// Image Preview
// ============================================

function previewImage(inputId, previewId) {
    const file = document.getElementById(inputId).files[0];
    const preview = document.getElementById(previewId);
    if (file) {
        const reader = new FileReader();
        reader.onload = function(e) {
            preview.src = e.target.result;
            preview.style.display = 'block';
        };
        reader.readAsDataURL(file);
    }
}

// ============================================
// Chat Assistant - Language Detected
// ============================================

function sendChat() {
    const message = document.getElementById('chat-input').value;
    // Use detected language from modal selector or user preference
    const language = document.getElementById('chat-lang').value || currentLanguage;
    
    if (!message.trim()) {
        showMessage('chat-message', 'Please enter a question', 'error');
        return;
    }
    
    showLoading('chat-loading', true);
    
    fetch('/api/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            text: message,
            lang: language  // Send detected language
        })
    })
    .then(res => res.json())
    .then(data => {
        showLoading('chat-loading', false);
        if (data.error) {
            showMessage('chat-message', 'Error: ' + data.error, 'error');
        } else {
            const response = document.getElementById('chat-response');
            // Display response in user's language
            response.textContent = data.response || data.answer || 'Response received in ' + language;
            response.classList.add('show');
            document.getElementById('chat-input').value = '';
        }
    })
    .catch(err => {
        showLoading('chat-loading', false);
        showMessage('chat-message', 'Error: ' + err.message, 'error');
    });
}

// ============================================
// Crop Diagnosis - Language Detected
// ============================================

function diagnoseCrop() {
    const file = document.getElementById('crop-file').files[0];
    const cropType = document.getElementById('crop-type').value;
    const language = document.getElementById('diagnose-lang').value || currentLanguage;
    
    if (!file || cropType === 'Select crop') {
        showMessage('diagnose-message', 'Please select a crop and upload an image', 'error');
        return;
    }
    
    showLoading('diagnose-loading', true);
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('crop', cropType);
    formData.append('lang', language);  // Send detected language
    
    fetch('/api/diagnose', {
        method: 'POST',
        body: formData
    })
    .then(res => res.json())
    .then(data => {
        showLoading('diagnose-loading', false);
        if (data.error) {
            showMessage('diagnose-message', 'Error: ' + data.error, 'error');
        } else {
            const response = document.getElementById('diagnose-response');
            // Display diagnosis in user's language
            response.textContent = data.diagnosis || data.result || 'Diagnosis completed in ' + language;
            response.classList.add('show');
            showMessage('diagnose-message', 'Diagnosis completed successfully', 'success');
        }
    })
    .catch(err => {
        showLoading('diagnose-loading', false);
        showMessage('diagnose-message', 'Error: ' + err.message, 'error');
    });
}

// ============================================
// Market Prices - Language Detected
// ============================================

function getMarketPrices() {
    const crop = document.getElementById('market-crop').value;
    const region = document.getElementById('market-region').value;
    const language = document.getElementById('market-lang').value || currentLanguage;
    
    showLoading('market-loading', true);
    
    fetch(`/api/market-prices?commodity=${crop}&state=${region}&lang=${language}`, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(res => res.json())
    .then(data => {
        showLoading('market-loading', false);
        const response = document.getElementById('market-response');
        
        if (data.error) {
            response.innerHTML = `<div class="price-card"><p>Error: ${data.error}</p></div>`;
        } else if (data.prices || data.data) {
            const prices = data.prices || data.data || [];
            let html = '';
            
            if (Array.isArray(prices)) {
                prices.forEach(p => {
                    html += `
                        <div class="price-card">
                            <div class="price-title">${p.commodity || crop} (${p.state || region})</div>
                            <div class="price-details">
                                <div class="price-item">
                                    <div class="price-label">Min Price</div>
                                    <div class="price-value">₹${p.min_price || p.minPrice || 'N/A'}</div>
                                </div>
                                <div class="price-item">
                                    <div class="price-label">Max Price</div>
                                    <div class="price-value">₹${p.max_price || p.maxPrice || 'N/A'}</div>
                                </div>
                                <div class="price-item">
                                    <div class="price-label">Current</div>
                                    <div class="price-value">₹${p.current_price || p.price || p.currentPrice || 'N/A'}</div>
                                </div>
                            </div>
                        </div>
                    `;
                });
            } else {
                html = `
                    <div class="price-card">
                        <div class="price-title">${crop} (${region})</div>
                        <div class="price-details">
                            <div class="price-item">
                                <div class="price-label">Min Price</div>
                                <div class="price-value">₹${prices.min_price || 'N/A'}</div>
                            </div>
                            <div class="price-item">
                                <div class="price-label">Max Price</div>
                                <div class="price-value">₹${prices.max_price || 'N/A'}</div>
                            </div>
                            <div class="price-item">
                                <div class="price-label">Current</div>
                                <div class="price-value">₹${prices.current_price || 'N/A'}</div>
                            </div>
                        </div>
                    </div>
                `;
            }
            response.innerHTML = html;
        }
    })
    .catch(err => {
        showLoading('market-loading', false);
        const response = document.getElementById('market-response');
        response.innerHTML = `<div class="price-card"><p>Error: ${err.message}</p></div>`;
    });
}

// ============================================
// Price Alerts
// ============================================

function setPriceAlert() {
    const crop = document.getElementById('alert-crop').value;
    const price = document.getElementById('alert-price').value;
    const type = document.querySelector('input[name="alert-type"]:checked').value;
    
    if (!price) {
        showMessage('alerts-message', 'Please enter a target price', 'error');
        return;
    }
    
    fetch('/api/price-alerts', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            commodity: crop,
            threshold: price,
            alert_type: type
        })
    })
    .then(res => res.json())
    .then(data => {
        if (data.error) {
            showMessage('alerts-message', 'Error: ' + data.error, 'error');
        } else {
            showMessage('alerts-message', `Price alert set for ${crop} at ₹${price} (${type})`, 'success');
            document.getElementById('alert-price').value = '';
        }
    })
    .catch(err => {
        showMessage('alerts-message', 'Error: ' + err.message, 'error');
    });
}

// ============================================
// Government Schemes - Language Detected
// ============================================

function getSchemes() {
    const state = document.getElementById('scheme-state').value;
    const language = document.getElementById('scheme-lang').value || currentLanguage;
    
    showLoading('scheme-loading', true);
    
    fetch(`/api/schemes?lang=${language}`, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(res => res.json())
    .then(data => {
        showLoading('scheme-loading', false);
        const response = document.getElementById('scheme-response');
        
        if (data.error) {
            response.innerHTML = `<div style="background: #f8d7da; padding: 15px; border-radius: 8px; color: #721c24;">Error: ${data.error}</div>`;
        } else if (data.schemes || data.data) {
            const schemes = data.schemes || data.data || [];
            let html = '';
            
            if (Array.isArray(schemes) && schemes.length > 0) {
                schemes.forEach(scheme => {
                    html += `
                        <div style="background: #f9f9f9; padding: 15px; border-radius: 8px; margin-bottom: 10px;">
                            <strong>${scheme.name || scheme.title || 'Government Scheme'}</strong><br>
                            <small>${scheme.description || scheme.details || 'No details available'}</small>
                        </div>
                    `;
                });
            } else {
                html = `
                    <div style="background: #f9f9f9; padding: 15px; border-radius: 8px; margin-bottom: 10px;">
                        <strong>PM Kisan Samman Nidhi</strong><br>
                        <small>₹6000/year in 3 installments | All eligible farmers</small>
                    </div>
                    <div style="background: #f9f9f9; padding: 15px; border-radius: 8px; margin-bottom: 10px;">
                        <strong>Soil Health Card Scheme</strong><br>
                        <small>Free soil testing | Better fertilizer recommendations</small>
                    </div>
                    <div style="background: #f9f9f9; padding: 15px; border-radius: 8px; margin-bottom: 10px;">
                        <strong>Pradhan Mantri Fasal Bima Yojana</strong><br>
                        <small>Crop insurance for natural calamities</small>
                    </div>
                `;
            }
            response.innerHTML = html;
        }
    })
    .catch(err => {
        showLoading('scheme-loading', false);
        const response = document.getElementById('scheme-response');
        response.innerHTML = `<div style="background: #f8d7da; padding: 15px; border-radius: 8px; color: #721c24;">Error: ${err.message}</div>`;
    });
}

// ============================================
// Subscribe
// ============================================

function subscribe() {
    const email = document.getElementById('subscribe-email').value;
    if (!email) {
        showMessage('subscribe-message', 'Please enter your email', 'error');
        return;
    }
    
    const categories = [];
    if (document.getElementById('sub-weather').checked) categories.push('weather');
    if (document.getElementById('sub-prices').checked) categories.push('prices');
    if (document.getElementById('sub-tips').checked) categories.push('tips');
    if (document.getElementById('sub-schemes').checked) categories.push('schemes');
    
    fetch('/api/scheme-notifications', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            categories: categories,
            frequency: 'weekly'
        })
    })
    .then(res => res.json())
    .then(data => {
        if (data.error) {
            showMessage('subscribe-message', 'Error: ' + data.error, 'error');
        } else {
            showMessage('subscribe-message', 'Subscription successful! Check your email for confirmation.', 'success');
            document.getElementById('subscribe-email').value = '';
            setTimeout(() => {
                closeModal('subscribe-modal');
            }, 2000);
        }
    })
    .catch(err => {
        showMessage('subscribe-message', 'Error: ' + err.message, 'error');
    });
}

// ============================================
// Language Selection
// ============================================

function setLanguage() {
    const lang = document.getElementById('language-select').value;
    currentLanguage = lang;
    userLanguagePreference = lang;
    
    // Update all modal selectors
    document.getElementById('chat-lang').value = lang;
    document.getElementById('diagnose-lang').value = lang;
    document.getElementById('market-lang').value = lang;
    document.getElementById('scheme-lang').value = lang;
    
    fetch('/api/language', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            language: lang
        })
    })
    .then(res => res.json())
    .then(data => {
        if (data.success) {
            console.log('Language changed to:', lang);
        }
    })
    .catch(err => console.error('Error changing language:', err));
}

// ============================================
// Helper Functions
// ============================================

function showLoading(elementId, show) {
    const element = document.getElementById(elementId);
    if (element) {
        element.style.display = show ? 'block' : 'none';
    }
}

function showMessage(elementId, text, type) {
    const element = document.getElementById(elementId);
    if (element) {
        element.textContent = text;
        element.className = `message ${type}`;
        element.style.display = 'block';
    }
}

function logout() {
    if (confirm('Are you sure you want to logout?')) {
        window.location.href = '/logout';
    }
}

// ============================================
// Initialize on Page Load
// ============================================

document.addEventListener('DOMContentLoaded', function() {
    console.log('KisanAI Dashboard loaded');
    
    // Initialize language from user preference
    initializeLanguage();
    
    // Fetch and display user data
    fetch('/api/user')
        .then(res => res.json())
        .then(data => {
            if (data.user) {
                document.getElementById('sidebar-user-name').textContent = data.user.name || 'Farmer User';
                if (data.user.phone !== 'guest') {
                    document.getElementById('sidebar-user-phone').textContent = data.user.phone || '+91-XXXXXXXXXX';
                } else {
                    document.getElementById('sidebar-user-phone').textContent = 'Guest Mode';
                }
            }
        })
        .catch(err => console.error('Error fetching user data:', err));
});
