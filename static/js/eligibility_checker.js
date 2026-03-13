// Eligibility Checker Logic
const eligibilitySchemes = {
    "PM-KISAN": {
        name: "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
        launchDate: "2018-12-01",
        description: "Income support scheme for all farmer families across the country",
        eligibleStates: ["all"],
        incomeCriteria: { max: 150000 }, // Annual income
        landSizeCriteria: { min: 0.1, max: 2 }, // in hectares
        categoryEligibility: ["General", "OBC", "SC", "ST"],
        farmerType: ["Small", "Marginal", "Medium", "Large"],
        benefits: "₹6,000 per year in three equal installments of ₹2,000 every 4 months",
        benefitsDetails: [
            "Direct benefit transfer to bank accounts",
            "No middlemen involved",
            "Covers all farming families"
        ],
        link: "https://pmkisan.gov.in/",
        status: "Open",
        documentsRequired: ["Aadhaar Card", "Land Records", "Bank Account Details", "Identity Proof"]
    },
    "PMFBY": {
        name: "Pradhan Mantri Fasal Bima Yojana (PMFBY)",
        launchDate: "2016-01-13",
        description: "Comprehensive crop insurance scheme with affordable premiums",
        eligibleStates: ["all"],
        incomeCriteria: {},
        landSizeCriteria: { min: 0.1 },
        categoryEligibility: ["General", "OBC", "SC", "ST"],
        farmerType: ["Small", "Marginal", "Medium", "Large"],
        benefits: "Comprehensive insurance coverage against crop failure, natural calamities, and pest attacks",
        benefitsDetails: [
            "Low premium rates (1.5% for Rabi, 2% for Kharif, 5% for commercial/horticultural crops)",
            "Claims settled within 3 weeks of harvest",
            "Use of technology for quick assessment"
        ],
        link: "https://pmfby.gov.in/",
        status: "Open",
        documentsRequired: ["Aadhaar Card", "Land Records", "Bank Account Details", "Sowing Declaration"]
    },
    "KCC": {
        name: "Kisan Credit Card (KCC)",
        launchDate: "1998-08-01",
        description: "Easy credit access for farmers at subsidized interest rates",
        eligibleStates: ["all"],
        incomeCriteria: {},
        landSizeCriteria: { min: 0.1 },
        categoryEligibility: ["General", "OBC", "SC", "ST"],
        farmerType: ["Small", "Marginal", "Medium", "Large"],
        benefits: "Affordable credit for agricultural needs with interest subvention benefits",
        benefitsDetails: [
            "Loans up to ₹3 lakh at 4% interest rate (7% - 3% subvention)",
            "Flexible repayment options",
            "Crop loan coverage and term loans"
        ],
        link: "https://www.iffcobank.com/msme-agri/kisan-credit-card.html",
        status: "Open",
        documentsRequired: ["Aadhaar Card", "Land Records", "Bank Account Details", "Identity Proof", "2 Passport Photos"]
    },
    "PMKSY": {
        name: "Pradhan Mantri Krishi Sinchayee Yojana (PMKSY)",
        launchDate: "2015-07-01",
        description: "Scheme to improve farm productivity through better water management",
        eligibleStates: ["all"],
        incomeCriteria: {},
        landSizeCriteria: { min: 0.1 },
        categoryEligibility: ["General", "OBC", "SC", "ST"],
        farmerType: ["Small", "Marginal"],
        benefits: "Financial assistance for micro-irrigation and water conservation",
        benefitsDetails: [
            "Up to 55% subsidy for small/marginal farmers (45% for others)",
            "Drip and sprinkler irrigation support",
            "Water harvesting structures"
        ],
        link: "https://pmksy.gov.in/",
        status: "Open",
        documentsRequired: ["Aadhaar Card", "Land Records", "Bank Account Details", "Land Possession Certificate"]
    },
    "PKVY": {
        name: "Paramparagat Krishi Vikas Yojana (PKVY)",
        launchDate: "2015-06-01",
        description: "Promotion of organic farming in India",
        eligibleStates: ["all"],
        incomeCriteria: { max: 300000 },
        landSizeCriteria: { min: 0.4, max: 4 }, // 1-10 acres
        categoryEligibility: ["General", "OBC", "SC", "ST"],
        farmerType: ["Small", "Marginal", "Medium"],
        benefits: "Financial assistance of ₹50,000 per hectare/3 years for organic farming",
        benefitsDetails: [
            "₹31,000 per hectare for organic inputs",
            "₹8,000 per hectare for value addition and marketing",
            "₹11,000 per hectare for certification and training"
        ],
        link: "https://pgsindia-ncof.gov.in/PKVY/PKVY_Home.aspx",
        status: "Open",
        documentsRequired: ["Aadhaar Card", "Land Records", "Bank Account Details", "Organic Farming Plan"]
    },
    "SMAM": {
        name: "Sub-Mission on Agricultural Mechanization (SMAM)",
        launchDate: "2014-15",
        description: "Promotion of agricultural mechanization among small and marginal farmers",
        eligibleStates: ["all"],
        incomeCriteria: { max: 500000 },
        landSizeCriteria: { min: 0.4 }, // 1+ acres
        categoryEligibility: ["General", "OBC", "SC", "ST"],
        farmerType: ["Small", "Marginal", "Medium"],
        benefits: "Financial assistance for purchasing agricultural machinery and equipment",
        benefitsDetails: [
            "50% subsidy for individual farmers (up to ₹1.25 lakh)",
            "Higher subsidies for SC/ST farmers",
            "Special provisions for women farmers"
        ],
        link: "https://farmech.dac.gov.in/SMAM/home.aspx",
        status: "Open",
        documentsRequired: ["Aadhaar Card", "Land Records", "Bank Account Details", "Quotation of Equipment"]
    },
    "PKVY": {
        name: "Paramparagat Krishi Vikas Yojana (PKVY)",
        launchDate: "2015-04-01",
        eligibleStates: ["all"],
        incomeCriteria: {},
        landSizeCriteria: { min: 0.4, max: 4 }, // 1-10 acres
        categoryEligibility: ["General", "OBC", "SC", "ST"],
        farmerType: ["Small", "Marginal"],
        benefits: "₹50,000 per hectare for 3 years for organic farming",
        link: "https://pgsindia-ncof.gov.in/PKVY/PKVY_Home.aspx",
        status: "Open"
    }
};

