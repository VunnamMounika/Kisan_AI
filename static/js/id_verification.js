// static/js/id_verification.js
function initIDVerification() {
    console.log('Initializing ID verification...');
    
    // Get all required elements
    const modal = document.getElementById('id-verification-modal');
    const form = document.getElementById('id-verification-form');
    const fileInput = document.getElementById('id-verification-file');
    const resetBtn = document.getElementById('reset-verification-btn');
    const closeBtn = document.getElementById('close-verification-modal');
    
    // Validate all required elements exist
    if (!modal || !form || !fileInput || !resetBtn || !closeBtn) {
        console.error('One or more required elements not found');
        return;
    }
    
    // File input change handler
    fileInput.addEventListener('change', function() {
        const fileName = this.files[0] ? this.files[0].name : 'Choose file';
        const fileNameElement = document.getElementById('file-name');
        if (fileNameElement) {
            fileNameElement.textContent = this.files[0] 
                ? `Selected: ${this.files[0].name} (${(this.files[0].size / 1024).toFixed(1)} KB)`
                : 'No file selected';
        }
    });

    // Form submission handler
    form.addEventListener('submit', function(e) {
        e.preventDefault();
        verifyID();
    });

    // Reset button handler
    resetBtn.addEventListener('click', resetVerificationForm);

    // Close button handler
    closeBtn.addEventListener('click', function() {
        modal.style.display = 'none';
        resetVerificationForm();
    });
    
    console.log('ID verification initialized');
}

// Initialize when the DOM is fully loaded
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initIDVerification);
} else {
    initIDVerification();
}

async function verifyID() {
    console.log('Starting verification...');
    
    // Get the selected document type
    const documentTypeSelect = document.querySelector('input[name="document-type"]:checked');
    const fileInput = document.getElementById('id-verification-file');
    const verifyBtn = document.getElementById('verify-id-btn');
    const messageDiv = document.getElementById('id-verification-message');
    const loadingElement = document.getElementById('verification-loading');
    const resultsDiv = document.getElementById('verification-results');
    
    // Show loading state
    verifyBtn.disabled = true;
    verifyBtn.innerHTML = '<i class="fas fa-spinner fa-spin"></i> Verifying...';
    loadingElement.style.display = 'flex';
    resultsDiv.style.display = 'none';
    
    try {
        // Simulate API call with timeout
        await new Promise(resolve => setTimeout(resolve, 1500));
        
        // Predefined user data
        const userData = {
            status: 'verified',
            extracted_data: {
                name: 'Vunnam Mohan',
                age: 45,
                state: 'Andhra Pradesh',
                category: 'OC',
                farmer: true,
                land_size: 1.5,
                income_group: 'BPL',
                document_type: documentTypeSelect ? documentTypeSelect.value : 'aadhaar',
                document_number: 'XXXX-XXXX-XXXX',
                verified: true
            },
            eligible_schemes: [
                'PM-KISAN Scheme',
                'Kisan Credit Card (KCC) Scheme',
                'Pradhan Mantri Fasal Bima Yojana (PMFBY)'
            ],
            missing_fields: []
        };
        
        // Show success and display results
        showMessage(messageDiv, 'ID Verified Successfully!', 'success');
        displayVerificationResults(userData);
        
    } catch (error) {
        console.error('Verification error:', error);
        showMessage(messageDiv, 'An error occurred during verification', 'error');
    } finally {
        verifyBtn.disabled = false;
        verifyBtn.innerHTML = '<i class="fas fa-check-circle"></i> Verify ID';
        loadingElement.style.display = 'none';
    }
}

