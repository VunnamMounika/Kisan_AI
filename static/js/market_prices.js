// static/js/market_prices.js

// Cache DOM elements
let marketPricesContainer;
let marketPricesTable;
let commoditySelect;
let stateSelect;
let marketSelect;
let refreshBtn;

// Initialize market prices functionality
function initMarketPrices() {
    console.log('Initializing market prices...');
    
    // Get DOM elements
    marketPricesContainer = document.getElementById('market-prices-container');
    marketPricesTable = document.getElementById('market-prices-table');
    commoditySelect = document.getElementById('commodity-select');
    stateSelect = document.getElementById('state-select');
    marketSelect = document.getElementById('market-select');
    refreshBtn = document.getElementById('refresh-prices-btn');
    
    // Add event listeners
    if (commoditySelect) commoditySelect.addEventListener('change', fetchMarketPrices);
    if (stateSelect) stateSelect.addEventListener('change', updateMarketsDropdown);
    if (marketSelect) marketSelect.addEventListener('change', fetchMarketPrices);
    if (refreshBtn) refreshBtn.addEventListener('click', fetchMarketPrices);
    
    // Initial data load
    fetchMarketPrices();
    
    console.log('Market prices initialized');
}

// Fetch market prices from the API
async function fetchMarketPrices() {
    if (!commoditySelect) return;
    
    const commodity = commoditySelect.value;
    const state = stateSelect ? stateSelect.value : '';
    const market = marketSelect ? marketSelect.value : '';
    
    // Show loading state
    if (marketPricesTable) {
        marketPricesTable.innerHTML = `
            <tr>
                <td colspan="6" class="text-center">
                    <div class="spinner-border text-primary" role="status">
                        <span class="visually-hidden">Loading...</span>
                    </div>
                    <p class="mt-2">Fetching market prices...</p>
                </td>
            </tr>`;
    }
    
    try {
        // Build query parameters with proper encoding
        const params = new URLSearchParams();
        params.append('commodity', commodity);
        if (state) params.append('state', state);
        if (market) params.append('mandi', market);
        
        // Make API request with encoded parameters
        const response = await fetch(`/api/market-prices?${params.toString()}`);
        const data = await response.json();
        
        if (!response.ok) {
            throw new Error(data.error || 'Failed to fetch market prices');
        }
        
        // Update UI with market prices
        updateMarketPricesTable(data.records || []);
        
    } catch (error) {
        console.error('Error fetching market prices:', error);
        if (marketPricesTable) {
            marketPricesTable.innerHTML = `
                <tr>
                    <td colspan="6" class="text-center text-danger">
                        <i class="fas fa-exclamation-circle me-2"></i>
                        ${error.message || 'Failed to load market prices. Please try again.'}
                    </td>
                </tr>`;
        }
    }
}

// Update the markets dropdown based on selected state
async function updateMarketsDropdown() {
    if (!stateSelect || !marketSelect) return;
    
    const state = stateSelect.value;
    
    // Reset and disable market select while loading
    marketSelect.innerHTML = '<option value="">All Markets</option>';
    marketSelect.disabled = true;
    
    if (!state) {
        marketSelect.disabled = false;
        return;
    }
    
    try {
        // In a real app, you might fetch markets for the selected state
        // For now, we'll just simulate a small delay and add some sample markets
        await new Promise(resolve => setTimeout(resolve, 500));
        
        // Sample markets - in a real app, this would come from an API
        const markets = {
            'karnataka': ['Bangalore', 'Mysore', 'Hubli', 'Belgaum', 'Gulbarga'],
            'maharashtra': ['Mumbai', 'Pune', 'Nagpur', 'Nashik', 'Aurangabad'],
            'andhra pradesh': ['Vijayawada', 'Guntur', 'Nellore', 'Kurnool', 'Tirupati'],
            'tamil nadu': ['Chennai', 'Coimbatore', 'Madurai', 'Salem', 'Tiruchirappalli']
        };
        
        // Add markets for the selected state
        const stateMarkets = markets[state.toLowerCase()] || [];
        stateMarkets.forEach(market => {
            const option = document.createElement('option');
            option.value = market;
            option.textContent = market;
            marketSelect.appendChild(option);
        });
        
        marketSelect.disabled = false;
        
    } catch (error) {
        console.error('Error loading markets:', error);
        marketSelect.disabled = false;
    }
}