// Indian states array
const indianStates = [
    'Andhra Pradesh', 'Arunachal Pradesh', 'Assam', 'Bihar', 'Chhattisgarh',
    'Goa', 'Gujarat', 'Haryana', 'Himachal Pradesh', 'Jharkhand',
    'Karnataka', 'Kerala', 'Madhya Pradesh', 'Maharashtra', 'Manipur',
    'Meghalaya', 'Mizoram', 'Nagaland', 'Odisha', 'Punjab',
    'Rajasthan', 'Sikkim', 'Tamil Nadu', 'Telangana', 'Tripura',
    'Uttar Pradesh', 'Uttarakhand', 'West Bengal', 'Andaman and Nicobar Islands',
    'Chandigarh', 'Dadra and Nagar Haveli and Daman and Diu', 'Delhi',
    'Jammu and Kashmir', 'Ladakh', 'Lakshadweep', 'Puducherry'
];

// Initialize the eligibility checker
document.addEventListener('DOMContentLoaded', function() {
    initializeEligibilityForm();
});

function initializeEligibilityForm() {
    const form = document.getElementById('eligibility-form');
    if (!form) return;

    // Populate state dropdown
    const stateSelect = document.getElementById('state');
    if (stateSelect) {
        // Clear existing options except the first one
        while (stateSelect.options.length > 1) {
            stateSelect.remove(1);
        }

        // Add states from the indianStates array
        indianStates.forEach(state => {
            const option = document.createElement('option');
            option.value = state;
            option.textContent = state;
            stateSelect.appendChild(option);
        });
    }

    // Add form validation
    form.addEventListener('submit', handleEligibilityFormSubmit);

    // Add real-time validation
    const requiredFields = form.querySelectorAll('[required]');
    requiredFields.forEach(field => {
        field.addEventListener('input', () => {
            if (field.value.trim() !== '') {
                field.classList.remove('is-invalid');
                const feedback = field.nextElementSibling;
                if (feedback && feedback.classList.contains('invalid-feedback')) {
                    feedback.style.display = 'none';
                }
            }
        });
    });

    // Initialize tooltips
    const tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });
    
    // Form submit handler is already added at the beginning of the function
}