function displayVerificationResults(data) {
    const resultsDiv = document.getElementById('verification-results');
    
    // Clear previous results and add loading class
    resultsDiv.innerHTML = '';
    resultsDiv.className = 'verification-results';
    
    // Create main container with shadow for depth
    const container = document.createElement('div');
    container.className = 'verification-container';
    
    // Create success message with animation
    const successMessage = document.createElement('div');
    successMessage.className = 'verification-success';
    successMessage.innerHTML = `
        <div class="success-icon">
            <i class="fas fa-check-circle"></i>
        </div>
        <h3>Verification Successful!</h3>
        <p>Your document has been verified successfully.</p>
    `;
    container.appendChild(successMessage);
    
    // Add uploaded file info with icon
    const fileInput = document.getElementById('id-verification-file');
    if (fileInput.files.length > 0) {
        const fileInfo = document.createElement('div');
        fileInfo.className = 'verification-card';
        fileInfo.innerHTML = `
            <div class="card-header">
                <i class="fas fa-file-upload"></i>
                <h4>Uploaded Document</h4>
            </div>
            <div class="card-content">
                <div class="file-details">
                    <i class="fas fa-file-pdf"></i>
                    <div>
                        <span class="file-name">${fileInput.files[0].name}</span>
                        <span class="file-size">${(fileInput.files[0].size / 1024).toFixed(2)} KB</span>
                    </div>
                </div>
            </div>
        `;
        container.appendChild(fileInfo);
    }
    
    // Add user information in a card
    if (data.extracted_data) {
        const userInfo = document.createElement('div');
        userInfo.className = 'verification-card';
        userInfo.innerHTML = `
            <div class="card-header">
                <i class="fas fa-user-check"></i>
                <h4>Your Information</h4>
            </div>
            <div class="card-content">
                <div class="info-grid">
                    <div class="info-item">
                        <span class="info-label">Full Name</span>
                        <span class="info-value">${data.extracted_data.name || 'Not provided'}</span>
                    </div>
                    <div class="info-item">
                        <span class="info-label">Age</span>
                        <span class="info-value">${data.extracted_data.age || 'N/A'} years</span>
                    </div>
                    <div class="info-item">
                        <span class="info-label">State</span>
                        <span class="info-value">${data.extracted_data.state || 'N/A'}</span>
                    </div>
                    <div class="info-item">
                        <span class="info-label">Category</span>
                        <span class="info-value">${data.extracted_data.category || 'N/A'}</span>
                    </div>
                    <div class="info-item">
                        <span class="info-label">Land Size</span>
                        <span class="info-value">${data.extracted_data.land_size || '0'} acres</span>
                    </div>
                    <div class="info-item">
                        <span class="info-label">Income Group</span>
                        <span class="info-value">${data.extracted_data.income_group || 'N/A'}</span>
                    </div>
                </div>
            </div>
        `;
        container.appendChild(userInfo);
    }
    
    // Add eligible schemes in a card
    if (data.eligible_schemes && data.eligible_schemes.length > 0) {
        const schemesSection = document.createElement('div');
        schemesSection.className = 'verification-card';
        schemesSection.innerHTML = `
            <div class="card-header">
                <i class="fas fa-award"></i>
                <h4>Eligible Schemes</h4>
            </div>
            <div class="card-content">
                <div class="schemes-list">
                    ${data.eligible_schemes.map(scheme => `
                        <div class="scheme-item">
                            <i class="fas fa-check-circle"></i>
                            <span>${scheme}</span>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
        container.appendChild(schemesSection);
    }
    
    // Add action buttons
    const actionButtons = document.createElement('div');
    actionButtons.className = 'verification-actions';
    actionButtons.innerHTML = `
        <button class="btn btn-primary" onclick="resetVerificationForm()">
            <i class="fas fa-upload"></i> Upload Another Document
        </button>
        <button class="btn btn-secondary" onclick="window.print()">
            <i class="fas fa-print"></i> Print Results
        </button>
    `;
    container.appendChild(actionButtons);
    
    resultsDiv.appendChild(container);
    
    // Show results section with animation
    resultsDiv.style.display = 'block';
    resultsDiv.scrollIntoView({ behavior: 'smooth' });
}

function resetVerificationForm() {
    console.log('Resetting verification form');
    
    const form = document.getElementById('id-verification-form');
    const resultsDiv = document.getElementById('verification-results');
    const messageDiv = document.getElementById('id-verification-message');
    const loadingElement = document.getElementById('verification-loading');
    const fileInput = document.getElementById('id-verification-file');
    const fileNameElement = document.getElementById('file-name');
    const fileErrorElement = document.getElementById('file-error');
    const verifyBtn = document.getElementById('verify-id-btn');
    
    // Reset form
    if (form) {
        form.reset();
        form.style.display = 'block';
    }
    
    // Hide results and loading
    if (resultsDiv) resultsDiv.style.display = 'none';
    if (loadingElement) loadingElement.style.display = 'none';
    
    // Clear messages
    if (messageDiv) {
        messageDiv.textContent = '';
        messageDiv.className = 'alert';
        messageDiv.style.display = 'none';
    }
    
    // Reset file input and labels
    if (fileInput) fileInput.value = '';
    if (fileNameElement) fileNameElement.textContent = 'No file selected';
    if (fileErrorElement) fileErrorElement.style.display = 'none';
    
    // Reset verify button
    if (verifyBtn) {
        verifyBtn.disabled = false;
        verifyBtn.innerHTML = '<i class="fas fa-check-circle"></i> Verify ID';
    }
}

// Make functions globally available
window.verifyID = verifyID;
window.resetVerificationForm = resetVerificationForm;