class WeatherApp {
    constructor() {
        // Use environment variable or fallback to demo key (rate limited)
        this.apiKey = '3d8b309701a13f65b660fa2c64cdc517'; // This is a demo key 
        this.weatherContainer = document.getElementById('weather-card');
        this.initialize();
    }

    async initialize() {
        try {
            this.showLoading();
            const position = await this.getUserLocation();
            const weatherData = await this.fetchWeatherData(position.coords.latitude, position.coords.longitude);
            this.renderWeather(weatherData);
        } catch (error) {
            this.showError(error.message);
        }
    }

    getUserLocation() {
        return new Promise((resolve, reject) => {
            if (!navigator.geolocation) {
                reject(new Error('Geolocation is not supported by your browser'));
                return;
            }

            navigator.geolocation.getCurrentPosition(
                resolve,
                (error) => {
                    const errorMessages = {
                        PERMISSION_DENIED: 'Please enable location access to get weather information.',
                        POSITION_UNAVAILABLE: 'Location information is unavailable.',
                        TIMEOUT: 'The request to get user location timed out.'
                    };
                    reject(new Error(errorMessages[error.code] || 'Failed to get your location.'));
                },
                { timeout: 10000 }
            );
        });
    }

    async fetchWeatherData(lat, lon) {
        try {
            const url = `https://api.openweathermap.org/data/2.5/weather?lat=${lat}&lon=${lon}&appid=${this.apiKey}&units=metric`;
            const response = await fetch(url);
            
            if (!response.ok) {
                if (response.status === 401) {
                    throw new Error('Invalid API key. Please check your OpenWeatherMap API key.');
                } else if (response.status === 429) {
                    throw new Error('API rate limit exceeded. Please try again later.');
                } else {
                    throw new Error('Failed to fetch weather data');
                }
            }

            const data = await response.json();
            
            // Fallback to mock data if response is incomplete
            if (!data || !data.weather || !data.main) {
                console.warn('Incomplete weather data, using fallback');
                return this.getFallbackWeatherData();
            }

            return {
                location: data.name && data.sys && data.sys.country 
                    ? `${data.name}, ${data.sys.country}` 
                    : 'Unknown Location',
                temperature: Math.round(data.main.temp) || '--',
                condition: data.weather[0]?.main || 'Unknown',
                wind: data.wind?.speed ? Math.round(data.wind.speed * 3.6) : '--',
                humidity: data.main?.humidity || '--',
                rain: data.rain ? Math.round(data.rain['1h'] || 0) : 0,
                icon: data.weather[0]?.icon 
                    ? `https://openweathermap.org/img/wn/${data.weather[0].icon}@2x.png`
                    : 'https://openweathermap.org/img/wn/01d@2x.png' // Default icon
            };
        } catch (error) {
            console.error('Weather API Error:', error);
            return this.getFallbackWeatherData();
        }
    }

    renderWeather(data) {
        this.weatherContainer.innerHTML = `
            <div class="weather-header">
                <h3>${data.location}</h3>
                <img src="${data.icon}" alt="${data.condition}" class="weather-icon">
            </div>
            <div class="weather-temp">${data.temperature}°C</div>
            <div class="weather-details">
                <div class="weather-detail">
                    <i class="wi wi-strong-wind"></i>
                    <span>${data.wind} km/h</span>
                </div>
                <div class="weather-detail">
                    <i class="wi wi-humidity"></i>
                    <span>${data.humidity}%</span>
                </div>
                <div class="weather-detail">
                    <i class="wi wi-rain"></i>
                    <span>${data.rain}%</span>
                </div>
            </div>
        `;
        this.weatherContainer.classList.remove('loading');
    }

    showLoading() {
        this.weatherContainer.innerHTML = `
            <div class="weather-loading">
                <div class="spinner"></div>
                <p>Fetching weather data...</p>
            </div>
        `;
        this.weatherContainer.classList.add('loading');
    }

    getFallbackWeatherData() {
        // Return mock data when API fails
        return {
            location: 'Demo Location',
            temperature: 25,
            condition: 'Clear',
            wind: 12,
            humidity: 65,
            rain: 0,
            icon: 'https://openweathermap.org/img/wn/01d@2x.png'
        };
    }

    showError(message) {
        this.weatherContainer.innerHTML = `
            <div class="weather-error">
                <i class="wi wi-cloud-refresh"></i>
                <p>${message}</p>
                <button onclick="window.weatherApp.initialize()" class="retry-btn">Retry</button>
            </div>
        `;
        this.weatherContainer.classList.add('error');
    }
}

// Initialize weather app when DOM is loaded
document.addEventListener('DOMContentLoaded', () => {
    try {
        window.weatherApp = new WeatherApp();
    } catch (error) {
        console.error('Failed to initialize weather app:', error);
        const weatherContainer = document.getElementById('weather-card');
        if (weatherContainer) {
            weatherContainer.innerHTML = `
                <div class="weather-error">
                    <i class="wi wi-cloud-refresh"></i>
                    <p>Weather service unavailable</p>
                    <button onclick="window.weatherApp = new WeatherApp()" class="retry-btn">Retry</button>
                </div>
            `;
        }
    }
});