function handleEligibilityFormSubmit(e) {
    e.preventDefault();
    
    // Get form data with null checks
    const form = e.target;
    const formData = {
        name: document.getElementById('farmer-name')?.value.trim() || '',
        age: parseInt(document.getElementById('age')?.value || '0', 10),
        state: document.getElementById('state')?.value || '',
        category: document.getElementById('category')?.value || '',
        farmerType: document.getElementById('farmer-type')?.value || '',
        landSize: parseFloat(document.getElementById('land-size')?.value || '0'),
        incomeGroup: document.getElementById('income-group')?.value || '',
        cropType: document.getElementById('crop-type')?.value || '',
        irrigationType: document.querySelector('input[name="irrigation-type"]:checked')?.value || 'Rainfed'
    };
    
    console.log('Form data:', formData); // Debug log

    // Validate form
    if (!validateForm(formData)) {
        return;
    }

    // Check eligibility
    const eligibleSchemes = checkEligibility(formData);
    
    // Display results
    displayEligibilityResults(eligibleSchemes);
    
    // Show results section
    document.getElementById('eligibility-form-container').style.display = 'none';
    document.getElementById('eligibility-results').style.display = 'block';
}

function validateForm(formData) {
    // Reset previous errors
    document.querySelectorAll('.error-message').forEach(el => el.remove());
    
    let isValid = true;
    
    // Validate name
    if (!formData.name) {
        showError('farmer-name', 'Please enter your name');
        isValid = false;
    }
    
    // Validate age
    if (isNaN(formData.age) || formData.age < 18 || formData.age > 120) {
        showError('age', 'Please enter a valid age (18-120)');
        isValid = false;
    }
    
    // Validate land size
    if (isNaN(formData.landSize) || formData.landSize <= 0) {
        showError('land-size', 'Please enter a valid land size');
        isValid = false;
    }
    
    return isValid;
}

function showError(fieldName, message) {
    const form = document.getElementById('eligibility-form');
    if (!form) return;
    
    const field = form.querySelector(`[name="${fieldName}"]`);
    if (!field) return;
    
    // Find the form group (parent of the input)
    const formGroup = field.closest('.form-group') || field.parentElement;
    if (!formGroup) return;
    
    // Remove existing error if any
    const existingError = formGroup.querySelector('.error-message');
    if (existingError) {
        existingError.remove();
    }
    
    // Add error message
    const errorElement = document.createElement('div');
    errorElement.className = 'error-message';
    errorElement.style.color = '#dc3545';
    errorElement.style.fontSize = '0.875rem';
    errorElement.style.marginTop = '0.25rem';
    errorElement.textContent = message;
    
    formGroup.appendChild(errorElement);
    field.classList.add('is-invalid');
}

function checkEligibility(formData) {
    console.log('Checking eligibility with data:', formData);
    const eligibleSchemes = [];
    
    // Convert land size from acres to hectares if needed (1 acre = 0.4047 hectares)
    const landSizeHectares = formData.landSize * 0.4047;
    console.log('Land size in hectares:', landSizeHectares);
    
    // Get income range
    let minIncome = 0, maxIncome = Number.MAX_SAFE_INTEGER;
    if (formData.incomeGroup) {
        switch(formData.incomeGroup) {
            case '<2.5L':
                maxIncome = 250000;
                break;
            case '2.5-5L':
                minIncome = 250001;
                maxIncome = 500000;
                break;
            case '>5L':
                minIncome = 500001;
                maxIncome = Number.MAX_SAFE_INTEGER;
                break;
        }
    }
    console.log('Income range:', { minIncome, maxIncome });
    
    // Check each scheme
    for (const [schemeId, scheme] of Object.entries(eligibilitySchemes)) {
        console.log(`\nChecking scheme: ${scheme.name}`);
        let isEligible = true;
        
        // Check state eligibility
        if (!scheme.eligibleStates.includes('all') && !scheme.eligibleStates.includes(formData.state)) {
            console.log(`- Failed state check: ${formData.state} not in`, scheme.eligibleStates);
            continue;
        }
        
        // Check category eligibility if category is provided
        if (formData.category && !scheme.categoryEligibility.includes(formData.category)) {
            console.log(`- Failed category check: ${formData.category} not in`, scheme.categoryEligibility);
            continue;
        }
        
        // Check farmer type if provided
        if (formData.farmerType && !scheme.farmerType.includes(formData.farmerType)) {
            console.log(`- Failed farmer type check: ${formData.farmerType} not in`, scheme.farmerType);
            continue;
        }
        
        // Check land size if provided
        if (formData.landSize && scheme.landSizeCriteria) {
            if (scheme.landSizeCriteria.min && landSizeHectares < scheme.landSizeCriteria.min) {
                console.log(`- Failed min land size: ${landSizeHectares} < ${scheme.landSizeCriteria.min}`);
                continue;
            }
            if (scheme.landSizeCriteria.max && landSizeHectares > scheme.landSizeCriteria.max) {
                console.log(`- Failed max land size: ${landSizeHectares} > ${scheme.landSizeCriteria.max}`);
                continue;
            }
        }
        
        // Check income criteria if specified
        if (scheme.incomeCriteria) {
            if (scheme.incomeCriteria.min && maxIncome < scheme.incomeCriteria.min) {
                console.log(`- Failed min income: ${maxIncome} < ${scheme.incomeCriteria.min}`);
                continue;
            }
            if (scheme.incomeCriteria.max && minIncome > scheme.incomeCriteria.max) {
                console.log(`- Failed max income: ${minIncome} > ${scheme.incomeCriteria.max}`);
                continue;
            }
        }
        
        console.log(`- Scheme ${scheme.name} is eligible!`);
        
        // If all checks passed, add to eligible schemes
        eligibleSchemes.push({
            id: schemeId,
            ...scheme,
            eligibilityReason: generateEligibilityReason(scheme, formData, landSizeHectares)
        });
    }
    
    console.log(`\nFound ${eligibleSchemes.length} eligible schemes`);
    
    // Sort schemes: national first, then state-specific, then by launch date (newest first)
    eligibleSchemes.sort((a, b) => {
        // National schemes first
        if (a.eligibleStates.includes('all') && !b.eligibleStates.includes('all')) return -1;
        if (!a.eligibleStates.includes('all') && b.eligibleStates.includes('all')) return 1;
        
        // Then by launch date (newest first)
        return new Date(b.launchDate) - new Date(a.launchDate);
    });
    
    return eligibleSchemes;
}