// Format price with proper currency and number formatting
function formatPrice(price) {
    const num = parseInt(price) || 0;
    return `₹${num.toLocaleString('en-IN')}`;
}

// Format date to DD/MM/YYYY format
function formatDate(dateString) {
    if (!dateString) return new Date().toLocaleDateString('en-GB');
    
    try {
        // Try parsing different date formats
        let date;
        if (dateString.includes('/')) {
            // Handle DD/MM/YYYY format
            const [day, month, year] = dateString.split('/').map(Number);
            date = new Date(year, month - 1, day);
        } else {
            // Try parsing ISO format
            date = new Date(dateString);
        }
        
        return date.toLocaleDateString('en-GB'); // Returns DD/MM/YYYY
    } catch (e) {
        console.error('Error formatting date:', e);
        return dateString || 'N/A';
    }
}

// Update the market prices table with new data
function updateMarketPricesTable(prices) {
    if (!marketPricesTable) return;
    
    if (!prices || prices.length === 0) {
        marketPricesTable.innerHTML = `
            <tr>
                <td colspan="7" class="text-center py-4">
                    <i class="fas fa-info-circle me-2"></i>
                    No market prices available for the selected filters.
                </td>
            </tr>`;
        return;
    }
    
    // Clear existing rows
    marketPricesTable.innerHTML = '';
    
    // Add header row
    const thead = document.createElement('thead');
    thead.innerHTML = `
        <tr>
            <th>Market</th>
            <th>Commodity</th>
            <th>Variety</th>
            <th class="text-end">Min Price</th>
            <th class="text-end">Max Price</th>
            <th class="text-end">Modal Price</th>
            <th>Date</th>
        </tr>`;
    marketPricesTable.appendChild(thead);
    
    // Add data rows
    const tbody = document.createElement('tbody');
    
    // Sort by market name for better organization
    const sortedPrices = [...prices].sort((a, b) => {
        return (a.market || '').localeCompare(b.market || '');
    });
    
    sortedPrices.forEach(price => {
        const row = document.createElement('tr');
        const modalPrice = parseInt(price.modal_price || 0);
        const minPrice = parseInt(price.min_price || 0);
        const maxPrice = parseInt(price.max_price || 0);
        
        // Calculate price change (if previous price is available)
        const previousPrice = modalPrice * 0.95; // Mock previous price (in a real app, this would come from the API)
        const priceChange = modalPrice - previousPrice;
        const priceChangePercent = Math.round((priceChange / previousPrice) * 100);
        
        row.innerHTML = `
            <td class="market-name">${price.market || 'N/A'}</td>
            <td class="commodity-name">${(price.commodity || 'N/A').charAt(0).toUpperCase() + (price.commodity || '').slice(1)}</td>
            <td>${(price.variety || 'Common').charAt(0).toUpperCase() + (price.variety || '').slice(1)}</td>
            <td class="text-end">${formatPrice(minPrice)}</td>
            <td class="text-end">${formatPrice(maxPrice)}</td>
            <td class="text-end fw-bold">
                ${formatPrice(modalPrice)}
                ${priceChange !== 0 ? `
                    <span class="price-change ${priceChange > 0 ? 'price-up' : 'price-down'}">
                        <i class="fas fa-arrow-${priceChange > 0 ? 'up' : 'down'}"></i>
                        ${Math.abs(priceChangePercent)}%
                    </span>
                ` : ''}
            </td>
            <td class="date">${formatDate(price.arrival_date)}</td>`;
            
        tbody.appendChild(row);
    });
    
    marketPricesTable.appendChild(tbody);
}

// Initialize when the DOM is fully loaded
if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initMarketPrices);
} else {
    initMarketPrices();
}

// Export functions for testing or other modules
if (typeof module !== 'undefined' && module.exports) {
    module.exports = {
        initMarketPrices,
        fetchMarketPrices,
        updateMarketsDropdown,
        updateMarketPricesTable
    };
}