function generateEligibilityReason(scheme, formData, landSizeHectares) {
    const reasons = [];
    
    // Add land size reason if applicable
    if (scheme.landSizeCriteria) {
        if (scheme.landSizeCriteria.min && scheme.landSizeCriteria.max) {
            reasons.push(`Your land size (${formData.landSize.toFixed(2)} acres) meets the requirement of ${scheme.landSizeCriteria.min.toFixed(2)}-${scheme.landSizeCriteria.max.toFixed(2)} hectares`);
        } else if (scheme.landSizeCriteria.min) {
            reasons.push(`Your land size (${formData.landSize.toFixed(2)} acres) meets the minimum requirement of ${scheme.landSizeCriteria.min.toFixed(2)} hectares`);
        } else if (scheme.landSizeCriteria.max) {
            reasons.push(`Your land size (${formData.landSize.toFixed(2)} acres) is within the maximum limit of ${scheme.landSizeCriteria.max.toFixed(2)} hectares`);
        }
    }
    
    // Add income reason if applicable
    if (scheme.incomeCriteria) {
        if (scheme.incomeCriteria.min && scheme.incomeCriteria.max) {
            reasons.push(`Your income falls within the required range of ₹${scheme.incomeCriteria.min.toLocaleString()}-${scheme.incomeCriteria.max.toLocaleString()}`);
        } else if (scheme.incomeCriteria.min) {
            reasons.push(`Your income meets the minimum requirement of ₹${scheme.incomeCriteria.min.toLocaleString()}`);
        } else if (scheme.incomeCriteria.max) {
            reasons.push(`Your income is within the maximum limit of ₹${scheme.incomeCriteria.max.toLocaleString()}`);
        }
    }
    
    // Add category reason if not general
    if (formData.category !== 'General' && scheme.categoryEligibility.includes(formData.category)) {
        reasons.push(`You belong to the eligible category: ${formData.category}`);
    }
    
    // Add farmer type reason
    reasons.push(`You are a ${formData.farmerType} farmer, which is eligible for this scheme`);
    
    return reasons;
}

function displayEligibilityResults(eligibleSchemes) {
    const resultsContainer = document.getElementById('eligibility-results');
    
    if (!resultsContainer) {
        console.error('Results container not found');
        return;
    }
    
    // Clear previous results
    resultsContainer.innerHTML = '';
    
    // Add back button
    const backButton = document.createElement('button');
    backButton.className = 'btn btn-outline-primary mb-4';
    backButton.innerHTML = '<i class="fas fa-arrow-left me-2"></i>Back to Form';
    backButton.onclick = () => {
        document.getElementById('eligibility-form-container').style.display = 'block';
        resultsContainer.style.display = 'none';
        // Scroll to top
        resultsContainer.scrollIntoView({ behavior: 'smooth' });
    };
    
    // Add heading with result count
    const heading = document.createElement('div');
    heading.className = 'd-flex justify-content-between align-items-center mb-4';
    heading.innerHTML = `
        <h3 class="mb-0">
            ${eligibleSchemes.length} Scheme${eligibleSchemes.length !== 1 ? 's' : ''} Available
            <small class="text-muted d-block mt-1" style="font-size: 0.8rem">
                Based on your profile information
            </small>
        </h3>
    `;
    heading.prepend(backButton);
    resultsContainer.appendChild(heading);
    
    if (eligibleSchemes.length === 0) {
        const noResults = document.createElement('div');
        noResults.className = 'alert alert-info';
        noResults.innerHTML = `
            <div class="d-flex align-items-center">
                <i class="fas fa-info-circle me-3" style="font-size: 1.5rem"></i>
                <div>
                    <h5 class="alert-heading">No schemes found</h5>
                    <p class="mb-0">Based on the information provided, you don't qualify for any schemes at this time. 
                    Please check back later or contact your local agriculture office for more information.</p>
                </div>
            </div>
        `;
        resultsContainer.appendChild(noResults);
        return;
    }
    
    // Create cards for each eligible scheme
    const row = document.createElement('div');
    row.className = 'row g-4';
    
    // Group by national and state schemes
    const nationalSchemes = [];
    const stateSchemes = [];
    
    eligibleSchemes.forEach(scheme => {
        if (scheme.eligibleStates.includes('all')) {
            nationalSchemes.push(scheme);
        } else {
            stateSchemes.push(scheme);
        }
    });
    
    // Function to create scheme card
    const createSchemeCard = (scheme) => {
        const col = document.createElement('div');
        col.className = 'col-12';
        
        const card = document.createElement('div');
        card.className = 'card h-100 border-0 shadow-sm';
        
        // Format launch date
        const launchDate = new Date(scheme.launchDate).toLocaleDateString('en-IN', {
            year: 'numeric',
            month: 'long',
            day: 'numeric'
        });
        
        // Create card HTML
        card.innerHTML = `
            <div class="card-header bg-white border-bottom-0 pb-0">
                <div class="d-flex justify-content-between align-items-start">
                    <div>
                        <h4 class="text-primary mb-1">${scheme.name}</h4>
                        <p class="text-muted mb-2">
                            <i class="far fa-calendar-alt me-1"></i> 
                            Launched: ${launchDate}
                            ${scheme.eligibleStates.includes('all') ? 
                                '<span class="badge bg-success-soft ms-2">National</span>' : 
                                '<span class="badge bg-info-soft ms-2">State</span>'}
                        </p>
                    </div>
                    <span class="badge ${scheme.status === 'Open' ? 'bg-success' : 'bg-secondary'}">
                        ${scheme.status}
                    </span>
                </div>
            </div>
            <div class="card-body">
                <h5 class="h6 text-uppercase text-muted mb-3">Scheme Overview</h5>
                <p class="mb-4">${scheme.description}</p>
                
                <div class="row g-3 mb-4">
                    <div class="col-md-6">
                        <div class="bg-light p-3 rounded h-100">
                            <h6 class="h6 text-uppercase text-muted mb-3">Key Benefits</h6>
                            <div class="text-primary mb-2">${scheme.benefits}</div>
                            <ul class="list-unstyled mb-0">
                                ${scheme.benefitsDetails ? scheme.benefitsDetails.map(benefit => 
                                    `<li class="mb-2">
                                        <i class="fas fa-check-circle text-success me-2"></i>
                                        ${benefit}
                                    </li>`
                                ).join('') : ''}
                            </ul>
                        </div>
                    </div>
                    <div class="col-md-6">
                        <div class="bg-light p-3 rounded h-100">
                            <h6 class="h6 text-uppercase text-muted mb-3">Eligibility Criteria</h6>
                            <ul class="list-unstyled mb-0">
                                ${scheme.eligibilityReason.map(reason => 
                                    `<li class="mb-2">
                                        <i class="fas fa-check-circle text-success me-2"></i>
                                        ${reason}
                                    </li>`
                                ).join('')}
                            </ul>
                        </div>
                    </div>
                </div>
                
                <div class="bg-light p-3 rounded mb-4">
                    <h6 class="h6 text-uppercase text-muted mb-3">Required Documents</h6>
                    <div class="d-flex flex-wrap gap-2">
                        ${scheme.documentsRequired ? scheme.documentsRequired.map(doc => 
                            `<span class="badge bg-light text-dark border">${doc}</span>`
                        ).join('') : ''}
                    </div>
                </div>
                
                <div class="d-flex flex-wrap justify-content-between align-items-center">
                    <div class="text-muted small">
                        <i class="fas fa-info-circle me-1"></i> 
                        For more details and to apply, click the button below
                    </div>
                    <a href="${scheme.link}" target="_blank" class="btn btn-primary">
                        <i class="fas fa-external-link-alt me-2"></i> Apply Now
                    </a>
                </div>
            </div>
        `;
        
        col.appendChild(card);
        return col;
    };
    
    // Add national schemes section
    if (nationalSchemes.length > 0) {
        const sectionHeader = document.createElement('div');
        sectionHeader.className = 'col-12';
        sectionHeader.innerHTML = `
            <div class="d-flex align-items-center mb-3">
                <div class="bg-primary text-white rounded-circle d-flex align-items-center justify-content-center" style="width: 36px; height: 36px;">
                    <i class="fas fa-flag"></i>
                </div>
                <h4 class="ms-3 mb-0">National Schemes</h4>
            </div>
        `;
        row.appendChild(sectionHeader);
        
        nationalSchemes.forEach(scheme => {
            row.appendChild(createSchemeCard(scheme));
        });
    }
    
    // Add state schemes section if any
    if (stateSchemes.length > 0) {
        const sectionHeader = document.createElement('div');
        sectionHeader.className = 'col-12 mt-5';
        sectionHeader.innerHTML = `
            <div class="d-flex align-items-center mb-3">
                <div class="bg-info text-white rounded-circle d-flex align-items-center justify-content-center" style="width: 36px; height: 36px;">
                    <i class="fas fa-map-marker-alt"></i>
                </div>
                <h4 class="ms-3 mb-0">State-Specific Schemes</h4>
            </div>
            <p class="text-muted">The following schemes are available in your state</p>
        `;
        row.appendChild(sectionHeader);
        
        stateSchemes.forEach(scheme => {
            row.appendChild(createSchemeCard(scheme));
        });
    }
    
    // Add some custom styles
    const style = document.createElement('style');
    style.textContent = `
        .card {
            transition: transform 0.2s, box-shadow 0.2s;
            border-radius: 0.75rem !important;
            overflow: hidden;
        }
        .card:hover {
            transform: translateY(-5px);
            box-shadow: 0 0.5rem 1.5rem rgba(0, 0, 0, 0.1) !important;
        }
        .card-header {
            border-bottom: 1px solid rgba(0,0,0,.05);
            padding: 1.5rem 1.5rem 0.5rem;
        }
        .card-body {
            padding: 1.5rem;
        }
        .bg-success-soft {
            background-color: rgba(25, 135, 84, 0.1) !important;
            color: #198754 !important;
        }
        .bg-info-soft {
            background-color: rgba(13, 202, 240, 0.1) !important;
            color: #0dcaf0 !important;
        }
        .h6.text-uppercase {
            letter-spacing: 0.5px;
            font-size: 0.75rem;
            font-weight: 600;
        }
        .btn-outline-primary {
            border-width: 2px;
            font-weight: 500;
        }
    `;
    document.head.appendChild(style);
    
    resultsContainer.appendChild(row);
    
    // Show results section and hide form
    document.getElementById('eligibility-form-container').style.display = 'none';
    resultsContainer.style.display = 'block';
    
    // Scroll to results
    resultsContainer.scrollIntoView({ behavior: 'smooth' });
}

// Initialize the form when the DOM is fully loaded
document.addEventListener('DOMContentLoaded', function() {
    initializeEligibilityForm();
});

// Function to open the eligibility checker modal
function openEligibilityChecker() {
    // Reset form
    const form = document.getElementById('eligibility-form');
    if (form) {
        form.reset();
    }
    
    // Show form and hide results
    document.getElementById('eligibility-form-container').style.display = 'block';
    document.getElementById('eligibility-results').style.display = 'none';
    
    // Open modal
    openModal('eligibility-modal');
}
